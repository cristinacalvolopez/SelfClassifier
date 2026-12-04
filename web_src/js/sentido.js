/* SelfClassifier · combinación de las tres dimensiones.
   Traducción a JavaScript de tst/sentido.py, que a su vez reproduce el proceso original
   en Stata (Process_old/Elaboracion/1a.CreacionSentido.do). */

window.SC = window.SC || {};

(function (SC) {
  "use strict";

  var FAMILIA_A_BANDERA = {
    "BIOSOCIAL": "fisicas", "ACTIVA": "activas", "FAMILIARES": "colectivas",
    "GRUPAL": "colectivas", "SOCIAL": "colectivas", "GENÉRICA": "generales"
  };

  var SUBCON = ["aspiraciones", "creencias", "preferencias", "autoestima", "atributos",
                "metafora", "duda", "indefinicion", "evasion"];
  var CONSENSUALES = ["grupales", "fisicas", "activas", "colectivas", "generales",
                      "relato", "propiedad"];
  var ORDEN_FINAL = ["colectivas", "generales", "atributos", "autoestima", "preferencias",
                     "aspiraciones", "creencias", "metafora", "duda", "indefinicion",
                     "sobre_otros", "evasion"];

  var CODIGOS = {
    fisicas: ["FISICA", "Física", "Consensual · grupal"],
    activas: ["ACTIVA", "Activa", "Consensual · grupal"],
    colectivas: ["COLECTIVA", "Colectiva", "Consensual · grupal"],
    generales: ["GENERALES", "General", "Consensual"],
    relato: ["RELATO", "Relato", "Consensual"],
    propiedad: ["PROPIEDAD", "Propiedad", "Consensual"],
    atributos: ["AUTOEVALUACION", "Autoevaluación", "Subconsensual · actitudinal"],
    autoestima: ["AUTOESTIMA", "Autoestima", "Subconsensual · actitudinal"],
    preferencias: ["PREFERENCIAS", "Preferencia", "Subconsensual · actitudinal"],
    aspiraciones: ["ASPIRACIONES", "Aspiración", "Subconsensual · actitudinal"],
    creencias: ["CREENCIAS", "Creencia", "Subconsensual · global"],
    metafora: ["METAFORA", "Metáfora", "Subconsensual · global"],
    duda: ["DUDA", "Duda o desconocimiento de sí", "Subconsensual · global"],
    indefinicion: ["INDEFINICION", "Indefinición", "Subconsensual · global"],
    sobre_otros: ["SOBRE OTROS", "Enunciado sobre otros", "Subconsensual · global"],
    evasion: ["EVASION", "Evasión del test", "Subconsensual · global"]
  };

  var DICCIONARIO_A_BANDERA = {
    "ASPIRACIONES": "aspiraciones", "AUTOESTIMA": "autoestima", "CREENCIAS": "creencias",
    "DUDA": "duda", "EVASION": "evasion", "INDEFINICION": "indefinicion",
    "METAFORA": "metafora", "NADA": "nada", "PREFERENCIAS": "preferencias",
    "PROPIEDAD": "propiedad", "RELATO": "relato", "SOBRE OTROS": "sobre_otros"
  };

  // «No creo en la justicia» u «odio los déspotas» expresan una idea política: con una
  // referencia política o ideológica, duda y preferencia pasan a creencia.
  var REGLA_IDEOLOGIA = true;
  var REFERENCIAS_IDEOLOGICAS = ["REFERENCIA POLÍTICA O IDEOLÓGICA"];

  function resolver(categorias, exSentido, hayAtributo, familias, subcategorias) {
    var f = {}, traza = [];
    Object.keys(CODIGOS).forEach(function (k) { f[k] = false; });
    f.grupales = false;
    f.nada = false;
    categorias.forEach(function (cat) {
      var bandera = DICCIONARIO_A_BANDERA[cat];
      if (bandera) f[bandera] = true;
    });
    f.atributos = !!hayAtributo;

    var ideologica = (subcategorias || []).some(function (s) {
      return REFERENCIAS_IDEOLOGICAS.indexOf(s) !== -1;
    });
    if (REGLA_IDEOLOGIA && (f.duda || f.preferencias) && ideologica) {
      traza.push("con referencia política o ideológica: pasa a creencia");
      f.duda = false;
      f.preferencias = false;
      f.creencias = true;
    }

    var subcon = SUBCON.some(function (k) { return f[k]; }) || !!exSentido;
    if (!subcon) {
      var r = {};
      (familias || []).forEach(function (fam) {
        if (FAMILIA_A_BANDERA[fam]) r[FAMILIA_A_BANDERA[fam]] = true;
      });
      f.fisicas = !!r.fisicas;
      f.activas = !!r.activas;
      f.colectivas = !!r.colectivas;
      f.grupales = !!(r.fisicas || r.activas || r.colectivas);
      f.generales = !!r.generales && !f.grupales;
      if (f.grupales || f.generales) {
        traza.push("consensual: sin categoría subconsensual, se toma de las referencias");
      }
    }

    var dicc = ["aspiraciones", "creencias", "preferencias", "autoestima", "metafora",
                "duda", "indefinicion", "evasion", "sobre_otros"];
    if (dicc.some(function (k) { return f[k]; })) {
      if (f.atributos) traza.push("el diccionario de sentido anula el atributo");
      f.atributos = false;
    }
    var cualquiera = ["grupales", "colectivas", "relato", "propiedad", "aspiraciones",
                      "creencias", "preferencias", "autoestima", "atributos", "metafora",
                      "duda", "indefinicion", "evasion", "sobre_otros"];
    if (cualquiera.some(function (k) { return f[k]; })) f.nada = false;
    if (f.metafora || f.duda) f.indefinicion = false;

    if (exSentido) {
      traza.push("EX_SENTIDO: se fuerza autoevaluación");
      f.atributos = true;
      ["aspiraciones", "creencias", "preferencias", "autoestima", "metafora", "duda",
       "indefinicion", "evasion", "sobre_otros"].forEach(function (k) { f[k] = false; });
    }

    function anular(dominante, anuladas) {
      if (!f[dominante]) return;
      var activas = anuladas.filter(function (k) { return f[k]; });
      if (activas.length) traza.push(dominante + " domina sobre " + activas.join(", "));
      anuladas.forEach(function (k) { f[k] = false; });
    }

    anular("evasion", ["aspiraciones", "creencias", "preferencias", "autoestima", "atributos",
                       "metafora", "duda", "indefinicion", "sobre_otros", "nada"]);
    anular("aspiraciones", ["creencias", "preferencias", "autoestima", "atributos", "metafora",
                            "duda", "indefinicion", "evasion", "sobre_otros", "nada"]);
    anular("creencias", ["preferencias", "autoestima", "atributos", "metafora", "duda",
                         "indefinicion", "evasion", "sobre_otros", "nada"]);
    anular("preferencias", ["autoestima", "atributos", "metafora", "duda", "indefinicion",
                            "evasion", "sobre_otros", "nada"]);
    anular("sobre_otros", CONSENSUALES.concat(["aspiraciones", "creencias", "preferencias",
                                               "autoestima", "atributos", "metafora", "duda",
                                               "indefinicion", "evasion", "nada"]));
    anular("relato", ["grupales", "fisicas", "activas", "colectivas", "generales", "propiedad",
                      "aspiraciones", "creencias", "preferencias", "autoestima", "atributos",
                      "metafora", "duda", "indefinicion", "evasion", "sobre_otros", "nada"]);
    anular("propiedad", ["grupales", "fisicas", "activas", "colectivas", "generales", "relato",
                         "autoestima", "atributos", "metafora", "duda", "indefinicion", "evasion"]);
    if (f.autoestima || f.duda) f.metafora = false;

    var algo = Object.keys(CODIGOS).some(function (k) { return f[k]; });
    if (!algo || f.nada) {
      traza.push(!algo ? "sin ninguna categoría: se codifica como evasión"
                       : "«nada» se recodifica como evasión");
      Object.keys(f).forEach(function (k) { f[k] = false; });
      f.evasion = true;
    }

    var ganadora = null;
    ORDEN_FINAL.forEach(function (k) { if (f[k]) ganadora = k; });
    if (f.colectivas) ganadora = "colectivas";
    else if (f.activas) ganadora = "activas";
    else if (f.fisicas) ganadora = "fisicas";
    if (f.relato) ganadora = "relato";
    if (f.propiedad) ganadora = "propiedad";

    var activas = Object.keys(f).filter(function (k) { return f[k] && k !== "nada"; });
    return { bandera: ganadora, activas: activas, traza: traza };
  }

  SC.CODIGOS = CODIGOS;
  SC.resolver = resolver;
})(window.SC);
