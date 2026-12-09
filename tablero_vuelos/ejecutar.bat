@echo off
rem Genera el tablero y lo abre en el navegador.
cd /d "%~dp0"

python main.py
if %errorlevel% neq 0 (
    echo.
    echo No se pudo generar el tablero. Revisar el mensaje anterior.
    pause
    exit /b 1
)

start "" "salida\tablero.html"
pause
