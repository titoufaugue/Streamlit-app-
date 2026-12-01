"""Axe 2 · Confiance : le piège AIComplex, dénominateurs, paradoxe confiance/vérification."""
from soai.axes import confidence as ax


def test_harmonised_vs_raw_trap(pop25, pop26):
    h = ax.complex_compare(pop25, pop26, harmonised=True).set_index("year")
    r = ax.complex_compare(pop25, pop26, harmonised=False).set_index("year")
    assert round(h.loc[2025, "share"], 3) == 0.325 and h.loc[2025, "base"] == 716
    assert round(r.loc[2025, "share"], 3) == 0.224 and r.loc[2025, "base"] == 1080
    assert ax.non_users_answering_complex(pop25, pop26) == {2025: 301, 2026: 2}


def test_verification_base_includes_everyone(pop26):
    t = ax.verification_practices(pop26)
    assert (t["base"] == 354).all()
    assert ax.NO_AI_VERIFY not in set(t["answer"])
    assert round(ax.use_as_is_rate(pop26)["share"], 3) == 0.093


def test_trust_distribution_excludes_not_sure(pop26):
    t = ax.trust_distribution(pop26)
    assert t["base"].iloc[0] == 380 and abs(t["share"].sum() - 1) < 1e-9


def test_trust_vs_verification_paradox(pop26):
    t = ax.trust_vs_verification(pop26).set_index("group")
    sceptic = "I do not trust it for most work tasks"
    trusting = "I trust it for many tasks, but not important work decisions"
    assert t.loc[sceptic, "inspect"] > t.loc[trusting, "inspect"]
    assert t.loc[sceptic, "as_is"] < t.loc[trusting, "as_is"]
    assert (t["base"] >= 30).all()


def test_costly_errors_top(pop26):
    assert ax.costly_errors(pop26)["label"].iloc[0] == "Code plausible mais faux"
