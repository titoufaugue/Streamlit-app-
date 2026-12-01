"""Axis 1 · Adoption and intensity (M1): decision 1, licenses for everyone or targeting by profile?"""
import streamlit as st

import ui  # noqa: F401
from soai import charts, config, population
from soai.axes import adoption as ax
from ui import cache, components, state

st.set_page_config(page_title="Axis 1 · Adoption", layout="wide")
f = state.sidebar_filters()
pop26 = cache.get_population(2026, f["countries"], f["statuses"], f["industry"])
pop25 = (cache.get_population(2025, f["countries"], f["statuses"])
         if f["compare_2025"] and f["industry"] is None else None)
lab = f["label_2026"]
v = st.session_state["filters_version"]

st.title("Over 3 in 4 respondents use AI, but daily use splits the profiles: target rather than equip everyone")
components.arbitrage_box(
    1, "option B: roll out licenses in waves, starting with the profiles that already use AI daily, "
       "and coach junior developers, who have the lowest daily use.")
components.population_banner(pop26, 2026, lab)

# --- Axis filters -----------------------------------------------------------------
c1, c2 = st.columns(2)
dim_label = c1.selectbox("Break down by", list(population.BREAKDOWNS), index=1, key=f"ax1_dim_{v}")
tool_choices = {"At least one AI tool": None, **{short: full for full, short in ax.TOOL_FR.items()}}
tool_label = c2.selectbox("Type of tool", list(tool_choices), key=f"ax1_tool_{v}")
by, tool = population.BREAKDOWNS[dim_label], tool_choices[tool_label]

# --- F1: types of tools -----------------------------------------------------------
st.subheader("1 · Coding assistants lead general-purpose chat")
t1 = ax.adoption_by_tool(pop26)
base1 = int(t1["base"].iloc[0])
fig = charts.barh_claim(
    t1, "label", "share",
    f"{t1['share'].iloc[0]:.0%} of respondents use a coding assistant at work; agents remain a minority",
    charts.source_note(2026, lab, base1, "AISelect, multi-select (total > 100%)"),
    highlight="Coding assistants")
components.show_figure(fig, "Base: respondents to the AISelect question (including those who do not use AI).")

# --- F2: adoption and daily use by profile ----------------------------------------
st.subheader(f"2 · Adoption and daily use by {dim_label.lower()}")
t2 = ax.adoption_rate_by(pop26, by, tool)
if t2.empty:
    st.info("No group reaches the respondent threshold.")
else:
    t2 = t2.sort_values("daily", ascending=False).reset_index(drop=True)
    t2["label"] = t2["group"] + " (n = " + t2["base"].astype(str) + ")"
    low = t2.iloc[-1]
    fig = charts.dumbbell(
        t2, "label", "daily", "share",
        f"Adoption varies little, daily use a lot: {low['group']} come last "
        f"({low['daily']:.0%} daily)",
        charts.source_note(2026, lab, int(t2["base"].sum()),
                           f"{tool_label.lower()}; daily = at least one tool used \"Daily\" (AIFreq)"),
        "Use AI daily", f"Use: {tool_label.lower()}")
    components.show_figure(fig, "How to read: grey dot = share of daily users; red dot = share of users. "
                                "The gap between them is the room for coaching.")
    components.masked_groups_notice(t2.attrs.get("masked_groups", []), config.MIN_N)
    with st.expander("Table (with 95% Wilson intervals)"):
        st.dataframe(t2[["group", "share", "ci_low", "ci_high", "daily", "n", "base"]]
                     .style.format({"share": "{:.0%}", "ci_low": "{:.0%}", "ci_high": "{:.0%}", "daily": "{:.0%}"}),
                     hide_index=True)

