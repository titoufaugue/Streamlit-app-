"""Axe 3 · Tâches : base de la matrice, dénominateur du taux de délégation, phases."""
import pandas as pd

from soai.axes import usages as ax


def test_delegation_denominator_is_people_doing_the_task():
    df = pd.DataFrame({
        "RoleFunctions": ["Deploying or releasing software;Debugging or troubleshooting"] * 2 + ["Debugging or troubleshooting"] * 2,
        "KnowAgentDelegate": ["Deploying or releasing software", "None of the above",
                              "Deploying or releasing software", "Debugging or troubleshooting"],
    })
    t = ax.delegation_rate(df, min_n=1).set_index("task")
    # 2 personnes déploient, 1 délègue -> 50 % (la 3e « délègue » sans déployer : ignorée)
    assert t.loc["Deploying or releasing software", "base"] == 2
    assert t.loc["Deploying or releasing software", "share"] == 0.5
    assert t.loc["Debugging or troubleshooting", "base"] == 4


def test_task_matrix_base(pop26):
    m = ax.task_matrix(pop26)
    assert (m["base"] == 333).all() and len(m) == 19 * 5


def test_shortlist_real_data(pop26):
    s = set(ax.shortlist(pop26, 4)["label"])
    assert {"Débogage et refactorisation", "Code dans un domaine connu", "Écriture de tests"} <= s


def test_security_most_wanted(pop26):
    d = ax.deployment_map(pop26)
    assert d.sort_values("more", ascending=False)["label"].iloc[0] == "Sécurité (détection, correction)"


def test_phase_usefulness_excludes_not_applicable(pop26):
    t = ax.phase_usefulness(pop26).set_index("phase")
    assert t.loc["Conception", "base"] == 339 - 83
    assert t["share"].between(0, 1).all()
