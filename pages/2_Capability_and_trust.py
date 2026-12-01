"""Axis 2 · Capability, trust and quality (M2): decision 2, require stronger review and tests?"""
import streamlit as st

import ui  # noqa: F401
from soai import charts, config, population
from soai.axes import confidence as ax
from ui import cache, components, state

st.set_page_config(page_title="Axis 2 · Trust", layout="wide")
f = state.sidebar_filters()
pop26 = cache.get_population(2026, f["countries"], f["statuses"], f["industry"])
pop25 = (cache.get_population(2025, f["countries"], f["statuses"])
         if f["compare_2025"] and f["industry"] is None else None)
lab = f["label_2026"]
v = st.session_state["filters_version"]

st.title("Among the AI users surveyed, the more they trust AI, the less they check: verification must be required, not left to each person")
components.arbitrage_box(
    2, "option B: stronger review of generated code and mandatory tests on client projects. "
       "Trust is conditional, and those who trust AI the most are those who check the least.")
components.population_banner(pop26, 2026, lab)

# --- F1: perceived capability 2025 -> 2026, raw / harmonized toggle ---------------
st.subheader("1 · Perceived capability nearly doubled… as long as the comparison is fair")
mode = st.radio("Comparison", ["Harmonized (AI users, excluding \"I don't know\")", "Raw (the trap)"],
                horizontal=True, key=f"ax2_mode_{v}")
harmonised = mode.startswith("Harmonized")
if pop25 is not None:
    t1 = ax.complex_compare(pop25, pop26, harmonised=harmonised)
    nu = ax.non_users_answering_complex(pop25, pop26)
    title = ("Among AI users, the share rating AI good at complex tasks nearly doubled"
             if harmonised else "Raw comparison: the rise looks even larger, but it is skewed")
    fig = charts.compare_bars(t1, title, charts.source_note(
        "2025 and 2026", lab, f"{int(t1['base'].iloc[0])} (2025), {int(t1['base'].iloc[1])} (2026)",
        "AIComplex, " + ("harmonized: ai_complex_pos (HARMONISATION.md)" if harmonised else "NOT harmonized")))
    components.show_figure(fig)
    if harmonised:
        st.caption("Rule: only AI users are kept and \"I don't use AI tools for complex tasks / I don't know\" "
                   "is excluded. The answer wording is identical in 2025 and 2026.")
    else:
        st.warning(f"**Why this is wrong:** in 2025, {nu[2025]} non-users answered this question "
                   f"(only {nu[2026]} in 2026) and \"I don't know\" stays in the denominator. "
                   "We are therefore not comparing the same people. Switch back to the harmonized comparison.")
else:
    st.info("2025 comparison off (box unticked or IT services zoom active).")
    r = population  # noqa: F841

# --- F2: trust by profile ---------------------------------------------------------
st.subheader("2 · Conditional trust, whatever the profile")
c1, c2 = st.columns(2)
dims = {k: val for k, val in population.BREAKDOWNS.items()
        if val in ("exp_band", "role_group", "ICorPM", "org_size", "Industry")}
dim_label = c1.selectbox("Break down by", list(dims), key=f"ax2_dim_{v}")
by = dims[dim_label]
t2 = ax.trust_distribution(pop26, by)
if not t2.empty:
    bases = t2.groupby("group")["base"].first()
    t2["group_n"] = [f"{g} (n = {bases[g]})" for g in t2["group"]]
    fig = charts.stacked_100(
        t2, "group_n", "label", "share",
        "In every group, \"only if I can easily verify it\" is the most common answer",
        charts.source_note(2026, lab, int(bases.sum()), "AITrust, excluding \"not sure\""),
        order=[ax.TRUST_FR[k] for k in ax.TRUST_ORDER], highlight=ax.TRUST_FR[ax.VERIFY])
    components.show_figure(fig)
components.masked_groups_notice(t2.attrs.get("masked_groups", []), config.MIN_N)

