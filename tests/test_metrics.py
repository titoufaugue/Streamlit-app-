import math

import pandas as pd

from soai import metrics


def test_wilson_bounds():
    lo, hi = metrics.wilson_ci(50, 100)
    assert 0.40 < lo < 0.5 < hi < 0.60
    assert all(math.isnan(x) for x in metrics.wilson_ci(0, 0))


def test_share_multi_denominator_is_people(tiny):
    t = metrics.share_multi(tiny, "Q").set_index("answer")
    assert (t["base"] == 4).all()          # 4 personnes ont répondu, pas 7 réponses
    assert t.loc["a", "n"] == 3 and abs(t.loc["a", "share"] - 0.75) < 1e-9
    assert t["share"].sum() > 1            # choix multiples : total > 100 %


def test_share_single_excludes(tiny):
    t = metrics.share_single(tiny, "S", exclude=("y",))
    assert t["base"].iloc[0] == 3 and t.set_index("answer").loc["x", "share"] == 1


def test_share_by_masks_small_groups(tiny):
    t = metrics.share_by(tiny, "S", "G", min_n=3)
    assert set(t["group"]) == {"g1"}
    assert any("g2" in m for m in t.attrs["masked_groups"])


def test_rate_ignores_na(tiny):
    r = metrics.rate(tiny, "F", min_n=0)
    assert r["base"] == 4 and r["n"] == 3


def test_rate_masked_below_min_n(tiny):
    assert math.isnan(metrics.rate(tiny, "F", min_n=30)["share"])


def test_compare_years_subset():
    a = pd.DataFrame({"f": pd.array([True, False], dtype="boolean"), "u": [True, False]})
    t = metrics.compare_years({2025: a, 2026: a}, "f", subset="u")
    assert list(t["share"]) == [1.0, 1.0] and list(t["base"]) == [1, 1]


def test_key_figures_real_data(pop25, pop26):
    pops = {2025: pop25, 2026: pop26}
    u = metrics.compare_years(pops, "uses_ai").set_index("year")
    assert u.loc[2026, "base"] == 497 and round(u.loc[2026, "share"], 3) == 0.775
    c = metrics.compare_years(pops, "ai_complex_pos", subset="uses_ai").set_index("year")
    assert round(c.loc[2025, "share"], 3) == 0.325 and round(c.loc[2026, "share"], 3) == 0.608
    f = metrics.compare_years(pops, "ai_favorable", subset="uses_ai").set_index("year")
    assert round(f.loc[2025, "share"], 3) == 0.721 and round(f.loc[2026, "share"], 3) == 0.574