# --- F3: intensity ----------------------------------------------------------------
st.subheader("3 · Intensity: daily users often spend several hours a day with AI")
c1, c2 = st.columns(2)
with c1:
    t3 = ax.daily_hours(pop26)
    heavy = t3[t3["answer"].isin(["2-4 hours/day", "4+ hours/day"])]["share"].sum()
    fig = charts.barh_claim(
        t3, "label", "share", f"{heavy:.0%} of daily users spend 2 hours or more a day with AI",
        charts.source_note(2026, lab, int(t3["base"].iloc[0]), "AIDaily, daily users"),
        highlight=["4+ h a day", "2-4 h a day"], sort=False)
    components.show_figure(fig)
with c2:
    t4 = ax.tool_count_distribution(pop26)
    t4["label"] = t4["answer"] + " tool(s)"
    fig = charts.barh_claim(
        t4, "label", "share",
        f"Most users use 1 or 2 AI tools a week (median: {t4.attrs['median']:.0f})",
        charts.source_note(2026, lab, int(t4["base"].iloc[0]), "AIToolCount capped at 0-30 (DECISIONS.md)"),
        highlight=["1 tool(s)", "2 tool(s)"], ci=False, sort=False)
    components.show_figure(fig)
with st.expander("Frequency by type of tool"):
    t5 = ax.frequency_by_tool(pop26)
    fig = charts.stacked_100(t5, "tool_n", "label", "share",
                             "Coding assistants are the most daily tool",
                             charts.source_note(2026, lab, "see each bar", "AIFreq_1..4, among the users of each tool"),
                             order=list(ax.FREQ_FR.values()), highlight="Daily")
    components.show_figure(fig)

# --- F4: country benchmark --------------------------------------------------------
st.subheader("4 · Benchmark: French respondents are not ahead")
bench = st.multiselect("Countries compared", state.COUNTRY_CHOICES,
                       default=["France", "Germany", "United Kingdom of Great Britain and Northern Ireland",
                                "United States of America", "Spain"],
                       format_func=lambda c: population.COUNTRY_LABELS.get(c, c), key=f"ax1_bench_{v}")
if bench:
    tb = ax.adoption_benchmark(cache.get_raw(2026), tuple(bench), f["statuses"])
    tb["label"] = tb["label"] + " (n = " + tb["base"].astype(str) + ")"
    fr = tb[tb["group"] == "France"]
    fig = charts.barh_claim(
        tb, "label", "share", "AI adoption at work by country, same population definition",
        charts.source_note(2026, "Working developers, selected countries", int(tb["base"].sum()), "AISelect"),
        highlight=list(fr["label"]))
    components.show_figure(fig)
    components.masked_groups_notice(tb.attrs.get("masked_groups", []), config.MIN_N)

# --- 2025 comparison --------------------------------------------------------------
st.subheader("5 · Compared with 2025")
if pop25 is not None:
    tc = ax.adoption_compare(pop25, pop26)
    fig = charts.compare_bars(
        tc, "Adoption rose slightly in one year (harmonized)",
        charts.source_note("2025 and 2026", lab, f"{int(tc['base'].iloc[0])} (2025), {int(tc['base'].iloc[1])} (2026)",
                           "uses_ai, HARMONISATION.md"))
    components.show_figure(fig, "Caveat: 2025 measures a frequency \"in your development process\", 2026 types of "
                                "tools \"in your role at work\"; non-response is higher in 2026.")
else:
    st.info("2025 comparison off (box unticked or IT services zoom active).")

components.explore_block(pop26, {
    "Types of AI tools used": ("AISelect", True),
    "Hours of AI per day": ("AIDaily", False),
    "Learning AI": ("LearnAI", False),
    "Frequency: coding assistants": ("AIFreq_1", False),
}, lab, "ax1", labels={**ax.TOOL_FR, **ax.DAILY_FR, **ax.FREQ_FR, config.NO_AI_2026: "Does not use AI"})

components.question_expander(["AISelect", "AIFreq_1", "AIFreq_2", "AIFreq_3", "AIFreq_4", "AIDaily",
                              "AIToolCount", "LearnAI"])
components.limits_box()
