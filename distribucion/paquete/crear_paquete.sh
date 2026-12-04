#!/bin/bash
# Crea ../compartir/TST_Clasificador (+ .zip) para enseñar la app en Windows o Mac.
set -euo pipefail
cd "$(dirname "$0")/../.."   # raíz del proyecto

OUT_DIR="../compartir"
PKG="$OUT_DIR/TST_Clasificador"

if [ -x .venv/bin/python ]; then
  echo "· Convirtiendo diccionarios"
  .venv/bin/python herramientas/build_dictionaries.py
  echo "· Exportando los diccionarios completos"
  .venv/bin/python herramientas/exportar_diccionarios.py >/dev/null
fi

echo "· Copiando archivos"
rm -rf "$PKG" "$OUT_DIR/TST_Clasificador.zip"
mkdir -p "$PKG/diccionarios_excel" "$PKG/diccionarios_completos"
cp app.py herramientas/build_dictionaries.py "$PKG/"
cp -R clasificador templates static data tests "$PKG/"
cp distribucion/paquete/LEEME.txt distribucion/paquete/INICIAR_WINDOWS.bat distribucion/paquete/iniciar_mac.command "$PKG/"
printf 'flask>=3.0\nxlrd>=2.0\npytest>=8.0\n' > "$PKG/requirements.txt"
cp ../Dictionaries/Atributos_tesauro10.xls ../Dictionaries/teasauroReferencias5.xls \
   ../Dictionaries/T_SENTIDO_CORRECTO_1.xls "$PKG/diccionarios_excel/"
cp ../Dictionaries/diccionarios_new/*_new.xlsx ../Dictionaries/diccionarios_new/LEEME.txt \
   "$PKG/diccionarios_completos/"
find "$PKG" \( -name "__pycache__" -o -name ".pytest_cache" \) -type d -prune -exec rm -rf {} +
find "$PKG" -name ".DS_Store" -delete

echo "· Comprimiendo"
(cd "$OUT_DIR" && zip -qr -X TST_Clasificador.zip TST_Clasificador)

echo "✓ Carpeta: $(cd "$PKG" && pwd)"
echo "✓ Zip:     $(cd "$OUT_DIR" && pwd)/TST_Clasificador.zip"
