@echo off
setlocal
cd /d "%~dp0"
title TST Clasificador

rem --- Buscar Python 3.9 o superior ---
set "PY="
py -3 -c "import sys; sys.exit(sys.version_info < (3, 9))" >nul 2>nul
if not errorlevel 1 set "PY=py -3"
if not defined PY (
  python -c "import sys; sys.exit(sys.version_info < (3, 9))" >nul 2>nul
  if not errorlevel 1 set "PY=python"
)
if not defined PY goto :nopython

rem --- Preparar el entorno solo la primera vez ---
if exist ".venv\instalado.txt" goto :run
echo Preparando la aplicacion por primera vez. Puede tardar unos minutos...
if exist ".venv" rmdir /s /q ".venv"
%PY% -m venv .venv
if errorlevel 1 goto :error
".venv\Scripts\python.exe" -m pip install --quiet -r requirements.txt
if errorlevel 1 goto :error
echo ok> ".venv\instalado.txt"

:run
if not exist "data\sentido.json" ".venv\Scripts\python.exe" build_dictionaries.py
echo.
echo ================================================================
echo   TST Clasificador en marcha: http://127.0.0.1:5050
echo   Se abrira el navegador. Para detenerla, cierra esta ventana.
echo ================================================================
echo.
".venv\Scripts\python.exe" app.py --abrir
pause
exit /b 0

:nopython
echo No se encuentra Python 3.9 o superior.
echo.
echo 1. Descargalo de https://www.python.org/downloads/
echo 2. Al instalarlo, marca la casilla "Add python.exe to PATH".
echo 3. Vuelve a hacer doble clic en INICIAR_WINDOWS.bat
echo.
pause
exit /b 1

:error
echo.
echo No se ha podido preparar la aplicacion.
echo Comprueba la conexion a Internet y vuelve a intentarlo.
pause
exit /b 1
