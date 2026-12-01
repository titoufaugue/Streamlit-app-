"""Axe 5 · Organisation, adhésion et formation (M5) : arbitrage 5, charte seule ou charte + pairs + référents ?

L'avis favorable est comparé 2025 -> 2026 sur les seuls utilisateurs d'IA (HARMONISATION.md, ai_sentiment_3).
"""
import pandas as pd

from soai import config, harmonize, metrics, population

AIUSE_FR: dict[str, str] = {
    "AI use is mostly optional and left up to individuals": "Left up to individuals",
    "My organization provides approved AI tools and guidance for how to use them": "Approved tools + guidance",
    "Some teams actively encourage AI use, but practices vary across the organization": "Encouraged by some teams",
    "My organization expects some employees to use AI tools for certain types of work": "Expected for some tasks",
    "My organization measures or evaluates AI use as part of employee or team performance": "Measured in performance",
    "My organization does not currently use AI tools or agents for work": "No AI in the organization",
    "Not sure": "Not sure",
}
AITRY_FR: dict[str, str] = {
    "We use a few approved tools or models": "A few approved tools",
    "We mostly use one approved tool or model": "One main approved tool",
    "Different teams choose their own tools or models": "Each team chooses",
    "We are trying multiple tools or models before deciding what to use longer-term": "Trying several tools",
    "We are not using AI tools or models in a meaningful way": "No meaningful use",
    "Not sure": "Not sure",
    "We are building internal tools or models": "Building internal tools",
}
AVOID_FR: dict[str, str] = {
    "I do not avoid using AI at work or school": "Does not avoid AI",
    "Concern over losing job skills or training an AI to replace you": "Fear of losing skills / being replaced",
    "Environmental concerns": "Environmental concerns",
    "Moral or ethical concerns": "Moral or ethical concerns",
    "Issues with privacy or security": "Privacy or security",
    "Difficulty or lack of training": "Difficulty or lack of training",
    "Other, please specify:": "Other",
}
LEARN_FR: dict[str, str] = {
    "Colleague or on-the-job training": "Colleagues or on-the-job training",
    "Technical documentation (is generated for/by the tool or system)": "Technical documentation",
    "AI CodeGen tools or AI-enabled apps": "The AI tools themselves",
    "Other online resources (e.g. standard search, forum, online community)": "Other online resources",
    "Blogs or podcasts": "Blogs or podcasts",
    "Videos (not associated with specific online course or certification)": "Videos",
    "Online Courses or Certification (includes all media types)": "Online courses / certifications",
    "Stack Overflow or Stack Exchange": "Stack Overflow",
    "Books / Physical media": "Books",
    "Other, please specify": "Other",
    "Games or coding challenges": "Games, coding challenges",
    "School (i.e., University, College, etc)": "School, university",
    "Coding Bootcamp": "Bootcamp",
}
TOKEN_FR: dict[str, str] = {
    "Set limits on AI tool or model usage or spending": "Usage or spending caps",
    "Approved different AI tools or models for different types of work": "Different tools for different work",
    "Set limits on who can use certain AI tools or models": "Access limited to some profiles",
    "Reviewed internal usage or spending data for AI tools or models": "Usage and spending reviews",
    "Not sure": "Not sure",
    "None of the above": "No measure",
    "Increased spending on AI tools or models because results justified it": "Budget raised (results justified it)",
    "Compared buying an AI tool with building something internally": "Compared buy vs build",
    "Stopped using or reduced spending on other software tools while increasing investment in AI tools or models":
        "Cut other software in favor of AI",
    "Negotiated shorter commitments or the ability to switch AI tools or models over time": "Negotiated shorter commitments",
}
EXCLUDE_OTHER = ("Other, please specify", "Other, please specify:")


def _users(pop: pd.DataFrame) -> pd.DataFrame:
    return pop[pop["uses_ai"].fillna(False).astype(bool)]


