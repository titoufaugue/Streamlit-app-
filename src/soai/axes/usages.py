"""Axe 3 · Usages et tâches (M3) : arbitrage 3, sur quelles 3 à 5 tâches pousser l'IA ?

Matrice « 19 tâches × 5 statuts » (AIWork…), taux de délégation (KnowAgentDelegate
parmi ceux qui font la tâche, RoleFunctions) et utilité/satisfaction par phase.
"""
import pandas as pd

from soai import config, metrics

STATUS_COLUMNS: dict[str, str] = {
    "AIWorkCurrentlyUse": "Already use it",
    "AIWorkExpectMore": "Want more",
    "AIWorkExpectLess": "Want less",
    "AIWorkDoNotPlanToUse": "Do not plan to use",
    "AIWorkNotInWorkflow": "Not part of their work",
}
TASK_FR: dict[str, str] = {
    "Generating code in a familiar area": "Code in a familiar area",
    "Generating code in an unfamiliar area": "Code in an unfamiliar area",
    "Debugging, troubleshooting, or refactoring code": "Debugging and refactoring",
    "Writing or improving tests": "Writing tests",
    "Writing documentation, comments, or knowledge base content": "Documentation",
    "Answering straightforward technical questions": "Simple technical questions",
    "Answering complex or ambiguous technical questions": "Complex technical questions",
    "Architecture or technical design exploration": "Architecture exploration",
    "Understanding or onboarding to a new codebase": "Onboarding to a codebase",
    "Searching, summarizing, or interpreting internal knowledge": "Searching internal docs",
    "Reviewing code, pull requests, or design decisions": "Code review",
    "Analyzing data, logs, metrics, or query results": "Analyzing logs and data",
    "Finding or fixing security issues": "Security (finding, fixing)",
    "Product, UX, or visual design": "Product / UX design",
    "Creating or configuring development/test environments": "Dev/test environments",
    "Writing tickets, requirements, plans, or project updates": "Tickets, specs, plans",
    "Writing emails, messages, summaries, or other communication": "Emails and communication",
    "Generating visual, audio, or multimedia elements": "Multimedia content",
    "Deploying, operating, or troubleshooting production systems": "Production (deploying, operating)",
}
FUNCTION_FR: dict[str, str] = {
    "Writing, editing, or generating code": "Writing code",
    "Debugging or troubleshooting": "Debugging",
    "Writing or maintaining tests": "Writing tests",
    "Writing or updating documentation": "Documenting",
    "Reviewing code, pull requests, or technical changes": "Reviewing code",
    "Making technical design or architecture decisions": "Architecture decisions",
    "Investigating an incident, outage, or production issue": "Investigating incidents",
    "Planning, scoping, or estimating work": "Planning, estimating",
    "Finding or fixing security, privacy, or compliance issues": "Security and compliance",
    "Onboarding to a new project, tool, system, or codebase": "Onboarding to a project",
    "Answering questions from teammates, customers, users, or stakeholders": "Answering questions",
    "Changing production code, systems, or infrastructure": "Changing production",
    "Maintaining dependencies, packages, or development environments": "Maintaining dependencies",
    "Analyzing data, reports, or business metrics": "Analyzing data",
    "Monitoring systems, logs, metrics, or alerts": "Monitoring systems",
    "Deploying or releasing software": "Deploying",
    "Coordinating work across teams or functions": "Coordinating teams",
}
PHASES: dict[int, str] = {   # sous-questions du schéma (colonne `sub`) pour AIImpact_i / AISat_i
    1: "Design", 2: "Implementation", 3: "Review", 4: "Debugging / refactoring",
    5: "Documentation", 6: "Architecture exploration", 7: "Communication",
}
USEFUL = ("Useful", "Very useful")
NOT_APPLICABLE = "Not applicable"
IMPROVED = ("Somewhat improved", "Greatly improved")
DECREASED = ("Somewhat decreased", "Greatly decreased")


def matrix_respondents(pop: pd.DataFrame) -> pd.DataFrame:
    """Personnes ayant répondu à au moins une colonne de la matrice des tâches (base commune)."""
    return pop[pop[list(STATUS_COLUMNS)].notna().any(axis=1)]


def task_matrix(pop: pd.DataFrame) -> pd.DataFrame:
    """Tâche × statut : n, base (répondants à la matrice), part. Une ligne par couple."""
    resp = matrix_respondents(pop)
    base = int(len(resp))
    rows = []
    for col, status in STATUS_COLUMNS.items():
        counts = metrics.explode_multi(resp[col]).value_counts()
        for task in TASK_FR:
            rows.append({"task": task, "status": status, "n": int(counts.get(task, 0)), "base": base})
    t = pd.DataFrame(rows)
    t["share"] = t["n"] / t["base"]
    t["label"] = t["task"].map(TASK_FR)
    return t


