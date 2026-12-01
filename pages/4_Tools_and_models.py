"""Axis 4 · Tools, models and sovereignty (M4): decision 4, one tool for all or a main tool + a European option?"""
import streamlit as st

import ui  # noqa: F401
from soai import charts, config, population
from soai.axes import tools as ax
from ui import cache, components, state

st.set_page_config(page_title="Axis 4 · Tools", layout="wide")
f = state.sidebar_filters()
pop26 = cache.get_population(2026, f["countries"], f["statuses"], f["industry"])
pop25 = (cache.get_population(2025, f["countries"], f["statuses"])
         if f["compare_2025"] and f["industry"] is None else None)
lab = f["label_2026"]
v = st.session_state["filters_version"]

st.title("A clear favorite tool, and a credible French option: Mistral AI is used twice as much by French respondents as by German ones")
components.arbitrage_box(
    4, "option B: one main assistant (the most used and most admired) and Mistral AI as a European option "
       "for public-sector and banking clients: its French user base is above the threshold and its users like it.")
components.population_banner(pop26, 2026, lab)

# --- Axis filters -----------------------------------------------------------------
c1, c2 = st.columns(2)
category = c1.selectbox("Tool category", list(ax.CATEGORIES), key=f"ax4_cat_{v}")
metric = c2.radio("Metric (figure 2)", list(ax.METRICS_FR), format_func=ax.METRICS_FR.get,
                  horizontal=True, key=f"ax4_metric_{v}")

# --- F1: usage x admiration -------------------------------------------------------
st.subheader(f"1 · {category}: used AND liked?")
t1 = ax.usage_vs_admiration(pop26, category)
if t1.empty:
    st.warning(f"No tool in this category reaches {config.MIN_N} users: no admiration rate can be shown. "
               "See the list of hidden tools below.")
else:
    leader = t1.sort_values("usage", ascending=False).iloc[0]
    hl = [leader["answer"]] + [e for e in ax.EUROPEAN if e in set(t1["answer"])]
    fig = charts.scatter_claim(
        t1, "usage", "admiration", "answer",
        f"{leader['answer']} is both the most used ({leader['usage']:.0%}) and among the most admired "
        f"({leader['admiration']:.0%})",
        charts.source_note(2026, lab, int(t1["base_q"].iloc[0]),
                           f"{ax.CATEGORIES[category]['used']}; admiration = want to keep using it, among its users"),
        highlight=hl, xlabel="Share of respondents who use it", ylabel="Admiration rate (among its users)")
    components.show_figure(fig, f"Dot size = number of users. Tools with fewer than {config.MIN_N} users are "
                                "excluded from the admiration rate.")
components.masked_groups_notice(t1.attrs.get("masked_groups", []), config.MIN_N)

# --- F2: usage, intention or admiration -------------------------------------------
st.subheader(f"2 · {ax.METRICS_FR[metric]}: the ranking")
if metric == "admired":
    t2 = ax.admiration_rate(pop26, category)
    note_extra = "among the users of each tool"
else:
    t2 = ax.tool_usage(pop26, category, metric, top=12)
    note_extra = f"{ax.CATEGORIES[category][metric]}, multi-select"
if len(t2):
    t2["label"] = t2["answer"] + ((" (n = " + t2["base"].astype(str) + ")") if metric == "admired" else "")
    eu = [x for x in t2["label"] if x.startswith(ax.EUROPEAN)]
    fig = charts.barh_claim(
        t2, "label", "share", f"{ax.METRICS_FR[metric]}: {t2['answer'].iloc[0]} comes first"
        + ("; European option in red" if eu else ""),
        charts.source_note(2026, lab, int(t2["base"].max()), note_extra), highlight=eu or [t2["label"].iloc[0]])
    components.show_figure(fig)
if category == "LLM vendors":
    ti = ax.intention_table(pop26, category)
    ti["label"] = ti["answer"]
    fig = charts.dumbbell(
        ti, "label", "used", "want",
        "Mistral AI is the 2nd vendor respondents want to use, ahead of OpenAI",
        charts.source_note(2026, lab, f"{int(ti['base_used'].max())} (use), {int(ti['base_want'].max())} (intention)",
                           "LLMHaveWorkedWith / LLMWantToWorkWith"),
        "Used", "Wanted next")
    components.show_figure(fig)

