"""Axe 1 · Adoption : dénominateurs, masquage, chiffres clés sur les vraies données."""
import pandas as pd

from soai import config
from soai.axes import adoption as ax


def test_daily_user_na_when_aiselect_missing():
    df = pd.DataFrame({"AISelect": ["x", None, "y"], "AIFreq_1": ["Daily", None, "Weekly"],
                       "AIFreq_2": [None] * 3, "AIFreq_3": [None] * 3, "AIFreq_4": [None] * 3})
    out = ax.daily_user(df)
    assert out.iloc[0] == True and pd.isna(out.iloc[1]) and out.iloc[2] == False  # noqa: E712


def test_adoption_by_tool(pop26):
    t = ax.adoption_by_tool(pop26)
    assert (t["base"] == 497).all()
    assert config.NO_AI_2026 not in set(t["answer"])
    assert t["label"].iloc[0] == "Assistants de code" and round(t["share"].iloc[0], 3) == 0.628


def test_rate_by_masks_small_groups(pop26):
    t = ax.adoption_rate_by(pop26, "role_group")
    assert (t["base"] >= config.MIN_N).all()
    assert any("Front-end" in m for m in t.attrs["masked_groups"])
    assert (t["daily"] <= t["share"] + 1e-9).all()     # quotidien ⊂ utilisateurs


def test_tool_count_shares_sum_to_one(pop26):
    t = ax.tool_count_distribution(pop26)
    assert abs(t["share"].sum() - 1) < 1e-9 and t["base"].iloc[0] == 333


def test_compare_and_benchmark(pop25, pop26, raw26):
    c = ax.adoption_compare(pop25, pop26)
    assert list(c["year"]) == [2025, 2026] and round(c["share"].iloc[0], 3) == 0.721
    b = ax.adoption_benchmark(raw26, ("France", "Germany"))
    assert set(b["group"]) == {"France", "Germany"}
    assert b.set_index("group").loc["France", "base"] == 497