def deployment_map(pop: pd.DataFrame) -> pd.DataFrame:
    """Une ligne par tâche : part qui l'utilisent déjà (x), qui en veulent plus (y), qui la refusent."""
    m = task_matrix(pop)
    pv = m.pivot_table(index=["task", "label"], columns="status", values="share").reset_index()
    pv = pv.rename(columns={"Already use it": "current", "Want more": "more",
                            "Do not plan to use": "refuse", "Want less": "less",
                            "Not part of their work": "not_in_workflow"})
    pv["base"] = int(m["base"].iloc[0])
    pv["potential"] = pv["current"] + pv["more"]
    return pv.sort_values("potential", ascending=False).reset_index(drop=True)


def shortlist(pop: pd.DataFrame, k: int = 5) -> pd.DataFrame:
    """Les k tâches au plus fort potentiel (déjà utilisées + voulues en plus), hors tâches refusées en majorité."""
    d = deployment_map(pop)
    d = d[d["refuse"] < d["current"]]
    return d.head(k).reset_index(drop=True)


def delegation_rate(pop: pd.DataFrame, by: str | None = None, min_n: int = config.MIN_N) -> pd.DataFrame:
    """Taux de délégation = délèguent la tâche (KnowAgentDelegate) PARMI ceux qui la font (RoleFunctions).

    Dénominateur juste : on ne compte pas comme « non délégant » quelqu'un qui ne fait pas la tâche.
    Base = personnes qui font la tâche ET ont répondu à KnowAgentDelegate. Tâches < min_n masquées.
    """
    df = pop[pop["KnowAgentDelegate"].notna() & pop["RoleFunctions"].notna()]
    groups = [None] if by is None else [g for g in df[by].dropna().unique()]
    rows, masked = [], []
    for g in groups:
        sub = df if g is None else df[df[by] == g]
        does = sub["RoleFunctions"].str.split(";")
        dele = sub["KnowAgentDelegate"].str.split(";")
        for task, fr in FUNCTION_FR.items():
            mask = does.map(lambda xs, t=task: t in xs)
            base = int(mask.sum())
            name = fr if g is None else f"{g} · {fr}"
            if base < min_n:
                masked.append(f"{name} (n = {base})")
                continue
            k = int(dele[mask].map(lambda xs, t=task: t in xs).sum())
            lo, hi = metrics.wilson_ci(k, base)
            rows.append({"group": g, "task": task, "label": fr, "n": k, "base": base,
                         "share": k / base, "ci_low": lo, "ci_high": hi})
    t = pd.DataFrame(rows).sort_values("share", ascending=False).reset_index(drop=True)
    t.attrs["masked_groups"] = masked
    return t


def _phase_table(pop: pd.DataFrame, prefix: str, positive: tuple, negative: tuple,
                 exclude: tuple = ()) -> pd.DataFrame:
    rows = []
    for i, phase in PHASES.items():
        s = pop[f"{prefix}_{i}"].dropna()
        s = s[~s.isin(exclude)]
        base = int(len(s))
        pos, neg = int(s.isin(positive).sum()), int(s.isin(negative).sum())
        lo, hi = metrics.wilson_ci(pos, base)
        rows.append({"phase": phase, "n": pos, "base": base, "share": pos / base if base else float("nan"),
                     "negative": neg / base if base else float("nan"), "ci_low": lo, "ci_high": hi})
    return pd.DataFrame(rows)


def phase_usefulness(pop: pd.DataFrame) -> pd.DataFrame:
    """Part qui juge l'IA utile ou très utile par phase (AIImpact_i), hors « Not applicable »."""
    return _phase_table(pop, "AIImpact", USEFUL, ("More impractical than useful, not useful",), (NOT_APPLICABLE,))


def phase_satisfaction(pop: pd.DataFrame) -> pd.DataFrame:
    """Part dont la satisfaction a augmenté (et diminué) avec l'IA, par phase (AISat_i)."""
    return _phase_table(pop, "AISat", IMPROVED, DECREASED)


def usefulness_vs_satisfaction(pop: pd.DataFrame) -> pd.DataFrame:
    """Table appariée par phase : utilité (x) et satisfaction en hausse (y)."""
    u = phase_usefulness(pop)[["phase", "share", "base"]].rename(columns={"share": "useful", "base": "base_u"})
    s = phase_satisfaction(pop)[["phase", "share", "negative", "base"]].rename(
        columns={"share": "improved", "negative": "decreased", "base": "base_s"})
    t = u.merge(s, on="phase")
    t["base"] = t[["base_u", "base_s"]].min(axis=1)
    return t
