"""Clasificación de respuestas al TST en sentido, referencias y atributos.

Los tres diccionarios marcan cada frase (como hace WordStat) y la combinación de las
tres dimensiones se resuelve como en el proceso original en Stata: ver clasificador/sentido.py
(Process_old/Elaboracion/1a.CreacionSentido.do). Criterios de las categorías: tesis de
Calvo López, §9.3 y §11.3.

Las listas de exclusión actúan sobre la frase completa, igual que en Stata:
  - atributos, IGNORAR/EXCLUSIONES (EX_ATRIBUTO) -> la frase no tiene ningún atributo;
  - referencias, EXCLUSIONES/EXCLUIR (EX_RE)     -> la frase no tiene ninguna referencia;
  - sentido, IGNORAR/EX_SENTIDO                  -> la frase es autoevaluación.
"""

import csv
import json
import re
from collections import Counter, OrderedDict
from pathlib import Path

from . import ayudas
from .sentido import CODIGOS, resolver
from .wordstat import Dictionary, Unit

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# Jerarquía de 4.Depura.do: consensual (grupal: física/activa/colectiva; relato;
# propiedad; general) y subconsensual (actitudinal y global).
SENSE_GROUPS = OrderedDict([
    ("CONSENSUAL", ("Consensuales", [
        ("FISICA", "Física"),
        ("ACTIVA", "Activa"),
        ("COLECTIVA", "Colectiva"),
        ("GENERALES", "General"),
        ("RELATO", "Relato"),
        ("PROPIEDAD", "Propiedad"),
    ])),
    ("ACTITUDINAL", ("Subconsensuales actitudinales", [
        ("AUTOEVALUACION", "Autoevaluación"),
        ("AUTOESTIMA", "Autoestima"),
        ("PREFERENCIAS", "Preferencia"),
        ("ASPIRACIONES", "Aspiración"),
    ])),
    ("GLOBALES", ("Subconsensuales globales", [
        ("CREENCIAS", "Creencia"),
        ("METAFORA", "Metáfora"),
        ("DUDA", "Duda o desconocimiento de sí"),
        ("INDEFINICION", "Indefinición"),
        ("SOBRE OTROS", "Enunciado sobre otros"),
        ("EVASION", "Evasión del test"),
    ])),
])

# Vacío = como en WordStat: una entrada marca la categoría aunque solo cubra parte de la
# frase. Si se rellena (p. ej. {"EVASION", "NADA", "INDEFINICION", "METAFORA"}), esas
# categorías solo se aplican cuando la entrada cubre la respuesta completa.
FULL_RESPONSE_ONLY = set()

SENSE_LABEL = {code: label for _, (_, cats) in SENSE_GROUPS.items() for code, label in cats}
SENSE_GROUP_OF = {code: group for group, (_, cats) in SENSE_GROUPS.items() for code, _ in cats}

LABEL_OVERRIDES = {
    "GENERO": "Género",
    "GENÉRICA": "Genéricas",
    "ACTIVA": "Activas",
    "BIOSOCIAL": "Biosociales",
    "FAMILIARES": "Familiares",
    "GRUPAL": "Grupales",
    "SOCIAL": "Sociales",
}


def pretty(name):
    if name in LABEL_OVERRIDES:
        return LABEL_OVERRIDES[name]
    text = " ".join(name.replace("_", " ").split()).lower()
    return text[:1].upper() + text[1:]


# ¿Se ignoran las tildes al comparar cada diccionario? El tesauro de atributos trae
# muchos códigos solo sin tilde (MAGNIFICE -> MAGNIFICO), de ahí que aquí sí se ignoren.
SIN_TILDES = {"atributos": True, "referencias": False, "sentido": False}


# Ponlo en False para cargar los diccionarios tal cual están en los Excel.
APLICAR_CORRECCIONES = True


