"""Carga, valida y transforma las estadísticas oficiales de gasto público."""

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
GROUPS = (
    "Gobierno",
    "Desarrollo social",
    "Desarrollo económico",
    "Fondos de Estabilización",
)
COMPONENTS = (
    "Programable",
    "Participaciones",
    "Adefas y otros",
    "Costo financiero",
)
TOTAL = "Total"
EXTERNAL_PDFS = frozenset({"comunicado_octubre.pdf", "comunicado_3t.pdf"})


def _verify_close(
    actual: float, target: float, tolerance: float = 0.3
) -> None:
    if not np.isclose(actual, target, atol=tolerance, rtol=0):
        raise ValueError(f"Conciliación fallida: {actual} frente a {target}")


def verify_sources(raw: Path) -> None:
    """Verifica datos incluidos y PDFs externos cuando estén presentes."""
    manifest = json.loads(
        (raw / "provenance.json").read_text(encoding="utf-8")
    )
    for entry in manifest:
        filename = entry["archivo"]
        path = raw / filename
        external = (
            filename in EXTERNAL_PDFS
            and entry.get("distribucion") == "referencia_externa"
        )
        if external and not path.exists():
            continue
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != entry["sha256"]:
            raise ValueError(f"Huella incorrecta: {entry['archivo']}")


def load_data(
    raw: Path = ROOT / "data" / "raw",
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Devuelve las tablas mensual y funcional, con cálculos derivados."""
    verify_sources(raw)
    oct_data = pd.read_csv(raw / "gasto_octubre.csv").set_index("concepto")
    comp = pd.read_csv(raw / "funcional_comparacion_3t.csv")
    advance = pd.read_csv(raw / "funcional_avance_3t.csv")
    for table in (comp, advance):
        table["concepto"] = table["concepto"].str.replace(
            r"^Total\s+1_?/$", TOTAL, regex=True
        )
        if not table["concepto"].is_unique:
            raise ValueError("Conceptos duplicados")
    func = comp.merge(advance, on="concepto", validate="one_to_one")
    if len(func) != len(comp) or len(func) != len(advance):
        raise ValueError("Los catálogos funcionales no coinciden")
    func = func.set_index("concepto")
    if oct_data.isna().any().any() or func.isna().any().any():
        raise ValueError("Datos faltantes")
    group = TOTAL
    for concept in func.index:
        if concept == TOTAL or concept in GROUPS:
            group = concept
        func.loc[concept, "finalidad"] = group
    func["nivel"] = [
        "total" if c == TOTAL else "finalidad" if c in GROUPS else "funcion"
        for c in func.index
    ]
    oct_data["brecha_mdp"] = (
        oct_data["observado_2026_mdp"] - oct_data["programa_2026_mdp"]
    )
    oct_data["ejecucion_pct"] = (
        oct_data["observado_2026_mdp"] / oct_data["programa_2026_mdp"] * 100
    )
    oct_data["participacion_pct"] = (
        oct_data["observado_2026_mdp"]
        / oct_data.loc[TOTAL, "observado_2026_mdp"]
        * 100
    )
    func["participacion_pct"] = (
        func["observado_2026_mdp"]
        / func.loc[TOTAL, "observado_2026_mdp"]
        * 100
    )
    validate(oct_data, func)
    return oct_data, func


def validate(oct_data: pd.DataFrame, func: pd.DataFrame) -> None:
    """Concilia jerarquías, montos entre tablas y redondeos de porcentajes."""
    if len(oct_data) != 18 or len(func) != 31:
        raise ValueError("Número inesperado de filas")
    for col in (
        "observado_2025_mdp",
        "programa_2026_mdp",
        "observado_2026_mdp",
    ):
        _verify_close(
            oct_data.loc[list(COMPONENTS), col].sum(), oct_data.loc[TOTAL, col]
        )
    for a, b in zip(
        oct_data["brecha_mdp"], oct_data["brecha_oficial_mdp"], strict=True
    ):
        _verify_close(a, b, 0.11)
    if not np.allclose(
        func["sep_mdp"], func["observado_2026_mdp"], atol=0.11, rtol=0
    ):
        raise ValueError("Montos de septiembre no coinciden")
    for col in (
        "observado_2025_mdp",
        "observado_2026_mdp",
        "programa_anual_mdp",
        "jul_mdp",
        "ago_mdp",
        "sep_mdp",
    ):
        _verify_close(
            func.loc[list(GROUPS), col].sum(), func.loc[TOTAL, col], 0.5
        )
        for group in GROUPS:
            children = func[
                (func["finalidad"] == group) & (func["nivel"] == "funcion")
            ]
            _verify_close(children[col].sum(), func.loc[group, col], 0.5)
    for month in ("jul", "ago", "sep"):
        calculated = func[f"{month}_mdp"] / func["programa_anual_mdp"] * 100
        if not np.allclose(
            calculated, func[f"avance_{month}_pct"], atol=0.12, rtol=0
        ):
            raise ValueError(f"Avance inconsistente: {month}")


def save_tables(
    oct_data: pd.DataFrame, func: pd.DataFrame, dest: Path
) -> None:
    """Guarda resultados tabulares y el resumen de indicadores."""
    dest.mkdir(parents=True, exist_ok=True)
    oct_data.to_csv(dest / "gasto_octubre.csv", float_format="%.6f")
    func.to_csv(dest / "gasto_funcional_3t.csv", float_format="%.6f")
    total = oct_data.loc[TOTAL]
    summary = {
        "gasto_octubre_mdp": float(total["observado_2026_mdp"]),
        "programa_octubre_mdp": float(total["programa_2026_mdp"]),
        "brecha_octubre_mdp": round(float(total["brecha_mdp"]), 1),
        "ejecucion_octubre_pct": round(float(total["ejecucion_pct"]), 2),
        "variacion_real_octubre_pct": float(total["variacion_real_pct"]),
        "desarrollo_social_participacion_3t_pct": round(
            float(func.loc["Desarrollo social", "participacion_pct"]), 2
        ),
        "avance_programable_3t_pct": float(func.loc[TOTAL, "avance_sep_pct"]),
    }
    (dest / "indicadores.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
