"""Combinación de las tres dimensiones para obtener el sentido de cada frase.

Reproduce el proceso original en Stata (Process_old/Elaboracion/1a.CreacionSentido.do,
apartado 4, y 2a.ColapsaCombina.do). WordStat marca con 1/0 cada categoría de cada
diccionario en cada frase y Stata resuelve después los solapamientos en este orden:

  1. `atributos` = la frase tiene algún adjetivo o locución (EX_ATRIBUTO los anula).
  2. `Subcon` = aspiraciones, creencias, preferencias, autoestima, atributos, metáfora,
     duda, indefinición, evasión o ex_sentido. Nótese que «sobre otros», relato y
     propiedad NO cuentan para Subcon.
  3. Las consensuales solo existen si Subcon == 0, y salen de las referencias:
     física (biosocial), activa, colectiva (familiares + grupales + sociales) y
     grupal (cualquiera de las tres). General = referencias genéricas, y se anula si
     la frase es grupal.
  4. El diccionario de sentido anula el atributo; «nada» se anula si hay cualquier otra;
     indefinición se anula ante metáfora o duda.
  5. `ex_sentido` (lista IGNORAR/EX_SENTIDO) fuerza autoevaluación y anula el resto.
  6. Cascada de dominancia, en este orden: evasión, aspiración, creencia, preferencia,
     «sobre otros», relato, propiedad. Metáfora se anula ante autoestima o duda.
  7. Si no queda ninguna categoría, o solo queda «nada», la frase es evasión.

El código final de cada frase se elige como en la parte 8 de ese do-file: gana la
última categoría de la lista, y relato y propiedad se imponen a todas.
"""

# Categorías consensuales derivadas de las referencias (familia -> bandera)
FAMILIA_A_BANDERA = {
    "BIOSOCIAL": "fisicas",
    "ACTIVA": "activas",
    "FAMILIARES": "colectivas",
    "GRUPAL": "colectivas",
    "SOCIAL": "colectivas",
    "GENÉRICA": "generales",
}

SUBCON = ("aspiraciones", "creencias", "preferencias", "autoestima", "atributos",
          "metafora", "duda", "indefinicion", "evasion")
CONSENSUALES = ("grupales", "fisicas", "activas", "colectivas", "generales",
                "relato", "propiedad")
# Orden de la parte 8 del do-file: gana la última que siga activa.
ORDEN_FINAL = ("colectivas", "generales", "atributos", "autoestima", "preferencias",
               "aspiraciones", "creencias", "metafora", "duda", "indefinicion",
               "sobre_otros", "evasion")

# banderas -> (código de la app, categoría, grupo)
CODIGOS = {
    "fisicas": ("FISICA", "Física", "Consensual · grupal"),
    "activas": ("ACTIVA", "Activa", "Consensual · grupal"),
    "colectivas": ("COLECTIVA", "Colectiva", "Consensual · grupal"),
    "generales": ("GENERALES", "General", "Consensual"),
    "relato": ("RELATO", "Relato", "Consensual"),
    "propiedad": ("PROPIEDAD", "Propiedad", "Consensual"),
    "atributos": ("AUTOEVALUACION", "Autoevaluación", "Subconsensual · actitudinal"),
    "autoestima": ("AUTOESTIMA", "Autoestima", "Subconsensual · actitudinal"),
    "preferencias": ("PREFERENCIAS", "Preferencia", "Subconsensual · actitudinal"),
    "aspiraciones": ("ASPIRACIONES", "Aspiración", "Subconsensual · actitudinal"),
    "creencias": ("CREENCIAS", "Creencia", "Subconsensual · global"),
    "metafora": ("METAFORA", "Metáfora", "Subconsensual · global"),
    "duda": ("DUDA", "Duda o desconocimiento de sí", "Subconsensual · global"),
    "indefinicion": ("INDEFINICION", "Indefinición", "Subconsensual · global"),
    "sobre_otros": ("SOBRE OTROS", "Enunciado sobre otros", "Subconsensual · global"),
    "evasion": ("EVASION", "Evasión del test", "Subconsensual · global"),
}
# Nombres de las subcategorías del diccionario de sentido -> banderas
DICCIONARIO_A_BANDERA = {
    "ASPIRACIONES": "aspiraciones", "AUTOESTIMA": "autoestima", "CREENCIAS": "creencias",
    "DUDA": "duda", "EVASION": "evasion", "INDEFINICION": "indefinicion",
    "METAFORA": "metafora", "NADA": "nada", "PREFERENCIAS": "preferencias",
    "PROPIEDAD": "propiedad", "RELATO": "relato", "SOBRE OTROS": "sobre_otros",
}


# «No creo en la justicia» o «odio la corrupción» expresan una idea política, no una
# duda ni una preferencia: si la frase lleva una referencia política o ideológica, la
# duda y la preferencia pasan a creencia. Criterio de la usuaria, 17-09-2026, y del
# manual de codificación (preferencia sobre valores o ideas -> creencia).
REGLA_IDEOLOGIA = True
REFERENCIAS_IDEOLOGICAS = {"REFERENCIA POLÍTICA O IDEOLÓGICA"}


