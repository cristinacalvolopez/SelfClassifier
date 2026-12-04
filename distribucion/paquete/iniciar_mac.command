#!/bin/bash
# Doble clic en Finder para arrancar la app del TST.
cd "$(dirname "$0")" || exit 1
if [ ! -f .venv/instalado.txt ]; then
  echo "Preparando la aplicación por primera vez (puede tardar unos minutos)..."
  rm -rf .venv
  python3 -m venv .venv && .venv/bin/pip install --quiet -r requirements.txt && echo ok > .venv/instalado.txt || exit 1
fi
[ -f data/sentido.json ] || .venv/bin/python build_dictionaries.py
echo "TST Clasificador en marcha: http://127.0.0.1:5050  —  cierra esta ventana para detenerla."
.venv/bin/python app.py --abrir
