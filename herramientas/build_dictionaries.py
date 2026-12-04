"""Convierte los diccionarios de WordStat exportados a Excel (.xls) en JSON.

Uso:
    .venv/bin/python herramientas/build_dictionaries.py

Lee los tesauros de diccionarios_excel/ (o, si no existe, de ../Dictionaries)
y escribe data/<dimension>.json. Si editas los Excel, vuelve a ejecutar este script.
"""

import json
from pathlib import Path

import xlrd

BASE = Path(__file__).resolve().parent
if not (BASE / "app.py").exists():   # en el repo están en herramientas/; en el paquete, junto a app.py
    BASE = BASE.parent
DICT_DIR = BASE / "diccionarios_excel"
if not DICT_DIR.is_dir():
    DICT_DIR = BASE.parent / "Dictionaries"
OUT_DIR = BASE / "data"

# dimensión -> (archivo, nº de columnas de categoría antes de ITEM)
SOURCES = {
    "atributos": ("Atributos_tesauro10.xls", 4),
    "referencias": ("teasauroReferencias5.xls", 3),
    "sentido": ("T_SENTIDO_CORRECTO_1.xls", 3),
}


def cell(value):
    if isinstance(value, float):
        value = "" if value != value else str(value)
    return str(value).replace("\xa0", " ").strip()


def convert(dimension, filename, n_cats):
    sheet = xlrd.open_workbook(DICT_DIR / filename).sheet_by_index(0)
    header = [cell(v) for v in sheet.row_values(0)]
    item_col = header.index("ITEM")
    entries = []
    for r in range(1, sheet.nrows):
        row = sheet.row_values(r)
        item = cell(row[item_col])
        if not item:
            continue
        path = [cell(v) for v in row[:n_cats]]
        while path and not path[-1]:
            path.pop()
        entries.append({"path": path, "item": item})
    out = OUT_DIR / f"{dimension}.json"
    out.write_text(
        json.dumps({"dimension": dimension, "source": filename, "entries": entries},
                   ensure_ascii=False, indent=1),
        encoding="utf-8",
    )
    print(f"{dimension}: {len(entries)} entradas -> {out.relative_to(BASE)}")


if __name__ == "__main__":
    OUT_DIR.mkdir(exist_ok=True)
    for dimension, (filename, n_cats) in SOURCES.items():
        convert(dimension, filename, n_cats)
