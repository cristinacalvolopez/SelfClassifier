#!/bin/bash
# Arranca / detiene el servidor de la app TST. Lo llama la .app (AppleScript).
#   launcher.sh needs-setup   -> "yes" si hay que crear el entorno de Python
#   launcher.sh start         -> prepara el entorno si hace falta, arranca y abre el navegador
#   launcher.sh stop          -> detiene el servidor
set -u

RES_DIR="$(cd "$(dirname "$0")" && pwd)"
APP_DIR="$RES_DIR/app"
SUPPORT="$HOME/Library/Application Support/TST Clasificador"
VENV="$SUPPORT/venv"
PIDFILE="$SUPPORT/server.pid"
LOG="$HOME/Library/Logs/TST Clasificador.log"
URL="http://127.0.0.1:5050"

mkdir -p "$SUPPORT" "$(dirname "$LOG")"

find_python() {
  for p in /opt/homebrew/bin/python3 /usr/local/bin/python3 \
           /Library/Frameworks/Python.framework/Versions/Current/bin/python3 \
           /opt/homebrew/bin/python3.* /usr/local/bin/python3.* /usr/bin/python3; do
    if [ -x "$p" ] && "$p" -c 'import sys; sys.exit(sys.version_info < (3, 9))' 2>/dev/null; then
      echo "$p"; return 0
    fi
  done
  return 1
}

needs_setup() {
  [ ! -x "$VENV/bin/python" ] || ! cmp -s "$APP_DIR/requirements.txt" "$VENV/requirements.txt"
}

setup() {
  local py
  py="$(find_python)" || { echo "No se encuentra Python 3.9 o superior. Instálalo desde python.org." >&2; exit 1; }
  rm -rf "$VENV"
  "$py" -m venv "$VENV" >>"$LOG" 2>&1 || { echo "No se pudo crear el entorno de Python." >&2; exit 1; }
  "$VENV/bin/pip" install --quiet -r "$APP_DIR/requirements.txt" >>"$LOG" 2>&1 \
    || { rm -rf "$VENV"; echo "No se pudieron instalar las dependencias (¿hay conexión a Internet?)." >&2; exit 1; }
  cp "$APP_DIR/requirements.txt" "$VENV/requirements.txt"
}

is_ours_running() {
  curl -s --max-time 1 "$URL/" 2>/dev/null | grep -q "Twenty Statements Test"
}

stop() {
  if [ -f "$PIDFILE" ]; then
    kill "$(cat "$PIDFILE")" 2>/dev/null
    rm -f "$PIDFILE"
  fi
}

start() {
  if is_ours_running; then
    open "$URL"; exit 0
  fi
  stop
  if curl -s --max-time 1 -o /dev/null "$URL/" 2>/dev/null; then
    echo "El puerto 5050 está ocupado por otro programa." >&2; exit 1
  fi
  needs_setup && setup
  cd "$APP_DIR" || exit 1
  nohup "$VENV/bin/python" app.py >>"$LOG" 2>&1 </dev/null &
  echo $! >"$PIDFILE"
  for _ in $(seq 1 60); do
    if is_ours_running; then open "$URL"; exit 0; fi
    if ! kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then break; fi
    sleep 0.5
  done
  echo "El servidor no ha arrancado. Revisa el registro: $LOG" >&2
  stop
  exit 1
}

case "${1:-}" in
  needs-setup) needs_setup && echo yes || echo no ;;
  start) start ;;
  stop) stop ;;
  *) echo "uso: $0 needs-setup|start|stop" >&2; exit 2 ;;
esac
