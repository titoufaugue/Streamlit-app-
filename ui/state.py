"""Filtres globaux (barre latérale) gardés dans st.session_state, partagés par toutes les pages.

Patron `filters_version` : chaque widget a une clé qui contient un numéro de version.
« Réinitialiser » remet les valeurs par défaut et augmente le numéro : Streamlit recrée
alors les widgets avec leurs valeurs par défaut.
"""
import streamlit as st

from soai import config, population

COUNTRY_CHOICES = [
    "France", "Germany", "United Kingdom of Great Britain and Northern Ireland",
    "United States of America", "Spain", "Italy", "Netherlands", "Belgium",
    "Switzerland", "Canada", "Poland", "India",
]
INDUSTRY_CHOICES = {"Tous les secteurs": None, "ESN uniquement (exploratoire)": config.ESN_INDUSTRY}

DEFAULTS = {
    "countries": config.DEFAULT_COUNTRIES,
    "statuses": config.ACTIVE_STATUSES,
    "industry": None,
    "compare_2025": True,
}


def init_state() -> None:
    for k, v in DEFAULTS.items():
        st.session_state.setdefault(k, v)
    st.session_state.setdefault("filters_version", 0)


def reset_filters() -> None:
    for k, v in DEFAULTS.items():
        st.session_state[k] = v
    st.session_state["filters_version"] += 1


def _label(code: str) -> str:
    return population.COUNTRY_LABELS.get(code, code)


def sidebar_filters() -> dict:
    """Affiche les filtres globaux et renvoie {countries, statuses, industry, compare_2025, label_2026, label_2025}."""
    init_state()
    v = st.session_state["filters_version"]
    with st.sidebar:
        st.header("Population")
        countries = st.multiselect(
            "Pays de résidence", COUNTRY_CHOICES, default=list(st.session_state["countries"]),
            format_func=_label, key=f"countries_{v}",
            help="France par défaut. Ajoutez des pays pour un benchmark.")
        statuses = st.multiselect(
            "Statut", list(config.ACTIVE_STATUSES), default=list(st.session_state["statuses"]),
            format_func=lambda s: population.STATUS_LABELS[s].capitalize(), key=f"statuses_{v}")
        inv = {val: k for k, val in INDUSTRY_CHOICES.items()}
        ind_label = st.radio(
            "Secteur (2026)", list(INDUSTRY_CHOICES),
            index=list(INDUSTRY_CHOICES).index(inv[st.session_state["industry"]]), key=f"industry_{v}",
            help="Zoom ESN exploratoire : petits effectifs, pas d'équivalent en 2025.")
        compare = st.checkbox("Comparer avec 2025 (harmonisé)", value=st.session_state["compare_2025"],
                              key=f"compare_{v}")
        if st.button("Réinitialiser les filtres", width="stretch"):
            reset_filters()
            st.rerun()
        st.caption(f"Groupes de moins de {config.MIN_N} répondants masqués.")

    if not countries:
        st.sidebar.warning("Aucun pays choisi : retour à la France.")
        countries = list(config.DEFAULT_COUNTRIES)
    if not statuses:
        st.sidebar.warning("Aucun statut choisi : retour aux deux statuts.")
        statuses = list(config.ACTIVE_STATUSES)

    st.session_state["countries"] = tuple(countries)
    st.session_state["statuses"] = tuple(statuses)
    st.session_state["industry"] = INDUSTRY_CHOICES[ind_label]
    st.session_state["compare_2025"] = compare

    c, s, i = tuple(countries), tuple(statuses), INDUSTRY_CHOICES[ind_label]
    return {
        "countries": c, "statuses": s, "industry": i, "compare_2025": compare,
        "label_2026": population.population_label(2026, c, s, i),
        "label_2025": population.population_label(2025, c, s),
    }
