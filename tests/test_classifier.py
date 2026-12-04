import pytest

from clasificador.classifier import DATA_DIR, Classifier
from clasificador.wordstat import Dictionary, Unit


def find_codes(entries, text):
    d = Dictionary([{"path": p, "item": i} for p, i in entries])
    accepted, _ = d.find(Unit.from_text(text), lambda e: e.path[0] == "C" or e.path[0] == "X")
    return [d.entries[m.entry].path[-1].lower() for m in accepted if d.entries[m.entry].path[0] == "C"]


# --- sintaxis de WordStat ---------------------------------------------------
def test_palabra_y_expresion():
    assert find_codes([(["C", "a"], "PERRO")], "Tengo un perro") == ["a"]
    assert find_codes([(["C", "a"], "ME_GUSTA")], "Me gusta leer") == ["a"]
    assert find_codes([(["C", "a"], "PERRO")], "perrote") == []


def test_comodines_y_clases():
    assert find_codes([(["C", "a"], "EMPRESARI*")], "Soy empresaria") == ["a"]
    assert find_codes([(["C", "a"], "CLIENT?")], "cliente") == ["a"]
    assert find_codes([(["C", "a"], "M[ÚU]SICO")], "musico") == ["a"]


def test_expresion_regular_anclada_a_la_respuesta():
    entries = [(["C", "a"], "~^BRILLANTE$")]
    assert find_codes(entries, "Brillante") == ["a"]
    assert find_codes(entries, "Soy brillante") == []


def test_gana_la_coincidencia_mas_larga():
    entries = [(["C", "corta"], "AMIGOS"), (["C", "larga"], "AMIGO_DE_MIS_AMIGOS")]
    assert find_codes(entries, "Amigo de mis amigos") == ["larga"]


def test_misma_palabra_en_dos_categorias():
    entries = [(["C", "lengua"], "FRANCÉS"), (["C", "estado"], "FRANCÉS")]
    assert sorted(find_codes(entries, "francés")) == ["estado", "lengua"]


def test_exclusion_bloquea_si_no_la_usa_ninguna_regla():
    entries = [(["C", "a"], "PERSONA"), (["X", "EXCLUIR"], "LA_PERSONA")]
    assert find_codes(entries, "la persona") == []
    assert find_codes(entries, "una persona") == ["a"]


def test_regla_not_con_categoria():
    entries = [(["C", "nombre"], "@CRISTINA [CRISTINA NOT #NOM /A /C]"), (["E", "NOM"], "SE_LLAMA")]
    assert find_codes(entries, "Cristina") == ["nombre"]
    assert find_codes(entries, "Mi hija se llama Cristina") == []
    # otra cláusula: la exclusión no aplica
    assert find_codes(entries, "Mi perra se llama Luna, Cristina") == ["nombre"]


def test_regla_not_after_con_distancia():
    entries = [(["C", "otros"], "@GUSTA [LE_GUSTA NOT AFTER QUE /A /C5]")]
    assert find_codes(entries, "Le gusta el cine") == ["otros"]
    assert find_codes(entries, "Alguien a quien no le gusta... que le gusta el cine") == ["otros"]
    assert find_codes(entries, "Una persona a la que le gusta el cine") == []


def test_regla_and():
    entries = [
        (["C", "propiedad"], "@PROPIEDAD [#VERBOS AND #COSAS /A /C]"),
        (["E", "VERBOS"], "TENGO"),
        (["E", "COSAS"], "COCHE"),
    ]
    assert find_codes(entries, "Tengo un coche") == ["propiedad"]
    assert find_codes(entries, "Tengo, coche") == []


# --- clasificación con los diccionarios reales --------------------------------
@pytest.fixture(scope="module")
def clf():
    # Los diccionarios no se distribuyen con el código (ver data/README.md)
    if not (DATA_DIR / "sentido.json").exists():
        pytest.skip("diccionarios no disponibles en data/")
    return Classifier()


@pytest.mark.parametrize("frase, sentido", [
    ("Soy inteligente", "AUTOEVALUACION"),        # atributo -> autoevaluación
    ("Brillante", "AUTOESTIMA"),                  # el diccionario de sentido anula el atributo
    ("Soy mecánico", "ACTIVA"),                   # referencia activa sin atributo
    ("Soy una chica", "FISICA"),                  # referencia biosocial
    ("Tengo dos hermanos", "COLECTIVA"),          # referencia familiar
    ("Un ser humano", "GENERALES"),               # solo referencias genéricas
    ("Me gusta vivir en la ciudad", "PREFERENCIAS"),
    ("Tengo un coche", "PROPIEDAD"),
    ("Le gusta el cine", "SOBRE OTROS"),
    ("¿Qué hora es?", "EVASION"),
    ("Magnífico", "AUTOEVALUACION"),              # el tesauro solo trae MAGNIFICO, sin tilde
    ("Esponja", "METAFORA"),                      # metáfora: el diccionario gana al atributo
    ("Un alien", "METAFORA"),                     # adiciones_sentido.csv
    ("Soy marciana", "METAFORA"),
    ("No creo en la justicia", "CREENCIAS"),      # duda + referencia ideológica -> creencia
    ("No creo en nada", "CREENCIAS"),   # Experto A e IA; libro de códigos (creencia religiosa)
    ("Odio los déspotas", "CREENCIAS"),
    ("xyzzy", "EVASION"),                         # sin ninguna categoría -> evasión
])
def test_sentido(clf, frase, sentido):
    assert clf.classify_sentence(frase)["sentido"]["codigo"] == sentido


