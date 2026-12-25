"""Tests for the DENUE extraction and indicator formulas."""

import json
from pathlib import Path

import pandas as pd
import pytest

from src.data import NATIONAL_TOTAL, load_data, read_matrix, verify_manifest
from src.indicators import hhi, location_quotient, summarize

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"


@pytest.fixture(scope="module")
def data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load the frozen official aggregates once for the module."""
    return load_data(RAW)


def test_sector_and_size_shapes(data: tuple) -> None:
    sector, size = data
    assert sector.shape == (20, 32)
    assert size.shape == (7, 32)


def test_control_totals(data: tuple) -> None:
    sector, size = data
    assert sector.to_numpy().sum() == NATIONAL_TOTAL
    assert size.to_numpy().sum() == NATIONAL_TOTAL
    pd.testing.assert_series_equal(sector.sum(), size.sum())


def test_known_margins(data: tuple) -> None:
    sector, size = data
    assert sector["15"].sum() == 821_567
    assert sector.loc["46"].sum() == 2_568_060
    assert size.loc["0 a 5"].sum() == 5_386_486


def test_scian_grouping(data: tuple) -> None:
    sector, _ = data
    assert sector.loc["31-33"].sum() == 658_226
    assert sector.loc["48-49"].sum() == 46_251


def test_hhi_equal_and_single() -> None:
    assert hhi(pd.Series([1, 1])) == 5_000
    assert hhi(pd.Series([10, 0])) == 10_000


@pytest.mark.parametrize("counts", [[0, 0], [-1, 2], [None, 5]])
def test_hhi_invalid(counts: list) -> None:
    with pytest.raises(ValueError):
        hhi(pd.Series(counts))


def test_location_quotient() -> None:
    matrix = pd.DataFrame([[75, 25], [25, 75]])
    expected = pd.DataFrame([[1.5, 0.5], [0.5, 1.5]])
    pd.testing.assert_frame_equal(location_quotient(matrix), expected)


def test_lq_weighted_mean(data: tuple) -> None:
    sector, _ = data
    weights = sector.sum() / sector.to_numpy().sum()
    weighted = location_quotient(sector).mul(weights, axis=1).sum(axis=1)
    assert weighted.tolist() == pytest.approx([1.0] * 20)


def test_percentages_sum(data: tuple) -> None:
    for table in summarize(*data):
        assert table["participacion_pct"].sum() == pytest.approx(100)


def test_corrupted_row(tmp_path: Path) -> None:
    table = pd.read_csv(RAW / "sector_entidad.psv", sep="|", index_col=0)
    table.iloc[0, 0] += 1
    path = tmp_path / "bad.psv"
    table.to_csv(path, sep="|")
    with pytest.raises(ValueError, match="fila"):
        read_matrix(path)


def test_manifest_detects_modified_file(tmp_path: Path) -> None:
    (tmp_path / "manifest.json").write_text(
        json.dumps({"files": [{"file": "test.csv", "sha256": "bad"}]}),
        encoding="utf-8",
    )
    (tmp_path / "test.csv").write_text("test", encoding="utf-8")
    with pytest.raises(ValueError, match="Integridad"):
        verify_manifest(tmp_path)
