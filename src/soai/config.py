"""Constantes communes : chemins, URLs, population, libellés, couleurs.

Toute valeur partagée par plusieurs modules vit ici, pour qu'une modification
en direct (ex. MIN_N, couleur d'accent) tienne en une ligne.
"""
from pathlib import Path

# --- Chemins -----------------------------------------------------------------
ROOT: Path = Path(__file__).resolve().parents[2]
DATA_RAW: Path = ROOT / "data" / "raw"
DATA_PROCESSED: Path = ROOT / "data" / "processed"

# --- Sources (Git LFS : toujours media.githubusercontent.com, jamais "raw") ---
_BASE = "https://media.githubusercontent.com/media/StackExchange/Survey/main/packages/archive"
URLS: dict[int, str] = {
    2026: f"{_BASE}/2026/survey_results_public.csv",
    2025: f"{_BASE}/2025/results.csv",
}
SCHEMA_URLS: dict[int, str] = {
    2026: f"{_BASE}/2026/survey_results_schema.csv",
    2025: f"{_BASE}/2025/schema.csv",
}
YEARS = (2025, 2026)
CURRENT_YEAR = 2026

# --- Population de référence -------------------------------------------------
MIN_N = 30
DEFAULT_COUNTRIES = ("France",)
ACTIVE_STATUSES = ("Employed", "Independent contractor, freelancer, or self-employed")
CODERS = {
    2026: ("CodeMain", ("I create code as a primary part of my job", "I create code occasionally")),
    2025: ("MainBranch", (
        "I am a developer by profession",
        "I am not primarily a developer, but I write code sometimes as part of my work/studies",
    )),
}
# Secteur des ESN dans la question Industry (2026) : sert au « zoom ESN »
ESN_INDUSTRY = "IT services, consulting, systems integration, or managed services"

# Attention : apostrophe typographique U+2019 dans la modalité 2026
NO_AI_2026 = "I don’t use AI tools"

# --- Textes de traçabilité ---------------------------------------------------
SOURCE = "Stack Overflow Developer Survey"
VOLUNTEER_NOTE = (
    "répondants volontaires d'un sondage en ligne, "
    "non représentatifs de l'ensemble des développeurs"
)

# --- Couleurs : gris pour le contexte, une seule couleur vive pour l'élément clé
GREY = "#B8B8B8"
DARK = "#4A4A4A"
ACCENT = "#C8102E"
ACCENT_2025 = "#7A7A7A"
