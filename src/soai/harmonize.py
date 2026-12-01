"""Harmonisation 2025 <-> 2026 : colonnes comparables d'une année à l'autre.

Chaque règle est écrite dans HARMONISATION.md. Règle générale : même population,
même sous-groupe de répondants, modalités regroupées explicitement.
"""
import pandas as pd

from soai import config

# --- Avis sur l'IA en 3 classes ---------------------------------------------
SENTIMENT_COLUMN = {2025: "AISent", 2026: "AISentiment"}
SENTIMENT_MAP: dict[int, dict[str, str]] = {
    2025: {
        "Very favorable": "Favorable",
        "Favorable": "Favorable",
        "Indifferent": "Neutral",
        "Unfavorable": "Unfavorable",
        "Very unfavorable": "Unfavorable",
        # "Unsure" -> exclu (NA)
    },
    2026: {
        "Very favorable": "Favorable",
        "Somewhat favorable": "Favorable",
        "Neutral": "Neutral",
        "Somewhat unfavorable": "Unfavorable",
        "Very unfavorable": "Unfavorable",
        # "Not sure" -> exclu (NA)
    },
}
SENTIMENT_ORDER = ["Favorable", "Neutral", "Unfavorable"]

# --- Capacité perçue sur les tâches complexes (libellés identiques 2025/2026)
COMPLEX_POSITIVE: tuple[str, ...] = (
    "Good, but not great at handling complex tasks",
    "Very well at handling complex tasks",
)
COMPLEX_EXCLUDE: str = "I don't use AI tools for complex tasks / I don't know"

# --- Fournisseurs de LLM : modèles 2025 -> fournisseurs 2026 -----------------
LLM_VENDOR_MAP_2025: dict[str, str | None] = {
    "openAI GPT (chatbot models)": "OpenAI",
    "openAI Reasoning models": "OpenAI",
    "openAI Image generating models": "OpenAI",
    "Anthropic: Claude Sonnet": "Anthropic",
    "Gemini (Flash general purpose models)": "Google AI",
    "Gemini (Pro Reasoning models)": "Google AI",
    "Mistral AI models": "Mistral AI",
    "DeepSeek (R- Reasoning models)": "DeepSeek",
    "DeepSeek (V- General purpose models)": "DeepSeek",
    "Meta Llama (all models)": "Meta AI",
    "X Grok models": "xAI",
    "Alibaba Cloud Qwen models": "Alibaba Qwen",
    "Microsoft Phi-4 models": "Microsoft",
    "Perplexity Sonar models": None,   # absent de la liste 2026
    "Cohere: Command A": None,         # absent de la liste 2026
}


def uses_ai(df: pd.DataFrame, year: int) -> pd.Series:
    """Utilise au moins un outil d'IA (True/False), NA si la question est sans réponse.

    2025 : AISelect commence par « Yes » (fréquence d'usage).
    2026 : AISelect (types d'outils) ne contient pas « I don’t use AI tools ».
    """
    s = df["AISelect"].astype("string")
    if year == 2025:
        out = s.str.startswith("Yes")
    elif year == 2026:
        out = ~s.str.contains(config.NO_AI_2026, regex=False)
    else:
        raise ValueError(f"Année non gérée : {year}")
    out = out.astype("boolean")
    out[s.isna()] = pd.NA  # non-réponse : exclue du dénominateur
    return out


def ai_complex_pos(df: pd.DataFrame) -> pd.Series:
    """Juge l'IA « bonne » ou « très bonne » sur les tâches complexes.

    NA si non-réponse ou « je ne sais pas » (exclu du dénominateur).
    """
    s = df["AIComplex"]
    out = s.isin(COMPLEX_POSITIVE).astype("boolean")
    out[s.isna() | (s == COMPLEX_EXCLUDE)] = pd.NA
    return out


def sentiment_3(df: pd.DataFrame, year: int) -> pd.Series:
    """Avis sur l'IA en 3 classes françaises (NA si non-réponse ou « pas sûr »)."""
    return df[SENTIMENT_COLUMN[year]].map(SENTIMENT_MAP[year])


def add_harmonised_columns(df: pd.DataFrame, year: int) -> pd.DataFrame:
    """Ajoute les colonnes comparables : year, uses_ai, ai_sentiment_3, ai_favorable,
    ai_complex_pos, job_sat, work_setting."""
    out = df.copy()
    out["year"] = year
    out["uses_ai"] = uses_ai(out, year)
    out["ai_sentiment_3"] = sentiment_3(out, year)
    fav = (out["ai_sentiment_3"] == "Favorable").astype("boolean")
    fav[out["ai_sentiment_3"].isna()] = pd.NA
    out["ai_favorable"] = fav
    out["ai_complex_pos"] = ai_complex_pos(out)
    out["job_sat"] = pd.to_numeric(out["JobSat"], errors="coerce")
    out["work_setting"] = out["RemoteWork" if year == 2025 else "WorkSetting"]
    return out


def vendors_2025(models: pd.Series) -> pd.Series:
    """AIModelsHaveWorkedWith (2025, modèles) -> fournisseurs dédoublonnés « a;b ».

    NA si la personne n'a pas répondu ou n'a cité que des modèles exclus.
    """
    def _one(cell):
        if pd.isna(cell):
            return pd.NA
        vendors = []
        for m in str(cell).split(";"):
            v = LLM_VENDOR_MAP_2025.get(m)
            if v and v not in vendors:
                vendors.append(v)
        return ";".join(vendors) if vendors else pd.NA

    return models.map(_one)
