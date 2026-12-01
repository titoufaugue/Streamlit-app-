"""Axis 5 · Organization, buy-in and training (M5): decision 5, charter alone or charter + peers + AI champions?"""
import streamlit as st

import ui  # noqa: F401
from soai import charts, config, harmonize, population
from soai.axes import organisation as ax
from ui import cache, components, state

st.set_page_config(page_title="Axis 5 · Organization", layout="wide")
f = state.sidebar_filters()
pop26 = cache.get_population(2026, f["countries"], f["statuses"], f["industry"])
pop25 = (cache.get_population(2025, f["countries"], f["statuses"])
         if f["compare_2025"] and f["industry"] is None else None)
lab = f["label_2026"]
v = st.session_state["filters_version"]

st.title("Favorable sentiment is falling in all 4 countries studied and governance alone changes nothing: respondents learn AI from their colleagues first")
components.arbitrage_box(
    5, "option B: a charter is not enough (favorable sentiment varies little with governance); peer training "
       "is the first learning channel, hence AI champions in each office.")
components.population_banner(pop26, 2026, lab)

# --- Axis filters -----------------------------------------------------------------
c1, c2 = st.columns(2)
dims = {k: val for k, val in population.BREAKDOWNS.items() if val in ("org_size", "Industry", "role_group", "exp_band")}
dim_label = c1.selectbox("Break governance down by", list(dims), index=list(dims.values()).index("org_size"),
                         key=f"ax5_dim_{v}")
gov_choices = {lbl: full for full, lbl in ax.AIUSE_FR.items() if full != "Not sure"}
gov_hl = c2.selectbox("Governance mode highlighted", list(gov_choices), key=f"ax5_gov_{v}")

# --- F1: governance modes ---------------------------------------------------------
st.subheader("1 · How organizations govern AI")
t1 = ax.governance_by(pop26, dims[dim_label])
if len(t1):
    bases = t1.groupby("group")["base"].first()
    t1["group_n"] = [f"{g} (n = {bases[g]})" for g in t1["group"]]
    fig = charts.stacked_100(
        t1, "group_n", "label", "share", f"\"{gov_hl}\" by {dim_label.lower()}",
        charts.source_note(2026, lab, int(bases.sum()), "AIUse, excluding \"not sure\""),
        order=[x for x in ax.AIUSE_FR.values() if x != "Not sure"], highlight=gov_hl)
    components.show_figure(fig)
components.masked_groups_notice(t1.attrs.get("masked_groups", []), config.MIN_N)
tg = ax.governance(pop26)
left_free = tg[tg["answer"] == "AI use is mostly optional and left up to individuals"]["share"].iloc[0]
governed = tg[tg["answer"].str.startswith("My organization provides approved")]["share"].iloc[0]
st.caption(f"Overall: {left_free:.0%} \"left up to individuals\", {governed:.0%} \"approved tools + guidance\" "
           f"(n = {int(tg['base'].iloc[0])}).")

# --- F2: sentiment is falling (AI users), everywhere ------------------------------
st.subheader("2 · Favorable sentiment is falling among AI users, and not only in France")
if pop25 is not None:
    c1, c2 = st.columns(2)
    with c1:
        users_only = st.toggle("Compare AI users only (harmonized)", value=True, key=f"ax5_users_{v}")
        tc = ax.favorable_compare(pop25, pop26, users_only)
        fig = charts.compare_bars(
            tc, "Among AI users, favorable sentiment fell from 72% to 57%" if users_only
            else "Without restriction, sentiment looks stable: this is misleading",
            charts.source_note("2025 and 2026", lab, f"{int(tc['base'].iloc[0])} (2025), {int(tc['base'].iloc[1])} (2026)",
                               "ai_sentiment_3 " + ("AI users (HARMONISATION.md)" if users_only else "NOT restricted")))
        components.show_figure(fig)
        if not users_only:
            st.warning("In 2026 the question is asked almost only to AI users; in 2025 non-users (less favorable) "
                       "answered it too. Without restriction, we compare different audiences.")
    with c2:
        tb = ax.sentiment_benchmark(cache.get_raw(2025), cache.get_raw(2026),
                                    ("France", "Germany", "United Kingdom of Great Britain and Northern Ireland",
                                     "United States of America"), f["statuses"])
        tb["label"] = tb["country"] + " (n = " + tb["n2026"].astype(str) + ")"
        fig = charts.dumbbell(tb, "label", "y2025", "y2026", "Favorable sentiment falls in all 4 countries",
                              charts.source_note("2025 and 2026", "Working developers who use AI, 4 countries",
                                                 f"{tb['n2026'].sum()} (2026)", "harmonized"), "2025", "2026")
        components.show_figure(fig, "What it means: the decline is not specific to one organization; a support plan "
                                    "has to take it into account.")
    with st.expander("Sentiment in 3 classes (AI users), 2025 and 2026"):
        ts = ax.sentiment_compare(pop25, pop26)
        ts["year"] = ts["year"].astype(str)
        fig = charts.stacked_100(ts, "year", "answer", "share", "Neutral and unfavorable views are growing",
                                 charts.source_note("2025 and 2026", lab,
                                                    "; ".join(f"{int(b)} ({y})" for y, b in ts.groupby("year")["base"].first().items()),
                                                    "ai_sentiment_3, AI users (HARMONISATION.md)"),
                                 order=harmonize.SENTIMENT_ORDER, highlight="Favorable")
        components.show_figure(fig)
