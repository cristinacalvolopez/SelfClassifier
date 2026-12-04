"""Exporta los tres diccionarios tal y como los usa la aplicación.

    .venv/bin/python herramientas/exportar_diccionarios.py

Escribe ../Dictionaries/diccionarios_new/ con un Excel por dimensión, ya con las
correcciones y las adiciones aplicadas, en el mismo formato de columnas que los originales
(CATEGORY, SUBCATEGORY…, ITEM), para poder reimportarlos en WordStat.
"""

import csv
import json
import re
import sys
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

BASE = Path(__file__).resolve().parents[1]
SALIDA = BASE.parent / "Dictionaries" / "diccionarios_new"

sys.path.insert(0, str(BASE))
from clasificador import classifier  # noqa: E402

ORIGINALES = {
    "atributos": "Atributos_tesauro10.xls",
    "referencias": "teasauroReferencias5.xls",
    "sentido": "T_SENTIDO_CORRECTO_1.xls",
}


def entradas(dimension):
    """Las entradas finales: Excel original + correcciones + adiciones."""
    entries = classifier.entradas_dimension(dimension)
    return [e for grupo in map(expandir_nombres, entries) for e in grupo]


def expandir_nombres(e):
    """Los nombres del INE van agrupados por inicial en la app (por velocidad); en el Excel, uno
    por fila y con el formato de los nombres originales: «@SERGIO [S[EÉ]RG[IÍ][OÓ] NOT #NOM /A /C]»."""
    m = re.match(r"@NOMBRES_INE_\w \[~\(\?<!\[\^_\]\)\(\?:(.*)\)\(\?!\[\^_\]\) NOT #NOM /A /C\]$", e["item"])
    if not m:
        return [e]
    filas = []
    for patron in m.group(1).split("|"):
        nombre = re.sub(r"\[(.)[^\]]*\]", r"\1", patron)
        filas.append({"path": e["path"], "item": f"@{nombre} [{patron} NOT #NOM /A /C]"})
    return filas


def cambios(dimension):
    """Filas de la hoja «Cambios»: cada corrección y adición, con su archivo y su motivo."""
    filas = []
    for f in sorted((BASE / "data").glob(f"correcciones_{dimension}*.csv")):
        for r in csv.DictReader(f.open(encoding="utf-8")):
            filas.append(["corrección", f.name, r["item"], r["categoria_excel"], r["categoria_2022"],
                          r.get("ejemplos") or ""])
    for f in sorted((BASE / "data").glob(f"adiciones_{dimension}*.csv")):
        for r in csv.DictReader(f.open(encoding="utf-8")):
            destino = r["ruta"] or f'SENTIDO|{r["grupo"]}|{r["categoria"]}'
            filas.append(["adición", f.name, r["item"], "", destino, r.get("motivo") or ""])
    return filas


