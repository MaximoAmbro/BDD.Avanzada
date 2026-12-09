"""Configuracion de conexion y rutas del proyecto."""

from pathlib import Path

SERVIDOR = r"DESKTOP-5QSNMRE\AMBROMSSQLSERVER"
BASE = "VuelosBDA"
DRIVER = "ODBC Driver 17 for SQL Server"

CARPETA_PROYECTO = Path(__file__).resolve().parent
RUTA_CONSULTAS = CARPETA_PROYECTO / "sql" / "consultas.sql"
RUTA_SALIDA = CARPETA_PROYECTO / "salida" / "tablero.html"