@pytest.mark.parametrize("frase, sentido", [
    ("Me gusta el futbol", "PREFERENCIAS"),       # ME_GUSTA estaba mal colocada en evasión
    ("Bueno y malo", "AUTOEVALUACION"),           # «~^BUENO» no existía en 2022
    ("Bueno", "AUTOEVALUACION"),
])
def test_sentido_con_diccionario_reparado(clf, frase, sentido):
    """Casos que dependen de data/correcciones_sentido.csv (diccionario de 2022)."""
    assert clf.classify_sentence(frase)["sentido"]["codigo"] == sentido


@pytest.mark.parametrize("frase, sentido", [
    ("No lo tengo claro", "DUDA"),
    ("No lo tengo muy claro", "DUDA"),
    ("No tengo claro quién soy", "DUDA"),
    ("Dudo", "DUDA"),
    ("Qué poner", "DUDA"),
    ("Una hormiga", "METAFORA"),
    ("Soy una hormiga", "METAFORA"),
])
def test_sentido_adiciones(clf, frase, sentido):
    """Casos corregidos a mano en data/adiciones_sentido.csv."""
    assert clf.classify_sentence(frase)["sentido"]["codigo"] == sentido


def test_claro_no_es_atributo_cuando_es_duda(clf):
    assert clf.classify_sentence("No lo tengo claro")["atributos"] == []
    assert [a["codigo"] for a in clf.classify_sentence("Soy claro")["atributos"]] == ["CLARE"]


def test_correcciones_de_contexto(clf):
    """Casos en los que el contexto cambia la lectura de una palabra."""
    # «una persona que…» es una coletilla, no una referencia genérica
    r = clf.classify_sentence("Una persona que se interesa por los demás")
    assert r["sentido"]["codigo"] == "AUTOEVALUACION"
    assert "Definición universal" not in [x["subcategoria"] for x in r["referencias"]]
    r = clf.classify_sentence("Una persona que vive de alquiler")
    assert [x["subcategoria"] for x in r["referencias"]] == ["Casa/hogar"]
    # pero «una persona» a secas sí lo es
    assert clf.classify_sentence("Una persona")["sentido"]["codigo"] == "GENERALES"

    # la posición entre hermanos ancla en la familia
    subs = {x["subcategoria"] for x in clf.classify_sentence("La mayor de 3")["referencias"]}
    assert "Familia nuclear" in subs

    # «la mejor amiga de» es un tipo de amistad, no una autocalificación
    r = clf.classify_sentence("La mejor amiga de mi hermana")
    assert r["atributos"] == []
    assert "Grupo primario no familiar" in [x["subcategoria"] for x in r["referencias"]]
    # «soy la mejor» sin amistad detrás sigue siendo autoestima
    assert clf.classify_sentence("Soy la mejor")["sentido"]["codigo"] == "AUTOESTIMA"

    # dueño/a de una mascota no es un rol laboral
    r = clf.classify_sentence("Dueña de una tortuga")
    assert [x["subcategoria"] for x in r["referencias"]] == ["Casa/hogar"]
    assert "Rol referido al trabajo" in [
        x["subcategoria"] for x in clf.classify_sentence("Dueña de un negocio")["referencias"]]


def test_entradas_defectuosas_del_excel(clf):
    """El tesauro traía una celda vacía que convertía cualquier cero en atributo."""
    assert clf.classify_sentence("Tengo 0 hijos")["atributos"] == []
    assert [x["subcategoria"] for x in clf.classify_sentence("Tengo 0 hijos")["referencias"]] == [
        "Familia nuclear"]
    # y un adjetivo sin código en el Excel se identifica por su forma, no con un número
    assert [a["codigo"] for a in clf.classify_sentence("Soy falsa")["atributos"]] == ["FALSA"]


def test_referencias_y_atributos(clf):
    r = clf.classify_sentence("No soy muy simpática")
    assert [a["codigo"] for a in r["atributos"]] == ["SIMPATIQUE"]
    assert [m["texto"] for m in r["atributos"][0]["modificadores"]] == ["no", "muy"]

    r = clf.classify_sentence("Mi padre es profesor")
    assert {x["subcategoria"] for x in r["referencias"]} == {
        "Familia nuclear", "Denominación específica del trabajo"}


