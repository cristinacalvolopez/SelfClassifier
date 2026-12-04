/* SelfClassifier · dibuja la página de resultados.
   Equivale a templates/resultados.html, pero construido en el navegador. */

window.SC = window.SC || {};

(function (SC) {
  "use strict";

  function esc(t) {
    return String(t == null ? "" : t)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function num(v) { return SC.pctEs(v); }

  function ayuda(texto, titulo) {
    if (!texto) return "";
    return '<span class="ayuda" tabindex="0" role="note" aria-label="' +
      esc(titulo) + ": " + esc(texto) + '"><span class="marca">?</span>' +
      '<span class="globo"><b>' + esc(titulo) + "</b><br>" + esc(texto) + "</span></span>";
  }

  function cifras(r) {
    var datos = [
      [r.n_frases, "frases"],
      [num(r.consensual.pct) + "%", "consensuales"],
      [num(r.subconsensual.pct) + "%", "subconsensuales"],
      [num(r.atributos.pct_frases) + "%", "frases con atributo"],
      [num(r.referencias.pct_frases) + "%", "frases con referencia"]
    ];
    return '<section class="stats">' + datos.map(function (d) {
      return '<div class="stat"><span class="value">' + esc(d[0]) + "</span>" +
        '<span class="label">' + esc(d[1]) + ayuda(SC.AYUDAS.CIFRAS[d[1]], d[1]) + "</span></div>";
    }).join("") + "</section>";
  }

  function tablaSentido(r) {
    var filas = r.sentido.map(function (g) {
      var sub = g.categorias.map(function (c) {
        return '<tr class="' + (c.n ? "" : "zero") + '">' +
          '<td class="sub">' + esc(c.categoria) + ayuda(c.ayuda, c.categoria) + "</td>" +
          '<td class="num">' + c.n + "</td><td class=\"num\">" + num(c.pct) + "</td>" +
          '<td class="bar-col"><span class="bar light" style="width:' + c.pct + '%"></span></td></tr>';
      }).join("");
      return "<tbody><tr class=\"group\"><th>" + esc(g.grupo) + ayuda(g.ayuda, g.grupo) + "</th>" +
        '<td class="num">' + g.n + '</td><td class="num">' + num(g.pct) + "</td>" +
        '<td class="bar-col"><span class="bar" style="width:' + g.pct + '%"></span></td></tr>' +
        sub + "</tbody>";
    }).join("");
    return '<section class="card"><h2>Sentido</h2><table class="dist">' +
      '<thead><tr><th>Categoría</th><th class="num">n</th><th class="num">%</th>' +
      '<th class="bar-col"></th></tr></thead>' + filas + "</table></section>";
  }

  function tablaReferencias(r) {
    if (!r.referencias.familias.length) {
      return '<section class="card"><h2>Referencias</h2>' +
        '<p class="empty">No se han encontrado referencias.</p></section>';
    }
    var filas = r.referencias.familias.map(function (f) {
      var sub = f.subcategorias.map(function (s) {
        return '<tr><td class="sub">' + esc(s.subcategoria) + "</td>" +
          '<td class="num">' + s.n + '</td><td class="num">' + num(s.pct) + "</td></tr>";
      }).join("");
      return '<tbody><tr class="group"><th>' + esc(f.familia) + ayuda(f.ayuda, f.familia) + "</th>" +
        '<td class="num">' + f.n + '</td><td class="num">' + num(f.pct_frases) + "</td></tr>" +
        sub + "</tbody>";
    }).join("");
    return '<section class="card"><h2>Referencias <small>' + r.referencias.total + "</small></h2>" +
      '<table class="dist"><thead><tr><th>Familia / subcategoría</th><th class="num">n</th>' +
      '<th class="num">% frases</th></tr></thead>' + filas + "</table></section>";
  }

  function tablaAtributos(r) {
    var cuerpo = r.atributos.codigos.length
      ? '<ul class="chips">' + r.atributos.codigos.map(function (a) {
          return '<li class="chip attr">' + esc(a.codigo) +
            (a.n > 1 ? " <b>×" + a.n + "</b>" : "") + "</li>";
        }).join("") + "</ul>"
      : '<p class="empty">No se han encontrado atributos.</p>';
    return '<section class="card"><h2>Atributos <small>' + r.atributos.total + "</small>" +
      ayuda(SC.AYUDAS.ATRIBUTOS, "Atributos") + "</h2>" + cuerpo + "</section>";
  }

  function tablaIndicadores(r) {
    var filas = r.indicadores.map(function (i) {
      return "<tr><td>" + esc(i.nombre) + ayuda(i.ayuda, i.nombre) + "</td>" +
        '<td class="num">' + esc(i.texto) + "</td>" +
        '<td class="detalle">' + esc(i.detalle) + "</td></tr>";
    }).join("");
    return '<section class="card"><h2>Indicadores</h2><table class="indicadores">' +
      "<caption>Índices de Calvo López (2024), calculados sobre tus respuestas.</caption>" +
      '<thead><tr><th>Indicador</th><th class="num">Valor</th><th>Cómo se lee</th></tr></thead>' +
      "<tbody>" + filas + "</tbody></table></section>";
  }

  function tablaFrases(datos) {
    var filas = datos.frases.map(function (f) {
      var refs = f.referencias.length
        ? f.referencias.map(function (x) {
            return '<span class="chip ref" title="' + esc(x.item) + '">' +
              esc(x.familia) + " › " + esc(x.subcategoria) + ' <i>“' + esc(x.texto) + "”</i></span>";
          }).join("")
        : '<span class="none">—</span>';
      var atrs = f.atributos.length
        ? f.atributos.map(function (a) {
            var mods = a.modificadores.map(function (m) {
              return '<span class="mod ' + m.direccion + '">' + esc(m.texto) + "</span>";
            }).join("");
            return '<span class="chip attr" title="' + esc(a.tipo + " · " + a.item) + '">' +
              esc(a.codigo) + ' <i>“' + esc(a.texto) + "”</i>" + mods + "</span>";
          }).join("")
        : '<span class="none">—</span>';
      return '<tr><td class="num">' + f.posicion + '</td><td class="text">' + esc(f.texto) + "</td>" +
        '<td><span class="sense">' + esc(f.sentido.categoria) +
        ayuda(SC.AYUDAS.SENTIDO[f.sentido.codigo], f.sentido.categoria) + "</span>" +
        '<span class="group-label">' + esc(f.sentido.grupo) + "</span>" +
        '<span class="reason">' + esc(f.sentido.motivo) + "</span></td>" +
        "<td>" + refs + "</td><td>" + atrs + "</td></tr>";
    }).join("");
    return '<section class="card"><h2>Análisis de cada frase</h2><div class="table-wrap">' +
      '<table class="sentences"><thead><tr><th>#</th><th>Frase</th><th>Sentido</th>' +
      "<th>Referencias</th><th>Atributos</th></tr></thead><tbody>" + filas +
      "</tbody></table></div></section>";
  }

  var AVISO = '<aside class="aviso"><p><b>Nada de lo que escribas se guarda.</b> Tus ' +
    'respuestas se analizan en tu propio dispositivo y desaparecen en cuanto cierras la ' +
    'página: no salen de aquí, no se almacenan en ningún sitio y no se recoge ningún otro ' +
    'dato tuyo. No hay registro, ni cuentas, ni cookies, ni seguimiento de ningún tipo.</p>' +
    '<p>Esta aplicación es solo para <b>divertirse y explorar la propia autodefinición</b>. ' +
    'No forma parte de ninguna investigación en curso, sus resultados no se recopilan y no ' +
    'debe tomarse como un diagnóstico ni como una prueba psicológica.</p></aside>';

  SC.dibujarResultados = function (datos) {
    var r = datos.resumen;
    return '<header class="intro">' +
      '<p class="eyebrow">SelfClassifier · resultados</p>' +
      "<h1>Clasificación de tus respuestas</h1>" +
      '<p class="lead">Sistema de Escobar en tres dimensiones: sentido, referencias y atributos.</p>' +
      '<div class="cta"><a class="boton secundario" href="tst.html">Responder de nuevo</a>' +
      '<a class="boton secundario" href="categorias.html">Las categorías</a>' +
      '<a class="boton secundario" href="saber-mas.html">El test y el sistema</a></div></header>' +
      cifras(r) + tablaSentido(r) +
      '<div class="two-col">' + tablaReferencias(r) + tablaAtributos(r) + "</div>" +
      tablaIndicadores(r) + tablaFrases(datos) + AVISO;
  };
})(window.SC);