def entradas_dimension(dimension, cambios=True):
    """Entradas del Excel (data/*.json) con las correcciones y todas las adiciones.

    Correcciones y adiciones pueden repartirse en varios archivos: correcciones_sentido.csv
    (generado por evaluacion/reparar_diccionario_sentido.py) y correcciones_sentido_manual.csv
    (a mano); adiciones_referencias.csv, adiciones_referencias_nombres.csv…
    """
    entries = json.loads((DATA_DIR / f"{dimension}.json").read_text(encoding="utf-8"))["entries"]
    if cambios:
        for correcciones in sorted(DATA_DIR.glob(f"correcciones_{dimension}*.csv")):
            entries = aplicar_correcciones(entries, correcciones)
        for adiciones in sorted(DATA_DIR.glob(f"adiciones_{dimension}*.csv")):
            entries = entries + leer_adiciones(adiciones)
    return entries


def load_dictionary(dimension):
    return Dictionary(entradas_dimension(dimension, APLICAR_CORRECCIONES),
                      fold=SIN_TILDES.get(dimension, False))


def leer_adiciones(ruta):
    """Entradas nuevas de un diccionario.

    El CSV lleva el ítem y su ruta de categorías, en una columna «ruta» separada por
    barras verticales (IGNORAR|EXCLUSIONES) o, para el diccionario de sentido, en las
    columnas «grupo» y «categoria». La columna «motivo» solo documenta por qué se añadió.
    """
    entradas = []
    with ruta.open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r.get("ruta"):
                # separador «|»: hay subcategorías con barra, como CASA/HOGAR
                path = [p.strip() for p in r["ruta"].split("|") if p.strip()]
            else:
                path = ["SENTIDO", r["grupo"], r["categoria"]]
            entradas.append({"path": path, "item": r["item"]})
    return entradas


def aplicar_correcciones(entries, ruta):
    """Mueve o elimina entradas según la reconstrucción del diccionario de 2022.

    El CSV lo genera evaluacion/reparar_diccionario_sentido.py: cada fila lleva el ítem,
    su categoría en el Excel y la que tenía en la exportación de WordStat de 2022
    (o ELIMINAR si allí no marcaba nada).
    """
    with ruta.open(encoding="utf-8") as fh:
        cambios = {(r["item"], r["categoria_excel"]): r["categoria_2022"]
                   for r in csv.DictReader(fh)}
    corregidas = []
    for e in entries:
        path = e["path"]
        nueva = cambios.get((e["item"], path[2] if len(path) > 2 else ""))
        if nueva is None:
            corregidas.append(e)
        elif nueva != "ELIMINAR":
            corregidas.append({"path": path[:2] + [nueva], "item": e["item"]})
    return corregidas


def codigo_atributo(path):
    """Código del adjetivo. Si falta en el Excel (celda vacía o un número), se usa la forma."""
    codigo = path[-2] if len(path) > 3 else path[-1]
    if not codigo.strip() or re.fullmatch(r"[\d.,]+", codigo.strip()):
        return path[-1]
    return codigo


def codigo_locucion(item):
    """Nombre legible de una locución: «@LA_MEJOR [...]» -> «LA MEJOR»."""
    regla = re.match(r"^@(\S+)\s*\[", item)
    return (regla.group(1) if regla else item).replace("_", " ")


def etiqueta_entrada(item):
    """Cómo se muestra una entrada en el motivo: las reglas, solo por su nombre («@PRETERITO»)."""
    regla = re.match(r"^@(\S+)\s*\[", item)
    return "@" + regla.group(1) if regla else item


def span_text(unit, match):
    return " ".join(unit.tokens[match.start:match.end]).lower()


