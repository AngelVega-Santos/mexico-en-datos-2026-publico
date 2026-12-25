"""Pruebas de integridad, resultados, meses ausentes y estilo básico."""

import ast
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from analisis import (  # noqa: E402
    analyze_imss,
    analyze_issste,
    clean_issste,
    read_issste,
    summarize,
)


class TestAbasto(unittest.TestCase):
    """Comprueba resultados reproducibles de los archivos congelados."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.raw = read_issste()
        cls.data = analyze_issste(cls.raw)
        cls.data.update(analyze_imss())
        cls.summary = summarize(cls.data)

    def test_integrity(self) -> None:
        self.assertEqual(len(self.raw), 4967)
        self.assertEqual(len(self.data["limpia"]), 4965)
        audit = self.data["auditoria"]
        self.assertEqual(audit["diferencia_total"].tolist(), [99, -1])
        valid = self.data["limpia"]
        self.assertTrue(valid["suma_categorias"].eq(valid["total"]).all())

    def test_issste_totals(self) -> None:
        s = self.summary
        self.assertEqual(s["issste_total_recetas"], 19456689)
        self.assertEqual(s["issste_completas"], 18363920)
        self.assertEqual(s["issste_parciales"], 688507)
        self.assertEqual(s["issste_negadas"], 404262)
        self.assertEqual(s["issste_incompletas"], 1092769)
        self.assertAlmostEqual(s["issste_completas_pct"], 94.3836, 4)

    def test_missing_months(self) -> None:
        m = self.data["mensual"].set_index("mes_num")
        self.assertTrue(m.loc[[2, 8, 9, 10, 11, 12], "total"].isna().all())
        self.assertEqual(m["archivo_disponible"].sum(), 6)

    def test_group_normalization(self) -> None:
        self.assertEqual(len(self.data["grupos"]), 52)
        self.assertEqual(self.summary["issste_grupos_territoriales"], 35)
        self.assertEqual(self.summary["issste_panel_seis_meses_claves"], 792)

    def test_sensitivity(self) -> None:
        rates = self.data["sensibilidad"]["completas_pct"]
        self.assertLess(abs(rates.iloc[0] - rates.iloc[1]), 0.001)

    def test_imss_indicators(self) -> None:
        s = self.summary
        self.assertEqual(s["imss_surtimiento_publicado_pct_2026_1s"], 97.2)
        self.assertAlmostEqual(s["imss_diferencia_fuente_pp"], 0.5384, 4)
        self.assertEqual(s["imss_logistica_2026_balance_piezas"], 2963002)

    def test_reject_unresolved_catalog(self) -> None:
        broken = self.raw.copy()
        broken.loc[0, "delegacion"] = "Etiqueta artificial"
        with self.assertRaises(ValueError):
            clean_issste(broken)

    def test_basic_style(self) -> None:
        files = [
            ROOT / "analisis.py",
            ROOT / "graficas.py",
            Path(__file__),
        ]
        for path in files:
            text = path.read_text(encoding="utf-8")
            ast.parse(text)
            for index, line in enumerate(text.splitlines(), start=1):
                msg = f"{path.name}:{index}"
                self.assertLessEqual(len(line), 79, msg)
                self.assertEqual(line.rstrip(), line, msg)
                self.assertNotIn("\t", line, msg)
            self.assertTrue(text.endswith("\n"))


if __name__ == "__main__":
    unittest.main()
