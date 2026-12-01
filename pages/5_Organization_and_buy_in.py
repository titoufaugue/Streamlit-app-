"""Axe 5 · Organisation, adhésion et formation (M5) : arbitrage 5, charte seule ou charte + pairs + référents ?"""
import streamlit as st

import ui  # noqa: F401
from soai import charts, config, harmonize, population
from soai.axes import organisation as ax
from ui import cache, components, state

st.set_page_config(page_title="Axe 5 · Organisation", layout="wide")
f = state.sidebar_filters()
pop26 = cache.get_population(2026, f["countries"], f["statuses"], f["industry"])
pop25 = (cache.get_population(2025, f["countries"], f["statuses"])
         if f["compare_2025"] and f["industry"] is None else None)
lab = f["label_2026"]
v = st.session_state["filters_version"]

st.title("L'avis favorable recule dans les 4 pays étudiés et l'encadrement seul n'y change rien : les répondants apprennent l'IA d'abord par leurs collègues")
components.arbitrage_box(
    5, "option B : une charte ne suffit pas (l'avis favorable varie peu selon l'encadrement) ; la formation "
       "par les pairs est le premier canal d'apprentissage, d'où des référents IA par agence.")
components.population_banner(pop26, 2026, lab)

# --- Filtres propres -------------------------------------------------------
c1, c2 = st.columns(2)
dims = {k: val for k, val in population.BREAKDOWNS.items() if val in ("org_size", "Industry", "role_group", "exp_band")}
dim_label = c1.selectbox("Ventiler l'encadrement par", list(dims), index=list(dims.values()).index("org_size"),
                         key=f"ax5_dim_{v}")
gov_choices = {lbl: en for en, lbl in ax.AIUSE_FR.items() if en != "Not sure"}
gov_hl = c2.selectbox("Mode d'encadrement mis en avant", list(gov_choices), key=f"ax5_gov_{v}")

# --- F1 : modes d'encadrement ---------------------------------------------------
st.subheader("1 · Comment les organisations encadrent l'IA")
t1 = ax.governance_by(pop26, dims[dim_label])
if len(t1):
    bases = t1.groupby("group")["base"].first()
    t1["group_n"] = [f"{g} (n = {bases[g]})" for g in t1["group"]]
    fig = charts.stacked_100(
        t1, "group_n", "label", "share", f"« {gov_hl} » selon « {dim_label.lower()} »",
        charts.source_note(2026, lab, int(bases.sum()), "AIUse, hors « ne sait pas »"),
        order=[x for x in ax.AIUSE_FR.values() if x != "Ne sait pas"], highlight=gov_hl)
    components.show_figure(fig)
components.masked_groups_notice(t1.attrs.get("masked_groups", []), config.MIN_N)
tg = ax.governance(pop26)
libre = tg[tg["answer"] == "AI use is mostly optional and left up to individuals"]["share"].iloc[0]
cadre = tg[tg["answer"].str.startswith("My organization provides approved")]["share"].iloc[0]
st.caption(f"Ensemble : {libre:.0%} « laissé libre à chacun », {cadre:.0%} « outils approuvés + consignes » "
           f"(n = {int(tg['base'].iloc[0])}).")

# --- F2 : l'avis recule (utilisateurs), partout --------------------------------------
st.subheader("2 · L'avis favorable recule chez les utilisateurs, et pas seulement en France")
if pop25 is not None:
    c1, c2 = st.columns(2)
    with c1:
        users_only = st.toggle("Comparer les seuls utilisateurs (harmonisé)", value=True, key=f"ax5_users_{v}")
        tc = ax.favorable_compare(pop25, pop26, users_only)
        fig = charts.compare_bars(
            tc, "Chez les utilisateurs, l'avis favorable passe de 72 % à 57 %" if users_only
            else "Sans restriction, l'avis paraît stable : c'est trompeur",
            charts.source_note("2025 et 2026", lab, f"{int(tc['base'].iloc[0])} (2025), {int(tc['base'].iloc[1])} (2026)",
                               "ai_sentiment_3 " + ("utilisateurs (HARMONISATION.md)" if users_only else "NON restreint")))
        components.show_figure(fig)
        if not users_only:
            st.warning("En 2026, la question n'est quasiment posée qu'aux utilisateurs ; en 2025, les non-utilisateurs "
                       "(moins favorables) répondaient aussi. Sans restriction, on compare des publics différents.")
    with c2:
        tb = ax.sentiment_benchmark(cache.get_raw(2025), cache.get_raw(2026),
                                    ("France", "Germany", "United Kingdom of Great Britain and Northern Ireland",
                                     "United States of America"), f["statuses"])
        tb["label"] = tb["country"] + " (n = " + tb["n2026"].astype(str) + ")"
        fig = charts.dumbbell(tb, "label", "y2025", "y2026", "Le recul de l'avis favorable touche les 4 pays",
                              charts.source_note("2025 et 2026", "Développeurs en activité utilisant l'IA, 4 pays",
                                                 f"{tb['n2026'].sum()} (2026)", "harmonisé"), "2025", "2026")
        components.show_figure(fig, "Implication : le recul n'est pas propre à une organisation ; un plan d'accompagnement "
                                    "doit le prendre en compte.")
    with st.expander("Avis en 3 classes (utilisateurs), 2025 et 2026"):
        ts = ax.sentiment_compare(pop25, pop26)
        ts["year"] = ts["year"].astype(str)
        fig = charts.stacked_100(ts, "year", "answer", "share", "Le neutre et le défavorable progressent",
                                 charts.source_note("2025 et 2026", lab,
                                                    " ; ".join(f"{int(b)} ({y})" for y, b in ts.groupby("year")["base"].first().items()),
                                                    "ai_sentiment_3, utilisateurs (HARMONISATION.md)"),
                                 order=harmonize.SENTIMENT_ORDER, highlight="Favorable")
        components.show_figure(fig)
