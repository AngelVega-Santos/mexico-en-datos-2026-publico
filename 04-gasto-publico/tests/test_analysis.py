"""Pruebas sobre los datos reales congelados y conciliaciones."""

import shutil
from pathlib import Path

import pytest

from src.analysis import COMPONENTS, GROUPS, ROOT, load_data, verify_sources


def test_source_integrity() -> None:
    verify_sources(ROOT / "data" / "raw")


def test_october_total() -> None:
    oct_data, _ = load_data()
    assert oct_data.loc["Total", "observado_2026_mdp"] == 7936082.6
    assert oct_data.loc["Total", "brecha_mdp"] == pytest.approx(-557935.6)
    assert oct_data.loc["Total", "ejecucion_pct"] == pytest.approx(
        93.43, abs=0.01
    )
    assert oct_data.loc[
        list(COMPONENTS), "participacion_pct"
    ].sum() == pytest.approx(100)


def test_functional_totals() -> None:
    _, func = load_data()
    assert func.loc["Total", "sep_mdp"] == 5153635.5
    assert func.loc[list(GROUPS), "participacion_pct"].sum() == pytest.approx(
        100
    )
    assert func.loc["Salud", "variacion_real_pct"] == 10.3
    assert func.loc["Desarrollo social", "participacion_pct"] == pytest.approx(
        71.88, abs=0.01
    )


def test_corrupted_data(tmp_path: Path) -> None:
    shutil.copytree(ROOT / "data" / "raw", tmp_path / "raw")
    path = tmp_path / "raw" / "gasto_octubre.csv"
    path.write_text("corrupt", encoding="utf-8")
    with pytest.raises(ValueError, match="Huella incorrecta"):
        load_data(tmp_path / "raw")


def test_missing_required_csv(tmp_path: Path) -> None:
    """Un CSV obligatorio no se puede omitir."""
    raw = tmp_path / "raw"
    shutil.copytree(ROOT / "data" / "raw", raw)
    (raw / "gasto_octubre.csv").unlink()
    with pytest.raises(FileNotFoundError):
        load_data(raw)


def test_external_pdf_integrity_if_present(tmp_path: Path) -> None:
    """Un PDF externo opcional se valida si está disponible localmente."""
    raw = tmp_path / "raw"
    shutil.copytree(ROOT / "data" / "raw", raw)
    pdf = raw / "comunicado_octubre.pdf"
    pdf.write_bytes(b"contenido de prueba no coincidente")
    with pytest.raises(ValueError, match="Huella incorrecta"):
        verify_sources(raw)
