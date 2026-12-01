"""Axe 2 · Capacité, confiance et qualité (M2) : arbitrage 2, imposer revue renforcée et tests ?"""
import streamlit as st

import ui  # noqa: F401
from soai import charts, config, population
from soai.axes import confidence as ax
from ui import cache, components, state

st.set_page_config(page_title="Axe 2 · Confiance", layout="wide")
f = state.sidebar_filters()
pop26 = cache.get_population(2026, f["countries"], f["statuses"], f["industry"])
pop25 = (cache.get_population(2025, f["countries"], f["statuses"])
         if f["compare_2025"] and f["industry"] is None else None)
lab = f["label_2026"]
v = st.session_state["filters_version"]

st.title("Chez les utilisateurs interrogés, plus la confiance est grande, moins on vérifie : la vérification doit être imposée, pas laissée à chacun")
components.arbitrage_box(
    2, "option B : revue renforcée du code généré et tests obligatoires sur les projets clients. "
       "La confiance est conditionnelle, et ceux qui font le plus confiance sont ceux qui vérifient le moins.")
components.population_banner(pop26, 2026, lab)

# --- F1 : capacité perçue 2025 -> 2026, bascule brute / harmonisée ------------------
st.subheader("1 · La capacité perçue a presque doublé… à condition de bien comparer")
mode = st.radio("Comparaison", ["Harmonisée (utilisateurs, hors « je ne sais pas »)", "Brute (le piège)"],
                horizontal=True, key=f"ax2_mode_{v}")
harmonised = mode.startswith("Harmonisée")
if pop25 is not None:
    t1 = ax.complex_compare(pop25, pop26, harmonised=harmonised)
    nu = ax.non_users_answering_complex(pop25, pop26)
    title = ("Chez les utilisateurs, la part qui juge l'IA bonne sur les tâches complexes a presque doublé"
             if harmonised else "Comparaison brute : la hausse paraît encore plus forte, mais elle est faussée")
    fig = charts.compare_bars(t1, title, charts.source_note(
        "2025 et 2026", lab, f"{int(t1['base'].iloc[0])} (2025), {int(t1['base'].iloc[1])} (2026)",
        "AIComplex, " + ("harmonisé : ai_complex_pos (HARMONISATION.md)" if harmonised else "NON harmonisé")))
    components.show_figure(fig)
    if harmonised:
        st.caption("Règle : on garde les seuls utilisateurs d'IA et on exclut « I don't use AI tools for complex "
                   "tasks / I don't know ». Les libellés de réponse sont identiques en 2025 et 2026.")
    else:
        st.warning(f"**Pourquoi c'est faux :** en 2025, {nu[2025]} non-utilisateurs ont répondu à cette question "
                   f"(en 2026, {nu[2026]} seulement) et « je ne sais pas » reste dans le dénominateur. "
                   "On ne compare donc pas les mêmes personnes. Revenez à la comparaison harmonisée.")
else:
    st.info("Comparaison 2025 désactivée (case décochée ou zoom ESN actif).")
    r = population  # noqa: F841

# --- F2 : confiance par profil -----------------------------------------------------
st.subheader("2 · Une confiance conditionnelle, quel que soit le profil")
c1, c2 = st.columns(2)
dims = {k: val for k, val in population.BREAKDOWNS.items()
        if val in ("exp_band", "role_group", "ICorPM", "org_size", "Industry")}
dim_label = c1.selectbox("Ventiler par", list(dims), key=f"ax2_dim_{v}")
by = dims[dim_label]
t2 = ax.trust_distribution(pop26, by)
if not t2.empty:
    bases = t2.groupby("group")["base"].first()
    t2["group_n"] = [f"{g} (n = {bases[g]})" for g in t2["group"]]
    fig = charts.stacked_100(
        t2, "group_n", "label", "share",
        f"Dans chaque groupe, « seulement si je peux vérifier » est la réponse la plus fréquente",
        charts.source_note(2026, lab, int(bases.sum()), "AITrust, hors « ne sait pas »"),
        order=[ax.TRUST_FR[k] for k in ax.TRUST_ORDER], highlight=ax.TRUST_FR[ax.VERIFY])
    components.show_figure(fig)
components.masked_groups_notice(t2.attrs.get("masked_groups", []), config.MIN_N)

# --- F3 : erreurs coûteuses et vérifications ------------------------------------
st.subheader("3 · Ce qu'ils craignent, et ce qu'ils vérifient déjà")
c1, c2 = st.columns(2)
with c1:
    t3 = ax.costly_errors(pop26)
    err = st.selectbox("Erreur à mettre en avant", list(t3["label"]), key=f"ax2_err_{v}")
    sel = t3[t3["label"] == err].iloc[0]
    fig = charts.barh_claim(
        t3, "label", "share",
        f"« {err} » : citée par {sel['share']:.0%} des utilisateurs comme erreur coûteuse",
        charts.source_note(2026, lab, int(t3["base"].iloc[0]), "Disruption, choix multiples (total > 100 %)"),
        highlight=err)
    components.show_figure(fig)
