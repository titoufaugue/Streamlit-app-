"""Axe 1 · Adoption et intensité (M1) : arbitrage 1, licences pour tous ou ciblage par profil ?

Fonctions pures : elles prennent une population (population.build_population) et
renvoient des tableaux avec `n` et `base`.
"""
import pandas as pd

from soai import config, metrics, population

TOOL_FR: dict[str, str] = {
    "AI coding assistants or coding agents": "Assistants de code",
    "General-purpose AI chat tools": "Chat généraliste",
    "AI agents or automated workflows": "Agents ou workflows automatisés",
    "Internal AI tools built by my company": "Outils internes de l'entreprise",
}
FREQ_COLUMNS: dict[str, str] = {   # AIFreq_i <-> type d'outil (sous-question du schéma)
    "AIFreq_1": "Assistants de code",
    "AIFreq_2": "Chat généraliste",
    "AIFreq_3": "Agents ou workflows automatisés",
    "AIFreq_4": "Outils internes de l'entreprise",
}
FREQ_ORDER = ["Daily", "Weekly", "Monthly or Infrequent"]
FREQ_FR = {"Daily": "Chaque jour", "Weekly": "Chaque semaine", "Monthly or Infrequent": "Chaque mois ou moins"}
DAILY_ORDER = ["<1 hour and not every day", "<1 hour every day", "1-2 hours/day", "2-4 hours/day", "4+ hours/day"]
DAILY_FR = {
    "<1 hour and not every day": "< 1 h, pas tous les jours",
    "<1 hour every day": "< 1 h par jour",
    "1-2 hours/day": "1-2 h par jour",
    "2-4 hours/day": "2-4 h par jour",
    "4+ hours/day": "4 h et + par jour",
}


def daily_user(pop: pd.DataFrame) -> pd.Series:
    """Utilise au moins un type d'outil d'IA chaque jour (base : répondants à AISelect).

    Les AIFreq_i ne sont posées qu'à ceux qui ont coché le type d'outil : une personne
    qui a répondu à AISelect sans « Daily » nulle part compte comme non quotidienne.
    """
    daily = pd.Series(False, index=pop.index)
    for c in FREQ_COLUMNS:
        daily |= pop[c].eq("Daily").fillna(False)
    out = daily.astype("boolean")
    out[pop["AISelect"].isna()] = pd.NA
    return out


def adoption_by_tool(pop: pd.DataFrame) -> pd.DataFrame:
    """Part des répondants à AISelect qui utilisent chaque type d'outil (choix multiples)."""
    t = metrics.share_multi(pop, "AISelect", exclude=(config.NO_AI_2026,))
    t["label"] = t["answer"].map(TOOL_FR).fillna(t["answer"])
    return t


def adoption_rate_by(pop: pd.DataFrame, by: str, tool: str | None = None) -> pd.DataFrame:
    """Taux d'adoption par groupe de `by` (Wilson, groupes < MIN_N masqués).

    tool=None : au moins un outil d'IA ; sinon un type d'outil d'AISelect (libellé anglais).
    Ajoute `daily` : part qui utilise l'IA chaque jour, sur la même base.
    """
    df = pop.copy()
    if tool is None:
        df["_flag"] = df["uses_ai"]
    else:
        f = df["AISelect"].astype("string").str.contains(tool, regex=False).astype("boolean")
        f[df["AISelect"].isna()] = pd.NA
        df["_flag"] = f
    df["_daily"] = daily_user(df)
    t = metrics.rate_by(df, "_flag", by)
    d = metrics.rate_by(df, "_daily", by).set_index("group")["share"]
    t["daily"] = t["group"].map(d)
    t["group"] = t["group"].astype(str)
    return t


def frequency_by_tool(pop: pd.DataFrame) -> pd.DataFrame:
    """Fréquence d'usage pour chaque type d'outil, parmi ceux qui l'utilisent."""
    parts = []
    for col, tool in FREQ_COLUMNS.items():
        t = metrics.share_single(pop, col, order=FREQ_ORDER)
        t.insert(0, "tool", tool)
        parts.append(t)
    t = pd.concat(parts, ignore_index=True)
    t["label"] = t["answer"].map(FREQ_FR)
    t["tool_n"] = t["tool"] + " (n = " + t["base"].astype(str) + ")"
    return t


def daily_hours(pop: pd.DataFrame) -> pd.DataFrame:
    """Heures d'usage par jour (AIDaily), parmi les utilisateurs qui ont répondu."""
    t = metrics.share_single(pop, "AIDaily", order=DAILY_ORDER)
    t["label"] = t["answer"].map(DAILY_FR)
    return t


def tool_count_distribution(pop: pd.DataFrame) -> pd.DataFrame:
    """Nombre d'outils d'IA utilisés par semaine (borné 0-30), regroupé 0 / 1 / 2 / 3 / 4 / 5 et +."""
    s = pop["ai_tool_count"].dropna().astype(int)
    labels = s.clip(upper=5).map(lambda x: "5 et +" if x >= 5 else str(x))
    order = ["0", "1", "2", "3", "4", "5 et +"]
    counts = labels.value_counts().reindex(order, fill_value=0)
    t = pd.DataFrame({"answer": order, "n": counts.values, "base": int(len(s))})
    t["share"] = t["n"] / t["base"]
    t.attrs["median"] = float(s.median()) if len(s) else float("nan")
    return t


def adoption_benchmark(raw: pd.DataFrame, countries: tuple[str, ...],
                       statuses: tuple[str, ...] = config.ACTIVE_STATUSES) -> pd.DataFrame:
    """Taux d'adoption et d'usage quotidien par pays, même définition de population (2026)."""
    pop = population.build_population(raw, 2026, tuple(countries), statuses)
    t = adoption_rate_by(pop, "Country")
    t["label"] = t["group"].map(population.COUNTRY_LABELS).fillna(t["group"])
    return t.sort_values("share", ascending=False).reset_index(drop=True)


def adoption_compare(pop25: pd.DataFrame, pop26: pd.DataFrame) -> pd.DataFrame:
    """Adoption harmonisée 2025 -> 2026 (uses_ai, HARMONISATION.md)."""
    return metrics.compare_years({2025: pop25, 2026: pop26}, "uses_ai")


def priority_profiles(pop: pd.DataFrame, by: str = "role_group") -> pd.DataFrame:
    """Profils classés par usage quotidien : écart adoption - quotidien = potentiel d'accompagnement."""
    t = adoption_rate_by(pop, by)
    t["gap"] = t["share"] - t["daily"]
    t = t.sort_values("daily", ascending=False).reset_index(drop=True)
    t.attrs["masked_groups"] = adoption_rate_by(pop, by).attrs.get("masked_groups", [])
    return t