class Classifier:
    def __init__(self):
        self.attributes = load_dictionary("atributos")
        self.references = load_dictionary("referencias")
        self.sense = load_dictionary("sentido")

    # --- roles de las entradas --------------------------------------------
    @staticmethod
    def _is_code(root):
        """Las entradas de código compiten por las palabras; las exclusiones, no."""
        return lambda entry: bool(entry.path) and entry.path[0] == root

    def _excluded(self, dictionary, unit, path):
        """¿Coincide alguna entrada de una lista de exclusión (EX_ATRIBUTO, EX_RE...)?"""
        cache = {}
        for idx, entry in enumerate(dictionary.entries):
            if entry.path[:len(path)] == list(path):
                if dictionary._entry_matches(unit, idx, cache):
                    return entry.item
        return None

    # --- dimensiones -------------------------------------------------------
    def _find_attributes(self, unit):
        d = self.attributes
        excluido = self._excluded(d, unit, ("IGNORAR", "EXCLUSIONES"))
        if excluido:
            return [], excluido
        accepted, cache = d.find(unit, self._is_code("ATRIBUTO"))
        modifiers = []
        for name, direction in (("DIR_NEG", "negativa"), ("DIR_POS", "positiva")):
            for m in d.category_matches(unit, name, cache):
                modifiers.append((m, direction))
        result, seen = [], set()
        for m in accepted:
            entry = d.entries[m.entry]
            if (m.start, m.end) in seen:
                continue
            seen.add((m.start, m.end))
            is_locution = len(entry.path) > 1 and entry.path[1] == "LOCUCION"
            mods = [
                {"texto": span_text(unit, mm), "direccion": direction}
                for mm, direction in modifiers
                if mm.end <= m.start and m.start - mm.end <= 2
                and unit.clauses[mm.start] == unit.clauses[m.start]
            ]
            result.append({
                "codigo": codigo_locucion(entry.item) if is_locution else codigo_atributo(entry.path),
                "tipo": "Locución adjetival" if is_locution else "Adjetivo",
                "texto": span_text(unit, m),
                "item": entry.item,
                "modificadores": mods,
            })
        return result, None

    def _find_references(self, unit):
        d = self.references
        excluido = self._excluded(d, unit, ("EXCLUSIONES", "EXCLUIR"))
        if excluido:
            return [], excluido
        accepted, _ = d.find(unit, self._is_code("REFERENCIA"))
        result, seen = [], set()
        for m in accepted:
            entry = d.entries[m.entry]
            if len(entry.path) < 3:
                continue
            key = (m.start, m.end, entry.path[1], entry.path[2])
            if key in seen:  # mismo término repetido en la misma subcategoría
                continue
            seen.add(key)
            result.append({
                "familia": pretty(entry.path[1]),
                "familia_codigo": entry.path[1],
                "subcategoria": pretty(entry.path[2]),
                "item_subcategoria": entry.path[2],
                "texto": span_text(unit, m),
                "item": entry.item,
            })
        return result, None

    def _sense_hits(self, unit):
        """Categorías del diccionario de sentido que marcan la frase, como en WordStat."""
        d = self.sense
        accepted, _ = d.find(unit, self._is_code("SENTIDO"))
        hits = {}
        for m in accepted:
            entry = d.entries[m.entry]
            if len(entry.path) < 3:
                continue
            code = entry.path[2]
            whole = m.start == 0 and m.end == len(unit.tokens)
            if code in FULL_RESPONSE_ONLY and not entry.item.startswith("~") and not whole:
                continue
            hits.setdefault(code, []).append(f"«{etiqueta_entrada(entry.item)}» en «{span_text(unit, m)}»")
        ex_sentido = self._excluded(d, unit, ("IGNORAR", "EX_SENTIDO"))
        return hits, ex_sentido

    # --- API pública -------------------------------------------------------
    def classify_sentence(self, text):
        units = {fold: Unit.from_text(text, fold=fold) for fold in {False, True}}
        attributes, attr_excl = self._find_attributes(units[self.attributes.fold])
        references, ref_excl = self._find_references(units[self.references.fold])
        hits, ex_sentido = self._sense_hits(units[self.sense.fold])
        familias = {r["familia_codigo"] for r in references}
        subcategorias = {r["item_subcategoria"] for r in references}
        bandera, activas, traza = resolver(set(hits), bool(ex_sentido), bool(attributes),
                                           familias, subcategorias)
        code, label, group = CODIGOS[bandera]

        motivo = []
        if hits:
            motivo.append("diccionario de sentido: " + "; ".join(
                f"{pretty(cat)} ({', '.join(v)})" for cat, v in hits.items()))
        if ex_sentido:
            motivo.append(f"EX_SENTIDO «{ex_sentido}»")
        if attributes:
            motivo.append("atributo: " + ", ".join(a["codigo"] for a in attributes))
        elif attr_excl:
            motivo.append(f"EX_ATRIBUTO «{attr_excl}»: sin atributos")
        if references:
            motivo.append("referencias: " + ", ".join(sorted(pretty(f) for f in familias)))
        elif ref_excl:
            motivo.append(f"EX_RE «{ref_excl}»: sin referencias")
        motivo.extend(traza)

        return {
            "texto": text,
            "sentido": {
                "codigo": code,
                "categoria": label,
                "grupo": group,
                "motivo": " · ".join(motivo) if motivo else "ninguna coincidencia",
                "banderas": activas,
            },
            "referencias": references,
            "atributos": attributes,
        }

    def classify(self, answers):
        sentences = [
            dict(self.classify_sentence(a.strip()), posicion=i)
            for i, a in enumerate(answers, start=1) if a and a.strip()
        ]
        return {"frases": sentences, "resumen": summarize(sentences)}