def governance_by(pop: pd.DataFrame, by: str, min_n: int = config.MIN_N) -> pd.DataFrame:
    """Mode d'encadrement de l'IA (AIUse, hors « ne sait pas ») par groupe."""
    sub = pop[pop["AIUse"] != "Not sure"]
    t = metrics.share_by(sub, "AIUse", by, min_n=min_n, order=list(AIUSE_FR))
    t["label"] = t["answer"].map(AIUSE_FR)
    t["group"] = t["group"].astype(str)
    return t


def governance(pop: pd.DataFrame) -> pd.DataFrame:
    t = metrics.share_single(pop, "AIUse")
    t["label"] = t["answer"].map(AIUSE_FR)
    return t


def sentiment_compare(pop25: pd.DataFrame, pop26: pd.DataFrame) -> pd.DataFrame:
    """Avis en 3 classes, 2025 et 2026, utilisateurs uniquement : [year, answer, n, base, share…]."""
    parts = []
    for year, p in ((2025, pop25), (2026, pop26)):
        t = metrics.share_single(_users(p), "ai_sentiment_3", order=harmonize.SENTIMENT_ORDER)
        t.insert(0, "year", year)
        parts.append(t)
    return pd.concat(parts, ignore_index=True)


def favorable_compare(pop25: pd.DataFrame, pop26: pd.DataFrame, users_only: bool = True) -> pd.DataFrame:
    """Avis favorable 2025 -> 2026 ; users_only=False montre la comparaison trompeuse (55 % -> 57 %)."""
    return metrics.compare_years({2025: pop25, 2026: pop26}, "ai_favorable",
                                 subset="uses_ai" if users_only else None)


def sentiment_benchmark(raw25: pd.DataFrame, raw26: pd.DataFrame, countries: tuple[str, ...],
                        statuses: tuple[str, ...] = config.ACTIVE_STATUSES) -> pd.DataFrame:
    """Avis favorable des utilisateurs 2025 et 2026 par pays : le recul est-il français ?"""
    rows = []
    for c in countries:
        a = population.build_population(raw25, 2025, (c,), statuses)
        b = population.build_population(raw26, 2026, (c,), statuses)
        t = favorable_compare(a, b).set_index("year")
        rows.append({"country": population.COUNTRY_LABELS.get(c, c), "y2025": t.loc[2025, "share"],
                     "y2026": t.loc[2026, "share"], "n2025": int(t.loc[2025, "base"]), "n2026": int(t.loc[2026, "base"])})
    return pd.DataFrame(rows)


def sentiment_by_governance(pop: pd.DataFrame, min_n: int = config.MIN_N) -> pd.DataFrame:
    """Avis favorable des utilisateurs selon le mode d'encadrement (résultat honnête : peu d'écart)."""
    t = metrics.rate_by(_users(pop), "ai_favorable", "AIUse", min_n=min_n)
    t["label"] = t["group"].map(AIUSE_FR).fillna(t["group"])
    return t.sort_values("share", ascending=False).reset_index(drop=True)


def avoidance_reasons(pop: pd.DataFrame) -> pd.DataFrame:
    """Raisons d'éviter l'IA (AIAvoid, choix multiples)."""
    t = metrics.share_multi(pop, "AIAvoid", exclude=EXCLUDE_OTHER)
    t["label"] = t["answer"].map(AVOID_FR).fillna(t["answer"])
    return t


def learning_channels(pop: pd.DataFrame) -> pd.DataFrame:
    """Comment ils apprennent l'IA (LearnAIHow, choix multiples)."""
    t = metrics.share_multi(pop, "LearnAIHow", exclude=EXCLUDE_OTHER)
    t["label"] = t["answer"].map(LEARN_FR).fillna(t["answer"])
    return t


def cost_controls(pop: pd.DataFrame) -> pd.DataFrame:
    """Mesures de maîtrise des coûts de l'IA prises par l'organisation (AIToken)."""
    t = metrics.share_multi(pop, "AIToken")
    t["label"] = t["answer"].map(TOKEN_FR).fillna(t["answer"])
    return t


def tool_strategy(pop: pd.DataFrame) -> pd.DataFrame:
    """Stratégie d'outillage de l'organisation (AITry)."""
    t = metrics.share_single(pop, "AITry")
    t["label"] = t["answer"].map(AITRY_FR).fillna(t["answer"])
    return t
