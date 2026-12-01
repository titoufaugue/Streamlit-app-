"""Axe 4 · Outils : taux d'admiration (dénominateur = utilisateurs), seuil, Mistral AI."""
import pandas as pd

from soai.axes import tools as ax


def test_admiration_denominator_is_users():
    df = pd.DataFrame({
        "AICodeAgentHaveWorkedWith": ["A;B", "A", "B", None],
        "AICodeAgentAdmired": ["A", None, "A", "A"],   # la 3e admire A sans l'avoir utilisé : ignorée
        "AICodeAgentWantToUseNext6Months": [None] * 4,
    })
    t = ax.admiration_rate(df, "Assistants de code", min_n=1).set_index("answer")
    assert t.loc["A", "base"] == 2 and t.loc["A", "share"] == 0.5
    assert t.loc["B", "share"] == 0.0


def test_admiration_masks_small_tools(pop26):
    t = ax.admiration_rate(pop26, "Assistants de code")
    assert (t["base"] >= 30).all()
    assert any(m.startswith("Gemini Code Assist") for m in t.attrs["masked_groups"])
    assert ax.admiration_rate(pop26, "Frameworks d'agents (petit n)").empty


def test_mistral_france_vs_benchmark(raw26):
    b = ax.vendor_benchmark(raw26, ("France", "United States of America"))
    m = b[b["answer"] == "Mistral AI"].set_index("group")["share"]
    assert m["France"] > 2 * m["United States of America"]


def test_vendor_compare_harmonised(pop25, pop26):
    t = ax.vendor_compare(pop25, pop26).set_index("answer")
    assert t.loc["Anthropic", "y2026"] > t.loc["Anthropic", "y2025"]
    assert "Perplexity" not in " ".join(t.index)


def test_switch_reasons_sum_to_one(pop26):
    t = ax.switch_reasons(pop26)
    assert abs(t["share"].sum() - 1) < 1e-9 and t["base"].iloc[0] == 355
