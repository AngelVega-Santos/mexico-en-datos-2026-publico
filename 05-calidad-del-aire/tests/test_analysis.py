"""Pruebas de integridad y cálculo sobre cifras oficiales."""

import shutil
from pathlib import Path

import pytest

from src.analysis import ROOT, indicators, load_data, verify_sources


def test_source_integrity() -> None:
    verify_sources(ROOT / "data" / "raw")


def test_compliance() -> None:
    data = load_data()
    values = indicators(data)
    assert values["cdmx_dias_cumplimiento"] == 11
    assert values["cdmx_dias_no_cumplimiento"] == 185
    assert values["zmvm_dias_cumplimiento"] == 3
    assert values["cdmx_cumplimiento_pct"] == pytest.approx(5.61)
    assert values["zmvm_cambio_pct"] == pytest.approx(-82.35)


def test_denominator() -> None:
    days = load_data()["cumplimiento"]
    assert (days.dias_reportados == 196).all()
    leap_years = days[days.anio.isin([2020, 2024])]
    assert (leap_years.diferencia_calendario == -1).all()


def test_unit_conflict() -> None:
    c = load_data()["concentraciones"].set_index("contaminante")
    assert not c.loc["SO2", "unidad_consistente"]
    assert c.loc["SO2", "variacion_calculada_pct"] == pytest.approx(60)


def test_corrupted_data(tmp_path: Path) -> None:
    shutil.copytree(ROOT / "data" / "raw", tmp_path / "raw")
    (tmp_path / "raw" / "cumplimiento.csv").write_text(
        "corrupt", encoding="utf-8"
    )
    with pytest.raises(ValueError, match="Huella incorrecta"):
        load_data(tmp_path / "raw")
