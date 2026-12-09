"""Pruebas de la lectura del archivo de consultas."""

import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.consultas import leer_indicadores  # noqa: E402


class TestLeerIndicadores(unittest.TestCase):

    def setUp(self):
        self.carpeta = tempfile.TemporaryDirectory()
        self.ruta = os.path.join(self.carpeta.name, "consultas.sql")

    def tearDown(self):
        self.carpeta.cleanup()

    def escribir(self, texto, codificacion="utf-8"):
        with open(self.ruta, "w", encoding=codificacion, newline="\n") as f:
            f.write(texto)

    def test_orden_del_archivo(self):
        self.escribir(
            "-- INDICADOR: zeta\nSELECT 1;\n"
            "-- INDICADOR: alfa\nSELECT 2;\n"
            "-- INDICADOR: medio\nSELECT 3;\n"
        )
        self.assertEqual(
            list(leer_indicadores(self.ruta)), ["zeta", "alfa", "medio"]
        )

    def test_ignora_texto_previo(self):
        self.escribir(
            "Texto libre\nSELECT 999;\n"
            "-- INDICADOR: uno\nSELECT 1;\n"
        )
        indicadores = leer_indicadores(self.ruta)
        self.assertEqual(indicadores, {"uno": "SELECT 1;"})

    def test_quita_use_y_go(self):
        self.escribir(
            "-- INDICADOR: uno\n"
            "USE VuelosBDA;\n"
            "GO\n"
            "\n"
            "SELECT 1;\n"
            "  go  \n"
            "\n"
        )
        self.assertEqual(leer_indicadores(self.ruta)["uno"], "SELECT 1;")

    def test_nombre_repetido(self):
        self.escribir(
            "-- INDICADOR: uno\nSELECT 1;\n"
            "-- INDICADOR: dos\nSELECT 2;\n"
            "-- INDICADOR: uno\nSELECT 3;\n"
        )
        with self.assertRaises(ValueError) as ctx:
            leer_indicadores(self.ruta)
        mensaje = str(ctx.exception)
        self.assertIn("uno", mensaje)
        self.assertIn("5", mensaje)

    def test_utf8_con_bom(self):
        self.escribir(
            "-- INDICADOR: uno\nSELECT N'Córdoba';\n", codificacion="utf-8-sig"
        )
        self.assertEqual(
            leer_indicadores(self.ruta), {"uno": "SELECT N'Córdoba';"}
        )

    def test_cp1252_con_tildes(self):
        self.escribir(
            "-- INDICADOR: uno\nSELECT N'Neuquén, Bogotá';\n",
            codificacion="cp1252",
        )
        self.assertEqual(
            leer_indicadores(self.ruta)["uno"], "SELECT N'Neuquén, Bogotá';"
        )

    def test_mencion_en_medio_no_es_marcador(self):
        self.escribir(
            "-- INDICADOR: uno\n"
            "-- Este bloque usa -- INDICADOR: falso en un comentario\n"
            "SELECT 1; -- INDICADOR: otro\n"
        )
        indicadores = leer_indicadores(self.ruta)
        self.assertEqual(list(indicadores), ["uno"])
        self.assertIn("SELECT 1;", indicadores["uno"])

    def test_bloque_sin_sql(self):
        self.escribir(
            "-- INDICADOR: vacio\nGO\n\n"
            "-- INDICADOR: uno\nSELECT 1;\n"
        )
        with self.assertRaises(ValueError) as ctx:
            leer_indicadores(self.ruta)
        self.assertIn("vacio", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
