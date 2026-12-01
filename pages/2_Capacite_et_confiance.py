"""Axe 2 · Capacité, confiance et qualité (M2) : page en construction, remplie sur la branche axis-2."""
import streamlit as st

import ui  # noqa: F401
from ui import cache, components, state

st.set_page_config(page_title="Axe 2 · Capacité, confiance et qualité", layout="wide")
f = state.sidebar_filters()
pop26 = cache.get_population(2026, f["countries"], f["statuses"], f["industry"])

st.title("Axe 2 · Capacité, confiance et qualité")
components.arbitrage_box(2, "en construction (branche axis-2).")
components.population_banner(pop26, 2026, f["label_2026"])
st.warning("Page en construction : le contenu arrive avec la branche `axis-2`.")
components.limits_box()