# --- F3: costly errors and checks -------------------------------------------------
st.subheader("3 · What they fear, and what they already check")
c1, c2 = st.columns(2)
with c1:
    t3 = ax.costly_errors(pop26)
    err = st.selectbox("Error to highlight", list(t3["label"]), key=f"ax2_err_{v}")
    sel = t3[t3["label"] == err].iloc[0]
    fig = charts.barh_claim(
        t3, "label", "share",
        f"\"{err}\": named by {sel['share']:.0%} of AI users as a costly error",
        charts.source_note(2026, lab, int(t3["base"].iloc[0]), "Disruption, multi-select (total > 100%)"),
        highlight=err)
    components.show_figure(fig)
with c2:
    t4 = ax.verification_practices(pop26)
    asis = t4[t4["answer"] == ax.AS_IS]["share"].iloc[0]
    fig = charts.barh_claim(
        t4, "label", "share", f"Only {asis:.0%} use AI code as-is: checking is already the norm",
        charts.source_note(2026, lab, int(t4["base"].iloc[0]), "AIWorkNext, multi-select"),
        highlight=["Use it as-is", "Inspect tests and security"])
    components.show_figure(fig)

# --- F4: the trust / verification paradox -----------------------------------------
st.subheader("4 · The paradox: more trust, less checking")
t5 = ax.trust_vs_verification(pop26)
if not t5.empty:
    t5["label_n"] = t5["label"] + " (n = " + t5["base"].astype(str) + ")"
    fig = charts.dumbbell(
        t5, "label_n", "as_is", "inspect",
        "Those who trust AI \"for many tasks\" inspect tests less and use the code as-is more often",
        charts.source_note(2026, lab, int(t5["base"].sum()), "AITrust × AIWorkNext; groups < 30 hidden"),
        "Use it as-is", "Inspect tests and security")
    components.show_figure(fig, "How to read: for each trust level, share using the code as-is (grey) "
                                "and share inspecting tests and security (red).")
    components.masked_groups_notice(t5.attrs.get("masked_groups", []), config.MIN_N)
    st.markdown("**What it means for Claire:** verification cannot rely on individual caution, which fades "
                "with habit. It has to be built into the process (review of generated code, mandatory tests).")

with st.expander("IT services zoom (exploratory): \"as-is\" use by industry"):
    t6 = ax.use_as_is_rate(pop26, "Industry")
    if not t6.empty:
        t6["label"] = t6["group"].str.slice(0, 40) + " (n = " + t6["base"].astype(str) + ")"
        esn = t6[t6["group"] == config.ESN_INDUSTRY]["label"].tolist()
        fig = charts.barh_claim(
            t6, "label", "share", "Lead to check: code is used as-is more often in IT services firms",
            charts.source_note(2026, lab, int(t6["base"].sum()), "AIWorkNext \"Use as-is\"; small numbers"),
            highlight=esn)
        components.show_figure(fig, "Exploratory: numbers close to the threshold, wide intervals. Not to be "
                                    "presented as a finding.")
        components.masked_groups_notice(t6.attrs.get("masked_groups", []), config.MIN_N)

# --- 2025 shown separately (not comparable) ---------------------------------------
if pop25 is not None:
    with st.expander("2025: trust in accuracy (AIAcc), not comparable to AITrust"):
        t7 = ax.accuracy_trust_2025(pop25)
        fig = charts.barh_claim(
            t7, "label", "share", "In 2025, distrust already prevailed",
            charts.source_note(2025, f["label_2025"], int(t7["base"].iloc[0]), "AIAcc"),
            highlight=["Somewhat distrust", "Highly distrust"], sort=False)
        components.show_figure(fig, "Not comparable: AIAcc is a 5-point trust scale; AITrust 2026 describes "
                                    "conditions of trust (HARMONISATION.md).")

components.explore_block(pop26, {
    "Trust level (AITrust)": ("AITrust", False),
    "Capability on complex tasks (AIComplex)": ("AIComplex", False),
    "Most costly errors (Disruption)": ("Disruption", True),
    "Checks (AIWorkNext)": ("AIWorkNext", True),
    "Importance of the source cited by AI": ("KnowledgeSourceAI", False),
}, lab, "ax2", labels={**ax.TRUST_FR, **ax.DISRUPTION_FR, **ax.VERIFY_FR, **ax.COMPLEX_FR})

components.question_expander(["AIComplex", "AITrust", "Disruption", "AIWorkNext", "KnowledgeSourceAI"])
if pop25 is not None:
    components.question_expander(["AIComplex", "AIAcc"], year=2025)
components.limits_box()
