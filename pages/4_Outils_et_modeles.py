"""Axe 4 · Outils, modèles et souveraineté (M4) : arbitrage 4, un outil pour tous ou principal + option européenne ?"""
import streamlit as st

import ui  # noqa: F401
from soai import charts, config, population
from soai.axes import tools as ax
from ui import cache, components, state

st.set_page_config(page_title="Axe 4 · Outils", layout="wide")
f = state.sidebar_filters()
pop26 = cache.get_population(2026, f["countries"], f["statuses"], f["industry"])
pop25 = (cache.get_population(2025, f["countries"], f["statuses"])
         if f["compare_2025"] and f["industry"] is None else None)
lab = f["label_2026"]
v = st.session_state["filters_version"]

st.title("Un outil principal plébiscité, et une option française crédible : Mistral AI est deux fois plus utilisé par les répondants français qu'allemands")
components.arbitrage_box(
    4, "option B : un assistant principal (le plus utilisé et le plus admiré) et Mistral AI comme option européenne "
       "pour les clients publics et bancaires : sa base d'utilisateurs français dépasse le seuil et ils l'apprécient.")
components.population_banner(pop26, 2026, lab)

# --- Filtres propres -------------------------------------------------------------
c1, c2 = st.columns(2)
category = c1.selectbox("Catégorie d'outils", list(ax.CATEGORIES), key=f"ax4_cat_{v}")
metric = c2.radio("Métrique (figure 2)", list(ax.METRICS_FR), format_func=ax.METRICS_FR.get,
                  horizontal=True, key=f"ax4_metric_{v}")

# --- F1 : usage x admiration ------------------------------------------------------
st.subheader(f"1 · {category} : utilisés ET appréciés ?")
t1 = ax.usage_vs_admiration(pop26, category)
if t1.empty:
    st.warning(f"Aucun outil de cette catégorie n'atteint {config.MIN_N} utilisateurs : pas de taux d'admiration "
               "affichable. Voir la liste des outils masqués ci-dessous.")
else:
    leader = t1.sort_values("usage", ascending=False).iloc[0]
    hl = [leader["answer"]] + [e for e in ax.EUROPEAN if e in set(t1["answer"])]
    fig = charts.scatter_claim(
        t1, "usage", "admiration", "answer",
        f"{leader['answer']} est à la fois le plus utilisé ({leader['usage']:.0%}) et parmi les plus admirés "
        f"({leader['admiration']:.0%})",
        charts.source_note(2026, lab, int(t1["base_q"].iloc[0]),
                           f"{ax.CATEGORIES[category]['used']} ; admiration = veulent continuer parmi les utilisateurs"),
        highlight=hl, xlabel="Part des répondants qui l'utilisent", ylabel="Taux d'admiration (parmi ses utilisateurs)")
    components.show_figure(fig, f"Taille des points = nombre d'utilisateurs. Outils de moins de {config.MIN_N} "
                                "utilisateurs exclus du calcul d'admiration.")
components.masked_groups_notice(t1.attrs.get("masked_groups", []), config.MIN_N)

# --- F2 : usage, intention ou admiration ------------------------------------------
st.subheader(f"2 · {ax.METRICS_FR[metric]} : le classement")
if metric == "admired":
    t2 = ax.admiration_rate(pop26, category)
    note_extra = "parmi les utilisateurs de chaque outil"
else:
    t2 = ax.tool_usage(pop26, category, metric, top=12)
    note_extra = f"{ax.CATEGORIES[category][metric]}, choix multiples"
if len(t2):
    t2["label"] = t2["answer"] + ((" (n = " + t2["base"].astype(str) + ")") if metric == "admired" else "")
    eu = [x for x in t2["label"] if x.startswith(ax.EUROPEAN)]
    fig = charts.barh_claim(
        t2, "label", "share", f"{ax.METRICS_FR[metric]} : {t2['answer'].iloc[0]} en tête"
        + (f", option européenne en rouge" if eu else ""),
        charts.source_note(2026, lab, int(t2["base"].max()), note_extra), highlight=eu or [t2["label"].iloc[0]])
    components.show_figure(fig)
if category == "Fournisseurs de LLM":
    ti = ax.intention_table(pop26, category)
    ti["label"] = ti["answer"]
    fig = charts.dumbbell(
        ti, "label", "used", "want",
        "Mistral AI est le 2e fournisseur que les répondants veulent utiliser, devant OpenAI",
        charts.source_note(2026, lab, f"{int(ti['base_used'].max())} (usage), {int(ti['base_want'].max())} (intention)",
                           "LLMHaveWorkedWith / LLMWantToWorkWith"),
        "Utilisé", "Voulu pour la suite")
    components.show_figure(fig)

