"""Axe 1 · Adoption et intensité (M1) : arbitrage 1, licences pour tous ou ciblage par profil ?"""
import streamlit as st

import ui  # noqa: F401
from soai import charts, config, population
from soai.axes import adoption as ax
from ui import cache, components, state

st.set_page_config(page_title="Axe 1 · Adoption", layout="wide")
f = state.sidebar_filters()
pop26 = cache.get_population(2026, f["countries"], f["statuses"], f["industry"])
pop25 = (cache.get_population(2025, f["countries"], f["statuses"])
         if f["compare_2025"] and f["industry"] is None else None)
lab = f["label_2026"]
v = st.session_state["filters_version"]

st.title("Plus de 3 répondants sur 4 utilisent l'IA, mais l'usage quotidien sépare les profils : cibler plutôt que tout équiper")
components.arbitrage_box(
    1, "option B : étendre les licences par vagues, en commençant par les profils déjà utilisateurs "
       "quotidiens, et accompagner les juniors, chez qui l'usage quotidien est le plus faible.")
components.population_banner(pop26, 2026, lab)

# --- Filtres propres à l'axe -------------------------------------------------
c1, c2 = st.columns(2)
dim_label = c1.selectbox("Ventiler par", list(population.BREAKDOWNS), index=1, key=f"ax1_dim_{v}")
tool_choices = {"Au moins un outil d'IA": None, **{fr: en for en, fr in ax.TOOL_FR.items()}}
tool_label = c2.selectbox("Type d'outil", list(tool_choices), key=f"ax1_tool_{v}")
by, tool = population.BREAKDOWNS[dim_label], tool_choices[tool_label]

# --- F1 : types d'outils --------------------------------------------------------
st.subheader("1 · Les assistants de code devancent le chat généraliste")
t1 = ax.adoption_by_tool(pop26)
base1 = int(t1["base"].iloc[0])
fig = charts.barh_claim(
    t1, "label", "share",
    f"{t1['share'].iloc[0]:.0%} des répondants utilisent un assistant de code au travail, "
    f"les agents restent minoritaires",
    charts.source_note(2026, lab, base1, "AISelect, choix multiples (total > 100 %)"),
    highlight="Assistants de code")
components.show_figure(fig, "Base : répondants à la question AISelect (y compris ceux qui n'utilisent pas l'IA).")

# --- F2 : adoption et usage quotidien par profil --------------------------------
st.subheader(f"2 · Adoption et usage quotidien selon « {dim_label.lower()} »")
t2 = ax.adoption_rate_by(pop26, by, tool)
if t2.empty:
    st.info("Aucun groupe n'atteint le seuil de répondants.")
else:
    t2 = t2.sort_values("daily", ascending=False).reset_index(drop=True)
    t2["label"] = t2["group"] + " (n = " + t2["base"].astype(str) + ")"
    low = t2.iloc[-1]
    fig = charts.dumbbell(
        t2, "label", "daily", "share",
        f"L'adoption varie peu, l'usage quotidien beaucoup : {low['group']} en dernier "
        f"({low['daily']:.0%} chaque jour)",
        charts.source_note(2026, lab, int(t2["base"].sum()),
                           f"{tool_label.lower()} ; quotidien = au moins un outil « Daily » (AIFreq)"),
        "Utilisent l'IA chaque jour", f"Utilisent : {tool_label.lower()}")
    components.show_figure(fig, "Lecture : point gris = part d'utilisateurs quotidiens ; point rouge = part "
                                "d'utilisateurs. L'écart entre les deux est le potentiel d'accompagnement.")
    components.masked_groups_notice(t2.attrs.get("masked_groups", []), config.MIN_N)
    with st.expander("Tableau (avec intervalles de Wilson à 95 %)"):
        st.dataframe(t2[["group", "share", "ci_low", "ci_high", "daily", "n", "base"]]
                     .style.format({"share": "{:.0%}", "ci_low": "{:.0%}", "ci_high": "{:.0%}", "daily": "{:.0%}"}),
                     hide_index=True)

