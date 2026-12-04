/* SelfClassifier · montaje del cuestionario y paso a los resultados. */

(function (SC) {
  "use strict";

  var N_LINEAS = 20;
  var lineas = document.getElementById("lineas");
  var formulario = document.getElementById("tst");
  var cuestionario = document.getElementById("cuestionario");
  var resultados = document.getElementById("resultados");
  var error = document.getElementById("error");

  for (var i = 1; i <= N_LINEAS; i++) {
    var li = document.createElement("li");
    li.innerHTML = '<label class="num" for="r' + i + '">' + i + ".</label>" +
      '<input id="r' + i + '" name="r' + i + '" type="text" autocomplete="off" placeholder="Soy…">';
    lineas.appendChild(li);
  }

  var campos = Array.prototype.slice.call(formulario.querySelectorAll("input[type=text]"));
  campos[0].focus();

  // El Enter pasa a la línea siguiente en vez de enviar el cuestionario.
  campos.forEach(function (campo, idx) {
    campo.addEventListener("keydown", function (e) {
      if (e.key === "Enter") {
        e.preventDefault();
        (campos[idx + 1] || formulario.querySelector("button[type=submit]")).focus();
      }
    });
  });

  // En pantallas táctiles no hay «pasar por encima»: el toque abre y cierra la ayuda.
  document.addEventListener("click", function (e) {
    var marca = e.target.closest ? e.target.closest(".ayuda") : null;
    document.querySelectorAll(".ayuda.abierta").forEach(function (a) {
      if (a !== marca) a.classList.remove("abierta");
    });
    if (marca) {
      marca.classList.toggle("abierta");
      e.preventDefault();
    }
  });

  var clasificador = null;

  formulario.addEventListener("submit", function (e) {
    e.preventDefault();
    var respuestas = campos.map(function (c) { return c.value; });
    if (!respuestas.some(function (r) { return r.trim(); })) {
      error.hidden = false;
      return;
    }
    error.hidden = true;
    if (!clasificador) clasificador = new SC.Clasificador(SC.DICCIONARIOS);
    var datos = clasificador.clasificar(respuestas);
    resultados.innerHTML = SC.dibujarResultados(datos);
    var pie = document.getElementById("pie-resultados");
    pie.innerHTML = SC.CITA;
    pie.hidden = false;
    cuestionario.hidden = true;
    resultados.hidden = false;
    window.scrollTo(0, 0);
  });
})(window.SC);
