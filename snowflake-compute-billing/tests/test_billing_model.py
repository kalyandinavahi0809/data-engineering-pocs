import csv
from pathlib import Path

import pytest

from billing_model import GEN1, GEN2, INTERACTIVE, SNOWPARK_M, SNOWPARK_XS, crossover_seconds

MODEL = {
    "POC_GEN1_XS": GEN1,
    "POC_GEN2_XS": GEN2,
    "POC_SNOWPARK_XS": SNOWPARK_XS,
    "POC_SNOWPARK_M": SNOWPARK_M,
    "POC_INTERACTIVE_XS": INTERACTIVE,
}
CSV = Path(__file__).parents[1] / "results" / "measured_2026-12-24.csv"


@pytest.mark.parametrize("row", list(csv.DictReader(CSV.open())), ids=lambda r: r["warehouse"])
def test_model_matches_what_snowflake_billed(row):
    expected = MODEL[row["warehouse"]].credits(int(row["query_total_ms"]) / 1000)
    assert float(row["credits_billed"]) == pytest.approx(expected, rel=1e-3)


def test_billing_is_per_second_past_the_minimum():
    assert GEN1.credits(7200) == pytest.approx(2.0)
    assert INTERACTIVE.credits(5400) == pytest.approx(0.9)


def test_gen2_passes_one_interactive_hour_after_27_minutes():
    assert crossover_seconds(GEN2, INTERACTIVE) / 60 == pytest.approx(26.67, abs=0.01)


def test_rejects_non_positive_runtime():
    with pytest.raises(ValueError):
        GEN1.credits(0)
