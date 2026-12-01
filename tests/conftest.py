"""Fixtures communes : petits DataFrames fabriqués + vraies données si disponibles."""
import pandas as pd
import pytest

from soai import data


def _real(year):
    if not data.parquet_path(year).exists():
        pytest.skip("données absentes : lancer `uv run python scripts/download_data.py`")
    return data.load_survey(year)


@pytest.fixture(scope="session")
def raw26():
    return _real(2026)


@pytest.fixture(scope="session")
def raw25():
    return _real(2025)


@pytest.fixture(scope="session")
def pop26(raw26):
    from soai import population
    return population.build_population(raw26, 2026)


@pytest.fixture(scope="session")
def pop25(raw25):
    from soai import population
    return population.build_population(raw25, 2025)


@pytest.fixture
def tiny():
    """5 personnes, choix multiples, une non-réponse."""
    return pd.DataFrame({
        "Q": ["a;b", "a", None, "b;c", "a;c"],
        "S": ["x", "y", "x", None, "x"],
        "G": ["g1", "g1", "g2", "g2", "g1"],
        "F": pd.array([True, False, pd.NA, True, True], dtype="boolean"),
    })
