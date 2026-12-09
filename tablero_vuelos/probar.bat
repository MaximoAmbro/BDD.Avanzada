@echo off
rem Ejecuta las pruebas. Lee la base, no la modifica.
cd /d "%~dp0"

python -m unittest discover -s tests -v
if %errorlevel% neq 0 (
    echo.
    echo Hay pruebas que fallaron. Revisar el mensaje anterior.
    pause
    exit /b 1
)

pause