# --- F3 : intensité ---------------------------------------------------------------
st.subheader("3 · Intensité : quand on l'utilise chaque jour, c'est souvent plusieurs heures")
c1, c2 = st.columns(2)
with c1:
    t3 = ax.daily_hours(pop26)
    heavy = t3[t3["answer"].isin(["2-4 hours/day", "4+ hours/day"])]["share"].sum()
    fig = charts.barh_claim(
        t3, "label", "share", f"{heavy:.0%} des utilisateurs quotidiens y passent 2 heures ou plus par jour",
        charts.source_note(2026, lab, int(t3["base"].iloc[0]), "AIDaily, utilisateurs quotidiens"),
        highlight=["4 h et + par jour", "2-4 h par jour"], sort=False)
    components.show_figure(fig)
with c2:
    t4 = ax.tool_count_distribution(pop26)
    t4["label"] = t4["answer"] + " outil(s)"
    fig = charts.barh_claim(
        t4, "label", "share",
        f"La plupart des utilisateurs utilisent 1 ou 2 outils d'IA par semaine (médiane : {t4.attrs['median']:.0f})",
        charts.source_note(2026, lab, int(t4["base"].iloc[0]), "AIToolCount borné à 0-30 (DECISIONS.md)"),
        highlight=["1 outil(s)", "2 outil(s)"], ci=False, sort=False)
    components.show_figure(fig)
with st.expander("Fréquence par type d'outil"):
    t5 = ax.frequency_by_tool(pop26)
    fig = charts.stacked_100(t5, "tool_n", "label", "share",
                             "Les assistants de code sont l'outil le plus quotidien",
                             charts.source_note(2026, lab, "voir chaque barre", "AIFreq_1..4, parmi les utilisateurs de chaque outil"),
                             order=list(ax.FREQ_FR.values()), highlight="Chaque jour")
    components.show_figure(fig)

# --- F4 : benchmark pays -------------------------------------------------------------
st.subheader("4 · Benchmark : les répondants français ne sont pas en avance")
bench = st.multiselect("Pays comparés", state.COUNTRY_CHOICES,
                       default=["France", "Germany", "United Kingdom of Great Britain and Northern Ireland",
                                "United States of America", "Spain"],
                       format_func=lambda c: population.COUNTRY_LABELS.get(c, c), key=f"ax1_bench_{v}")
if bench:
    tb = ax.adoption_benchmark(cache.get_raw(2026), tuple(bench), f["statuses"])
    tb["label"] = tb["label"] + " (n = " + tb["base"].astype(str) + ")"
    fr = tb[tb["group"] == "France"]
    fig = charts.barh_claim(
        tb, "label", "share", "Adoption de l'IA au travail par pays, même définition de population",
        charts.source_note(2026, "Développeurs en activité, pays choisis", int(tb["base"].sum()), "AISelect"),
        highlight=list(fr["label"]))
    components.show_figure(fig)
    components.masked_groups_notice(tb.attrs.get("masked_groups", []), config.MIN_N)

# --- Comparaison 2025 ---------------------------------------------------------------------
st.subheader("5 · Par rapport à 2025")
if pop25 is not None:
    tc = ax.adoption_compare(pop25, pop26)
    fig = charts.compare_bars(
        tc, "L'adoption progresse un peu en un an (harmonisé)",
        charts.source_note("2025 et 2026", lab, f"{int(tc['base'].iloc[0])} (2025), {int(tc['base'].iloc[1])} (2026)",
                           "uses_ai, HARMONISATION.md"))
    components.show_figure(fig, "Réserve : 2025 mesure une fréquence « dans votre processus de développement », "
                                "2026 des types d'outils « dans votre rôle au travail » ; la non-réponse est plus forte en 2026.")
else:
    st.info("Comparaison 2025 désactivée (case décochée ou zoom ESN actif).")

components.explore_block(pop26, {
    "Types d'outils d'IA utilisés": ("AISelect", True),
    "Heures d'IA par jour": ("AIDaily", False),
    "Apprentissage de l'IA": ("LearnAI", False),
    "Fréquence : assistants de code": ("AIFreq_1", False),
}, lab, "ax1", labels={**ax.TOOL_FR, **ax.DAILY_FR, **ax.FREQ_FR, config.NO_AI_2026: "N'utilise pas l'IA"})

components.question_expander(["AISelect", "AIFreq_1", "AIFreq_2", "AIFreq_3", "AIFreq_4", "AIDaily",
                              "AIToolCount", "LearnAI"])
components.limits_box()
