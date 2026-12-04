#!/bin/bash
# Doble clic en Finder para arrancar la app del TST.
cd "$(dirname "$0")/../.." || exit 1   # raíz del proyecto
if [ ! -x .venv/bin/python ]; then
  echo "Preparando el entorno (solo la primera vez)..."
  python3 -m venv .venv && .venv/bin/pip install --quiet -r requirements.txt || exit 1
fi
if [ ! -f data/sentido.json ]; then
  .venv/bin/python herramientas/build_dictionaries.py || exit 1
fi
(sleep 2 && open "http://127.0.0.1:5050") &
echo "App en http://127.0.0.1:5050  —  cierra esta ventana o pulsa Ctrl+C para pararla."
.venv/bin/python app.py
