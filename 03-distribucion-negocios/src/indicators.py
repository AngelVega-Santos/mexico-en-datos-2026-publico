"""Descriptive indicators of establishment distributions."""

import pandas as pd

from src.data import SECTOR_LABELS, STATE_LABELS


def hhi(counts: pd.Series) -> float:
    """Return the concentration index on the 0–10,000 scale."""
    if counts.isna().any() or (counts < 0).any() or counts.sum() <= 0:
        raise ValueError("Distribución no válida para IHH")
    return float(((counts / counts.sum()) ** 2).sum() * 10_000)


def location_quotient(matrix: pd.DataFrame) -> pd.DataFrame:
    """Compare the local sector share with its national sector share."""
    if (matrix < 0).any().any() or matrix.isna().any().any():
        raise ValueError("Conteos inválidos")
    if (matrix.sum(axis=0) == 0).any() or (matrix.sum(axis=1) == 0).any():
        raise ValueError("No hay denominador para el cociente")
    national = matrix.sum(axis=1) / matrix.to_numpy().sum()
    local = matrix.div(matrix.sum(axis=0), axis=1)
    return local.div(national, axis=0)


def summarize(
    sectors: pd.DataFrame, sizes: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Construct national, state and size summary tables."""
    total = sectors.to_numpy().sum()
    state = sectors.sum().rename("establecimientos").to_frame()
    state["entidad"] = state.index.map(STATE_LABELS)
    state["participacion_pct"] = state["establecimientos"] / total * 100
    state["estrato_0_5_pct"] = (
        sizes.loc["0 a 5"] / state["establecimientos"] * 100
    )
    state["ihh_sectorial"] = sectors.apply(hhi)
    state.index.name = "cve_ent"
    state = state.sort_values("establecimientos", ascending=False)

    sector = sectors.sum(axis=1).rename("establecimientos").to_frame()
    sector["sector"] = sector.index.map(SECTOR_LABELS)
    sector["participacion_pct"] = sector["establecimientos"] / total * 100
    sector["ihh_territorial"] = sectors.apply(hhi, axis=1)
    sector.index.name = "scian"
    sector = sector.sort_values("establecimientos", ascending=False)

    size = sizes.sum(axis=1).rename("establecimientos").to_frame()
    size["participacion_pct"] = size["establecimientos"] / total * 100
    size.index.name = "estrato"
    return state, sector, size