else:
    st.info("2025 comparison off (box unticked or IT services zoom active).")

# --- F3: sentiment by governance (honest result) ----------------------------------
st.subheader("3 · Governance alone does not create buy-in")
t3 = ax.sentiment_by_governance(pop26)
if len(t3):
    t3["label_n"] = t3["label"] + " (n = " + t3["base"].astype(str) + ")"
    lo, hi = t3["share"].min(), t3["share"].max()
    fig = charts.barh_claim(
        t3, "label_n", "share",
        f"Favorable sentiment varies little with governance ({lo:.0%} to {hi:.0%}), within the margins of error",
        charts.source_note(2026, lab, int(t3["base"].sum()), "AI users; AISentiment × AIUse; Wilson CIs"),
        highlight=[x for x in t3["label_n"] if x.startswith(gov_hl)])
    components.show_figure(fig, "The confidence intervals overlap: no governance mode stands out.")
components.masked_groups_notice(t3.attrs.get("masked_groups", []), config.MIN_N)

# --- F4: barriers or training -----------------------------------------------------
st.subheader("4 · Barriers and learning")
view = st.radio("Show", ["Training: how they learn AI", "Barriers: why they avoid it",
                         "Costs: what the organization does"], horizontal=True, key=f"ax5_view_{v}")
if view.startswith("Training"):
    t4 = ax.learning_channels(pop26)
    first = t4.iloc[0]
    online = t4[t4["label"] == "Online courses / certifications"]["share"].iloc[0]
    fig = charts.barh_claim(
        t4, "label", "share",
        f"Colleagues and on-the-job training come first ({first['share']:.0%}), far ahead of "
        f"online courses ({online:.0%})",
        charts.source_note(2026, lab, int(t4["base"].iloc[0]), "LearnAIHow, multi-select"),
        highlight=["Colleagues or on-the-job training", "Online courses / certifications"])
    components.show_figure(fig, "A direct argument for AI champions in each office and peer training.")
elif view.startswith("Barriers"):
    t4 = ax.avoidance_reasons(pop26)
    fig = charts.barh_claim(
        t4, "label", "share", "Top reason to avoid AI: fear of losing one's skills",
        charts.source_note(2026, lab, int(t4["base"].iloc[0]), "AIAvoid, multi-select"),
        highlight="Fear of losing skills / being replaced")
    components.show_figure(fig, "Peer training can address this fear by showing how AI adds to know-how instead of "
                                "replacing it.")
else:
    t4 = ax.cost_controls(pop26)
    fig = charts.barh_claim(
        t4, "label", "share", "Cost control relies first on usage caps",
        charts.source_note(2026, lab, int(t4["base"].iloc[0]), "AIToken, multi-select"),
        highlight="Usage or spending caps")
    components.show_figure(fig)

components.explore_block(pop26, {
    "AI governance (AIUse)": ("AIUse", False),
    "Tooling strategy (AITry)": ("AITry", False),
    "Sentiment toward AI (3 classes)": ("ai_sentiment_3", False),
    "Reasons to avoid AI": ("AIAvoid", True),
    "Learning channels": ("LearnAIHow", True),
}, lab, "ax5", labels={**ax.AIUSE_FR, **ax.AITRY_FR, **ax.AVOID_FR, **ax.LEARN_FR})

components.question_expander(["AIUse", "AITry", "AIToken", "AISentiment", "AIAvoid", "LearnAI", "LearnAIHow"])
if pop25 is not None:
    components.question_expander(["AISent"], year=2025)
components.limits_box()
