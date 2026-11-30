"""Dashboard principal (version 0 : vérifie que les données se chargent).

Le vrai dashboard (message pour Claire, KPI, 3 figures) arrive avec core/app-dashboard.
"""
import streamlit as st

from soai import config, data

st.set_page_config(page_title="IA & développeurs en France", layout="wide")
st.title("Stack Overflow 2026 × IA : application en construction")

for year in config.YEARS:
    df = data.load_survey(year)
    fr = int((df["Country"] == "France").sum())
    st.write(f"**{year}** : {len(df):,} répondants dans le monde, dont {fr:,} résidant en France.")

st.caption(f"Source : {config.SOURCE} 2025 et 2026 · {config.VOLUNTEER_NOTE}")
