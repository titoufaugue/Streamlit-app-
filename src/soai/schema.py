"""Libellés exacts des questions, lus dans le fichier schéma de chaque année."""
import html
import re
from functools import lru_cache

import pandas as pd

from soai import data

_TAGS = re.compile(r"<[^>]+>")


def _clean(text: object) -> str:
    if pd.isna(text):
        return ""
    return _TAGS.sub("", html.unescape(str(text))).strip()


@lru_cache(maxsize=None)
def load_schema(year: int) -> pd.DataFrame:
    """Schéma de `year`, téléchargé si besoin. Colonnes normalisées en minuscules."""
    path = data.schema_path(year)
    if not path.exists():
        data.download(year)
    df = pd.read_csv(path, encoding="utf-8-sig")
    df.columns = [c.lower() for c in df.columns]
    return df


def question_text(column: str, year: int = 2026) -> str:
    """Libellé nettoyé de la question qui a produit `column` (+ sous-question si matrice).

    2026 : une ligne par colonne (champ `column`).
    2025 : une ligne par question (champ `qname`) ; on retire le suffixe des
    colonnes dérivées (ex. LanguageHaveWorkedWith -> Language) si besoin.
    """
    sch = load_schema(year)
    key = "column" if "column" in sch.columns else "qname"
    row = sch[sch[key] == column]
    if row.empty and key == "qname":
        for suffix in ("HaveWorkedWith", "WantToWorkWith", "Admired"):
            if column.endswith(suffix):
                row = sch[sch["qname"] == column[: -len(suffix)]]
                break
    if row.empty:
        return column
    r = row.iloc[0]
    text = _clean(r.get("question"))
    sub = _clean(r.get("sub")) if "sub" in sch.columns else ""
    return f"{text} — {sub}" if sub and sub != "NA" else text
