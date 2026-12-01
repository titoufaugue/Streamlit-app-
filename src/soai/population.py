"""Population de référence, tranches d'expérience, groupes de rôles, tailles d'organisation.

2026 : France, CodeMain ∈ {crée du code (principal ou occasionnel)}, Employment ∈ {salarié, indépendant} -> n = 612.
2025 : France, MainBranch ∈ {développeur, écrit du code parfois}, même Employment -> n = 1 127.
"""
import pandas as pd

from soai import config, harmonize

# --- Tranches d'expérience professionnelle (WorkExp, en années) -------------
EXP_BINS = [-1, 2, 5, 10, 20, 100]
EXP_LABELS = ["0-2 years", "3-5 years", "6-10 years", "11-20 years", "21+ years"]

# --- Groupes de rôles (Role 2026 / DevType 2025 -> 8 groupes) ---------------
ROLE_GROUPS: dict[str, str] = {
    "Developer, full-stack": "Full-stack",
    "Developer, back-end": "Back-end",
    "Developer, front-end": "Front-end & mobile",
    "Developer, mobile": "Front-end & mobile",
    "Developer, desktop or enterprise applications": "Embedded & other dev",
    "Developer, embedded applications or devices": "Embedded & other dev",
    "Developer, game or graphics": "Embedded & other dev",
    "Developer, QA or test": "Embedded & other dev",
    "Software engineer": "Embedded & other dev",
    "AI/ML engineer": "Data & AI",
    "Data engineer": "Data & AI",
    "Data scientist": "Data & AI",
    "Data scientist or machine learning specialist": "Data & AI",
    "Data or business analyst": "Data & AI",
    "Developer, AI": "Data & AI",
    "DevOps engineer or professional": "DevOps, cloud & SRE",
    "DevOps specialist": "DevOps, cloud & SRE",
    "Cloud infrastructure engineer": "DevOps, cloud & SRE",
    "Site reliability engineer": "DevOps, cloud & SRE",
    "System administrator": "DevOps, cloud & SRE",
    "Cybersecurity or InfoSec professional": "DevOps, cloud & SRE",
    "Architect, software or solutions": "Architect & management",
    "Engineering manager": "Architect & management",
    "Senior executive (C-suite, VP, etc.)": "Architect & management",
    "Founder or entrepreneur": "Architect & management",
    "Product manager": "Architect & management",
    "Project manager": "Architect & management",
}
ROLE_GROUP_ORDER = [
    "Full-stack", "Back-end", "Front-end & mobile", "Data & AI",
    "DevOps, cloud & SRE", "Architect & management", "Embedded & other dev", "Other",
]

# --- Tailles d'organisation -------------------------------------------------
ORG_SIZE_ORDER = [
    "Just me - I am a freelancer, sole proprietor, etc.",
    "Less than 20 employees",
    "20 to 99 employees",
    "100 to 499 employees",
    "500 to 999 employees",
    "1,000 to 4,999 employees",
    "5,000 to 9,999 employees",
    "10,000 or more employees",
]
ORG_SIZE_LABELS = [
    "Freelancer", "< 20", "20-99", "100-499", "500-999",
    "1,000-4,999", "5,000-9,999", "10,000+",
]

STATUS_LABELS: dict[str, str] = {
    "Employed": "employees",
    "Independent contractor, freelancer, or self-employed": "independents",
}
COUNTRY_LABELS: dict[str, str] = {
    "France": "France",
    "Germany": "Germany",
    "United Kingdom of Great Britain and Northern Ireland": "United Kingdom",
    "United States of America": "United States",
    "Spain": "Spain",
    "Italy": "Italy",
    "Netherlands": "Netherlands",
    "Belgium": "Belgium",
    "Switzerland": "Switzerland",
    "Canada": "Canada",
    "Poland": "Poland",
    "India": "India",
}


def build_population(
    raw: pd.DataFrame,
    year: int,
    countries: tuple[str, ...] = config.DEFAULT_COUNTRIES,
    statuses: tuple[str, ...] = config.ACTIVE_STATUSES,
    industry: str | None = None,
) -> pd.DataFrame:
    """Filtre la population de référence et ajoute les colonnes harmonisées et dérivées.

    `industry` (2026 seulement) restreint à un secteur (ex. config.ESN_INDUSTRY).
    """
    code_col, code_values = config.CODERS[year]
    mask = (
        raw["Country"].isin(countries)
        & raw[code_col].isin(code_values)
        & raw["Employment"].isin(statuses)
    )
    if industry is not None and year == 2026:
        mask &= raw["Industry"] == industry
    pop = harmonize.add_harmonised_columns(raw.loc[mask], year)

    exp = pd.to_numeric(pop["WorkExp"], errors="coerce")
    pop["exp_band"] = pd.cut(exp, bins=EXP_BINS, labels=EXP_LABELS)

    role_col = "Role" if year == 2026 else "DevType"
    first_role = pop[role_col].astype("string").str.split(";").str[0]
    groups = first_role.map(ROLE_GROUPS).fillna("Other")
    groups[first_role.isna()] = pd.NA
    pop["role_group"] = pd.Categorical(groups, categories=ROLE_GROUP_ORDER, ordered=True)

    size = pop["OrgSize"].map(dict(zip(ORG_SIZE_ORDER, ORG_SIZE_LABELS)))
    pop["org_size"] = pd.Categorical(size, categories=ORG_SIZE_LABELS, ordered=True)

    if "AIToolCount" in pop.columns:
        cnt = pd.to_numeric(pop["AIToolCount"], errors="coerce")
        pop["ai_tool_count"] = cnt.where(cnt.between(0, 30))
    return pop.reset_index(drop=True)


def population_label(
    year: int,
    countries: tuple[str, ...],
    statuses: tuple[str, ...],
    industry: str | None = None,
) -> str:
    """Ex. « Développeurs en activité (salariés et indépendants) résidant en France »."""
    st = " and ".join(STATUS_LABELS.get(s, s) for s in statuses) or "no status"
    pays = ", ".join(COUNTRY_LABELS.get(c, c) for c in countries) or "no country"
    label = f"Working developers ({st}) living in {pays}"
    if industry is not None and year == 2026:
        label += " · IT services sector (exploratory)"
    return label


# --- Ventilations proposées dans les axes (libellé affiché -> colonne) -------
BREAKDOWNS: dict[str, str] = {
    "Role group": "role_group",
    "Professional experience": "exp_band",
    "Organization size": "org_size",
    "Age": "Age",
    "Status (employee / independent)": "Employment",
    "Individual contributor or manager": "ICorPM",
    "Work setting": "work_setting",
    "Industry": "Industry",
}


# --- Colonnes utiles à l'app (le reste est écarté pour économiser la mémoire) ---
_KEEP_PREFIXES = ("AI", "LLM", "DevIDE", "Learn")
_KEEP_COLUMNS = {
    "Country", "CodeMain", "MainBranch", "Employment", "Role", "DevType", "WorkExp", "OrgSize",
    "Industry", "ICorPM", "WorkSetting", "RemoteWork", "JobSat", "Age", "RoleFunctions", "Education",
    "KnowAgentDelegate", "KnowledgeSourceAI", "Disruption",
}


def useful_columns(raw: pd.DataFrame) -> pd.DataFrame:
    """Garde les colonnes utilisées par l'app (filtres, ventilations, questions IA)."""
    cols = [c for c in raw.columns if c in _KEEP_COLUMNS or c.startswith(_KEEP_PREFIXES)]
    return raw[cols]
