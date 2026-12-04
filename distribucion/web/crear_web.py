"""Genera la versión web estática de SelfClassifier, que clasifica en el navegador.

    .venv/bin/python crear_web.py

Escribe ../web/ con todo lo necesario: no hay servidor ni Python detrás, así que las
respuestas nunca salen del dispositivo de quien contesta. La carpeta se puede copiar tal
cual a un servidor (o abrir index.html con doble clic).

  - data/diccionarios.js  los tres diccionarios, ya con correcciones y adiciones
  - data/ayudas.js        los textos de los cuadros de ayuda
  - js/                   el motor traducido a JavaScript (distribucion/web/js)
  - index.html, tst.html, saber-mas.html, categorias.html, autoria.html, css/, img/
"""

import json
import re
import shutil
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]      # raíz del proyecto
SALIDA = BASE.parent / "web"
FUENTE = Path(__file__).resolve().parent        # distribucion/web

import sys  # noqa: E402

sys.path.insert(0, str(BASE))
from clasificador import ayudas, classifier  # noqa: E402


def escribir_diccionarios():
    datos = {}
    for dimension in ("atributos", "referencias", "sentido"):
        entries = classifier.entradas_dimension(dimension)
        datos[dimension] = {"sinTildes": classifier.SIN_TILDES.get(dimension, False),
                            "entries": entries}
        print(f"  {dimension}: {len(entries)} entradas")
    destino = SALIDA / "data" / "diccionarios.js"
    destino.write_text("window.SC = window.SC || {};\nwindow.SC.DICCIONARIOS = "
                       + json.dumps(datos, ensure_ascii=False, separators=(",", ":"))
                       + ";\n", encoding="utf-8")
    return destino


def escribir_ayudas():
    datos = {"GRUPOS": ayudas.GRUPOS, "SENTIDO": ayudas.SENTIDO,
             "REFERENCIAS": ayudas.REFERENCIAS, "INDICADORES": ayudas.INDICADORES,
             "CIFRAS": ayudas.CIFRAS, "ATRIBUTOS": ayudas.ATRIBUTOS}
    destino = SALIDA / "data" / "ayudas.js"
    destino.write_text("window.SC = window.SC || {};\nwindow.SC.AYUDAS = "
                       + json.dumps(datos, ensure_ascii=False, indent=1) + ";\n",
                       encoding="utf-8")
    return destino


def render_paginas():
    """Reaprovecha las plantillas de Flask para la portada y «Saber más»."""
    import app as flask_app

    flask_app.app.config["SERVER_NAME"] = "selfclassifier.local"
    cliente = flask_app.app.test_client()
    # (?=["#]) permite que el enlace lleve ancla: /saber-mas#referencias
    enlaces = [
        (r'href="/tst(?=["#])', 'href="tst.html'),
        (r'href="/saber-mas(?=["#])', 'href="saber-mas.html'),
        (r'href="/categorias(?=["#])', 'href="categorias.html'),
        (r'href="/autoria(?=["#])', 'href="autoria.html'),
        (r'href="/"(?![\w-])', 'href="index.html"'),
        (r'href="/static/style\.css"', 'href="css/style.css"'),   # la hoja va en css/
        (r'href="/static/', 'href="'),
        (r'src="/static/', 'src="'),
    ]
    paginas = (("/", "index.html"), ("/saber-mas", "saber-mas.html"),
               ("/categorias", "categorias.html"), ("/autoria", "autoria.html"))
    for ruta, nombre in paginas:
        html = cliente.get(ruta, headers={"Referer": "/"}).get_data(as_text=True)
        for patron, cambio in enlaces:
            html = re.sub(patron, cambio, html)
        html = html.replace('href="http://selfclassifier.local/', 'href="')
        (SALIDA / nombre).write_text(html, encoding="utf-8")
        print(f"  {nombre}")


def main():
    if SALIDA.exists():
        shutil.rmtree(SALIDA)
    (SALIDA / "data").mkdir(parents=True)
    (SALIDA / "css").mkdir()

    print("· Diccionarios")
    escribir_diccionarios()
    escribir_ayudas()

    print("· Motor y páginas")
    shutil.copytree(FUENTE / "js", SALIDA / "js")
    import app as flask_app
    tst = (FUENTE / "tst.html").read_text(encoding="utf-8")
    (SALIDA / "tst.html").write_text(tst.replace("{{FECHA_REVISION}}", flask_app.FECHA_REVISION),
                                     encoding="utf-8")
    shutil.copy(BASE / "static" / "style.css", SALIDA / "css" / "style.css")
    shutil.copytree(BASE / "static" / "img", SALIDA / "img")
    shutil.copy(FUENTE / "LEEME.txt", SALIDA / "LEEME.txt")
    render_paginas()

    total = sum(f.stat().st_size for f in SALIDA.rglob("*") if f.is_file())
    print(f"✓ Web estática en {SALIDA} ({total / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
