"""Blocs d'affichage réutilisés par toutes les pages."""
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from soai import config, schema

ARBITRAGES = {
    1: ("Scope", "Who should get a license in 2027?",
        "A. all 2,000 developers · B. targeting by profile with a gradual ramp-up"),
    2: ("Quality guardrails", "What should be required on client projects?",
        "A. nothing beyond the current review · B. stronger review of generated code + mandatory tests"),
    3: ("Priority use cases", "Which tasks should AI be pushed on in the offers?",
        "A. code generation everywhere · B. 3 to 5 targeted tasks where use and appetite are strong"),
    4: ("Tools", "Which tools to approve, and is a sovereign option needed?",
        "A. a single tool for everyone · B. a main tool + a European option (Mistral AI)"),
    5: ("Support", "Which charter and which training?",
        "A. a usage charter alone · B. charter + peer training + AI champions in each office"),
}


def _fmt_n(n) -> str:
    return f"{int(n):,}"


def population_banner(pop: pd.DataFrame, year: int, label: str) -> None:
    st.info(f"**Population**: {label} · **{year}** · **n = {_fmt_n(len(pop))}** · {config.VOLUNTEER_NOTE}.")


def show_figure(fig, caption: str | None = None) -> None:
    st.pyplot(fig, width="stretch")
    plt.close(fig)
    if caption:
        st.caption(caption)


def kpi(label: str, value: str, n: int, help_text: str | None = None, delta: str | None = None) -> None:
    st.metric(label, value, delta=delta, help=help_text, delta_color="off")
    st.caption(f"n = {_fmt_n(n)} respondents")


def masked_groups_notice(masked: list[str], min_n: int) -> None:
    if masked:
        st.caption(f"Hidden groups (fewer than {min_n} respondents): " + ", ".join(map(str, masked)) + ".")


def arbitrage_box(numero: int, recommandation: str) -> None:
    nom, question, options = ARBITRAGES[numero]
    st.markdown(
        f"> **Claire's decision {numero} · {nom}** (executive committee, 14 January 2027)  \n"
        f"> {question}  \n> *Options: {options}*  \n> **What this axis says:** {recommandation}")


def question_expander(columns: list[str], year: int = 2026) -> None:
    with st.expander("Exact survey questions"):
        for c in columns:
            try:
                txt = schema.question_text(c, year)
            except Exception:  # schéma indisponible : on affiche le nom de colonne
                txt = c
            st.markdown(f"- `{c}` ({year}): {txt}")


def limits_box() -> None:
    with st.expander("What we don't know", expanded=False):
        st.markdown(
            "- **Self-selected** sample (Stack Overflow readers, rather engaged): representative neither "
            "of French developers nor of Altaïs consultants.\n"
            "- The number of respondents in France drops between 2025 (1,409) and 2026 (794); about 380 people "
            "answered the AI questions.\n"
            "- Many 2026 AI questions are asked **to AI users only**: their shares only hold for them.\n"
            "- We measure **statements**, not actual productivity or code quality, nor any ROI.\n"
            "- **Non-response** rises in 2026 (497 answers to `AISelect` out of 612, vs 1,087 out of 1,127 in 2025).\n"
            "- The sentiment wording changes between years (\"Favorable\" in 2025, \"Somewhat favorable\" in 2026).")


def explore_block(pop: pd.DataFrame, questions: dict[str, tuple[str, bool]], label: str,
                  key_prefix: str, breakdowns: dict[str, str] | None = None,
                  labels: dict[str, str] | None = None) -> None:
    """Vue « explorer librement » : le lecteur choisit une question et une ventilation.

    questions : {libellé affiché: (colonne, choix_multiples)} ; labels : traductions des modalités.
    """
    from soai import charts, metrics, population  # import local : évite un cycle au chargement

    breakdowns = breakdowns or population.BREAKDOWNS
    v = st.session_state.get("filters_version", 0)
    st.subheader("Explore freely")
    c1, c2, c3 = st.columns([2, 2, 1])
    q = c1.selectbox("Question", list(questions), key=f"{key_prefix}_q_{v}")
    b = c2.selectbox("Breakdown", list(breakdowns), key=f"{key_prefix}_b_{v}")
    top = c3.number_input("Max. answers", 3, 15, 6, key=f"{key_prefix}_top_{v}")
    col, multi = questions[q]
    by = breakdowns[b]
    t = metrics.share_by(pop, col, by, multi=multi)
    masked = t.attrs.get("masked_groups", [])
    if t.empty:
        st.info("No group reaches the respondent threshold for this combination.")
        masked_groups_notice(masked, config.MIN_N)
        return
    keep = (t.groupby("answer")["n"].sum().sort_values(ascending=False).head(int(top)).index)
    t = t[t["answer"].isin(keep)].copy()
    t["answer"] = t["answer"].map(labels or {}).fillna(t["answer"]).astype(str).str.slice(0, 45)
    bases = t.groupby("group", observed=True)["base"].first()
    t["group"] = [f"{g} (n = {bases[g]})" for g in t["group"]]
    fig = charts.heatmap_share(
        t, "group", "answer", "share", f"{q} by {b.lower()}",
        charts.source_note(2026, label, int(bases.sum()),
                           "share of respondents in each group" + ("; multi-select" if multi else "")))
    show_figure(fig, "How to read: each cell = share of the group's respondents (row) who chose the answer (column).")
    masked_groups_notice(masked, config.MIN_N)
