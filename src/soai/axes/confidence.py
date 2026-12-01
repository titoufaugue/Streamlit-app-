"""Axe 2 · Capacité, confiance et qualité (M2) : arbitrage 2, imposer revue renforcée et tests ?

Fonctions pures sur une population ; tableaux avec `n` et `base`.
"""
import pandas as pd

from soai import config, harmonize, metrics
from soai.axes.dashboard import DISRUPTION_FR, TRUST_FR, VERIFY

TRUST_ORDER = [
    "I trust it for many tasks, including important work decisions",
    "I trust it for many tasks, but not important work decisions",
    "I trust it when I can easily verify the output",
    "I trust it for low-risk work tasks only",
    "I do not trust it for most work tasks",
]
VERIFY_FR: dict[str, str] = {
    "Run it locally": "L'exécutent en local",
    "Compare against codebase context": "Le comparent au code existant",
    "Inspect tests/security implications": "Inspectent tests et sécurité",
    "Read official docs": "Lisent la documentation officielle",
    "Search Stack Overflow": "Cherchent sur Stack Overflow",
    "Use as-is": "L'utilisent tel quel",
    "Ask a coworker": "Demandent à un collègue",
}
NO_AI_VERIFY = "I do not use AI tools."
AS_IS = "Use as-is"
INSPECT = "Inspect tests/security implications"
COMPLEX_FR: dict[str, str] = {
    "Very well at handling complex tasks": "Très bonne",
    "Good, but not great at handling complex tasks": "Bonne sans plus",
    "Neither good or bad at handling complex tasks": "Ni bonne ni mauvaise",
    "Bad at handling complex tasks": "Mauvaise",
    "Very poor at handling complex tasks": "Très mauvaise",
    harmonize.COMPLEX_EXCLUDE: "N'utilise pas pour ça / ne sait pas",
}
AIACC_FR: dict[str, str] = {
    "Highly trust": "Confiance élevée",
    "Somewhat trust": "Plutôt confiance",
    "Neither trust nor distrust": "Ni confiance ni défiance",
    "Somewhat distrust": "Plutôt défiance",
    "Highly distrust": "Forte défiance",
}


def _contains_flag(pop: pd.DataFrame, col: str, value: str) -> pd.Series:
    s = pop[col].astype("string")
    out = s.str.contains(value, regex=False).astype("boolean")
    out[s.isna()] = pd.NA
    return out


def complex_compare(pop25: pd.DataFrame, pop26: pd.DataFrame, harmonised: bool = True) -> pd.DataFrame:
    """Capacité perçue sur les tâches complexes, 2025 -> 2026.

    harmonised=True : utilisateurs d'IA seulement, hors « je ne sais pas » (HARMONISATION.md).
    harmonised=False : comparaison brute, tous les répondants à AIComplex (le piège).
    """
    pops = {2025: pop25, 2026: pop26}
    if harmonised:
        return metrics.compare_years(pops, "ai_complex_pos", subset="uses_ai")
    raw = {}
    for y, p in pops.items():
        q = p.copy()
        f = q["AIComplex"].isin(harmonize.COMPLEX_POSITIVE).astype("boolean")
        f[q["AIComplex"].isna()] = pd.NA
        q["_raw"] = f
        raw[y] = q
    return metrics.compare_years(raw, "_raw")


def non_users_answering_complex(pop25: pd.DataFrame, pop26: pd.DataFrame) -> dict[int, int]:
    """Nombre de non-utilisateurs d'IA qui ont répondu à AIComplex (cause du piège)."""
    return {y: int((p["AIComplex"].notna() & (p["uses_ai"] == False)).sum())  # noqa: E712
            for y, p in {2025: pop25, 2026: pop26}.items()}


def trust_distribution(pop: pd.DataFrame, by: str | None = None) -> pd.DataFrame:
    """Niveau de confiance (AITrust, hors « ne sait pas »), éventuellement par groupe."""
    excl = ("Not sure / I do not use AI tools",)
    if by is None:
        t = metrics.share_single(pop, "AITrust", order=TRUST_ORDER, exclude=excl)
    else:
        sub = pop[~pop["AITrust"].isin(excl)]
        t = metrics.share_by(sub, "AITrust", by, order=TRUST_ORDER)
        t["group"] = t["group"].astype(str)
    t["label"] = t["answer"].map(TRUST_FR).fillna(t["answer"])
    return t


def costly_errors(pop: pd.DataFrame) -> pd.DataFrame:
    """Erreurs d'IA jugées les plus coûteuses (Disruption, choix multiples)."""
    t = metrics.share_multi(pop, "Disruption", exclude=("Other, please specify",))
    t["label"] = t["answer"].map(DISRUPTION_FR).fillna(t["answer"])
    return t


def verification_practices(pop: pd.DataFrame) -> pd.DataFrame:
    """Ce qu'ils font avant d'utiliser une réponse d'IA (AIWorkNext). Base = tous les répondants."""
    t = metrics.share_multi(pop, "AIWorkNext", exclude=(NO_AI_VERIFY,))
    t["label"] = t["answer"].map(VERIFY_FR).fillna(t["answer"])
    return t


def use_as_is_rate(pop: pd.DataFrame, by: str | None = None):
    """Part qui utilise la réponse de l'IA « telle quelle » (sans vérification)."""
    df = pop.copy()
    df["_asis"] = _contains_flag(df, "AIWorkNext", AS_IS)
    if by is None:
        return metrics.rate(df, "_asis")
    t = metrics.rate_by(df, "_asis", by)
    t["group"] = t["group"].astype(str)
    return t


def verification_by(pop: pd.DataFrame, by: str, practice: str = INSPECT) -> pd.DataFrame:
    """Part qui pratique `practice` (libellé anglais d'AIWorkNext) par groupe."""
    df = pop.copy()
    df["_p"] = _contains_flag(df, "AIWorkNext", practice)
    t = metrics.rate_by(df, "_p", by)
    t["group"] = t["group"].astype(str)
    return t


def trust_vs_verification(pop: pd.DataFrame) -> pd.DataFrame:
    """Pour chaque niveau de confiance : part qui inspecte tests/sécurité et part qui utilise tel quel."""
    df = pop.copy()
    df["_insp"] = _contains_flag(df, "AIWorkNext", INSPECT)
    df["_asis"] = _contains_flag(df, "AIWorkNext", AS_IS)
    a = metrics.rate_by(df, "_insp", "AITrust")
    b = metrics.rate_by(df, "_asis", "AITrust").set_index("group")["share"]
    t = a.rename(columns={"share": "inspect"})
    t["as_is"] = t["group"].map(b)
    t["label"] = t["group"].map(TRUST_FR).fillna(t["group"])
    order = {k: i for i, k in enumerate(TRUST_ORDER)}
    t = t.sort_values("group", key=lambda s: s.map(order)).reset_index(drop=True)
    t.attrs["masked_groups"] = a.attrs.get("masked_groups", [])
    return t


def accuracy_trust_2025(pop25: pd.DataFrame) -> pd.DataFrame:
    """AIAcc 2025 (confiance dans l'exactitude) : montrée à part, NON comparable à AITrust."""
    t = metrics.share_single(pop25, "AIAcc", order=list(AIACC_FR))
    t["label"] = t["answer"].map(AIACC_FR)
    return t


__all__ = [
    "complex_compare", "trust_distribution", "costly_errors", "verification_practices",
    "use_as_is_rate", "trust_vs_verification", "verification_by", "accuracy_trust_2025",
    "non_users_answering_complex", "VERIFY", "config",
]
