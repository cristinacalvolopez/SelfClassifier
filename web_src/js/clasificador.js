/* SelfClassifier · clasificador completo en el navegador.
   Traducción a JavaScript de tst/classifier.py. Los diccionarios llegan en
   data/diccionarios.js, ya con las correcciones y adiciones aplicadas. */

window.SC = window.SC || {};

(function (SC) {
  "use strict";

  var SENSE_GROUPS = [
    ["Consensuales", [["FISICA", "Física"], ["ACTIVA", "Activa"], ["COLECTIVA", "Colectiva"],
                      ["GENERALES", "General"], ["RELATO", "Relato"], ["PROPIEDAD", "Propiedad"]]],
    ["Subconsensuales actitudinales", [["AUTOEVALUACION", "Autoevaluación"],
                                       ["AUTOESTIMA", "Autoestima"],
                                       ["PREFERENCIAS", "Preferencia"],
                                       ["ASPIRACIONES", "Aspiración"]]],
    ["Subconsensuales globales", [["CREENCIAS", "Creencia"], ["METAFORA", "Metáfora"],
                                  ["DUDA", "Duda o desconocimiento de sí"],
                                  ["INDEFINICION", "Indefinición"],
                                  ["SOBRE OTROS", "Enunciado sobre otros"],
                                  ["EVASION", "Evasión del test"]]]
  ];

  var LABEL_OVERRIDES = {
    "GENERO": "Género", "GENÉRICA": "Genéricas", "ACTIVA": "Activas", "BIOSOCIAL": "Biosociales",
    "FAMILIARES": "Familiares", "GRUPAL": "Grupales", "SOCIAL": "Sociales"
  };

  var ANCLAJE_PRIMARIO = [["FAMILIARES", null], ["GRUPAL", "GRUPO PRIMARIO NO FAMILIAR"]];
  var ANCLAJE_SECUNDARIO = [["GRUPAL", "GRUPO SECUNDARIO"], ["GRUPAL", "OTRO GENERALIZADO"],
                            ["ACTIVA", null], ["SOCIAL", null]];
  var MAX_PALABRAS = 389;   // máximo de la muestra de Calvo López (2024)

  function pretty(name) {
    if (LABEL_OVERRIDES[name]) return LABEL_OVERRIDES[name];
    var t = name.replace(/_/g, " ").split(/\s+/).filter(Boolean).join(" ").toLowerCase();
    return t.charAt(0).toUpperCase() + t.slice(1);
  }

  function pct(part, total) {
    return total ? Math.round(1000 * part / total) / 10 : 0;
  }

  function pctEs(valor) {
    var v = Number(valor);
    if (Number.isInteger(v)) return String(v);
    return String(v).replace(".", ",");
  }

  /* Código del adjetivo. Si falta en el Excel (celda vacía o un número), se usa la forma. */
  function codigoAtributo(path) {
    var codigo = path[path.length > 3 ? path.length - 2 : path.length - 1] || "";
    return (!codigo.trim() || /^[\d.,]+$/.test(codigo.trim())) ? path[path.length - 1] : codigo;
  }

  /* Nombre legible de una locución: «@LA_MEJOR [...]» -> «LA MEJOR». */
  function codigoLocucion(item) {
    var m = /^@(\S+)\s*\[/.exec(item);
    return (m ? m[1] : item).replace(/_/g, " ");
  }

  /* Cómo se muestra una entrada en el motivo: las reglas, solo por su nombre («@PRETERITO»). */
  function etiquetaEntrada(item) {
    var m = /^@(\S+)\s*\[/.exec(item);
    return m ? "@" + m[1] : item;
  }

  function spanText(unit, m) {
    return unit.tokens.slice(m.start, m.end).join(" ").toLowerCase();
  }

  function esCodigo(root) {
    return function (entry) { return entry.path.length > 0 && entry.path[0] === root; };
  }

  function Clasificador(diccionarios) {
    this.atributos = new SC.Dictionary(diccionarios.atributos.entries, diccionarios.atributos.sinTildes);
    this.referencias = new SC.Dictionary(diccionarios.referencias.entries, diccionarios.referencias.sinTildes);
    this.sentido = new SC.Dictionary(diccionarios.sentido.entries, diccionarios.sentido.sinTildes);
  }

  /* ¿Coincide alguna entrada de una lista de exclusión (EX_ATRIBUTO, EX_RE, EX_SENTIDO)? */
  Clasificador.prototype._excluido = function (dicc, unit, path) {
    var cache = {}, candidatas = dicc._candidatas(unit);
    for (var c = 0; c < candidatas.length; c++) {
      var idx = candidatas[c], p = dicc.entries[idx].path;
      var coincide = path.every(function (nombre, i) { return p[i] === nombre; });
      if (coincide && dicc._entryMatches(unit, idx, cache).length) return dicc.entries[idx].item;
    }
    return null;
  };

  Clasificador.prototype._atributos = function (unit) {
    var d = this.atributos;
    var excluido = this._excluido(d, unit, ["IGNORAR", "EXCLUSIONES"]);
    if (excluido) return { lista: [], excluido: excluido };
    var res = d.find(unit, esCodigo("ATRIBUTO"));
    var modificadores = [];
    [["DIR_NEG", "negativa"], ["DIR_POS", "positiva"]].forEach(function (par) {
      d.categoryMatches(unit, par[0], res.cache).forEach(function (m) {
        modificadores.push({ m: m, direccion: par[1] });
      });
    });
    var lista = [], vistos = {};
    res.accepted.forEach(function (m) {
      var entry = d.entries[m.entry], clave = m.start + ":" + m.end;
      if (vistos[clave]) return;
      vistos[clave] = true;
      var esLocucion = entry.path.length > 1 && entry.path[1] === "LOCUCION";
      var mods = modificadores.filter(function (mm) {
        return mm.m.end <= m.start && m.start - mm.m.end <= 2 &&
               unit.clauses[mm.m.start] === unit.clauses[m.start];
      }).map(function (mm) {
        return { texto: spanText(unit, mm.m), direccion: mm.direccion };
      });
      lista.push({
        codigo: esLocucion ? codigoLocucion(entry.item) : codigoAtributo(entry.path),
        tipo: esLocucion ? "Locución adjetival" : "Adjetivo",
        texto: spanText(unit, m), item: entry.item, modificadores: mods
      });
    });
    return { lista: lista, excluido: null };
  };

  Clasificador.prototype._referencias = function (unit) {
    var d = this.referencias;
    var excluido = this._excluido(d, unit, ["EXCLUSIONES", "EXCLUIR"]);
    if (excluido) return { lista: [], excluido: excluido };
    var res = d.find(unit, esCodigo("REFERENCIA"));
    var lista = [], vistos = {};
    res.accepted.forEach(function (m) {
      var entry = d.entries[m.entry];
      if (entry.path.length < 3) return;
      var clave = [m.start, m.end, entry.path[1], entry.path[2]].join(":");
      if (vistos[clave]) return;
      vistos[clave] = true;
      lista.push({
        familia: pretty(entry.path[1]), familiaCodigo: entry.path[1],
        subcategoria: pretty(entry.path[2]), subcategoriaCodigo: entry.path[2],
        texto: spanText(unit, m), item: entry.item
      });
    });
    return { lista: lista, excluido: null };
  };

  Clasificador.prototype._sentido = function (unit) {
    var d = this.sentido;
    var res = d.find(unit, esCodigo("SENTIDO"));
    var hits = {};
    res.accepted.forEach(function (m) {
      var entry = d.entries[m.entry];
      if (entry.path.length < 3) return;
      var code = entry.path[2];
      (hits[code] = hits[code] || []).push("«" + etiquetaEntrada(entry.item) + "» en «" + spanText(unit, m) + "»");
    });
    return { hits: hits, exSentido: this._excluido(d, unit, ["IGNORAR", "EX_SENTIDO"]) };
  };

  Clasificador.prototype.clasificarFrase = function (texto) {
    var units = {
      false: new SC.Unit(texto, false),
      true: new SC.Unit(texto, true)
    };
    var atrib = this._atributos(units[this.atributos.fold]);
    var refs = this._referencias(units[this.referencias.fold]);
    var sen = this._sentido(units[this.sentido.fold]);

    var familias = {}, subcats = {};
    refs.lista.forEach(function (r) {
      familias[r.familiaCodigo] = true;
      subcats[r.subcategoriaCodigo] = true;
    });
    var r = SC.resolver(Object.keys(sen.hits), !!sen.exSentido, atrib.lista.length > 0,
                        Object.keys(familias), Object.keys(subcats));
    var cod = SC.CODIGOS[r.bandera];

    var motivo = [];
    var cats = Object.keys(sen.hits);
    if (cats.length) {
      motivo.push("diccionario de sentido: " + cats.map(function (c) {
        return pretty(c) + " (" + sen.hits[c].join(", ") + ")";
      }).join("; "));
    }
    if (sen.exSentido) motivo.push("EX_SENTIDO «" + sen.exSentido + "»");
    if (atrib.lista.length) {
      motivo.push("atributo: " + atrib.lista.map(function (a) { return a.codigo; }).join(", "));
    } else if (atrib.excluido) {
      motivo.push("EX_ATRIBUTO «" + atrib.excluido + "»: sin atributos");
    }
    if (refs.lista.length) {
      motivo.push("referencias: " + Object.keys(familias).map(pretty).sort().join(", "));
    } else if (refs.excluido) {
      motivo.push("EX_RE «" + refs.excluido + "»: sin referencias");
    }
    motivo = motivo.concat(r.traza);

    return {
      texto: texto,
      sentido: {
        codigo: cod[0], categoria: cod[1], grupo: cod[2],
        motivo: motivo.length ? motivo.join(" · ") : "ninguna coincidencia",
        banderas: r.activas
      },
      referencias: refs.lista,
      atributos: atrib.lista
    };
  };

  Clasificador.prototype.clasificar = function (respuestas) {
    var frases = [];
    respuestas.forEach(function (a, i) {
      var t = (a || "").trim();
      if (!t) return;
      var f = this.clasificarFrase(t);
      f.posicion = i + 1;
      frases.push(f);
    }, this);
    return { frases: frases, resumen: resumir(frases) };
  };

  function enConjunto(conjunto, familia, sub) {
    return conjunto.some(function (par) {
      return par[0] === familia && (par[1] === null || par[1] === sub);
    });
  }

  function resumir(frases) {
    var n = frases.length;
    var cuenta = {};
    frases.forEach(function (f) {
      cuenta[f.sentido.codigo] = (cuenta[f.sentido.codigo] || 0) + 1;
    });
    var consensual = frases.filter(function (f) {
      return f.sentido.grupo.indexOf("Consensual") === 0;
    }).length;
    var subconsensual = n - consensual;

    var sentido = SENSE_GROUPS.map(function (g) {
      var filas = g[1].map(function (par) {
        return { categoria: par[1], codigo: par[0], n: cuenta[par[0]] || 0,
                 pct: pct(cuenta[par[0]] || 0, n),
                 ayuda: (SC.AYUDAS && SC.AYUDAS.SENTIDO[par[0]]) || "" };
      });
      var total = filas.reduce(function (s, f) { return s + f.n; }, 0);
      return { grupo: g[0], n: total, pct: pct(total, n), categorias: filas,
               ayuda: (SC.AYUDAS && SC.AYUDAS.GRUPOS[g[0]]) || "" };
    });

    var familias = {}, subCuenta = {};
    frases.forEach(function (f) {
      var vistas = {};
      f.referencias.forEach(function (r) {
        var fam = familias[r.familia] || (familias[r.familia] = {
          familia: r.familia, n: 0, frases: 0, subcategorias: {},
          ayuda: (SC.AYUDAS && SC.AYUDAS.REFERENCIAS[r.familiaCodigo]) || ""
        });
        fam.n += 1;
        fam.subcategorias[r.subcategoria] = (fam.subcategorias[r.subcategoria] || 0) + 1;
        var clave = r.familiaCodigo + "|" + r.subcategoriaCodigo;
        subCuenta[clave] = (subCuenta[clave] || 0) + 1;
        if (!vistas[r.familia]) { fam.frases += 1; vistas[r.familia] = true; }
      });
    });
    var referencias = Object.keys(familias).map(function (k) { return familias[k]; })
      .sort(function (a, b) { return b.n - a.n; })
      .map(function (f) {
        return {
          familia: f.familia, n: f.n, frases: f.frases, pct_frases: pct(f.frases, n),
          ayuda: f.ayuda,
          subcategorias: Object.keys(f.subcategorias).map(function (s) {
            return { subcategoria: s, n: f.subcategorias[s], pct: pct(f.subcategorias[s], n) };
          }).sort(function (a, b) { return b.n - a.n; })
        };
      });

    var primario = 0, secundario = 0;
    Object.keys(subCuenta).forEach(function (k) {
      var p = k.split("|");
      if (enConjunto(ANCLAJE_PRIMARIO, p[0], p[1])) primario += subCuenta[k];
      if (enConjunto(ANCLAJE_SECUNDARIO, p[0], p[1])) secundario += subCuenta[k];
    });

    var codigosAtrib = {};
    var conAtributo = 0, conReferencia = 0, totalAtrib = 0;
    frases.forEach(function (f) {
      if (f.atributos.length) conAtributo += 1;
      if (f.referencias.length) conReferencia += 1;
      f.atributos.forEach(function (a) {
        codigosAtrib[a.codigo] = (codigosAtrib[a.codigo] || 0) + 1;
        totalAtrib += 1;
      });
    });
    var palabras = frases.reduce(function (s, f) {
      return s + f.texto.split(/\s+/).filter(Boolean).length;
    }, 0);
    var evaluaciones = (cuenta.AUTOEVALUACION || 0) + (cuenta.AUTOESTIMA || 0);
    var objetividad = n ? Math.round(((consensual - subconsensual) / n * 50 + 50) * 10) / 10 : 0;

    var indicadores = [
      { nombre: "Diferenciación", valor: pct(n, 20),
        detalle: "Has usado " + n + " de las 20 líneas disponibles. Cuanto más alto, más " +
                 "facetas de ti mismo/a has nombrado." },
      { nombre: "Complejidad", valor: pct(palabras, MAX_PALABRAS),
        detalle: "Has escrito " + palabras + " palabras en total. Se expresa sobre las " +
                 MAX_PALABRAS + " palabras de la persona más extensa de la muestra de " +
                 "referencia (5.808 personas de cinco países)." },
      { nombre: "Objetividad", valor: objetividad,
        detalle: consensual + " respuestas consensuales (objetivas) y " + subconsensual +
                 " subconsensuales (subjetivas). 100 = solo objetivas, 0 = solo subjetivas, " +
                 "50 = mitad y mitad." },
      { nombre: "Anclaje", valor: pct(primario + secundario, n),
        detalle: (primario + secundario) + " referencias a grupos y roles sociales por cada " +
                 n + " respuestas. Mide cuánto te defines por tu posición social." },
      { nombre: "Anclaje primario", valor: pct(primario, n),
        detalle: primario + " de esas referencias son a la familia y al grupo de relación cercana." },
      { nombre: "Anclaje secundario", valor: pct(secundario, n),
        detalle: secundario + " son a grupos más amplios: asociaciones, trabajo, estudios, " +
                 "territorio, ideología o religión." },
      { nombre: "Atribución", valor: pct(evaluaciones, n),
        detalle: evaluaciones + " de tus " + n + " respuestas te describen con cualidades " +
                 "propias (autoevaluación o autoestima), en vez de con referencias externas." }
    ];
    indicadores.forEach(function (i) {
      i.texto = pctEs(i.valor) + " %";
      i.ayuda = (SC.AYUDAS && SC.AYUDAS.INDICADORES[i.nombre]) || "";
    });

    return {
      n_frases: n,
      consensual: { n: consensual, pct: pct(consensual, n) },
      subconsensual: { n: subconsensual, pct: pct(subconsensual, n) },
      sentido: sentido,
      indicadores: indicadores,
      referencias: {
        total: referencias.reduce(function (s, f) { return s + f.n; }, 0),
        frases_con_referencia: conReferencia, pct_frases: pct(conReferencia, n),
        familias: referencias, primarias: primario, secundarias: secundario
      },
      atributos: {
        total: totalAtrib, frases_con_atributo: conAtributo, pct_frases: pct(conAtributo, n),
        evaluaciones: evaluaciones,
        codigos: Object.keys(codigosAtrib).map(function (k) {
          return { codigo: k, n: codigosAtrib[k], pct: pct(codigosAtrib[k], n) };
        }).sort(function (a, b) { return b.n - a.n; })
      }
    };
  }

  SC.Clasificador = Clasificador;
  SC.pctEs = pctEs;
})(window.SC);
