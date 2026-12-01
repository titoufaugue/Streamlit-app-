"""Axe 5 · Organisation, adhésion et formation (M5) : arbitrage 5, charte seule ou charte + pairs + référents ?

L'avis favorable est comparé 2025 -> 2026 sur les seuls utilisateurs d'IA (HARMONISATION.md, ai_sentiment_3).
"""
import pandas as pd

from soai import config, harmonize, metrics, population

AIUSE_FR: dict[str, str] = {
    "AI use is mostly optional and left up to individuals": "Laissé libre à chacun",
    "My organization provides approved AI tools and guidance for how to use them": "Outils approuvés + consignes",
    "Some teams actively encourage AI use, but practices vary across the organization": "Encouragé par certaines équipes",
    "My organization expects some employees to use AI tools for certain types of work": "Attendu pour certaines tâches",
    "My organization measures or evaluates AI use as part of employee or team performance": "Mesuré dans la performance",
    "My organization does not currently use AI tools or agents for work": "Pas d'IA dans l'organisation",
    "Not sure": "Ne sait pas",
}
AITRY_FR: dict[str, str] = {
    "We use a few approved tools or models": "Quelques outils approuvés",
    "We mostly use one approved tool or model": "Un outil approuvé principal",
    "Different teams choose their own tools or models": "Chaque équipe choisit",
    "We are trying multiple tools or models before deciding what to use longer-term": "Phase de test de plusieurs outils",
    "We are not using AI tools or models in a meaningful way": "Pas d'usage significatif",
    "Not sure": "Ne sait pas",
    "We are building internal tools or models": "Outils internes en construction",
}
AVOID_FR: dict[str, str] = {
    "I do not avoid using AI at work or school": "N'évite pas l'IA",
    "Concern over losing job skills or training an AI to replace you": "Peur de perdre ses compétences / d'être remplacé",
    "Environmental concerns": "Préoccupations environnementales",
    "Moral or ethical concerns": "Préoccupations morales ou éthiques",
    "Issues with privacy or security": "Confidentialité ou sécurité",
    "Difficulty or lack of training": "Difficulté ou manque de formation",
    "Other, please specify:": "Autre",
}
LEARN_FR: dict[str, str] = {
    "Colleague or on-the-job training": "Collègues ou formation sur le poste",
    "Technical documentation (is generated for/by the tool or system)": "Documentation technique",
    "AI CodeGen tools or AI-enabled apps": "Les outils d'IA eux-mêmes",
    "Other online resources (e.g. standard search, forum, online community)": "Autres ressources en ligne",
    "Blogs or podcasts": "Blogs ou podcasts",
    "Videos (not associated with specific online course or certification)": "Vidéos",
    "Online Courses or Certification (includes all media types)": "Formations en ligne / certifications",
    "Stack Overflow or Stack Exchange": "Stack Overflow",
    "Books / Physical media": "Livres",
    "Other, please specify": "Autre",
    "Games or coding challenges": "Jeux, défis de code",
    "School (i.e., University, College, etc)": "École, université",
    "Coding Bootcamp": "Bootcamp",
}
TOKEN_FR: dict[str, str] = {
    "Set limits on AI tool or model usage or spending": "Plafonds d'usage ou de dépense",
    "Approved different AI tools or models for different types of work": "Outils différents selon le travail",
    "Set limits on who can use certain AI tools or models": "Accès limité à certains profils",
    "Reviewed internal usage or spending data for AI tools or models": "Suivi des usages et dépenses",
    "Not sure": "Ne sait pas",
    "None of the above": "Aucune mesure",
    "Increased spending on AI tools or models because results justified it": "Budget augmenté (résultats probants)",
    "Compared buying an AI tool with building something internally": "Comparé acheter vs construire",
    "Stopped using or reduced spending on other software tools while increasing investment in AI tools or models":
        "Réduit d'autres logiciels au profit de l'IA",
    "Negotiated shorter commitments or the ability to switch AI tools or models over time": "Engagements courts négociés",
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
