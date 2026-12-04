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

  function dim(nombre) {
    return '<span class="dim dim-' + nombre + '" aria-hidden="true"></span>';
  }

  var NUMEROS = ["ninguna", "una", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho",
    "nueve", "diez", "once", "doce", "trece", "catorce", "quince", "dieciséis", "diecisiete",
    "dieciocho", "diecinueve", "veinte"];
  function letras(n) { return NUMEROS[n] || String(n); }
  function mayus(t) { return t.charAt(0).toUpperCase() + t.slice(1); }

  // Igual que el primer párrafo de templates/resultados.html
  function resumen(r) {
    var n = r.n_frases, c = r.consensual, s = r.subconsensual;
    var ref = r.referencias.frases_con_referencia, atr = r.atributos.frases_con_atributo;
    return '<div class="resumen"><div class="texto"><p>' +
      "Has escrito " + letras(n) + " " + (n === 1 ? "frase" : "frases") + ". " +
      mayus(letras(c.n)) + " " + (c.n <= 1 ? "es consensual" : "son consensuales") +
      " (" + num(c.pct) + "&nbsp;%)" + ayuda(SC.AYUDAS.CIFRAS.consensuales, "Consensuales") +
      " y " + letras(s.n) + " " + (s.n <= 1 ? "subconsensual" : "subconsensuales") +
      " (" + num(s.pct) + "&nbsp;%)" + ayuda(SC.AYUDAS.CIFRAS.subconsensuales, "Subconsensuales") + ". " +
      (ref ? mayus(letras(ref)) + " " + (ref === 1 ? "menciona" : "mencionan") + " alguna entidad social"
           : "Ninguna menciona entidades sociales") +
      (atr ? " y " + letras(atr) + " " + (atr === 1 ? "contiene" : "contienen") + " algún atributo."
           : " y ninguna contiene atributos.") + "</p>" +
      "<p>Cada frase se ha clasificado en las tres dimensiones del sistema de Escobar, que " +
      "resume la figura. Abajo tienes el recuento de cada una y, al final, la clasificación " +
      "frase a frase con el motivo de cada decisión.</p>" +
      '<p class="enlace-accion"><a href="tst.html">Responder de nuevo</a> · ' +
      '<a href="categorias.html">Qué significa cada categoría</a></p></div>' +
      '<figure><a href="img/sistema-tridimensional.png" target="_blank" title="Abrir la figura a ' +
      'tamaño completo"><img src="img/sistema-tridimensional.png" alt="Esquema del sistema de ' +
      "codificación tridimensional: referencia (sustantivos), atributo (adjetivos) y sentido " +
      '(contenido de los enunciados)."></a><figcaption><i>Figura 1.</i> El sistema de codificación ' +
      "tridimensional. Fuente: Calvo López (2024).</figcaption></figure></div>";
  }

  function tablaSentido(r) {
    var filas = r.sentido.map(function (g) {
      var sub = g.categorias.map(function (c) {
        return '<tr class="' + (c.n ? "" : "zero") + '">' +
          '<td class="sub">' + esc(c.categoria) + ayuda(c.ayuda, c.categoria) + "</td>" +
          '<td class="num">' + c.n + '</td><td class="num">' + num(c.pct) + "</td></tr>";
      }).join("");
      return '<tbody><tr class="group"><th>' + esc(g.grupo) + ayuda(g.ayuda, g.grupo) + "</th>" +
        '<td class="num">' + g.n + '</td><td class="num">' + num(g.pct) + "</td></tr>" +
        sub + "</tbody>";
    }).join("");
    return '<section class="bloque estrecho"><h2>' + dim("sentido") + "Sentido</h2>" +
      '<p class="titulo-tabla">Tabla 1. <i>Distribución de las frases según su sentido</i></p>' +
      '<table class="dist"><thead><tr><th>Categoría</th><th class="num">n</th>' +
      '<th class="num">%</th></tr></thead>' + filas + "</table>" +
      '<p class="nota"><i>Nota.</i> Cada frase recibe una sola categoría; en gris, las que no ' +
      "tienen ninguna. Consensuales y subconsensuales según Kuhn y McPartland (1954).</p></section>";
  }

  function tablaReferencias(r) {
    var cabeza = '<section class="bloque"><h2>' + dim("referencias") + "Referencias <small>" +
      r.referencias.total + "</small></h2>" +
      '<p class="titulo-tabla">Tabla 2. <i>Entidades mencionadas, por familia</i></p>';
    if (!r.referencias.familias.length) {
      return cabeza + '<p class="empty">No se han encontrado referencias.</p></section>';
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
    return cabeza + '<table class="dist"><thead><tr><th>Familia y subcategoría</th>' +
      '<th class="num">n</th><th class="num">% frases</th></tr></thead>' + filas +
      "</table></section>";
  }

  function tablaAtributos(r) {
    var cuerpo = r.atributos.codigos.length
      ? '<table class="atributos-tabla"><thead><tr><th>Código</th><th class="num">n</th></tr></thead>' +
        "<tbody>" + r.atributos.codigos.map(function (a) {
          return "<tr><td>" + esc(a.codigo.toLowerCase()) + '</td><td class="num">' + a.n + "</td></tr>";
        }).join("") + "</tbody></table>"
      : '<p class="empty">No se han encontrado atributos.</p>';
    return '<section class="bloque menor"><h2>' + dim("atributos") + "Atributos <small>" +
      r.atributos.total + "</small></h2>" +
      '<p class="titulo-tabla">Tabla 3. <i>Adjetivos referidos a quien responde</i></p>' +
      cuerpo + '<p class="nota"><i>Nota.</i> ' + esc(SC.AYUDAS.ATRIBUTOS) + "</p></section>";
  }

  function tablaIndicadores(r) {
    var filas = r.indicadores.map(function (i) {
      return "<tr><td>" + esc(i.nombre) + ayuda(i.ayuda, i.nombre) + "</td>" +
        '<td class="num">' + esc(i.texto) + "</td>" +
        '<td class="detalle">' + esc(i.detalle) + "</td></tr>";
    }).join("");
    return '<section class="bloque"><h2>Indicadores</h2>' +
      '<p class="titulo-tabla">Tabla 4. <i>Índices de Calvo López (2024) calculados sobre tus ' +
      "respuestas</i></p>" +
      '<table class="indicadores"><thead><tr><th>Indicador</th><th class="num">Valor</th>' +
      "<th>Lectura</th></tr></thead><tbody>" + filas + "</tbody></table></section>";
  }

  function tablaFrases(datos) {
    var filas = datos.frases.map(function (f) {
      var refs = f.referencias.length
        ? f.referencias.map(function (x) {
            return '<span class="item" title="' + esc(x.item) + '">' + esc(x.familia) + ": " +
              esc(x.subcategoria.toLowerCase()) + " <i>«" + esc(x.texto) + "»</i></span>";
          }).join("")
        : '<span class="none">—</span>';
      var atrs = f.atributos.length
        ? f.atributos.map(function (a) {
            var mods = a.modificadores.map(function (m) {
              return '<span class="mod ' + m.direccion + '">' + esc(m.texto) + "</span>";
            }).join("");
            return '<span class="item attr" title="' + esc(a.tipo + " · " + a.item) + '">' +
              '<span class="codigo">' + esc(a.codigo.toLowerCase()) + "</span> <i>«" +
              esc(a.texto) + "»</i>" + mods + "</span>";
          }).join("")
        : '<span class="none">—</span>';
      return '<tr><td class="num">' + f.posicion + '</td><td class="text">' + esc(f.texto) + "</td>" +
        '<td><span class="sense">' + esc(f.sentido.categoria) +
        ayuda(SC.AYUDAS.SENTIDO[f.sentido.codigo], f.sentido.categoria) + "</span>" +
        '<span class="group-label">' + esc(f.sentido.grupo) + "</span>" +
        '<span class="reason">' + esc(f.sentido.motivo) + "</span></td>" +
        "<td>" + refs + "</td><td>" + atrs + "</td></tr>";
    }).join("");
    return '<section class="bloque"><h2>Frase a frase</h2>' +
      '<p class="titulo-tabla">Tabla 5. <i>Clasificación de cada respuesta y motivo</i></p>' +
      '<div class="table-wrap"><table class="sentences"><thead><tr><th class="num">Núm.</th>' +
      '<th>Frase</th><th class="col-sentido">Sentido</th><th class="col-referencias">Referencias</th>' +
      '<th class="col-atributos">Atributos</th></tr></thead><tbody>' + filas +
      "</tbody></table></div></section>";
  }

  var AVISO = '<aside class="aviso"><p><b>Nada de lo que escribas se guarda.</b> Tus ' +
    'respuestas se analizan en tu propio dispositivo y desaparecen en cuanto cierras la ' +
    'página: no salen de aquí, no se almacenan en ningún sitio y no se recoge ningún otro ' +
    'dato tuyo. No hay registro, ni cuentas, ni cookies, ni seguimiento de ningún tipo.</p>' +
    '<p>Esta aplicación es solo para <b>divertirse y explorar la propia autodefinición</b>. ' +
    'No forma parte de ninguna investigación en curso, sus resultados no se recopilan y no ' +
    'debe tomarse como un diagnóstico ni como una prueba psicológica.</p></aside>';

  // Copia de templates/_cita.html
  SC.CITA = "<p><i>Cómo citar:</i> Calvo López, C. (2024). <i>Autodefinición y modernización: " +
    "la identidad entre el individualismo y la globalización</i> [Tesis doctoral, Universidad " +
    'de Salamanca]. <a href="https://doi.org/10.14201/gredos.158811">' +
    "https://doi.org/10.14201/gredos.158811</a></p>" +
    '<p>¿Alguna frase mal clasificada? <a href="autoria.html#contacto">Escríbeme</a>: ' +
    "los diccionarios mejoran así.</p>";

  SC.dibujarResultados = function (datos) {
    var r = datos.resumen;
    return "<h1>Clasificación de tus respuestas</h1>" + resumen(r) + tablaSentido(r) +
      '<div class="pareja">' + tablaReferencias(r) + tablaAtributos(r) + "</div>" +
      tablaIndicadores(r) + tablaFrases(datos) + AVISO;
  };
})(window.SC);