def resolver(categorias_diccionario, ex_sentido, hay_atributo, familias_referencia,
             subcategorias_referencia=()):
    """Devuelve (bandera ganadora, banderas activas, traza de las reglas aplicadas)."""
    f = {k: False for k in list(CODIGOS) + ["grupales", "nada"]}
    for cat in categorias_diccionario:
        bandera = DICCIONARIO_A_BANDERA.get(cat)
        if bandera:
            f[bandera] = True
    f["atributos"] = bool(hay_atributo)
    traza = []

    if REGLA_IDEOLOGIA and (f["duda"] or f["preferencias"]) and \
            set(subcategorias_referencia) & REFERENCIAS_IDEOLOGICAS:
        traza.append("con referencia política o ideológica: pasa a creencia")
        f["duda"] = f["preferencias"] = False
        f["creencias"] = True

    subcon = any(f[k] for k in SUBCON) or ex_sentido
    if not subcon:
        r = {FAMILIA_A_BANDERA[fam] for fam in familias_referencia if fam in FAMILIA_A_BANDERA}
        f["fisicas"] = "fisicas" in r
        f["activas"] = "activas" in r
        f["colectivas"] = "colectivas" in r
        f["grupales"] = bool({"fisicas", "activas", "colectivas"} & r)
        f["generales"] = "generales" in r and not f["grupales"]
        if f["grupales"] or f["generales"]:
            traza.append("consensual: sin categoría subconsensual, se toma de las referencias")

    if any(f[k] for k in ("aspiraciones", "creencias", "preferencias", "autoestima",
                          "metafora", "duda", "indefinicion", "evasion", "sobre_otros")):
        if f["atributos"]:
            traza.append("el diccionario de sentido anula el atributo")
        f["atributos"] = False
    if any(f[k] for k in ("grupales", "colectivas", "relato", "propiedad", "aspiraciones",
                          "creencias", "preferencias", "autoestima", "atributos", "metafora",
                          "duda", "indefinicion", "evasion", "sobre_otros")):
        f["nada"] = False
    if f["metafora"] or f["duda"]:
        f["indefinicion"] = False

    if ex_sentido:
        traza.append("EX_SENTIDO: se fuerza autoevaluación")
        f["atributos"] = True
        for k in ("aspiraciones", "creencias", "preferencias", "autoestima",
                  "metafora", "duda", "indefinicion", "evasion", "sobre_otros"):
            f[k] = False

    def anular(dominante, anuladas):
        if f[dominante]:
            if any(f[k] for k in anuladas):
                traza.append(f"{dominante} domina sobre {', '.join(k for k in anuladas if f[k])}")
            for k in anuladas:
                f[k] = False

    anular("evasion", ("aspiraciones", "creencias", "preferencias", "autoestima", "atributos",
                       "metafora", "duda", "indefinicion", "sobre_otros", "nada"))
    anular("aspiraciones", ("creencias", "preferencias", "autoestima", "atributos", "metafora",
                            "duda", "indefinicion", "evasion", "sobre_otros", "nada"))
    anular("creencias", ("preferencias", "autoestima", "atributos", "metafora", "duda",
                         "indefinicion", "evasion", "sobre_otros", "nada"))
    anular("preferencias", ("autoestima", "atributos", "metafora", "duda", "indefinicion",
                            "evasion", "sobre_otros", "nada"))
    anular("sobre_otros", CONSENSUALES + ("aspiraciones", "creencias", "preferencias",
                                          "autoestima", "atributos", "metafora", "duda",
                                          "indefinicion", "evasion", "nada"))
    anular("relato", ("grupales", "fisicas", "activas", "colectivas", "generales", "propiedad",
                      "aspiraciones", "creencias", "preferencias", "autoestima", "atributos",
                      "metafora", "duda", "indefinicion", "evasion", "sobre_otros", "nada"))
    anular("propiedad", ("grupales", "fisicas", "activas", "colectivas", "generales", "relato",
                         "autoestima", "atributos", "metafora", "duda", "indefinicion", "evasion"))
    if f["autoestima"] or f["duda"]:
        f["metafora"] = False

    if not any(f[k] for k in CODIGOS) or f["nada"]:
        traza.append("sin ninguna categoría: se codifica como evasión"
                     if not any(f[k] for k in CODIGOS) else "«nada» se recodifica como evasión")
        f = {k: False for k in f}
        f["evasion"] = True

    # código final: gana la última de ORDEN_FINAL; relato y propiedad se imponen
    ganadora = None
    for k in ORDEN_FINAL:
        if f[k]:
            ganadora = k
    if f["colectivas"]:
        ganadora = "colectivas"
    elif f["activas"]:
        ganadora = "activas"
    elif f["fisicas"]:
        ganadora = "fisicas"
    if f["relato"]:
        ganadora = "relato"
    if f["propiedad"]:
        ganadora = "propiedad"
    activas = [k for k in f if f[k] and k != "nada"]
    return ganadora, activas, traza
