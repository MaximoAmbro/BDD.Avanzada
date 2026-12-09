"""Pruebas de la generacion de graficos."""

import base64
import sys
import unittest
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.graficos import _etiqueta_mes, _pesos, generar_grafico  # noqa: E402

PNG_FIRMA = b"\x89PNG"


class TestGenerarGrafico(unittest.TestCase):

    def test_columnas_completas(self):
        columnas = ["anio", "mes", "pasajes_vendidos", "monto_total"]
        filas = [(2025, 1, 10, Decimal("1200000.50")), (2025, 2, 8, Decimal("950000"))]
        grafico, aviso = generar_grafico("ventas_por_mes", columnas, filas)
        self.assertIsNone(aviso)
        self.assertTrue(grafico)
        self.assertTrue(base64.b64decode(grafico).startswith(PNG_FIRMA))

    def test_columnas_completas_cumplimiento(self):
        columnas = ["anio", "mes", "vuelos_objetivo", "vuelos_vendidos", "estado"]
        filas = [(2025, 1, 10, 12, "cumple"), (2025, 2, 10, 7, "no cumple")]
        grafico, aviso = generar_grafico("cumplimiento_meta", columnas, filas)
        self.assertIsNone(aviso)
        self.assertTrue(grafico)

    def test_formato_de_montos(self):
        texto = _pesos(1250000.4)
        self.assertEqual(texto, "$1.250.000")
        self.assertTrue(texto.startswith("$"))
        self.assertNotIn(",", texto)

    def test_etiqueta_de_mes(self):
        self.assertEqual(_etiqueta_mes((2026, 2), {"anio": 0, "mes": 1}), "Feb 2026")
        self.assertEqual(_etiqueta_mes((8,), {"mes": 0}), "Ago")

    def test_falta_columna(self):
        grafico, aviso = generar_grafico(
            "ventas_por_destino", ["ciudad", "pais"], [("Lima", "Peru")]
        )
        self.assertIsNone(grafico)
        self.assertIn("monto_total", aviso)

    def test_sin_filas(self):
        grafico, aviso = generar_grafico(
            "ventas_por_destino", ["ciudad", "monto_total"], []
        )
        self.assertIsNone(grafico)
        self.assertEqual(aviso, "Sin filas")

    def test_indicador_no_registrado(self):
        self.assertEqual(
            generar_grafico("otro_indicador", ["a"], [(1,)]), (None, None)
        )

    def test_columnas_sin_distinguir_mayusculas(self):
        grafico, aviso = generar_grafico(
            "ventas_por_destino", ["CIUDAD", "Monto_Total"], [("Lima", 1500)]
        )
        self.assertIsNone(aviso)
        self.assertTrue(grafico)


if __name__ == "__main__":
    unittest.main()
