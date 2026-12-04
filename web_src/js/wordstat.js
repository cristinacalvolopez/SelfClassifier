/* SelfClassifier · motor de búsqueda con la sintaxis de WordStat.
   Traducción a JavaScript de tst/wordstat.py: misma sintaxis, mismos resultados.
   Todo ocurre en el navegador; ninguna respuesta sale del dispositivo. */

window.SC = window.SC || {};

(function (SC) {
  "use strict";

  var WORD_RE = /[\p{L}\p{N}]+/gu;
  var CLAUSE_BREAK_RE = /[,;:.!?¡¿()[\]"«»\n]/;
  var RULE_RE = /^@(\S+)\s*\[(.*)\]\s*(?:\(\d+\))?$/;
  var RULE_EXPR_RE =
    /^(\S+)\s+(NOT\s+AFTER|NOT\s+BEFORE|NOT\s+NEAR|NOT|AND|OR|NEAR|AFTER|BEFORE)\s+(\S+)((?:\s+\/\w+)*)$/;

  var ACENTOS = { "Á": "A", "À": "A", "Â": "A", "Ä": "A", "É": "E", "È": "E", "Ê": "E", "Ë": "E",
                  "Í": "I", "Ì": "I", "Î": "I", "Ï": "I", "Ó": "O", "Ò": "O", "Ô": "O", "Ö": "O",
                  "Ú": "U", "Ù": "U", "Û": "U" };

  function normalize(text, fold) {
    var s = String(text == null ? "" : text).normalize("NFC").toUpperCase();
    if (!fold) return s;
    return s.replace(/[ÁÀÂÄÉÈÊËÍÌÎÏÓÒÔÖÚÙÛ]/g, function (c) { return ACENTOS[c]; });
  }

  function escapeRe(ch) {
    return ch.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  }

  /* Una respuesta tokenizada: palabras, cláusula de cada palabra y cadena unida. */
  function Unit(text, fold) {
    this.text = text;
    this.tokens = [];
    this.clauses = [];
    this.offsets = [];
    var norm = normalize(text, fold).replace(/_/g, " ");
    var clause = 0, pos = 0, m;
    WORD_RE.lastIndex = 0;
    while ((m = WORD_RE.exec(norm)) !== null) {
      if (CLAUSE_BREAK_RE.test(norm.slice(pos, m.index))) clause += 1;
      this.tokens.push(m[0]);
      this.clauses.push(clause);
      pos = m.index + m[0].length;
    }
    var offset = 0;
    for (var i = 0; i < this.tokens.length; i++) {
      this.offsets.push(offset);
      offset += this.tokens[i].length + 1;
    }
    this.joined = this.tokens.join("_");
  }

  /* Convierte un rango de caracteres de `joined` en rango de palabras [ini, fin). */
  Unit.prototype.tokenSpan = function (a, b) {
    var start = null, end = null;
    for (var i = 0; i < this.offsets.length; i++) {
      var tokEnd = this.offsets[i] + this.tokens[i].length;
      if (tokEnd > a && this.offsets[i] < b) {
        if (start === null) start = i;
        end = i + 1;
      }
    }
    return start === null ? null : [start, end];
  };

  /* Ítem del diccionario -> expresión regular.
     *  = cualquier secuencia dentro de la palabra, ? = un carácter, [AB] = uno de ellos.
     El límite izquierdo se resuelve con (?:^|_) en vez de con lookbehind, que Safari
     no admite en versiones antiguas; por eso el grupo 1 es la coincidencia real. */
  function plainToRegex(item, fold) {
    var s = normalize(item, fold).replace(/ /g, "_");
    if (s.indexOf("¿") !== -1) s = s.replace(/\?/g, "");
    s = s.replace(/[^\p{L}\p{N}_*?[\]]/gu, "_").replace(/_+/g, "_").replace(/^_|_$/g, "");
    if (!s) return null;
    var out = [], i = 0;
    while (i < s.length) {
      var ch = s[i];
      if (ch === "*") {
        out.push("[^_]*");
      } else if (ch === "?") {
        out.push("[^_]");
      } else if (ch === "[" && s.indexOf("]", i + 1) !== -1) {
        var j = s.indexOf("]", i + 1);
        out.push("[" + escapeRe(s.slice(i + 1, j)) + "]");
        i = j;
      } else if (ch === "_") {
        out.push("_");
      } else {
        out.push(escapeRe(ch));
      }
      i += 1;
    }
    try {
      return new RegExp("(?:^|_)(" + out.join("") + ")(?![^_])", "g");
    } catch (e) {
      return null;
    }
  }

  function compileOperand(text, fold) {
    if (text.charAt(0) === "#") return { kind: "cat", value: normalize(text.slice(1), fold) };
    if (text.charAt(0) === "~") {
      try {
        return { kind: "pattern", value: new RegExp(normalize(text.slice(1), fold), "g") };
      } catch (e) {
        return { kind: "pattern", value: null };
      }
    }
    return { kind: "pattern", value: plainToRegex(text, fold) };
  }

  function compileEntry(path, item, fold) {
    var raw = String(item).replace(/ /g, " ").trim();
    var m = RULE_RE.exec(raw);
    if (m) {
      var expr = RULE_EXPR_RE.exec(m[2].trim().replace(/\s+/g, " "));
      if (!expr) return null;
      var scope = "C", dist = null;
      (expr[4] || "").split(/\s+/).forEach(function (opt) {
        var om = /^\/([CSW])(\d*)$/.exec(opt.toUpperCase());
        if (om) {
          scope = om[1] === "S" ? "S" : "C";
          dist = om[2] ? parseInt(om[2], 10) : null;
        }
      });
      var a = compileOperand(expr[1], fold), b = compileOperand(expr[3], fold);
      if (a.value === null || b.value === null) return null;
      return { path: path, item: raw, kind: "rule",
               rule: { a: a, op: expr[2].replace(/\s+/g, " "), b: b, dist: dist, scope: scope } };
    }
    var pattern;
    if (raw.charAt(0) === "~") {
      try {
        pattern = new RegExp(normalize(raw.slice(1), fold), "g");
      } catch (e) {
        return null;
      }
    } else {
      pattern = plainToRegex(raw, fold);
    }
    if (!pattern) return null;
    return { path: path, item: raw, kind: "pattern", pattern: pattern };
  }

  /* Palabra literal que toda coincidencia de la entrada necesita, o null si no la hay.
     Sirve de índice: si esa palabra no está en la frase, la entrada no puede casar. */
  function claveLiteral(item, fold) {
    var raw = String(item).replace(/\u00a0/g, " ").trim();
    var m = RULE_RE.exec(raw);
    if (m) {
      var expr = RULE_EXPR_RE.exec(m[2].trim().replace(/\s+/g, " "));
      if (!expr || expr[2] === "OR") return null;
      raw = expr[1];                         // el operando A manda: sin él no hay regla
      if (raw.charAt(0) === "#") return null;
    }
    if (raw.charAt(0) === "~") return null;  // expresiones regulares: sin índice
    var s2 = normalize(raw, fold).replace(/ /g, "_");
    if (s2.indexOf("¿") !== -1) s2 = s2.replace(/\?/g, "");
    s2 = s2.replace(/[^\p{L}\p{N}_*?[\]]/gu, "_").replace(/_+/g, "_").replace(/^_|_$/g, "");
    var mejor = null;
    s2.split("_").forEach(function (parte) {
      if (!parte || /[*?[\]]/.test(parte)) return;      // con comodín no vale como clave
      if (!mejor || parte.length > mejor.length) mejor = parte;
    });
    return mejor;
  }

  function Dictionary(rawEntries, fold) {
    this.fold = !!fold;
    this.entries = [];
    this.skipped = [];
    for (var i = 0; i < rawEntries.length; i++) {
      var e = rawEntries[i];
      var path = e.path.map(function (p) { return normalize(p, this.fold); }, this);
      var entry = compileEntry(path, e.item, this.fold);
      if (entry) this.entries.push(entry); else this.skipped.push(e.item);
    }
    this.byCategory = {};
    this.referenced = {};
    this.porToken = {};
    this.siempre = [];
    for (var k = 0; k < this.entries.length; k++) {
      var ent = this.entries[k];
      for (var j = 0; j < ent.path.length; j++) {
        var name = ent.path[j];
        (this.byCategory[name] = this.byCategory[name] || []).push(k);
      }
      if (ent.kind === "rule") {
        [ent.rule.a, ent.rule.b].forEach(function (op) {
          if (op.kind === "cat") this.referenced[op.value] = true;
        }, this);
      }
      var clave = claveLiteral(ent.item, this.fold);
      if (clave) (this.porToken[clave] = this.porToken[clave] || []).push(k);
      else this.siempre.push(k);
    }
  }

  Dictionary.prototype._patternMatches = function (unit, pattern, entryIdx) {
    var found = [];
    pattern.lastIndex = 0;
    var m;
    while ((m = pattern.exec(unit.joined)) !== null) {
      var texto = m[1] !== undefined ? m[1] : m[0];
      var ini = m.index + (m[0].length - texto.length);
      var span = unit.tokenSpan(ini, ini + texto.length);
      if (span) found.push({ start: span[0], end: span[1], entry: entryIdx });
      if (m.index === pattern.lastIndex) pattern.lastIndex += 1;   // patrones vacíos
    }
    return found;
  };

  Dictionary.prototype._operandMatches = function (unit, operand, cache, stack) {
    if (operand.kind === "pattern") return this._patternMatches(unit, operand.value, -1);
    var found = [], idxs = this.byCategory[operand.value] || [];
    for (var i = 0; i < idxs.length; i++) {
      found = found.concat(this._entryMatches(unit, idxs[i], cache, stack));
    }
    return found;
  };

  Dictionary.prototype._entryMatches = function (unit, idx, cache, stack) {
    stack = stack || [];
    if (cache[idx]) return cache[idx];
    if (stack.indexOf(idx) !== -1) return [];
    var entry = this.entries[idx], result;
    if (entry.kind === "pattern") {
      result = this._patternMatches(unit, entry.pattern, idx);
    } else {
      result = this._ruleMatches(unit, idx, entry.rule, cache, stack.concat([idx]));
    }
    cache[idx] = result;
    return result;
  };

  Dictionary.prototype._ruleMatches = function (unit, idx, rule, cache, stack) {
    var aList = this._operandMatches(unit, rule.a, cache, stack);
    var bList = this._operandMatches(unit, rule.b, cache, stack);
    var self = this;

    function inScope(a, b) {
      if (rule.scope === "C" && unit.clauses[a.start] !== unit.clauses[b.start]) return false;
      if (rule.dist !== null) {
        var gap = Math.max(a.start - b.end, b.start - a.end, 0);
        return gap < rule.dist;
      }
      return true;
    }

    if (rule.op === "OR") {
      return aList.concat(bList).map(function (m) {
        return { start: m.start, end: m.end, entry: idx };
      });
    }
    var result = [];
    aList.forEach(function (a) {
      var near = bList.filter(function (b) {
        return inScope(a, b) && !(b.start === a.start && b.end === a.end);
      });
      var before = near.filter(function (b) { return b.end <= a.start; });
      var after = near.filter(function (b) { return b.start >= a.end; });
      var ok;
      if (rule.op === "NOT" || rule.op === "NOT NEAR") ok = near.length === 0;
      else if (rule.op === "NOT AFTER") ok = before.length === 0;
      else if (rule.op === "NOT BEFORE") ok = after.length === 0;
      else if (rule.op === "AND" || rule.op === "NEAR") ok = near.length > 0;
      else if (rule.op === "AFTER") ok = before.length > 0;
      else ok = after.length > 0;                       // BEFORE
      if (!ok) return;
      if (rule.op === "AND" || rule.op === "NEAR") {
        var b0 = near[0];
        result.push({ start: Math.min(a.start, b0.start), end: Math.max(a.end, b0.end), entry: idx });
      } else {
        result.push({ start: a.start, end: a.end, entry: idx });
      }
    });
    return result;
  };

  /* Busca y resuelve solapamientos como WordStat: gana la coincidencia más larga y,
     si dos entradas cubren exactamente las mismas palabras, se conservan las dos. */
  /* Entradas que pueden casar con esta frase: las que no tienen clave y las que la
     tienen presente entre sus palabras. */
  Dictionary.prototype._candidatas = function (unit) {
    var vistas = {}, lista = this.siempre.slice();
    this.siempre.forEach(function (i) { vistas[i] = true; });
    unit.tokens.forEach(function (tok) {
      (this.porToken[tok] || []).forEach(function (i) {
        if (!vistas[i]) { vistas[i] = true; lista.push(i); }
      });
    }, this);
    return lista;
  };

  Dictionary.prototype.find = function (unit, isCode) {
    var cache = {}, raw = [], candidatas = this._candidatas(unit);
    for (var c = 0; c < candidatas.length; c++) {
      var idx = candidatas[c];
      if (isCode(this.entries[idx])) raw = raw.concat(this._entryMatches(unit, idx, cache));
    }
    var vistos = {};
    raw = raw.filter(function (m) {
      var k = m.start + ":" + m.end + ":" + m.entry;
      if (vistos[k]) return false;
      vistos[k] = true;
      return true;
    });
    raw.sort(function (x, y) {
      return (y.end - y.start) - (x.end - x.start) || x.start - y.start || x.entry - y.entry;
    });
    var accepted = [], spans = {};
    raw.forEach(function (m) {
      var span = m.start + ":" + m.end;
      if (!spans[span]) {
        var solapa = Object.keys(spans).some(function (s) {
          var p = s.split(":");
          return m.start < +p[1] && +p[0] < m.end;
        });
        if (solapa) return;
      }
      spans[span] = true;
      accepted.push(m);
    });
    accepted.sort(function (x, y) { return x.start - y.start || x.entry - y.entry; });
    return { accepted: accepted, cache: cache };
  };

  Dictionary.prototype.categoryMatches = function (unit, name, cache) {
    var found = [], idxs = this.byCategory[name] || [];
    for (var i = 0; i < idxs.length; i++) {
      found = found.concat(this._entryMatches(unit, idxs[i], cache));
    }
    return found;
  };

  SC.normalize = normalize;
  SC.Unit = Unit;
  SC.Dictionary = Dictionary;
})(window.SC);
