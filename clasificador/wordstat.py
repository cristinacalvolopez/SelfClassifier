"""Reimplementación de la búsqueda por diccionario de WordStat.

Sintaxis soportada en los ítems de los tesauros:
  PALABRA            palabra exacta
  VARIAS_PALABRAS    expresión: el guion bajo separa palabras consecutivas
  ACTIV*             comodín: cualquier secuencia de caracteres dentro de la palabra
  CLIENT?            comodín: un único carácter
  M[ÚU]SICO          uno de los caracteres entre corchetes
  ~^EXPRESIÓN$       expresión regular sobre la respuesta completa
                     (palabras unidas por guion bajo, ^ y $ = inicio y fin de la respuesta)
  @NOMBRE [A OP B /A /C]
                     regla de proximidad. A y B son ítems o categorías (#CATEGORÍA).
                     OP: NOT, NOT AFTER, NOT BEFORE, AND, NEAR, AFTER, BEFORE, OR.
                     Ámbito: /C = misma cláusula, /S = misma respuesta,
                     /C5 = misma cláusula y a 5 palabras como máximo. /A se ignora.
"""

import re
import unicodedata
from dataclasses import dataclass, field

WORD_RE = re.compile(r"[^\W_]+")
CLAUSE_BREAK_RE = re.compile(r"[,;:.!?¡¿()\[\]\"«»\n]")
RULE_RE = re.compile(r"^@(\S+)\s*\[(.*)\]\s*(?:\(\d+\))?$")
RULE_EXPR_RE = re.compile(
    r"^(\S+)\s+(NOT\s+AFTER|NOT\s+BEFORE|NOT\s+NEAR|NOT|AND|OR|NEAR|AFTER|BEFORE)\s+(\S+)((?:\s+/\w+)*)$"
)


# Muchos códigos del tesauro de atributos solo traen la forma sin tilde
# (MAGNIFICE -> MAGNIFICO, MAGNIFICA), así que por omisión las tildes se ignoran al
# comparar. La eñe y la diéresis se conservan. Cámbialo antes de cargar los diccionarios.
IGNORE_ACCENTS = False
_ACCENTS = str.maketrans("ÁÀÂÄÉÈÊËÍÌÎÏÓÒÔÖÚÙÛ", "AAAAEEEEIIIIOOOOUUU")


def normalize(text, fold=None):
    text = unicodedata.normalize("NFC", text).upper()
    fold = IGNORE_ACCENTS if fold is None else fold
    return text.translate(_ACCENTS) if fold else text


@dataclass
class Unit:
    """Una respuesta tokenizada: palabras, cláusula de cada palabra y cadena unida."""

    text: str
    tokens: list = field(default_factory=list)
    clauses: list = field(default_factory=list)
    joined: str = ""
    offsets: list = field(default_factory=list)

    @classmethod
    def from_text(cls, text, fold=None):
        unit = cls(text=text)
        norm = normalize(text, fold).replace("_", " ")
        clause, pos = 0, 0
        for m in WORD_RE.finditer(norm):
            if CLAUSE_BREAK_RE.search(norm, pos, m.start()):
                clause += 1
            unit.tokens.append(m.group())
            unit.clauses.append(clause)
            pos = m.end()
        offset = 0
        for tok in unit.tokens:
            unit.offsets.append(offset)
            offset += len(tok) + 1
        unit.joined = "_".join(unit.tokens)
        return unit

    def token_span(self, a, b):
        """Convierte un rango de caracteres de `joined` en rango de palabras [ini, fin)."""
        start = end = None
        for i, off in enumerate(self.offsets):
            tok_end = off + len(self.tokens[i])
            if tok_end > a and off < b:
                if start is None:
                    start = i
                end = i + 1
        return (start, end) if start is not None else None


def _plain_to_regex(item, fold=None):
    s = normalize(item, fold).replace(" ", "_")
    if "¿" in s:
        s = s.replace("?", "")
    s = re.sub(r"[^\w\*\?\[\]]", "_", s)
    s = re.sub(r"_+", "_", s).strip("_")
    if not s:
        return None
    out, i = [], 0
    while i < len(s):
        ch = s[i]
        if ch == "*":
            out.append("[^_]*")
        elif ch == "?":
            out.append("[^_]")
        elif ch == "[" and "]" in s[i + 1:]:
            j = s.index("]", i + 1)
            out.append("[" + re.escape(s[i + 1:j]) + "]")
            i = j
        elif ch == "_":
            out.append("_")
        else:
            out.append(re.escape(ch))
        i += 1
    return re.compile(r"(?<![^_])" + "".join(out) + r"(?![^_])")


def compile_operand(text, fold=None):
    """Operando de una regla: ('cat', NOMBRE) o ('pattern', regex)."""
    if text.startswith("#"):
        return ("cat", normalize(text[1:], fold))
    if text.startswith("~"):
        return ("pattern", re.compile(normalize(text[1:], fold)))
    return ("pattern", _plain_to_regex(text, fold))


@dataclass
class Entry:
    path: list
    item: str
    kind: str  # "pattern" | "rule"
    pattern: object = None
    rule: tuple = None  # (operando A, operador, operando B, distancia, ámbito)


