"""Axe 4 · Outils, modèles et souveraineté (M4) : arbitrage 4, un outil pour tous ou principal + option européenne ?

Taux d'admiration (méthode Stack Overflow) = parmi ceux qui ont utilisé l'outil, part qui veut continuer
(colonne Admired), calculé seulement si au moins MIN_N utilisateurs.
"""
import pandas as pd

from soai import config, harmonize, metrics, population

CATEGORIES: dict[str, dict[str, str]] = {
    "Assistants de code": {"used": "AICodeAgentHaveWorkedWith", "want": "AICodeAgentWantToUseNext6Months",
                           "admired": "AICodeAgentAdmired"},
    "Fournisseurs de LLM": {"used": "LLMHaveWorkedWith", "want": "LLMWantToWorkWith", "admired": "LLMAdmired"},
    "Environnements de développement (IDE)": {"used": "DevIDEHaveWorkedWith", "want": "DevIDEWantToWorkWith",
                                              "admired": "DevIDEAdmired"},
    "Frameworks d'agents (petit n)": {"used": "AIOrchHaveWorkedWith", "want": "AIOrchWantToUseNext6Months",
                                      "admired": "AIOrchAdmired"},
}
METRICS_FR = {"used": "Utilisé", "want": "Voulu pour la suite", "admired": "Admiré"}
EUROPEAN = ("Mistral AI", "Mistral Vibe")
OTHER = ("Other, please specify",)
SWITCH_FR: dict[str, str] = {
    "No": "N'a pas changé d'outil",
    "Yes — better output quality": "Oui : meilleure qualité des réponses",
    "Yes — my organization required or recommended a different tool": "Oui : demandé par l'organisation",
    "Yes — better integration with my workflow or development environment": "Oui : meilleure intégration",
    "Yes — lower cost": "Oui : moins cher",
    "Yes — better support for agents, automation, or coding workflows": "Oui : meilleur support des agents",
    "Yes — another reason (write in)": "Oui : autre raison",
    "Yes — the previous tool became too expensive, limited, or unavailable": "Oui : l'ancien outil est devenu trop cher ou limité",
    "Yes — better security, privacy, or compliance": "Oui : sécurité, confidentialité, conformité",
    "Yes — access to a preferred model or provider": "Oui : accès à un modèle préféré",
    "Yes — for a specific feature": "Oui : une fonctionnalité précise",
    "Not applicable — I do not use AI tools for work": "N'utilise pas l'IA au travail",
}


def tool_usage(pop: pd.DataFrame, category: str, metric: str = "used", top: int | None = None) -> pd.DataFrame:
    """Part des répondants de la question qui citent chaque outil (choix multiples)."""
    return metrics.share_multi(pop, CATEGORIES[category][metric], top=top, exclude=OTHER)


def admiration_rate(pop: pd.DataFrame, category: str, min_n: int = config.MIN_N) -> pd.DataFrame:
    """Taux d'admiration par outil = Admired ∩ HaveWorkedWith / HaveWorkedWith (si ≥ min_n utilisateurs)."""
    cols = CATEGORIES[category]
    df = pop[pop[cols["used"]].notna()]
    used = df[cols["used"]].str.split(";")
    adm = df[cols["admired"]].fillna("").str.split(";")
    tools = metrics.explode_multi(df[cols["used"]]).value_counts()
    rows, masked = [], []
    for tool, base in tools.items():
        if tool in OTHER:
            continue
        if base < min_n:
            masked.append(f"{tool} (n = {base})")
            continue
        users = used.map(lambda xs, t=tool: t in xs)
        k = int(adm[users].map(lambda xs, t=tool: t in xs).sum())
        lo, hi = metrics.wilson_ci(k, int(base))
        rows.append({"answer": tool, "n": k, "base": int(base), "share": k / base, "ci_low": lo, "ci_high": hi})
    t = pd.DataFrame(rows, columns=["answer", "n", "base", "share", "ci_low", "ci_high"])
    t = t.sort_values("share", ascending=False).reset_index(drop=True)
    t.attrs["masked_groups"] = masked
    return t


def usage_vs_admiration(pop: pd.DataFrame, category: str, min_n: int = config.MIN_N) -> pd.DataFrame:
    """Table appariée : usage (part des répondants) × admiration (parmi les utilisateurs)."""
    u = tool_usage(pop, category)[["answer", "share", "base"]].rename(columns={"share": "usage", "base": "base_q"})
    a = admiration_rate(pop, category, min_n)
    t = a.rename(columns={"share": "admiration"}).merge(u, on="answer")
    t.attrs["masked_groups"] = a.attrs["masked_groups"]
    return t


def intention_table(pop: pd.DataFrame, category: str, top: int = 8) -> pd.DataFrame:
    """Usage actuel et intention (« voulu pour la suite ») côte à côte, pour un dumbbell."""
    u = tool_usage(pop, category, "used")[["answer", "share", "base"]].rename(columns={"share": "used", "base": "base_used"})
    w = tool_usage(pop, category, "want")[["answer", "share", "base"]].rename(columns={"share": "want", "base": "base_want"})
    t = u.merge(w, on="answer", how="outer").fillna({"used": 0, "want": 0})
    return t.sort_values("want", ascending=False).head(top).reset_index(drop=True)


def switch_reasons(pop: pd.DataFrame) -> pd.DataFrame:
    """A-t-on changé d'outil d'IA, et pourquoi (AIToolSwitch, choix unique). Base = répondants."""
    t = metrics.share_single(pop, "AIToolSwitch")
    t["label"] = t["answer"].map(SWITCH_FR).fillna(t["answer"])
    return t


def vendor_benchmark(raw: pd.DataFrame, countries: tuple[str, ...],
                     statuses: tuple[str, ...] = config.ACTIVE_STATUSES, metric: str = "used") -> pd.DataFrame:
    """Part de chaque fournisseur de LLM par pays (même population, 2026)."""
    pop = population.build_population(raw, 2026, tuple(countries), statuses)
    col = CATEGORIES["Fournisseurs de LLM"][metric]
    t = metrics.share_by(pop, col, "Country", multi=True)
    t = t[~t["answer"].isin(OTHER)].copy()
    t["country"] = t["group"].map(population.COUNTRY_LABELS).fillna(t["group"])
    return t


def vendor_compare(pop25: pd.DataFrame, pop26: pd.DataFrame, top: int = 8) -> pd.DataFrame:
    """Fournisseurs 2025 (modèles regroupés par fournisseur, HARMONISATION.md) -> 2026 (LLMHaveWorkedWith)."""
    p25 = pd.DataFrame({"v": harmonize.vendors_2025(pop25["AIModelsHaveWorkedWith"])})
    t25 = metrics.share_multi(p25, "v")[["answer", "share", "base"]].rename(columns={"share": "y2025", "base": "n2025"})
    t26 = metrics.share_multi(pop26, "LLMHaveWorkedWith", exclude=OTHER)[["answer", "share", "base"]].rename(
        columns={"share": "y2026", "base": "n2026"})
    t = t26.merge(t25, on="answer", how="inner")
    return t.sort_values("y2026", ascending=False).head(top).reset_index(drop=True)