# --- F3 : benchmark pays, accent Mistral AI ----------------------------------------
st.subheader("3 · Benchmark : la France, terrain naturel de Mistral AI")
bench = st.multiselect("Pays comparés", state.COUNTRY_CHOICES,
                       default=["France", "Germany", "United Kingdom of Great Britain and Northern Ireland",
                                "United States of America"],
                       format_func=lambda c: population.COUNTRY_LABELS.get(c, c), key=f"ax4_bench_{v}")
vendor = st.selectbox("Fournisseur mis en avant", ["Mistral AI", "Anthropic", "OpenAI", "Google AI", "DeepSeek"],
                      key=f"ax4_vendor_{v}")
if bench:
    tb = ax.vendor_benchmark(cache.get_raw(2026), tuple(bench), f["statuses"])
    tv = tb[tb["answer"] == vendor].copy()
    tv["label"] = tv["country"] + " (n = " + tv["base"].astype(str) + ")"
    if len(tv):
        fr = tv[tv["group"] == "France"]
        fig = charts.barh_claim(
            tv, "label", "share", f"Part des répondants qui utilisent {vendor}, par pays",
            charts.source_note(2026, "Développeurs en activité, pays choisis", int(tv["base"].sum()), "LLMHaveWorkedWith"),
            highlight=list(fr["label"]))
        components.show_figure(fig)
    components.masked_groups_notice(tb.attrs.get("masked_groups", []), config.MIN_N)

# --- F4 : changements d'outil ---------------------------------------------------------
st.subheader("4 · Pourquoi on change d'outil : la qualité d'abord, l'organisation ensuite")
t4 = ax.switch_reasons(pop26)
changed = 1 - t4[t4["answer"].isin(["No", "Not applicable — I do not use AI tools for work"])]["share"].sum()
fig = charts.barh_claim(
    t4, "label", "share", f"{changed:.0%} ont déjà changé d'outil d'IA, d'abord pour la qualité des réponses",
    charts.source_note(2026, lab, int(t4["base"].iloc[0]), "AIToolSwitch"),
    highlight=["Oui : meilleure qualité des réponses", "Oui : demandé par l'organisation"])
components.show_figure(fig, "Implication : référencer un outil n'empêche pas de changer ; prévoir une clause de "
                            "révision et un second outil limite la dépendance à un fournisseur.")

# --- Comparaison 2025 ------------------------------------------------------------------
st.subheader("5 · Fournisseurs de LLM, 2025 → 2026")
if pop25 is not None:
    tc = ax.vendor_compare(pop25, pop26)
    fig = charts.dumbbell(
        tc, "answer", "y2025", "y2026", "Anthropic dépasse OpenAI ; Mistral AI garde sa place (~30 %)",
        charts.source_note("2025 et 2026", lab, f"{int(tc['n2025'].iloc[0])} (2025), {int(tc['n2026'].iloc[0])} (2026)",
                           "2025 : modèles regroupés par fournisseur (HARMONISATION.md)"),
        "2025", "2026")
    components.show_figure(fig, "Réserve : 2025 demande des modèles « pour le développement », 2026 des fournisseurs "
                                "« pour les outils d'IA au travail ». Perplexity et Cohere (absents en 2026) sont exclus.")
else:
    st.info("Comparaison 2025 désactivée (case décochée ou zoom ESN actif).")

components.explore_block(pop26, {
    "Assistants de code utilisés": ("AICodeAgentHaveWorkedWith", True),
    "Fournisseurs de LLM utilisés": ("LLMHaveWorkedWith", True),
    "Fournisseurs de LLM voulus": ("LLMWantToWorkWith", True),
    "Changement d'outil": ("AIToolSwitch", False),
}, lab, "ax4", labels=ax.SWITCH_FR)

components.question_expander(["AICodeAgentHaveWorkedWith", "AICodeAgentAdmired", "LLMHaveWorkedWith",
                              "LLMWantToWorkWith", "LLMAdmired", "AIToolSwitch", "DevIDEHaveWorkedWith"])
if pop25 is not None:
    components.question_expander(["AIModelsHaveWorkedWith"], year=2025)
components.limits_box()