def test_resumen_e_indicadores(clf):
    out = clf.classify(["Soy inteligente", "", "Soy mecánico", "Me gusta vivir en la ciudad", "Tímida"])
    res = out["resumen"]
    assert res["n_frases"] == 4
    assert [f["posicion"] for f in out["frases"]] == [1, 3, 4, 5]
    assert sum(g["n"] for g in res["sentido"]) == 4
    assert res["consensual"]["n"] + res["subconsensual"]["n"] == 4
    assert res["atributos"]["frases_con_atributo"] == 2
    indicadores = {i["nombre"]: i["valor"] for i in res["indicadores"]}
    assert indicadores["Diferenciación"] == 20.0          # 4 frases de 20
    assert indicadores["Atribución"] == 50.0             # 2 de 4 son autoevaluación
    assert 0 <= indicadores["Objetividad"] <= 100


# --- mejoras del 21-09-2026 (libro de códigos, corpus y codificaciones con IA) --------------
@pytest.mark.parametrize("frase, sentido", [
    # frases de la captura revisadas por la usuaria
    ("Soy Sergio G", "FISICA"),                                  # nombres del INE
    ("Soy Lucía", "FISICA"),                                     # con tilde
    ("Soy un chico con Esclerosis Multiple", "FISICA"),          # identidad sanitaria, no propiedad
    ("Soy luz", "METAFORA"),                                     # sustantivo suelto
    ("Soy amor", "METAFORA"),
    ("Soy el chico de las poesías", "EVASION"),                  # frase hecha
    ("Soy el amigo que desearía para mi mismo", "AUTOESTIMA"),
    ("Soy la envidia de muchos", "AUTOESTIMA"),
    ("Soy un ser excepcional", "AUTOESTIMA"),
    ("Soy un ser humano", "GENERALES"),                          # Global consensual, no indefinición
    ("Soy dicotómico", "AUTOEVALUACION"),
    # libro de códigos
    ("Mi marido es camionero", "SOBRE OTROS"),
    ("Quiero montar mi propio negocio", "ASPIRACIONES"),
    ("Me encanta el cine de terror", "PREFERENCIAS"),
    ("Alguien a quien le encanta viajar", "PREFERENCIAS"),
    ("Me encanta mi vida", "AUTOESTIMA"),
    ("Viví diez años en Alemania", "RELATO"),
    ("Soy un volcán dormido", "METAFORA"),
    ("Soy un crack", "AUTOESTIMA"),
    ("Soy un inútil", "AUTOESTIMA"),                             # como sustantivo
    ("Inútil", "AUTOEVALUACION"),                                # como adjetivo
    ("Soy feliz", "AUTOESTIMA"),
    ("No me gusta la hipocresía", "CREENCIAS"),
    ("Hay que cuidar el planeta", "CREENCIAS"),
    ("Me gusta estar con mis amigos", "AUTOEVALUACION"),         # gusto por relaciones
    ("Preocupada por el futuro", "AUTOEVALUACION"),              # anímica
    ("Un poco egoísta", "AUTOEVALUACION"),                       # «un poco» ya no anula atributos
    ("Soy un poco cabezota", "AUTOEVALUACION"),                  # adjetivo graduado fuera del tesauro
    ("Creo que esta sociedad es injusta", "CREENCIAS"),          # «creo que» ya no fuerza autoevaluación
    ("Con ganas de trabajar", "ASPIRACIONES"),
    ("Cinéfilo", "PREFERENCIAS"),
    ("Ciudadano del mundo", "GENERALES"),
    ("Soy yo", "GENERALES"),
    ("Me aburre este test", "EVASION"),
    ("No me conozco", "DUDA"),
    ("No se qué poner", "DUDA"),
    ("Tengo tres tortugas", "PROPIEDAD"),
    ("Me gusta estar en casa con mi familia", "AUTOEVALUACION"), # «con» ya no es posesión
])
def test_mejoras_libro_y_corpus(clf, frase, sentido):
    assert clf.classify_sentence(frase)["sentido"]["codigo"] == sentido


def test_quiero_y_futuro(clf):
    assert clf.classify_sentence("Quiero a mi familia")["sentido"]["codigo"] != "ASPIRACIONES"
    assert clf.classify_sentence("Buscaré un camino")["sentido"]["codigo"] != "RELATO"   # futuro, no pretérito


def test_nombres_protegidos_por_nom(clf):
    """Los nombres no cuentan tras un artículo o «mi»; y los que son palabras no están."""
    assert "Nombre" not in [x["subcategoria"] for x in clf.classify_sentence("Mi hija Lucía")["referencias"]]
    assert "Nombre" not in [x["subcategoria"] for x in clf.classify_sentence("Soy un ángel")["referencias"]]
    assert clf.classify_sentence("Leo mucho")["sentido"]["codigo"] == "ACTIVA"
    assert "Identidad local" not in [x["subcategoria"] for x in clf.classify_sentence("Soy el de las gafas")["referencias"]]


def test_motivo_muestra_el_nombre_de_la_regla(clf):
    motivo = clf.classify_sentence("Viví diez años en Alemania")["sentido"]["motivo"]
    assert "@PRETERITO" in motivo and "[~" not in motivo