# --- F3: country benchmark, Mistral AI highlighted --------------------------------
st.subheader("3 · Benchmark: France, Mistral AI's home ground")
bench = st.multiselect("Countries compared", state.COUNTRY_CHOICES,
                       default=["France", "Germany", "United Kingdom of Great Britain and Northern Ireland",
                                "United States of America"],
                       format_func=lambda c: population.COUNTRY_LABELS.get(c, c), key=f"ax4_bench_{v}")
vendor = st.selectbox("Vendor highlighted", ["Mistral AI", "Anthropic", "OpenAI", "Google AI", "DeepSeek"],
                      key=f"ax4_vendor_{v}")
if bench:
    tb = ax.vendor_benchmark(cache.get_raw(2026), tuple(bench), f["statuses"])
    tv = tb[tb["answer"] == vendor].copy()
    tv["label"] = tv["country"] + " (n = " + tv["base"].astype(str) + ")"
    if len(tv):
        fr = tv[tv["group"] == "France"]
        fig = charts.barh_claim(
            tv, "label", "share", f"Share of respondents who use {vendor}, by country",
            charts.source_note(2026, "Working developers, selected countries", int(tv["base"].sum()), "LLMHaveWorkedWith"),
            highlight=list(fr["label"]))
        components.show_figure(fig)
    components.masked_groups_notice(tb.attrs.get("masked_groups", []), config.MIN_N)

# --- F4: tool switching -----------------------------------------------------------
st.subheader("4 · Why people switch tools: quality first, the organization second")
t4 = ax.switch_reasons(pop26)
changed = 1 - t4[t4["answer"].isin(["No", "Not applicable — I do not use AI tools for work"])]["share"].sum()
fig = charts.barh_claim(
    t4, "label", "share", f"{changed:.0%} have already switched AI tools, first for output quality",
    charts.source_note(2026, lab, int(t4["base"].iloc[0]), "AIToolSwitch"),
    highlight=["Yes: better output quality", "Yes: required by the organization"])
components.show_figure(fig, "What it means: approving a tool does not stop people from switching; a review clause "
                            "and a second tool limit vendor lock-in.")

# --- 2025 comparison --------------------------------------------------------------
st.subheader("5 · LLM vendors, 2025 → 2026")
if pop25 is not None:
    tc = ax.vendor_compare(pop25, pop26)
    fig = charts.dumbbell(
        tc, "answer", "y2025", "y2026", "Anthropic overtakes OpenAI; Mistral AI holds its ground (~30%)",
        charts.source_note("2025 and 2026", lab, f"{int(tc['n2025'].iloc[0])} (2025), {int(tc['n2026'].iloc[0])} (2026)",
                           "2025: models grouped by vendor (HARMONISATION.md)"),
        "2025", "2026")
    components.show_figure(fig, "Caveat: 2025 asks about models \"for development work\", 2026 about vendors "
                                "\"for AI tools used for work\". Perplexity and Cohere (absent in 2026) are excluded.")
else:
    st.info("2025 comparison off (box unticked or IT services zoom active).")

components.explore_block(pop26, {
    "Coding assistants used": ("AICodeAgentHaveWorkedWith", True),
    "LLM vendors used": ("LLMHaveWorkedWith", True),
    "LLM vendors wanted": ("LLMWantToWorkWith", True),
    "Tool switching": ("AIToolSwitch", False),
}, lab, "ax4", labels=ax.SWITCH_FR)

components.question_expander(["AICodeAgentHaveWorkedWith", "AICodeAgentAdmired", "LLMHaveWorkedWith",
                              "LLMWantToWorkWith", "LLMAdmired", "AIToolSwitch", "DevIDEHaveWorkedWith"])
if pop25 is not None:
    components.question_expander(["AIModelsHaveWorkedWith"], year=2025)
components.limits_box()
