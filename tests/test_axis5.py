"""Axe 5 · Organisation : piège de l'avis favorable, encadrement, canaux d'apprentissage."""
from soai.axes import organisation as ax


def test_favorable_trap(pop25, pop26):
    u = ax.favorable_compare(pop25, pop26, users_only=True).set_index("year")
    a = ax.favorable_compare(pop25, pop26, users_only=False).set_index("year")
    assert round(u.loc[2025, "share"], 3) == 0.721 and round(u.loc[2026, "share"], 3) == 0.574
    assert a.loc[2025, "share"] < u.loc[2025, "share"]      # les non-utilisateurs tirent 2025 vers le bas


def test_sentiment_3_classes_sum_to_one(pop25, pop26):
    t = ax.sentiment_compare(pop25, pop26)
    for _, g in t.groupby("year"):
        assert abs(g["share"].sum() - 1) < 1e-9


def test_sentiment_by_governance_small_spread(pop26):
    t = ax.sentiment_by_governance(pop26)
    assert (t["base"] >= 30).all()
    assert t["share"].max() - t["share"].min() < 0.15


def test_learning_channels_peers_first(pop26):
    t = ax.learning_channels(pop26)
    assert t["label"].iloc[0] == "Collègues ou formation sur le poste"
    assert t["base"].iloc[0] == 435 and round(t["share"].iloc[0], 3) == 0.478


def test_avoidance_skills_first_reason(pop26):
    t = ax.avoidance_reasons(pop26)
    reasons = t[t["label"] != "N'évite pas l'IA"]
    assert reasons["label"].iloc[0].startswith("Peur de perdre")
