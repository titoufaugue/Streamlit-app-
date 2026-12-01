"""Chiffres du tableau de bord principal (message pour Claire)."""
import pandas as pd

from soai import metrics

TRUST_FR: dict[str, str] = {
    "I trust it when I can easily verify the output": "Only if I can easily verify it",
    "I trust it for low-risk work tasks only": "Only for low-risk tasks",
    "I trust it for many tasks, but not important work decisions": "For many tasks, not important decisions",
    "I trust it for many tasks, including important work decisions": "For many tasks, including important decisions",
    "I do not trust it for most work tasks": "Not for most tasks",
    "Not sure / I do not use AI tools": "Not sure / does not use AI",
}
VERIFY = "I trust it when I can easily verify the output"

DISRUPTION_FR: dict[str, str] = {
    "Plausible but wrong code": "Plausible but wrong code",
    "Hard-to-review generated code": "Hard-to-review generated code",
    "Missing context": "Missing context",
    "Hallucinated package/config": "Hallucinated package or config",
    "Incorrect or stale internal knowledge": "Wrong or stale internal knowledge",
    "Outdated APIs": "Outdated APIs",
    "Security/privacy issue": "Security or privacy issue",
    "Poor debugging path": "Poor debugging path",
    "Licensing/source uncertainty": "Licensing or source uncertainty",
    "Other, please specify": "Other",
}


def kpis(pop25: pd.DataFrame | None, pop26: pd.DataFrame) -> dict:
    """Les 4 chiffres clés.

    uses_ai, complex, favorable : DataFrames [year, share, n, base, ci_low, ci_high]
    (une ligne par année disponible ; complex et favorable sur les seuls utilisateurs).
    verify : dict {share, n, base, ci_low, ci_high} (2026 seulement).
    """
    pops = {2026: pop26} if pop25 is None else {2025: pop25, 2026: pop26}
    verify = pop26["AITrust"].dropna()
    flag = (verify == VERIFY).astype("boolean")
    return {
        "uses_ai": metrics.compare_years(pops, "uses_ai"),
        "complex": metrics.compare_years(pops, "ai_complex_pos", subset="uses_ai"),
        "favorable": metrics.compare_years(pops, "ai_favorable", subset="uses_ai"),
        "verify": metrics.rate(pd.DataFrame({"f": flag}), "f", min_n=0),
    }


def capability_vs_sentiment(k: dict) -> pd.DataFrame:
    """Table du dumbbell 2025 -> 2026 : capacité perçue et avis favorable (utilisateurs)."""
    rows = []
    for key, label in [("uses_ai", "Use AI at work"),
                       ("complex", "Rate AI good at complex tasks (AI users)"),
                       ("favorable", "Feel favorable toward AI (AI users)")]:
        t = k[key].set_index("year")
        if 2025 not in t.index:
            continue
        rows.append({"indicator": label, "y2025": t.loc[2025, "share"], "y2026": t.loc[2026, "share"],
                     "n2025": int(t.loc[2025, "base"]), "n2026": int(t.loc[2026, "base"])})
    return pd.DataFrame(rows)


def trust_table(pop26: pd.DataFrame) -> pd.DataFrame:
    t = metrics.share_single(pop26, "AITrust")
    t["label"] = t["answer"].map(TRUST_FR).fillna(t["answer"])
    return t


def costly_errors_table(pop26: pd.DataFrame, top: int = 8) -> pd.DataFrame:
    t = metrics.share_multi(pop26, "Disruption", top=top, exclude=("Other, please specify",))
    t["label"] = t["answer"].map(DISRUPTION_FR).fillna(t["answer"])
    return t
