from soai.axes import dashboard as db


def test_kpis_values(pop25, pop26):
    k = db.kpis(pop25, pop26)
    assert round(k["verify"]["share"], 3) == 0.492 and k["verify"]["base"] == 382
    cmp = db.capability_vs_sentiment(k)
    assert len(cmp) == 3


def test_kpis_without_2025(pop26):
    k = db.kpis(None, pop26)
    assert list(k["uses_ai"]["year"]) == [2026]
    assert db.capability_vs_sentiment(k).empty


def test_errors_top_is_plausible_wrong(pop26):
    t = db.costly_errors_table(pop26)
    assert t["label"].iloc[0] == "Code plausible mais faux"
