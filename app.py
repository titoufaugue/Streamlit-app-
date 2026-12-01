"""Main dashboard: ONE message for Claire Lefèvre (CTO of Altaïs Conseil).

Arc: hook (adoption) -> insight (perceived capability x2) -> aha (falling sentiment, conditional
trust, plausible but wrong code) -> action (option B: verification + training, licenses by profile).
"""
import streamlit as st

import ui  # noqa: F401  (adds src/ to the import path if needed)
from soai import charts, config
from soai.axes import dashboard as db
from ui import cache, components, state

st.set_page_config(page_title="AI & developers in France · Altaïs", layout="wide")
f = state.sidebar_filters()
pop26 = cache.get_population(2026, f["countries"], f["statuses"], f["industry"])
show25 = f["compare_2025"] and f["industry"] is None
pop25 = cache.get_population(2025, f["countries"], f["statuses"]) if show25 else None

st.title("AI looks twice as capable but wins fewer fans: fund verification before licenses")
st.markdown(
    "**For Claire Lefèvre, CTO of Altaïs Conseil · executive committee, 14 January 2027 · "
    "\"AI Delivery Plan 2027\"**  \n"
    "*External benchmark: what French developers say they do with AI, and what they think of it.*")
components.population_banner(pop26, 2026, f["label_2026"])
if pop25 is not None:
    st.caption(f"Comparison: {f['label_2025']} · 2025 · n = {len(pop25):,} · rules in HARMONISATION.md.")
elif f["industry"] is not None:
    st.caption("IT services zoom active: no 2025 comparison (no equivalent category in 2025).")

k = db.kpis(pop25, pop26)


def _row(table, year):
    t = table.set_index("year")
    return t.loc[year] if year in t.index else None


def _delta(table):
    a, b = _row(table, 2025), _row(table, 2026)
    if a is None:
        return None
    return f"{(b['share'] - a['share']) * 100:+.0f} pts vs 2025 ({a['share']:.0%}, n = {int(a['base'])})"


c1, c2, c3, c4 = st.columns(4)
with c1:
    r = _row(k["uses_ai"], 2026)
    components.kpi("Use at least one AI tool at work", f"{r['share']:.0%}", r["base"],
                   "Among respondents to the AISelect question. 2025: AISelect starts with \"Yes\".",
                   _delta(k["uses_ai"]))
with c2:
    r = _row(k["complex"], 2026)
    components.kpi("Rate AI good at complex tasks", f"{r['share']:.0%}", r["base"],
                   "AI users, excluding \"I don't know\" (harmonized).", _delta(k["complex"]))
with c3:
    r = _row(k["favorable"], 2026)
    components.kpi("Feel favorable toward AI", f"{r['share']:.0%}", r["base"],
                   "AI users, sentiment in 3 harmonized classes, excluding \"not sure\".", _delta(k["favorable"]))
with c4:
    v = k["verify"]
    components.kpi("Only trust it if they can verify", f"{v['share']:.0%}", v["base"],
                   "AITrust 2026: \"I trust it when I can easily verify the output\". Not comparable to 2025.",
                   "not comparable to 2025")

st.divider()
left, right = st.columns([1.1, 1])
with left:
    st.subheader("1 · Perceived capability up, buy-in down")
    cmp = db.capability_vs_sentiment(k)
    if not cmp.empty:
        note = charts.source_note("2025 and 2026", f["label_2026"],
                                  f"{cmp['n2025'].min()}-{cmp['n2025'].max()} (2025), "
                                  f"{cmp['n2026'].min()}-{cmp['n2026'].max()} (2026)",
                                  "harmonized (HARMONISATION.md)")
        fig = charts.dumbbell(cmp, "indicator", "y2025", "y2026",
                              "Among AI users, perceived capability nearly doubled, but favorable sentiment fell",
                              note, "2025", "2026")
        components.show_figure(fig)
    else:
        st.info("Tick \"Compare with 2025\" (outside the IT services zoom) to see the trend.")