def compile_entry(path, item, fold=None):
    raw = item.replace("\xa0", " ").strip()
    m = RULE_RE.match(raw)
    if m:
        expr = RULE_EXPR_RE.match(re.sub(r"\s+", " ", m.group(2).strip()))
        if not expr:
            return None
        a, op, b, opts = expr.groups()
        scope, dist = "C", None
        for opt in opts.split():
            om = re.match(r"/([CSW])(\d*)$", opt.upper())
            if om:
                scope = "S" if om.group(1) == "S" else "C"
                dist = int(om.group(2)) if om.group(2) else None
        a_op, b_op = compile_operand(a, fold), compile_operand(b, fold)
        if a_op[1] is None or b_op[1] is None:
            return None
        return Entry(path, raw, "rule", rule=(a_op, re.sub(r"\s+", " ", op), b_op, dist, scope))
    if raw.startswith("~"):
        try:
            pattern = re.compile(normalize(raw[1:], fold))
        except re.error:
            return None
    else:
        pattern = _plain_to_regex(raw, fold)
    if pattern is None:
        return None
    return Entry(path, raw, "pattern", pattern=pattern)


@dataclass(frozen=True)
class Match:
    start: int
    end: int
    entry: int  # índice de la entrada en el diccionario

    @property
    def length(self):
        return self.end - self.start


class Dictionary:
    def __init__(self, raw_entries, fold=None):
        self.fold = IGNORE_ACCENTS if fold is None else fold
        self.entries = []
        self.skipped = []
        for e in raw_entries:
            entry = compile_entry([normalize(p, self.fold) for p in e["path"]], e["item"], self.fold)
            if entry is None:
                self.skipped.append(e["item"])
            else:
                self.entries.append(entry)
        self.by_category = {}
        for idx, entry in enumerate(self.entries):
            for name in entry.path:
                self.by_category.setdefault(name, []).append(idx)
        self.referenced = {
            op[1]
            for entry in self.entries if entry.kind == "rule"
            for op in (entry.rule[0], entry.rule[2]) if op[0] == "cat"
        }

    # --- búsqueda ------------------------------------------------------
    def _pattern_matches(self, unit, pattern, entry_idx):
        found = []
        for m in pattern.finditer(unit.joined):
            span = unit.token_span(m.start(), m.end())
            if span:
                found.append(Match(span[0], span[1], entry_idx))
        return found

    def _operand_matches(self, unit, operand, cache, stack):
        kind, value = operand
        if kind == "pattern":
            return self._pattern_matches(unit, value, -1)
        found = []
        for idx in self.by_category.get(value, []):
            found.extend(self._entry_matches(unit, idx, cache, stack))
        return found

    def _entry_matches(self, unit, idx, cache, stack=()):
        if idx in cache:
            return cache[idx]
        if idx in stack:
            return []
        entry = self.entries[idx]
        if entry.kind == "pattern":
            result = self._pattern_matches(unit, entry.pattern, idx)
        else:
            result = self._rule_matches(unit, idx, entry.rule, cache, stack + (idx,))
        cache[idx] = result
        return result

    def _rule_matches(self, unit, idx, rule, cache, stack):
        a_op, op, b_op, dist, scope = rule
        a_list = self._operand_matches(unit, a_op, cache, stack)
        b_list = self._operand_matches(unit, b_op, cache, stack)

        def in_scope(a, b):
            if scope == "C" and unit.clauses[a.start] != unit.clauses[b.start]:
                return False
            if dist is not None:
                gap = max(a.start - b.end, b.start - a.end, 0)
                return gap < dist
            return True

        result = []
        if op == "OR":
            return [Match(m.start, m.end, idx) for m in a_list + b_list]
        for a in a_list:
            near = [b for b in b_list if in_scope(a, b) and (b.start, b.end) != (a.start, a.end)]
            before = [b for b in near if b.end <= a.start]
            after = [b for b in near if b.start >= a.end]
            if op == "NOT" or op == "NOT NEAR":
                ok = not near
            elif op == "NOT AFTER":
                ok = not before
            elif op == "NOT BEFORE":
                ok = not after
            elif op in ("AND", "NEAR"):
                ok = bool(near)
            elif op == "AFTER":
                ok = bool(before)
            else:  # BEFORE
                ok = bool(after)
            if not ok:
                continue
            if op in ("AND", "NEAR"):
                b = near[0]
                result.append(Match(min(a.start, b.start), max(a.end, b.end), idx))
            else:
                result.append(Match(a.start, a.end, idx))
        return result

    def find(self, unit, consuming):
        """Busca en la respuesta y resuelve solapamientos como WordStat.

        `consuming(entry)` indica si la entrada compite por las palabras (códigos y
        exclusiones). Gana la coincidencia más larga; si dos entradas cubren
        exactamente las mismas palabras, se conservan ambas (doble codificación).
        Devuelve (coincidencias aceptadas, todas las coincidencias en bruto).
        """
        cache = {}
        raw = []
        for idx, entry in enumerate(self.entries):
            if consuming(entry):
                raw.extend(self._entry_matches(unit, idx, cache))
        raw = sorted(set(raw), key=lambda m: (-m.length, m.start, m.entry))
        accepted, spans = [], set()
        for m in raw:
            span = (m.start, m.end)
            if span not in spans and any(m.start < e and s < m.end for s, e in spans):
                continue
            spans.add(span)
            accepted.append(m)
        accepted.sort(key=lambda m: (m.start, m.entry))
        return accepted, cache

    def category_matches(self, unit, name, cache):
        found = []
        for idx in self.by_category.get(name, []):
            found.extend(self._entry_matches(unit, idx, cache))
        return found
