"""Command-line entry point; regenerate all results without network access."""

import argparse
import json
from pathlib import Path

import pandas as pd

from src.data import NATIONAL_TOTAL, load_data
from src.indicators import hhi, location_quotient, summarize
from src.plots import make_figures


def run(root: Path) -> dict:
    """Validate sources, calculate indicators, and export tables and plots."""
    raw = root / "data" / "raw"
    processed = root / "data" / "processed"
    processed.mkdir(parents=True, exist_ok=True)
    outputs = root / "outputs"
    outputs.mkdir(exist_ok=True)

    sectors, sizes = load_data(raw)
    state, sector, size = summarize(sectors, sizes)
    lq = location_quotient(sectors)
    editions = pd.read_csv(raw / "ediciones.csv")
    if editions["establecimientos"].tolist() != [6_138_075, NATIONAL_TOTAL]:
        raise ValueError("Los totales no coinciden con los comunicados")
    editions["diferencia"] = editions["establecimientos"].diff()
    editions["variacion_pct"] = editions["establecimientos"].pct_change() * 100
    hosting = pd.read_csv(raw / "alojamiento_sureste.csv")
    hosting["diferencia"] = hosting["2026-11"] - hosting["2010-07"]
    hosting["variacion_pct"] = hosting["diferencia"] / hosting["2010-07"] * 100

    tables = {
        "entidades": state,
        "sectores": sector,
        "estratos": size,
        "sector_entidad": sectors.rename_axis("scian"),
        "estrato_entidad": sizes.rename_axis("estrato"),
        "cocientes_localizacion": lq.rename_axis("scian"),
    }
    for name, table in tables.items():
        table.to_csv(processed / f"{name}.csv", float_format="%.8f")
    editions.to_csv(processed / "ediciones.csv", index=False)
    hosting.to_csv(processed / "alojamiento_sureste.csv", index=False)

    total = int(state["establecimientos"].sum())
    metrics = {
        "edicion": "2026-11",
        "total_establecimientos": total,
        "entidades": int(len(state)),
        "sectores_scian": int(len(sector)),
        "estratos": int(len(size)),
        "top_5_entidades_pct": float(state["participacion_pct"].head(5).sum()),
        "estrato_0_5_pct": float(size.loc["0 a 5", "participacion_pct"]),
        "comercio_minorista_pct": float(sector.loc["46", "participacion_pct"]),
        "ihh_territorial": hhi(state["establecimientos"]),
        "ihh_sectorial_nacional": hhi(sector["establecimientos"]),
        "variacion_ediciones_pct": float(editions["variacion_pct"].iloc[-1]),
        "diferencia_ediciones": int(editions["diferencia"].iloc[-1]),
        "validacion_margenes": "coincidentes",
    }
    (outputs / "indicadores.json").write_text(
        json.dumps(metrics, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    make_figures(state, sector, size, lq, editions, raw, outputs / "figures")
    return metrics


def main() -> None:
    """Print a machine-readable summary."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parents[1]
    )
    args = parser.parse_args()
    print(json.dumps(run(args.root), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