with right:
    st.subheader("2 · Conditional trust")
    t = db.trust_table(pop26)
    fig = charts.barh_claim(t, "label", "share",
                            "Half of AI users only trust AI if they can verify the output",
                            charts.source_note(2026, f["label_2026"], int(t["base"].iloc[0]), "AITrust"),
                            highlight=db.TRUST_FR[db.VERIFY])
    components.show_figure(fig)

st.subheader("3 · What they fear: plausible but wrong code")
t = db.costly_errors_table(pop26)
fig = charts.barh_claim(t, "label", "share",
                        "\"Plausible but wrong code\": the AI error rated the most costly",
                        charts.source_note(2026, f["label_2026"], int(t["base"].iloc[0]),
                                           "Disruption, multi-select (total > 100%)"),
                        highlight=["Plausible but wrong code", "Hard-to-review generated code"])
components.show_figure(fig)

st.divider()
st.subheader("Recommendation for the 14 January committee: vote for option B")
st.success(
    "1. **Fund verification first**: stronger review of generated code and mandatory tests on "
    "client projects (decision 2).  \n"
    "2. **Train through peers**, with AI champions in each office, on top of a charter (decision 5).  \n"
    "3. **Extend licenses by profile**, with a gradual ramp-up, rather than 2,000 licenses at once (decision 1), "
    "on 3 to 5 targeted tasks (decision 3) and with a European option for sensitive clients (decision 4).")

with st.expander("Brief for Claire (1 page)"):
    st.markdown(f"""
**AI looks twice as capable but wins fewer fans: fund verification before licenses.**

**In one sentence.** The French developers surveyed already use AI widely and rate it far more capable than
in 2025, but their enthusiasm is falling and their trust depends on being able to verify: the value will come
from the verification and training setup, not from the number of licenses.

**What we know.**
- Adoption: {_row(k['uses_ai'], 2026)['share']:.0%} of respondents in the population use at least one AI tool at work (n = {int(_row(k['uses_ai'], 2026)['base'])}).
- Perceived capability on complex tasks, among AI users: {_row(k['complex'], 2026)['share']:.0%} rate it good (n = {int(_row(k['complex'], 2026)['base'])}), vs 33% in 2025.
- Favorable sentiment among AI users: {_row(k['favorable'], 2026)['share']:.0%} (n = {int(_row(k['favorable'], 2026)['base'])}), vs 72% in 2025. The same decline appears in Germany, the United Kingdom and the United States.
- {k['verify']['share']:.0%} only trust AI if they can verify it (n = {k['verify']['base']}); "plausible but wrong code" is the most cited error.

**What we don't know.** The sample is made of volunteers and is not representative; we measure statements,
not actual productivity or quality; non-response rises in 2026; the sentiment wording changes.

**Recommendations.** Option B on all 5 decisions: verification (review + tests), peer training and AI champions,
licenses by profile, targeted tasks, a European option. Each axis details its decision.

**Source and method.** {config.SOURCE} 2025 and 2026, working developers living in France; harmonized
comparisons (HARMONISATION.md); 95% Wilson intervals; groups with fewer than {config.MIN_N} respondents hidden.
""")

st.subheader("Preparing each decision: the 5 axes")
cols = st.columns(5)
links = [
    ("pages/1_Adoption.py", "1 · Adoption", "Who should be equipped first?"),
    ("pages/2_Capability_and_trust.py", "2 · Trust", "Require review and tests?"),
    ("pages/3_Uses_and_tasks.py", "3 · Tasks", "Which tasks to push AI on?"),
    ("pages/4_Tools_and_models.py", "4 · Tools", "Which tool, and Mistral AI?"),
    ("pages/5_Organization_and_buy_in.py", "5 · Organization", "Charter alone or training?"),
]
for col, (path, label, question) in zip(cols, links):
    with col:
        st.page_link(path, label=label)
        st.caption(question)

components.question_expander(["AISelect", "AIComplex", "AISentiment", "AITrust", "Disruption"])
components.limits_box()
