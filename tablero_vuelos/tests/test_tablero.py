"""Pruebas del armado del HTML, sin base de datos."""

import sys
import unittest
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.tablero import armar_html  # noqa: E402


def resultado(columnas, filas, grafico=None, aviso=None, error=None):
    return {
        "columnas": columnas,
        "filas": filas,
        "grafico": grafico,
        "aviso": aviso,
        "error": error,
    }


class TestArmarHtml(unittest.TestCase):

    def test_escapa_valores(self):
        salida = armar_html({"uno": resultado(["texto"], [("<b>x</b>",)])})
        self.assertIn("&lt;b&gt;x&lt;/b&gt;", salida)
        self.assertNotIn("<b>x</b>", salida)

    def test_monto_con_pesos_sin_decimales(self):
        for valor in (Decimal("1234567.5"), 1234567.5):
            with self.subTest(valor=valor):
                salida = armar_html({"uno": resultado(["monto_total"], [(valor,)])})
                self.assertIn("<td>$1.234.568</td>", salida)

    def test_decimal_no_monto(self):
        salida = armar_html({"uno": resultado(["promedio"], [(3.5,)])})
        self.assertIn("<td>3,50</td>", salida)

    def test_entero_con_separador(self):
        salida = armar_html({"uno": resultado(["pasajes_vendidos"], [(1500,)])})
        self.assertIn("<td>1.500</td>", salida)

    def test_anio_sin_separador(self):
        salida = armar_html({"uno": resultado(["anio"], [(2026,)])})
        self.assertIn("<td>2026</td>", salida)

    def test_mes_en_espanol(self):
        salida = armar_html({"uno": resultado(["mes"], [(2,)])})
        self.assertIn("<td>Febrero</td>", salida)

    def test_encabezado_traducido(self):
        salida = armar_html({"uno": resultado(["monto_total"], [(1,)])})
        self.assertIn("<th>Monto total</th>", salida)
        self.assertNotIn("<th>monto_total</th>", salida)

    def test_encabezado_sin_traduccion(self):
        salida = armar_html({"uno": resultado(["tasa_ocupacion"], [(1,)])})
        self.assertIn("<th>Tasa ocupacion</th>", salida)

    def test_none_celda_vacia(self):
        salida = armar_html({"uno": resultado(["a", "b"], [(None, 1)])})
        self.assertIn("<td></td>", salida)

    def test_clases_de_estado(self):
        salida = armar_html({
            "uno": resultado(["mes", "Estado"], [(6, "no cumple"), (1, "cumple")])
        })
        self.assertIn('<span class="pill pill-no-cumple">no cumple</span>', salida)
        self.assertIn('<span class="pill pill-cumple">cumple</span>', salida)

    def test_error_sin_tabla(self):
        salida = armar_html({
            "uno": resultado([], [], error="Invalid object name 'pasajes'")
        })
        self.assertIn("Invalid object name &#x27;pasajes&#x27;", salida)
        self.assertIn('class="error"', salida)
        self.assertNotIn("<table", salida)

    def test_aviso_sin_grafico(self):
        salida = armar_html({
            "uno": resultado(["mes"], [(1,)], aviso="Faltan columnas: monto_total")
        })
        self.assertIn('<p class="aviso">Faltan columnas: monto_total</p>', salida)

    def test_titulo_de_seccion(self):
        salida = armar_html({"ventas_por_mes": resultado(["mes"], [(1,)])})
        self.assertIn("<h2>Ventas por mes</h2>", salida)

    def test_resumen(self):
        salida = armar_html({
            "ventas_por_mes": resultado(
                ["anio", "mes", "pasajes_vendidos", "monto_total"],
                [(2026, 1, 1000, Decimal("600000")), (2026, 2, 500, Decimal("650000.6"))],
            ),
            "cumplimiento_meta": resultado(
                ["mes", "estado"], [(1, "cumple"), (2, "no cumple"), (3, "cumple")]
            ),
        })
        self.assertIn('<p class="resumen-valor">$1.250.001</p>', salida)
        self.assertIn('<p class="resumen-valor">1.500</p>', salida)
        self.assertIn('<p class="resumen-valor">2 de 3</p>', salida)

    def test_resumen_sin_columnas(self):
        salida = armar_html({"ventas_por_mes": resultado(["mes"], [(1,)])})
        self.assertEqual(salida.count('<p class="resumen-valor">—</p>'), 3)

    def test_css_de_impresion(self):
        salida = armar_html({"uno": resultado(["mes"], [(1,)])})
        self.assertIn("page-break-inside: avoid", salida)


if __name__ == "__main__":
    unittest.main()
