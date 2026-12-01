"""Chiffres du tableau de bord principal (message pour Claire)."""
import pandas as pd

from soai import metrics

TRUST_FR: dict[str, str] = {
    "I trust it when I can easily verify the output": "Seulement si je peux vérifier facilement",
    "I trust it for low-risk work tasks only": "Seulement pour les tâches à faible risque",
    "I trust it for many tasks, but not important work decisions": "Pour beaucoup de tâches, pas les décisions importantes",
    "I trust it for many tasks, including important work decisions": "Pour beaucoup de tâches, y compris les décisions importantes",
    "I do not trust it for most work tasks": "Pas pour la plupart des tâches",
    "Not sure / I do not use AI tools": "Ne sait pas / n'utilise pas l'IA",
}
VERIFY = "I trust it when I can easily verify the output"

DISRUPTION_FR: dict[str, str] = {
    "Plausible but wrong code": "Code plausible mais faux",
    "Hard-to-review generated code": "Code généré difficile à relire",
    "Missing context": "Contexte manquant",
    "Hallucinated package/config": "Paquet ou configuration inventés",
    "Incorrect or stale internal knowledge": "Connaissance interne fausse ou périmée",
    "Outdated APIs": "API obsolètes",
    "Security/privacy issue": "Problème de sécurité ou de confidentialité",
    "Poor debugging path": "Mauvaise piste de débogage",
    "Licensing/source uncertainty": "Licence ou source incertaine",
    "Other, please specify": "Autre",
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
    for key, label in [("uses_ai", "Utilisent l'IA au travail"),
                       ("complex", "Jugent l'IA bonne sur les tâches complexes (utilisateurs)"),
                       ("favorable", "Ont un avis favorable sur l'IA (utilisateurs)")]:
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
