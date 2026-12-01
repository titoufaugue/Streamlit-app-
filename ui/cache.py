"""Cache Streamlit autour de la logique pure. Seul fichier qui utilise les décorateurs de cache.

- get_raw : @st.cache_resource, un seul exemplaire partagé, sans copie (la table brute n'est jamais modifiée :
  build_population travaille sur une copie). On garde seulement les colonnes utiles pour limiter la mémoire.
- get_population : @st.cache_data, une copie par appel (la page peut la modifier sans risque).
Les arguments sont hashables (tuples) pour que le cache fonctionne.
"""
import pandas as pd
import streamlit as st

from soai import data, population


@st.cache_resource(show_spinner="Chargement des données (le premier lancement télécharge ~260 Mo)…")
def get_raw(year: int) -> pd.DataFrame:
    return population.useful_columns(data.load_survey(year))


@st.cache_data(show_spinner=False)
def get_population(year: int, countries: tuple, statuses: tuple, industry: str | None = None) -> pd.DataFrame:
    """Population filtrée. `industry` est ignoré pour 2025 (pas de catégorie ESN équivalente)."""
    return population.build_population(get_raw(year), year, tuple(countries), tuple(statuses),
                                       industry if year == 2026 else None)
