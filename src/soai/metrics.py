"""Calcul des parts avec le bon dénominateur.

Toutes les fonctions renvoient des tableaux qui portent `n` (personnes concernées)
et `base` (personnes ayant répondu à la question) : chaque chiffre affiché peut
ainsi citer sa population. Les groupes de moins de MIN_N répondants sont masqués
et listés dans `table.attrs["masked_groups"]`.
"""
import math

import pandas as pd

from soai import config


def wilson_ci(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Intervalle de confiance de Wilson à 95 % pour une proportion k/n."""
    if n == 0:
        return (math.nan, math.nan)
    p = k / n
    denom = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def answered(df: pd.DataFrame, col: str) -> pd.DataFrame:
    """Lignes ayant répondu à `col` (non-NA)."""
    return df[df[col].notna()]


def explode_multi(s: pd.Series) -> pd.Series:
    """Série de choix multiples « a;b;c » -> une ligne par modalité (index conservé)."""
    return s.dropna().astype(str).str.split(";").explode().str.strip()


def _with_ci(table: pd.DataFrame) -> pd.DataFrame:
    table["share"] = table["n"] / table["base"]
    cis = [wilson_ci(int(k), int(b)) for k, b in zip(table["n"], table["base"])]
    table["ci_low"] = [c[0] for c in cis]
    table["ci_high"] = [c[1] for c in cis]
    return table


def share_single(df: pd.DataFrame, col: str, order=None, exclude=()) -> pd.DataFrame:
    """Parts d'une question à choix unique. Base = répondants (hors modalités exclues)."""
    s = df[col].dropna()
    s = s[~s.isin(exclude)]
    counts = s.value_counts()
    if order is not None:
        counts = counts.reindex([o for o in order if o in counts.index] +
                                [i for i in counts.index if i not in order], fill_value=0)
    table = pd.DataFrame({"answer": counts.index, "n": counts.values.astype(int)})
    table["base"] = int(len(s))
    return _with_ci(table).reset_index(drop=True)


def share_multi(df: pd.DataFrame, col: str, top=None, exclude=()) -> pd.DataFrame:
    """Parts d'une question à choix multiples.

    Base = nombre de PERSONNES ayant répondu (pas le nombre de réponses éclatées) ;
    la somme des parts dépasse donc 100 %.
    """
    s = df[col].dropna()
    base = int(len(s))
    exploded = explode_multi(s)
    exploded = exploded[~exploded.isin(exclude)]
    # une personne compte une fois par modalité
    counts = exploded.reset_index().drop_duplicates().iloc[:, 1].value_counts()
    table = pd.DataFrame({"answer": counts.index, "n": counts.values.astype(int)})
    table["base"] = base
    table = _with_ci(table).sort_values("n", ascending=False)
    if top is not None:
        table = table.head(top)
    return table.reset_index(drop=True)


def _groups(df: pd.DataFrame, by: str) -> list:
    g = df[by]
    if isinstance(g.dtype, pd.CategoricalDtype):
        return [c for c in g.cat.categories if (g == c).any()]
    return sorted(g.dropna().unique(), key=str)


def share_by(df: pd.DataFrame, col: str, by: str, multi: bool = False,
             min_n: int = config.MIN_N, order=None) -> pd.DataFrame:
    """Parts de `col` dans chaque groupe de `by`. Masque les groupes de base < min_n."""
    parts, masked = [], []
    for g in _groups(df, by):
        sub = df[df[by] == g]
        base = int(sub[col].notna().sum())
        if base < min_n:
            masked.append(f"{g} (n = {base})")
            continue
        t = share_multi(sub, col) if multi else share_single(sub, col, order=order)
        t.insert(0, "group", g)
        parts.append(t)
    cols = ["group", "answer", "n", "base", "share", "ci_low", "ci_high"]
    table = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=cols)
    table.attrs["masked_groups"] = masked
    return table


def rate(df: pd.DataFrame, flag_col: str, min_n: int = config.MIN_N) -> dict:
    """Part de True dans une colonne booléenne (NA exclus du dénominateur).

    Si base < min_n, share vaut NaN (chiffre non affichable).
    """
    s = df[flag_col].dropna()
    base, k = int(len(s)), int(s.astype(bool).sum())
    lo, hi = wilson_ci(k, base)
    share = k / base if base >= min_n and base > 0 else math.nan
    return {"share": share, "n": k, "base": base, "ci_low": lo, "ci_high": hi}


def rate_by(df: pd.DataFrame, flag_col: str, by: str, min_n: int = config.MIN_N) -> pd.DataFrame:
    """Taux de `flag_col` par groupe de `by` ; groupes < min_n masqués et listés."""
    rows, masked = [], []
    for g in _groups(df, by):
        r = rate(df[df[by] == g], flag_col, min_n=min_n)
        if r["base"] < min_n:
            masked.append(f"{g} (n = {r['base']})")
            continue
        rows.append({"group": g, **r})
    table = pd.DataFrame(rows, columns=["group", "share", "n", "base", "ci_low", "ci_high"])
    table.attrs["masked_groups"] = masked
    return table


def compare_years(pops: dict[int, pd.DataFrame], flag_col: str, subset: str | None = None) -> pd.DataFrame:
    """Taux de `flag_col` par année. subset="uses_ai" restreint aux utilisateurs d'IA."""
    rows = []
    for year in sorted(pops):
        df = pops[year]
        if subset is not None:
            df = df[df[subset].fillna(False).astype(bool)]
        r = rate(df, flag_col, min_n=0)
        rows.append({"year": year, **r})
    return pd.DataFrame(rows, columns=["year", "share", "n", "base", "ci_low", "ci_high"])
