"""Pruebas de integracion contra VuelosBDA."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pyodbc  # noqa: E402

from src.datos import obtener_resultados  # noqa: E402


class TestBase(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        try:
            cls.resultados = obtener_resultados()
        except pyodbc.Error:
            raise unittest.SkipTest("No hay conexión a VuelosBDA")

    def columnas(self, nombre):
        return [c.lower() for c in self.resultados[nombre]["columnas"]]

    def test_sin_errores(self):
        for nombre, resultado in self.resultados.items():
            with self.subTest(indicador=nombre):
                self.assertIsNone(resultado["error"])

    def test_ventas_por_mes(self):
        columnas = self.columnas("ventas_por_mes")
        for col in ("mes", "monto_total"):
            self.assertIn(col, columnas)

    def test_ventas_por_destino(self):
        columnas = self.columnas("ventas_por_destino")
        for col in ("ciudad", "monto_total"):
            self.assertIn(col, columnas)

    def test_cumplimiento_meta(self):
        columnas = self.columnas("cumplimiento_meta")
        for col in ("mes", "vuelos_objetivo", "vuelos_vendidos", "estado"):
            self.assertIn(col, columnas)
        self.assertEqual(len(self.resultados["cumplimiento_meta"]["filas"]), 12)


if __name__ == "__main__":
    unittest.main()
