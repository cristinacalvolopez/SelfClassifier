"""SelfClassifier: aplicación web local para responder al TST y clasificar las respuestas.

Uso:
    .venv/bin/python app.py
y abre http://127.0.0.1:5050 en el navegador.

No guarda nada: las respuestas se clasifican en memoria y se muestran al momento.
"""

import subprocess
import sys
import threading
import webbrowser
from datetime import date
from pathlib import Path

from flask import Flask, jsonify, render_template, request, url_for

from clasificador import ayudas
from clasificador import classifier as motor
from clasificador.classifier import Classifier

N_LINES = 20
RAIZ = Path(__file__).resolve().parent
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]


def fecha_revision():
    """Fecha de la versión, para el pie: la del último commit o, sin repositorio (el zip
    que se reparte), la del archivo de la app modificado más recientemente."""
    try:
        if not (RAIZ / ".git").exists():   # sin git instalado, macOS pediría instalarlo
            raise FileNotFoundError
        salida = subprocess.run(["git", "log", "-1", "--format=%cs"], cwd=RAIZ, timeout=5,
                                capture_output=True, text=True, check=True).stdout.strip()
        fecha = date.fromisoformat(salida)
    except (OSError, subprocess.SubprocessError, ValueError):
        archivos = [RAIZ / "app.py"] + [f for carpeta in ("clasificador", "templates", "static", "data")
                                        for f in (RAIZ / carpeta).rglob("*") if f.is_file()]
        fecha = date.fromtimestamp(max(f.stat().st_mtime for f in archivos))
    return f"{MESES[fecha.month - 1]} de {fecha.year}"


FECHA_REVISION = fecha_revision()

app = Flask(__name__)
classifier = Classifier()


@app.template_filter("es")
def numero_es(valor):
    """Número con coma decimal y sin decimales inútiles: 37.5 -> «37,5»; 8.0 -> «8»."""
    if isinstance(valor, float) and valor.is_integer():
        valor = int(valor)
    return str(valor).replace(".", ",")


NUMEROS = ["ninguna", "una", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve",
           "diez", "once", "doce", "trece", "catorce", "quince", "dieciséis", "diecisiete",
           "dieciocho", "diecinueve", "veinte"]


@app.template_filter("letras")
def numero_en_letras(n):
    """Cantidad de frases en letra, como se escribe en un texto: 3 -> «tres»."""
    return NUMEROS[n] if 0 <= n < len(NUMEROS) else str(n)


@app.context_processor
def paginas_de_documentacion():
    """Las tres páginas de documentación, para la navegación y el pie."""
    return {"fecha_revision": FECHA_REVISION, "paginas_doc": [
        {"id": "saber", "url": url_for("saber_mas"), "nombre": "El test y el sistema",
         "descripcion": "Qué es el TST, por qué cuesta analizarlo y en qué consiste el "
                        "sistema de codificación de Escobar."},
        {"id": "categorias", "url": url_for("categorias"), "nombre": "Las categorías",
         "descripcion": "Glosario de consulta: qué significa cada uno de los códigos que "
                        "aparecen en tus resultados."},
        {"id": "autoria", "url": url_for("autoria"), "nombre": "Autoría y contacto",
         "descripcion": "Quién ha hecho qué en este sistema, quién soy y cómo escribirme."},
    ]}


@app.get("/")
def inicio():
    return render_template("inicio.html")


@app.get("/tst")
def tst():
    return render_template("tst.html", n_lines=N_LINES, pagina="tst")


@app.get("/saber-mas")
def saber_mas():
    return render_template("saber_mas.html", pagina="saber", volver_a=_volver())


@app.get("/categorias")
def categorias():
    return render_template("categorias.html", pagina="categorias", volver_a=_volver(),
                           categorias_sentido=glosario_sentido(),
                           categorias_referencias=glosario_referencias(),
                           ayuda_atributos=ayudas.ATRIBUTOS)


@app.get("/autoria")
def autoria():
    return render_template("autoria.html", pagina="autoria", volver_a=_volver())


def _volver():
    """A dónde lleva «Volver»: a la página anterior, si no era de documentación."""
    ref = request.referrer or ""
    if any(p in ref for p in ("/saber-mas", "/categorias", "/autoria")):
        return url_for("inicio")
    return ref or url_for("inicio")


def partir_ejemplo(texto):
    """Separa «Qué es» y «Por ejemplo, …» de los textos de ayuda."""
    if "Por ejemplo," in texto:
        que_es, ejemplo = texto.split("Por ejemplo,", 1)
        return que_es.strip(), ejemplo.strip().rstrip(".").strip()
    return texto.strip(), ""


def glosario_sentido():
    grupos = []
    for _, (etiqueta, cats) in motor.SENSE_GROUPS.items():
        filas = []
        for code, nombre in cats:
            que_es, ejemplo = partir_ejemplo(ayudas.SENTIDO.get(code, ""))
            filas.append({"categoria": nombre, "que_es": que_es, "ejemplo": ejemplo})
        grupos.append((etiqueta, filas))
    return grupos


def glosario_referencias():
    orden = ["BIOSOCIAL", "FAMILIARES", "GRUPAL", "ACTIVA", "SOCIAL", "GENÉRICA"]
    return [{"familia": motor.pretty(f), "que_es": ayudas.REFERENCIAS[f]} for f in orden]


@app.post("/resultados")
def results():
    answers = [request.form.get(f"r{i}", "") for i in range(1, N_LINES + 1)]
    if not any(a.strip() for a in answers):
        return render_template("tst.html", n_lines=N_LINES, pagina="tst",
                               error="Escribe al menos una respuesta antes de terminar.")
    return render_template("resultados.html", **classifier.classify(answers),
                           ayudas_cifras=ayudas.CIFRAS, ayudas_sentido=ayudas.SENTIDO,
                           ayuda_atributos=ayudas.ATRIBUTOS)


@app.post("/api/clasificar")
def api_classify():
    data = request.get_json(silent=True) or {}
    answers = data.get("respuestas", [])
    if not isinstance(answers, list):
        return jsonify(error="'respuestas' debe ser una lista de textos"), 400
    return jsonify(classifier.classify([str(a) for a in answers[:N_LINES]]))


if __name__ == "__main__":
    if "--abrir" in sys.argv:
        threading.Timer(1.5, webbrowser.open, ["http://127.0.0.1:5050"]).start()
    app.run(host="127.0.0.1", port=5050, debug=False)