def pct(part, total):
    return round(100 * part / total, 1) if total else 0.0


def pct_es(valor):
    """37.5 -> «37,5»; 40.0 -> «40»."""
    if float(valor).is_integer():
        valor = int(valor)
    return str(valor).replace(".", ",")


# Agregados de referencias del proceso original (4.Depura.do)
ANCLAJE_PRIMARIO = {("FAMILIARES", None), ("GRUPAL", "GRUPO PRIMARIO NO FAMILIAR")}
ANCLAJE_SECUNDARIO = {("GRUPAL", "GRUPO SECUNDARIO"), ("GRUPAL", "OTRO GENERALIZADO"),
                      ("ACTIVA", None), ("SOCIAL", None)}
# «Referencias colectivas» (1_CreacionIndicadores.do): familiares + grupales + sociales
REFERENCIAS_COLECTIVAS = {"FAMILIARES", "GRUPAL", "SOCIAL"}
MAX_PALABRAS = 389  # máximo de palabras por persona en la muestra de la tesis


def _en(conjunto, familia, subcategoria):
    return (familia, None) in conjunto or (familia, subcategoria) in conjunto


def summarize(sentences):
    n = len(sentences)
    codes = [s["sentido"]["codigo"] for s in sentences]
    sense_counts = Counter(codes)
    consensual = sum(1 for s in sentences if s["sentido"]["grupo"].startswith("Consensual"))
    subconsensual = n - consensual

    sense = []
    for group, (group_label, cats) in SENSE_GROUPS.items():
        rows = [{"categoria": label, "n": sense_counts[code], "pct": pct(sense_counts[code], n),
                 "ayuda": ayudas.SENTIDO.get(code, "")} for code, label in cats]
        total = sum(r["n"] for r in rows)
        sense.append({"grupo": group_label, "n": total, "pct": pct(total, n), "categorias": rows,
                      "ayuda": ayudas.GRUPOS.get(group_label, "")})

    families = OrderedDict()
    sub_counts = Counter()
    for s in sentences:
        seen = set()
        for r in s["referencias"]:
            fam = families.setdefault(r["familia"], {
                "familia": r["familia"], "n": 0, "frases": 0, "subcategorias": Counter(),
                "ayuda": ayudas.REFERENCIAS.get(r["familia_codigo"], "")})
            fam["n"] += 1
            fam["subcategorias"][r["subcategoria"]] += 1
            sub_counts[(r["familia_codigo"], r["item_subcategoria"])] += 1
            if r["familia"] not in seen:
                fam["frases"] += 1
                seen.add(r["familia"])
    references = [{
        "familia": f["familia"], "n": f["n"], "frases": f["frases"], "pct_frases": pct(f["frases"], n),
        "ayuda": f["ayuda"],
        "subcategorias": [{"subcategoria": k, "n": v, "pct": pct(v, n)}
                          for k, v in f["subcategorias"].most_common()],
    } for f in sorted(families.values(), key=lambda f: -f["n"])]

    primario = sum(v for (fam, sub), v in sub_counts.items() if _en(ANCLAJE_PRIMARIO, fam, sub))
    secundario = sum(v for (fam, sub), v in sub_counts.items() if _en(ANCLAJE_SECUNDARIO, fam, sub))
    colectivas = sum(v for (fam, _), v in sub_counts.items() if fam in REFERENCIAS_COLECTIVAS)

    attr_codes = Counter(a["codigo"] for s in sentences for a in s["atributos"])
    with_attr = sum(1 for s in sentences if s["atributos"])
    with_ref = sum(1 for s in sentences if s["referencias"])
    palabras = sum(len(s["texto"].split()) for s in sentences)
    evaluaciones = sense_counts["AUTOEVALUACION"] + sense_counts["AUTOESTIMA"]

    # Indicadores del proceso original (1_CreacionIndicadores.do y 4.Depura.do)
    objetividad = round((consensual - subconsensual) / n * 50 + 50, 1) if n else 0.0
    indicadores = [
        {
            "nombre": "Diferenciación",
            "valor": pct(n, 20), "unidad": "%",
            "detalle": f"Has usado {n} de las 20 líneas disponibles. Cuanto más alto, "
                       "más facetas de ti mismo/a has nombrado.",
        },
        {
            "nombre": "Complejidad",
            "valor": pct(palabras, MAX_PALABRAS), "unidad": "%",
            "detalle": f"Has escrito {palabras} palabras en total. Se expresa sobre las "
                       f"{MAX_PALABRAS} palabras de la persona más extensa de la muestra de "
                       "referencia (5.808 personas de cinco países).",
        },
        {
            "nombre": "Objetividad",
            "valor": objetividad, "unidad": "%",
            "detalle": f"{consensual} respuestas consensuales (objetivas) y {subconsensual} "
                       "subconsensuales (subjetivas). 100 = solo objetivas, 0 = solo "
                       "subjetivas, 50 = mitad y mitad.",
        },
        {
            "nombre": "Anclaje",
            "valor": pct(primario + secundario, n), "unidad": "%",
            "detalle": f"{primario + secundario} referencias a grupos y roles sociales por "
                       f"cada {n} respuestas. Mide cuánto te defines por tu posición social.",
        },
        {
            "nombre": "Anclaje primario",
            "valor": pct(primario, n), "unidad": "%",
            "detalle": f"{primario} de esas referencias son a la familia y al grupo de "
                       "relación cercana.",
        },
        {
            "nombre": "Anclaje secundario",
            "valor": pct(secundario, n), "unidad": "%",
            "detalle": f"{secundario} son a grupos más amplios: asociaciones, trabajo, "
                       "estudios, territorio, ideología o religión.",
        },
        {
            "nombre": "Atribución",
            "valor": pct(evaluaciones, n), "unidad": "%",
            "detalle": f"{evaluaciones} de tus {n} respuestas te describen con cualidades "
                       "propias (autoevaluación o autoestima), en vez de con referencias "
                       "externas.",
        },
    ]

    for i in indicadores:
        i["texto"] = f'{pct_es(i["valor"])} %'
        i["ayuda"] = ayudas.INDICADORES.get(i["nombre"], "")

    return {
        "n_frases": n,
        "consensual": {"n": consensual, "pct": pct(consensual, n)},
        "subconsensual": {"n": subconsensual, "pct": pct(subconsensual, n)},
        "sentido": sense,
        "indicadores": indicadores,
        "referencias": {
            "total": sum(f["n"] for f in references),
            "frases_con_referencia": with_ref,
            "pct_frases": pct(with_ref, n),
            "familias": references,
            "colectivas": colectivas,
            "primarias": primario,
            "secundarias": secundario,
        },
        "atributos": {
            "total": sum(attr_codes.values()),
            "frases_con_atributo": with_attr,
            "pct_frases": pct(with_attr, n),
            "evaluaciones": evaluaciones,
            "codigos": [{"codigo": k, "n": v, "pct": pct(v, n)} for k, v in attr_codes.most_common()],
        },
    }