def escribir_excel(dimension, entries):
    niveles = max(len(e["path"]) for e in entries)
    wb = Workbook()
    ws = wb.active
    ws.title = dimension.capitalize()
    cabecera = ["CATEGORY"] + [f"SUBCATEGORY {i}" for i in range(2, niveles + 1)] + ["ITEM"]
    ws.append(cabecera)
    for celda in ws[1]:
        celda.font = Font(bold=True)
    for e in sorted(entries, key=lambda e: (e["path"], e["item"])):
        path = list(e["path"]) + [""] * (niveles - len(e["path"]))
        ws.append(path + [e["item"]])
    for i, ancho in enumerate([22] * niveles + [46], 1):
        ws.column_dimensions[get_column_letter(i)].width = ancho
    ws.freeze_panes = "A2"
    hc = wb.create_sheet("Cambios")
    hc.append(["TIPO", "ARCHIVO", "ITEM", "CATEGORÍA ANTES", "CATEGORÍA DESPUÉS", "MOTIVO"])
    for celda in hc[1]:
        celda.font = Font(bold=True)
    for fila in cambios(dimension):
        hc.append(fila)
    for i, ancho in enumerate([12, 34, 46, 26, 40, 80], 1):
        hc.column_dimensions[get_column_letter(i)].width = ancho
    hc.freeze_panes = "A2"
    destino = SALIDA / f"{dimension.capitalize()}_new.xlsx"
    wb.save(destino)
    return destino


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    resumen = []
    for dimension in ("atributos", "referencias", "sentido"):
        original = json.loads((BASE / "data" / f"{dimension}.json").read_text(encoding="utf-8"))
        finales = entradas(dimension)
        destino = escribir_excel(dimension, finales)
        resumen.append((dimension, len(original["entries"]), len(finales), destino.name))
        print(f"  {dimension}: {len(finales)} entradas -> {destino.name}")

    lineas = [
        "DICCIONARIOS ACTUALIZADOS",
        "=========================",
        "",
        f"Generados el {date.today():%d/%m/%Y} con herramientas/exportar_diccionarios.py.",
        "",
        "Son los tres diccionarios tal y como los usa SelfClassifier: parten de los Excel",
        "originales de la carpeta Dictionaries y llevan aplicadas las correcciones y las",
        "adiciones posteriores.",
        "",
        "Dimensión      Excel original                 Entradas antes  ahora   Archivo",
    ]
    for dimension, antes, ahora, archivo in resumen:
        lineas.append(f"{dimension:14} {ORIGINALES[dimension]:30} {antes:>14}  {ahora:>5}   {archivo}")
    lineas += [
        "",
        "QUÉ CAMBIA RESPECTO A LOS ORIGINALES",
        "",
        "1. Correcciones (tst_app/data/correcciones_*.csv): entradas que se mueven de",
        "   categoría o se eliminan.",
        "   - correcciones_sentido.csv: reconstruidas con la exportación de WordStat de 2022",
        "     (Process_old/Elaboracion/1a.inputs/). ME_GUSTA estaba en evasión, por ejemplo.",
        "   - correcciones_*_corpus.csv: auditoría contra todo el corpus español codificado",
        "     en 2022 (todos+.dta), sin las frases de validación. Por ejemplo, «UN_POCO»",
        "     anulaba todos los atributos («un poco egoísta» salía como evasión), «CREO_QUE»",
        "     forzaba autoevaluación y «CON» contaba como verbo de posesión.",
        "   - correcciones_sentido_manual.csv y correcciones_referencias.csv: casos",
        "     revisados a mano («chico» no es una posesión, «las» no es identidad local).",
        "",
        "2. Adiciones (tst_app/data/adiciones_*.csv): entradas nuevas.",
        "   - adiciones_referencias_nombres.csv: 11.849 nombres de pila del INE (padrón de",
        "     2025) en Biosocial › Nombre, con y sin tilde. Se excluyen los que son palabras",
        "     corrientes («Luz», «Amor», «Paz»…). Fuente: Dictionaries/fuentes/.",
        "   - adiciones_*_libro.csv: los criterios del libro de códigos de sentido",
        "     (CodificacionIA/libro_codigos_sentido.md) y lo aprendido al comparar la app con",
        "     el corpus, con la muestra inventada (Experto A) y con las codificaciones con IA:",
        "     sobre otros («Mi marido es camionero»), aspiraciones («Quiero…»), gustos con",
        "     cualquier pronombre, pretérito como relato, sustantivos sueltos como metáfora,",
        "     elogios e insultos como autoestima, valores e ideas como creencia, enfermedades",
        "     como identidad sanitaria, adjetivos graduados como autoevaluación…",
        "     Generadas por tst_app/evaluacion/generar_adiciones_libro.py.",
        "   - adiciones_*.csv: casos revisados antes («no lo tengo claro», «un alien»).",
        "",
        "La hoja «Cambios» de cada Excel enumera todas las correcciones y adiciones con su",
        "motivo. Los CSV llevan la misma información.",
        "",
        "FORMATO",
        "",
        "Una hoja con el diccionario completo, con las columnas del original: CATEGORY,",
        "SUBCATEGORY 2, SUBCATEGORY 3 (y 4 en atributos) e ITEM, para reimportarlo en",
        "WordStat. Las reglas nuevas usan la sintaxis que ya usaban los originales",
        "(@NOMBRE [A NOT B /C], expresiones ~ y clases [AÁ]).",
        "",
        "PARA REGENERARLOS",
        "",
        "  .venv/bin/python herramientas/exportar_diccionarios.py",
    ]
    (SALIDA / "LEEME.txt").write_text("\n".join(lineas) + "\n", encoding="utf-8")
    print(f"✓ {SALIDA}")


if __name__ == "__main__":
    main()
