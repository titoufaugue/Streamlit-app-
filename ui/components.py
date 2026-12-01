"""Blocs d'affichage réutilisés par toutes les pages."""
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from soai import config, schema

ARBITRAGES = {
    1: ("Périmètre", "À qui donner une licence en 2027 ?",
        "A. les 2 000 développeurs · B. ciblage par profil avec montée en charge"),
    2: ("Garde-fous qualité", "Que faut-il imposer sur les projets clients ?",
        "A. rien de plus que la revue actuelle · B. revue renforcée du code généré + tests obligatoires"),
    3: ("Cas d'usage prioritaires", "Sur quelles tâches pousser l'IA dans les offres ?",
        "A. génération de code partout · B. 3 à 5 tâches ciblées où l'usage et l'envie sont forts"),
    4: ("Outils", "Lesquels référencer, et faut-il une option souveraine ?",
        "A. un seul outil pour tous · B. un outil principal + une option européenne (Mistral AI)"),
    5: ("Accompagnement", "Quelle charte et quelle formation ?",
        "A. charte d'usage seule · B. charte + formation par les pairs + référents IA par agence"),
}


def _fmt_n(n) -> str:
    return f"{int(n):,}".replace(",", " ")


def population_banner(pop: pd.DataFrame, year: int, label: str) -> None:
    st.info(f"**Population** : {label} · **{year}** · **n = {_fmt_n(len(pop))}** · {config.VOLUNTEER_NOTE}.")


def show_figure(fig, caption: str | None = None) -> None:
    st.pyplot(fig, width="stretch")
    plt.close(fig)
    if caption:
        st.caption(caption)


def kpi(label: str, value: str, n: int, help_text: str | None = None, delta: str | None = None) -> None:
    st.metric(label, value, delta=delta, help=help_text, delta_color="off")
    st.caption(f"n = {_fmt_n(n)} répondants")


def masked_groups_notice(masked: list[str], min_n: int) -> None:
    if masked:
        st.caption(f"Groupes masqués (moins de {min_n} répondants) : " + ", ".join(map(str, masked)) + ".")


def arbitrage_box(numero: int, recommandation: str) -> None:
    nom, question, options = ARBITRAGES[numero]
    st.markdown(
        f"> **Arbitrage {numero} de Claire · {nom}** (comité de direction du 14/01/2027)  \n"
        f"> {question}  \n> *Options : {options}*  \n> **Ce que dit cet axe :** {recommandation}")


def question_expander(columns: list[str], year: int = 2026) -> None:
    with st.expander("Questions exactes du sondage"):
        for c in columns:
            try:
                txt = schema.question_text(c, year)
            except Exception:  # schéma indisponible : on affiche le nom de colonne
                txt = c
            st.markdown(f"- `{c}` ({year}) : {txt}")


def limits_box() -> None:
    with st.expander("Ce qu'on ne sait pas", expanded=False):
        st.markdown(
            "- Échantillon **auto-sélectionné** (lecteurs de Stack Overflow, plutôt engagés) : ni représentatif "
            "des développeurs français, ni des consultants d'Altaïs.\n"
            "- Le nombre de répondants en France chute entre 2025 (1 409) et 2026 (794) ; sur les questions IA, ~380 personnes.\n"
            "- Beaucoup de questions IA 2026 ne sont posées **qu'aux utilisateurs** : leurs parts ne valent que pour eux.\n"
            "- On mesure des **déclarations**, pas la productivité ni la qualité réelles du code, ni un ROI.\n"
            "- La **non-réponse** progresse en 2026 (497 réponses à `AISelect` sur 612, contre 1 087 sur 1 127 en 2025).\n"
            "- La formulation de l'avis change entre les années (« Favorable » en 2025, « Somewhat favorable » en 2026).")


def explore_block(pop: pd.DataFrame, questions: dict[str, tuple[str, bool]], label: str,
                  key_prefix: str, breakdowns: dict[str, str] | None = None,
                  labels: dict[str, str] | None = None) -> None:
    """Vue « explorer librement » : le lecteur choisit une question et une ventilation.

    questions : {libellé affiché: (colonne, choix_multiples)} ; labels : traductions des modalités.
    """
    from soai import charts, metrics, population  # import local : évite un cycle au chargement

    breakdowns = breakdowns or population.BREAKDOWNS
    v = st.session_state.get("filters_version", 0)
    st.subheader("Explorer librement")
    c1, c2, c3 = st.columns([2, 2, 1])
    q = c1.selectbox("Question", list(questions), key=f"{key_prefix}_q_{v}")
    b = c2.selectbox("Ventilation", list(breakdowns), key=f"{key_prefix}_b_{v}")
    top = c3.number_input("Modalités max.", 3, 15, 6, key=f"{key_prefix}_top_{v}")
    col, multi = questions[q]
    by = breakdowns[b]
    t = metrics.share_by(pop, col, by, multi=multi)
    masked = t.attrs.get("masked_groups", [])
    if t.empty:
        st.info("Aucun groupe n'atteint le seuil de répondants pour cette combinaison.")
        masked_groups_notice(masked, config.MIN_N)
        return
    keep = (t.groupby("answer")["n"].sum().sort_values(ascending=False).head(int(top)).index)
    t = t[t["answer"].isin(keep)].copy()
    t["answer"] = t["answer"].map(labels or {}).fillna(t["answer"]).astype(str).str.slice(0, 45)
    bases = t.groupby("group", observed=True)["base"].first()
    t["group"] = [f"{g} (n = {bases[g]})" for g in t["group"]]
    fig = charts.heatmap_share(
        t, "group", "answer", "share", f"{q} selon « {b.lower()} »",
        charts.source_note(2026, label, int(bases.sum()),
                           "part des répondants de chaque groupe" + (" ; choix multiples" if multi else "")))
    show_figure(fig, "Lecture : chaque case = part des répondants du groupe (ligne) qui ont choisi la modalité (colonne).")
    masked_groups_notice(masked, config.MIN_N)