with c2:
    t4 = ax.verification_practices(pop26)
    asis = t4[t4["answer"] == ax.AS_IS]["share"].iloc[0]
    fig = charts.barh_claim(
        t4, "label", "share", f"Seuls {asis:.0%} utilisent le code de l'IA tel quel : la vérification est déjà la norme",
        charts.source_note(2026, lab, int(t4["base"].iloc[0]), "AIWorkNext, choix multiples"),
        highlight=["L'utilisent tel quel", "Inspectent tests et sécurité"])
    components.show_figure(fig)

# --- F4 : le paradoxe confiance / vérification ------------------------------------
st.subheader("4 · Le paradoxe : plus de confiance, moins de vérification")
t5 = ax.trust_vs_verification(pop26)
if not t5.empty:
    t5["label_n"] = t5["label"] + " (n = " + t5["base"].astype(str) + ")"
    fig = charts.dumbbell(
        t5, "label_n", "as_is", "inspect",
        "Ceux qui font confiance « pour beaucoup de tâches » inspectent moins les tests et utilisent plus le code tel quel",
        charts.source_note(2026, lab, int(t5["base"].sum()), "AITrust × AIWorkNext ; groupes < 30 masqués"),
        "Utilisent tel quel", "Inspectent tests et sécurité")
    components.show_figure(fig, "Lecture : pour chaque niveau de confiance, part qui utilise le code tel quel (gris) "
                                "et part qui inspecte les tests et la sécurité (rouge).")
    components.masked_groups_notice(t5.attrs.get("masked_groups", []), config.MIN_N)
    st.markdown("**Implication pour Claire :** la vérification ne peut pas reposer sur la méfiance individuelle, "
                "qui recule avec l'habitude. Il faut l'inscrire dans le processus (revue du code généré, tests "
                "obligatoires).")

with st.expander("Zoom ESN (exploratoire) : utilisation « telle quelle » par secteur"):
    t6 = ax.use_as_is_rate(pop26, "Industry")
    if not t6.empty:
        t6["label"] = t6["group"].str.slice(0, 40) + " (n = " + t6["base"].astype(str) + ")"
        esn = t6[t6["group"] == config.ESN_INDUSTRY]["label"].tolist()
        fig = charts.barh_claim(
            t6, "label", "share", "Piste à vérifier : le code est plus souvent utilisé tel quel dans les ESN",
            charts.source_note(2026, lab, int(t6["base"].sum()), "AIWorkNext « Use as-is » ; petits effectifs"),
            highlight=esn)
        components.show_figure(fig, "Exploratoire : effectifs proches du seuil, intervalles larges. À ne pas "
                                    "présenter comme un résultat.")
        components.masked_groups_notice(t6.attrs.get("masked_groups", []), config.MIN_N)

# --- 2025 à part (non comparable) ---------------------------------------------
if pop25 is not None:
    with st.expander("2025 : confiance dans l'exactitude (AIAcc), non comparable à AITrust"):
        t7 = ax.accuracy_trust_2025(pop25)
        fig = charts.barh_claim(
            t7, "label", "share", "En 2025, la défiance dominait déjà",
            charts.source_note(2025, f["label_2025"], int(t7["base"].iloc[0]), "AIAcc"),
            highlight=["Plutôt défiance", "Forte défiance"], sort=False)
        components.show_figure(fig, "Non comparable : AIAcc est une échelle de confiance en 5 points ; AITrust 2026 "
                                    "décrit des conditions de confiance (HARMONISATION.md).")

components.explore_block(pop26, {
    "Niveau de confiance (AITrust)": ("AITrust", False),
    "Capacité sur les tâches complexes (AIComplex)": ("AIComplex", False),
    "Erreurs les plus coûteuses (Disruption)": ("Disruption", True),
    "Vérifications (AIWorkNext)": ("AIWorkNext", True),
    "Importance de la source citée par l'IA": ("KnowledgeSourceAI", False),
}, lab, "ax2", labels={**ax.TRUST_FR, **ax.DISRUPTION_FR, **ax.VERIFY_FR, **ax.COMPLEX_FR})

components.question_expander(["AIComplex", "AITrust", "Disruption", "AIWorkNext", "KnowledgeSourceAI"])
if pop25 is not None:
    components.question_expander(["AIComplex", "AIAcc"], year=2025)
components.limits_box()
