#!/bin/bash
# Crea «TST Clasificador.app» en la carpeta SelfClassifier.
# Vuelve a ejecutarlo cuando cambies el código o los diccionarios.
set -euo pipefail
cd "$(dirname "$0")/../.."   # raíz del proyecto
MAC=distribucion/mac

DEST="../TST Clasificador.app"
BUILD="$(mktemp -d)"
trap 'rm -rf "$BUILD"' EXIT
# Se construye y firma fuera del Escritorio (iCloud añade atributos que rompen la firma)
APP="$BUILD/TST Clasificador.app"
RES="$APP/Contents/Resources"

if [ -x .venv/bin/python ]; then
  echo "· Convirtiendo diccionarios"
  .venv/bin/python herramientas/build_dictionaries.py
fi

echo "· Compilando la aplicación"
osacompile -o "$APP" $MAC/main.applescript

echo "· Copiando el código"
mkdir -p "$RES/app"
cp app.py "$RES/app/"
cp -R clasificador templates static data "$RES/app/"
find "$RES/app" -name "__pycache__" -type d -prune -exec rm -rf {} +
echo "flask>=3.0" > "$RES/app/requirements.txt"
cp $MAC/launcher.sh "$RES/launcher.sh"
chmod +x "$RES/launcher.sh"

if [ ! -f $MAC/icon.icns ] && command -v swiftc >/dev/null; then
  echo "· Generando el icono"
  tmp="$(mktemp -d)"
  { swiftc -o "$tmp/icono" $MAC/icono.swift && "$tmp/icono" "$tmp/icon.iconset" \
    && iconutil -c icns "$tmp/icon.iconset" -o $MAC/icon.icns; } >/dev/null 2>&1 || echo "  (sin icono propio)"
  rm -rf "$tmp"
fi
if [ -f $MAC/icon.icns ]; then
  cp $MAC/icon.icns "$RES/applet.icns"
  # el Assets.car que añade osacompile taparía el icono propio
  rm -f "$RES/Assets.car"
  plutil -remove CFBundleIconName "$APP/Contents/Info.plist" 2>/dev/null || true
fi

plutil -replace CFBundleName -string "TST Clasificador" "$APP/Contents/Info.plist"
plutil -replace CFBundleIdentifier -string "es.usal.tst-clasificador" "$APP/Contents/Info.plist"
xattr -cr "$APP"
codesign --force --deep -s - "$APP" >/dev/null 2>&1 || echo "  (no se pudo firmar)"

rm -rf "$DEST"
ditto "$APP" "$DEST"
touch "$DEST"
echo "✓ Creada: $(cd "$(dirname "$DEST")" && pwd)/$(basename "$DEST")"
