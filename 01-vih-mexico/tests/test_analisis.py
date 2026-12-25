import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analisis import derive, load_data, validate_data


class TestVIH(unittest.TestCase):
    def test_source_tables_reconcile(self) -> None:
        validate_data(load_data())

    def test_results(self) -> None:
        d = derive(load_data())
        s = d["summary"]
        self.assertEqual(s["diagnosticos_2026_parcial"], 9539)
        self.assertEqual(s["hombres"] + s["mujeres"], 9539)
        self.assertEqual(s["jovenes_15_24"], 1936)
        self.assertEqual(s["estadios_3_4"], 3429)
        self.assertEqual(s["diferencia_cortes_2t"], 493)
        self.assertEqual(s["entidad_mayor_numero"], "Estado de México")
        self.assertEqual(s["entidad_mayor_tasa"], "Quintana Roo")
        self.assertTrue(
            d["national"]
            .loc[d["national"].anio == 2026, "variacion_anual_pct"]
            .isna()
            .all()
        )

    def test_invalid_input_fails(self) -> None:
        data = load_data()
        data["sex"].loc[0, "hombres"] += 1
        with self.assertRaises(ValueError):
            validate_data(data)


if __name__ == "__main__":
    unittest.main()