else:
    st.info("Comparaison 2025 désactivée (case décochée ou zoom ESN actif).")

# --- F3 : avis selon l'encadrement (résultat honnête) --------------------------------
st.subheader("3 · Encadrer ne suffit pas à faire adhérer")
t3 = ax.sentiment_by_governance(pop26)
if len(t3):
    t3["label_n"] = t3["label"] + " (n = " + t3["base"].astype(str) + ")"
    lo, hi = t3["share"].min(), t3["share"].max()
    fig = charts.barh_claim(
        t3, "label_n", "share",
        f"L'avis favorable varie peu selon l'encadrement ({lo:.0%} à {hi:.0%}), dans les marges d'erreur",
        charts.source_note(2026, lab, int(t3["base"].sum()), "utilisateurs ; AISentiment × AIUse ; IC de Wilson"),
        highlight=[x for x in t3["label_n"] if x.startswith(gov_hl)])
    components.show_figure(fig, "Les intervalles de confiance se chevauchent : aucun mode d'encadrement ne se distingue.")
components.masked_groups_notice(t3.attrs.get("masked_groups", []), config.MIN_N)

# --- F4 : freins ou formation --------------------------------------------------------
st.subheader("4 · Freins et apprentissage")
view = st.radio("Afficher", ["Formation : comment ils apprennent l'IA", "Freins : pourquoi ils l'évitent",
                             "Coûts : ce que fait l'organisation"], horizontal=True, key=f"ax5_view_{v}")
if view.startswith("Formation"):
    t4 = ax.learning_channels(pop26)
    first = t4.iloc[0]
    online = t4[t4["label"] == "Formations en ligne / certifications"]["share"].iloc[0]
    fig = charts.barh_claim(
        t4, "label", "share",
        f"Les collègues et la formation sur le poste arrivent en tête ({first['share']:.0%}), loin devant "
        f"les formations en ligne ({online:.0%})",
        charts.source_note(2026, lab, int(t4["base"].iloc[0]), "LearnAIHow, choix multiples"),
        highlight=["Collègues ou formation sur le poste", "Formations en ligne / certifications"])
    components.show_figure(fig, "Argument direct pour des référents IA par agence et une formation par les pairs.")
elif view.startswith("Freins"):
    t4 = ax.avoidance_reasons(pop26)
    fig = charts.barh_claim(
        t4, "label", "share", "Première raison d'éviter l'IA : la peur de perdre ses compétences",
        charts.source_note(2026, lab, int(t4["base"].iloc[0]), "AIAvoid, choix multiples"),
        highlight="Peur de perdre ses compétences / d'être remplacé")
    components.show_figure(fig, "Une formation par les pairs peut répondre à cette crainte en montrant comment "
                                "l'IA s'ajoute au savoir-faire au lieu de le remplacer.")
else:
    t4 = ax.cost_controls(pop26)
    fig = charts.barh_claim(
        t4, "label", "share", "La maîtrise des coûts passe d'abord par des plafonds d'usage",
        charts.source_note(2026, lab, int(t4["base"].iloc[0]), "AIToken, choix multiples"),
        highlight="Plafonds d'usage ou de dépense")
    components.show_figure(fig)

components.explore_block(pop26, {
    "Encadrement de l'IA (AIUse)": ("AIUse", False),
    "Stratégie d'outillage (AITry)": ("AITry", False),
    "Avis sur l'IA (3 classes)": ("ai_sentiment_3", False),
    "Raisons d'éviter l'IA": ("AIAvoid", True),
    "Canaux d'apprentissage": ("LearnAIHow", True),
}, lab, "ax5", labels={**ax.AIUSE_FR, **ax.AITRY_FR, **ax.AVOID_FR, **ax.LEARN_FR})

components.question_expander(["AIUse", "AITry", "AIToken", "AISentiment", "AIAvoid", "LearnAI", "LearnAIHow"])
if pop25 is not None:
    components.question_expander(["AISent"], year=2025)
components.limits_box()
