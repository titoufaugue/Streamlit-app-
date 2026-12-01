"""Axis 3 · Uses and tasks (M3): decision 3, which 3 to 5 tasks should AI be pushed on?"""
import streamlit as st

import ui  # noqa: F401
from soai import charts, config, population
from soai.axes import usages as ax
from ui import cache, components, state

st.set_page_config(page_title="Axis 3 · Tasks", layout="wide")
f = state.sidebar_filters()
pop26 = cache.get_population(2026, f["countries"], f["statuses"], f["industry"])
lab = f["label_2026"]
v = st.session_state["filters_version"]

st.title("Debugging, code, tests, documentation: AI is already there, and security is the most wanted task")
components.arbitrage_box(
    3, "option B: build the offers around 4 tasks that are already adopted (debugging, code in a familiar area, "
       "tests, documentation) and pilot security, where appetite exceeds use. Leave production and communication aside.")
components.population_banner(pop26, 2026, lab)

# --- Axis filters -----------------------------------------------------------------
c1, c2 = st.columns(2)
statuses = c1.multiselect("Statuses shown (matrix)", list(ax.STATUS_COLUMNS.values()),
                          default=["Already use it", "Want more", "Do not plan to use"], key=f"ax3_status_{v}")
all_tasks = list(ax.TASK_FR.values())
tasks = c2.multiselect("Tasks (empty = all)", all_tasks, key=f"ax3_tasks_{v}")

# --- F1: deployment map -----------------------------------------------------------
st.subheader("1 · Deployment map: where AI is used, and where people want more")
d = ax.deployment_map(pop26)
if tasks:
    d = d[d["label"].isin(tasks)]
base = int(d["base"].iloc[0]) if len(d) else 0
short = ax.shortlist(pop26)
top_more = d.sort_values("more", ascending=False).iloc[0] if len(d) else None
if len(d):
    fig = charts.scatter_claim(
        d, "current", "more", "label",
        f"Top right: the tasks to push; \"{top_more['label']}\" is the most wanted "
        f"({top_more['more']:.0%} want more)",
        charts.source_note(2026, lab, base, "AIWork… matrix, base = matrix respondents"),
        highlight=list(short["label"]) + [top_more["label"]],
        xlabel="Already use AI for this task", ylabel="Want to use it more next year")
    components.show_figure(fig, "Dotted lines mark the medians. In red: the shortlist proposed to Claire. "
                                "Unlabelled points are detailed in the table below.")
    with st.expander("Map table"):
        st.dataframe(d[["label", "current", "more", "refuse", "potential"]]
                     .rename(columns={"label": "Task", "current": "Already use it", "more": "Want more",
                                      "refuse": "Do not plan to use", "potential": "Potential"})
                     .style.format({c: "{:.0%}" for c in ["Already use it", "Want more", "Do not plan to use",
                                                          "Potential"]}),
                     hide_index=True)
st.markdown("**Shortlist for the offers** (potential = already use it + want more, excluding tasks refused "
            "by more people than use them): "
            + ", ".join(f"{r.label} ({r.current:.0%} + {r.more:.0%})" for r in short.itertuples()) + ".")

with st.expander("Full task × status matrix"):
    m = ax.task_matrix(pop26)
    m = m[m["status"].isin(statuses or list(ax.STATUS_COLUMNS.values()))]
    if tasks:
        m = m[m["label"].isin(tasks)]
    fig = charts.heatmap_share(m, "label", "status", "share", "Status of each task with respect to AI",
                               charts.source_note(2026, lab, base, "one answer per task and per person"))
    components.show_figure(fig)

# --- F2: delegation rate ----------------------------------------------------------
st.subheader("2 · What they actually delegate, among those who do the task")
dims = {"Whole population": None, **{k: val for k, val in population.BREAKDOWNS.items()
                                      if val in ("role_group", "exp_band", "org_size")}}
dim_label = st.selectbox("Break down by", list(dims), key=f"ax3_dim_{v}")
by = dims[dim_label]
t2 = ax.delegation_rate(pop26, by)
if by is None:
    t2["label_n"] = t2["label"] + " (n = " + t2["base"].astype(str) + ")"
    fig = charts.barh_claim(
        t2, "label_n", "share",
        "Two thirds of respondents who write code delegate it; fewer than one in ten delegate deployment",
        charts.source_note(2026, lab, int(t2["base"].max()),
                           "KnowAgentDelegate among those who do the task (RoleFunctions), last 30 days"),
        highlight=[x for x in t2["label_n"] if x.startswith(("Writing code", "Writing tests", "Debugging", "Documenting"))])
    components.show_figure(fig, "Fair denominator: someone who never deploys is not counted as \"not delegating deployment\".")
else:
    t2["group"] = t2["group"].astype(str)
    fig = charts.heatmap_share(t2, "label", "group", "share", f"Delegation rate by {dim_label.lower()}",
                               charts.source_note(2026, lab, "see each cell (≥ 30)", "delegate among those who do the task"))
    components.show_figure(fig)
components.masked_groups_notice(t2.attrs.get("masked_groups", []), config.MIN_N)

# --- F3: usefulness vs satisfaction per phase -------------------------------------
st.subheader("3 · Useful is not always satisfying: the case of implementation")
t3 = ax.usefulness_vs_satisfaction(pop26)
c1, c2 = st.columns(2)
with c1:
    fig = charts.scatter_claim(
        t3, "useful", "improved", "phase",
        "Implementation is rated useful, yet it is where satisfaction drops most often",
        charts.source_note(2026, lab, f"{int(t3['base'].min())}-{int(t3['base'].max())}",
                           "AIImpact (excluding \"Not applicable\") and AISat"),
        highlight="Implementation", xlabel="Rate AI useful or very useful", ylabel="Satisfaction up with AI")
    components.show_figure(fig)
with c2:
    t4 = t3.rename(columns={"decreased": "share"})
    t4["label"] = t4["phase"] + " (n = " + t4["base_s"].astype(str) + ")"
    impl = t4[t4["phase"] == "Implementation"]
    fig = charts.barh_claim(
        t4, "label", "share",
        f"{impl['share'].iloc[0]:.0%} say AI lowered their satisfaction in implementation",
        charts.source_note(2026, lab, int(t4["base_s"].max()), "AISat, \"Somewhat / Greatly decreased\""),
        highlight=list(impl["label"]), ci=False)
    components.show_figure(fig, "Coaching lead: preserve the design and problem-solving share of developers' work.")

st.info("**2025: not comparable.** The 2025 question on tasks (`AITool…`) used different answers "
        "(HARMONISATION.md). This axis shows 2026 only.")

components.explore_block(pop26, {
    "Tasks where AI is already used": ("AIWorkCurrentlyUse", True),
    "Tasks where they want more": ("AIWorkExpectMore", True),
    "Tasks they do not plan to use AI for": ("AIWorkDoNotPlanToUse", True),
    "Tasks delegated (30 days)": ("KnowAgentDelegate", True),
    "Usefulness: implementation": ("AIImpact_2", False),
}, lab, "ax3", labels={**ax.TASK_FR, **ax.FUNCTION_FR})

components.question_expander(list(ax.STATUS_COLUMNS) + ["KnowAgentDelegate", "RoleFunctions", "AIImpact_2", "AISat_2"])
components.limits_box()
