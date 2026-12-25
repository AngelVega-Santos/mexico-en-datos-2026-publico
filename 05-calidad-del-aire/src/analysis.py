"""Análisis reproducible de cifras oficiales de calidad del aire."""

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATASETS = (
    "concentraciones",
    "cumplimiento",
    "redes",
    "largo_plazo",
    "episodios_diciembre",
    "contexto",
)


def verify_sources(raw: Path) -> None:
    """Verifica las huellas de las tablas y metadatos congelados."""
    manifest = json.loads(
        (raw / "provenance.json").read_text(encoding="utf-8")
    )
    for entry in manifest["archivos"]:
        actual = hashlib.sha256(
            (raw / entry["archivo"]).read_bytes()
        ).hexdigest()
        if actual != entry["sha256"]:
            raise ValueError(f"Huella incorrecta: {entry['archivo']}")


def load_data(raw: Path = ROOT / "data" / "raw") -> dict[str, pd.DataFrame]:
    """Lee instantáneas originales, valida y calcula indicadores."""
    verify_sources(raw)
    tables = {name: pd.read_csv(raw / f"{name}.csv") for name in DATASETS}
    c = tables["concentraciones"]
    d = tables["cumplimiento"]
    n = tables["redes"]
    e = tables["episodios_diciembre"]
    if any(table.isna().any().any() for table in tables.values()):
        raise ValueError("Datos faltantes en las tablas agregadas")
    if set(c.contaminante) != {"O3", "NO2", "SO2", "CO", "PM10", "PM2.5"}:
        raise ValueError("Catálogo de contaminantes inesperado")
    if (
        c.contaminante.duplicated().any()
        or (c[["promedio_2025", "promedio_2026"]] <= 0).any().any()
    ):
        raise ValueError("Concentraciones inválidas")
    c["variacion_calculada_pct"] = (
        c.promedio_2026 / c.promedio_2025 - 1
    ) * 100
    c["unidad_consistente"] = c.unidad_informe == c.unidad_rama
    if not np.allclose(
        c.variacion_calculada_pct, c.variacion_publicada_pct, atol=1, rtol=0
    ):
        raise ValueError("Variación inconsistente con la publicada")
    if len(d) != 14 or d.duplicated(["anio", "area"]).any():
        raise ValueError("Serie histórica incompleta o duplicada")
    if set(d.area) != {"CDMX", "ZMVM"} or set(d.anio) != set(
        range(2020, 2027)
    ):
        raise ValueError("Ámbitos o años inesperados")
    if (d[["dias_cumplimiento", "dias_no_cumplimiento"]] < 0).any().any():
        raise ValueError("Conteo negativo")
    d["dias_reportados"] = d.dias_cumplimiento + d.dias_no_cumplimiento
    d["dias_calendario"] = [
        (pd.Timestamp(f"{year}-07-15") - pd.Timestamp(f"{year}-01-01")).days
        + 1
        for year in d.anio
    ]
    d["diferencia_calendario"] = d.dias_reportados - d.dias_calendario
    if not (d.dias_reportados == 196).all():
        raise ValueError("Total reportado inesperado")
    d["cumplimiento_pct"] = d.dias_cumplimiento / d.dias_reportados * 100
    d["no_cumplimiento_pct"] = d.dias_no_cumplimiento / d.dias_reportados * 100
    if len(n) != 4 or n.red.duplicated().any():
        raise ValueError("Redes inesperadas")
    if (
        e.duplicated(["fecha", "hora", "estacion"]).any()
        or not (e.concentracion_ppb > 0).all()
    ):
        raise ValueError("Registros de episodios inválidos")
    return tables


def indicators(tables: dict[str, pd.DataFrame]) -> dict[str, float | int]:
    """Resume el periodo comparable sin extrapolar a todo 2026."""
    d = tables["cumplimiento"].set_index(["area", "anio"])
    result = {}
    for area in ("CDMX", "ZMVM"):
        current = d.loc[(area, 2026)]
        previous = d.loc[(area, 2025)]
        key = area.lower()
        result[f"{key}_dias_cumplimiento"] = int(current.dias_cumplimiento)
        result[f"{key}_dias_no_cumplimiento"] = int(
            current.dias_no_cumplimiento
        )
        result[f"{key}_cumplimiento_pct"] = round(
            float(current.cumplimiento_pct), 2
        )
        result[f"{key}_cambio_dias"] = int(
            current.dias_cumplimiento - previous.dias_cumplimiento
        )
        result[f"{key}_cambio_pct"] = round(
            float(
                (current.dias_cumplimiento / previous.dias_cumplimiento - 1)
                * 100
            ),
            2,
        )
    return result


def save_tables(tables: dict[str, pd.DataFrame], output: Path) -> None:
    """Exporta datos enriquecidos y resumen de indicadores."""
    output.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(output / f"{name}.csv", index=False, float_format="%.6f")
    d = tables["cumplimiento"].pivot(
        index="anio", columns="area", values="cumplimiento_pct"
    )
    d["brecha_pp"] = d.CDMX - d.ZMVM
    d.to_csv(output / "brecha_geografica.csv", float_format="%.6f")
    (output / "indicadores.json").write_text(
        json.dumps(indicators(tables), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
