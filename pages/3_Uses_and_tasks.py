"""Axe 3 · Usages et tâches (M3) : arbitrage 3, sur quelles 3 à 5 tâches pousser l'IA ?"""
import streamlit as st

import ui  # noqa: F401
from soai import charts, config, population
from soai.axes import usages as ax
from ui import cache, components, state

st.set_page_config(page_title="Axe 3 · Tâches", layout="wide")
f = state.sidebar_filters()
pop26 = cache.get_population(2026, f["countries"], f["statuses"], f["industry"])
lab = f["label_2026"]
v = st.session_state["filters_version"]

st.title("Débogage, code, tests, documentation : l'IA est déjà là, et la sécurité est la tâche la plus demandée")
components.arbitrage_box(
    3, "option B : centrer les offres sur 4 tâches déjà adoptées (débogage, code dans un domaine connu, tests, "
       "documentation) et piloter la sécurité, où l'envie dépasse l'usage. Laisser de côté la production et la communication.")
components.population_banner(pop26, 2026, lab)

# --- Filtres propres -----------------------------------------------------------
c1, c2 = st.columns(2)
statuses = c1.multiselect("Statuts affichés (matrice)", list(ax.STATUS_COLUMNS.values()),
                          default=["Utilisent déjà", "En veulent plus", "N'envisagent pas"], key=f"ax3_status_{v}")
all_tasks = list(ax.TASK_FR.values())
tasks = c2.multiselect("Tâches (vide = toutes)", all_tasks, key=f"ax3_tasks_{v}")

# --- F1 : carte de déploiement -------------------------------------------------------
st.subheader("1 · Carte de déploiement : où l'IA est utilisée, et où on en veut plus")
d = ax.deployment_map(pop26)
if tasks:
    d = d[d["label"].isin(tasks)]
base = int(d["base"].iloc[0]) if len(d) else 0
short = ax.shortlist(pop26)
top_more = d.sort_values("more", ascending=False).iloc[0] if len(d) else None
if len(d):
    fig = charts.scatter_claim(
        d, "current", "more", "label",
        f"En haut à droite, les tâches à pousser ; « {top_more['label']} » est la plus demandée "
        f"({top_more['more']:.0%} en veulent plus)",
        charts.source_note(2026, lab, base, "matrice AIWork…, base = répondants à la matrice"),
        highlight=list(short["label"]) + [top_more["label"]],
        xlabel="Utilisent déjà l'IA pour cette tâche", ylabel="Veulent l'utiliser davantage l'an prochain")
    components.show_figure(fig, "Les pointillés marquent les médianes. En rouge : la liste courte proposée à Claire. "
                                "Les points sans étiquette sont détaillés dans le tableau ci-dessous.")
    with st.expander("Tableau de la carte"):
        st.dataframe(d[["label", "current", "more", "refuse", "potential"]]
                     .rename(columns={"label": "Tâche", "current": "Utilisent", "more": "En veulent plus",
                                      "refuse": "N'envisagent pas", "potential": "Potentiel"})
                     .style.format({c: "{:.0%}" for c in ["Utilisent", "En veulent plus", "N'envisagent pas", "Potentiel"]}),
                     hide_index=True)
st.markdown("**Liste courte pour les offres** (potentiel = utilisent déjà + en veulent plus, hors tâches "
            "refusées par plus de monde qu'elles n'en utilisent) : "
            + ", ".join(f"{r.label} ({r.current:.0%} + {r.more:.0%})" for r in short.itertuples()) + ".")

with st.expander("Matrice complète tâche × statut"):
    m = ax.task_matrix(pop26)
    m = m[m["status"].isin(statuses or list(ax.STATUS_COLUMNS.values()))]
    if tasks:
        m = m[m["label"].isin(tasks)]
    fig = charts.heatmap_share(m, "label", "status", "share", "Statut de chaque tâche vis-à-vis de l'IA",
                               charts.source_note(2026, lab, base, "une réponse par tâche et par personne"))
    components.show_figure(fig)

# --- F2 : taux de délégation ------------------------------------------------------------
st.subheader("2 · Ce qu'ils délèguent vraiment, parmi ceux qui font la tâche")
dims = {"Toute la population": None, **{k: val for k, val in population.BREAKDOWNS.items()
                                         if val in ("role_group", "exp_band", "org_size")}}
dim_label = st.selectbox("Ventiler par", list(dims), key=f"ax3_dim_{v}")
by = dims[dim_label]
t2 = ax.delegation_rate(pop26, by)
if by is None:
    t2["label_n"] = t2["label"] + " (n = " + t2["base"].astype(str) + ")"
    fig = charts.barh_claim(
        t2, "label_n", "share",
        f"Deux tiers des répondants qui codent délèguent l'écriture de code ; moins d'un sur dix délègue le déploiement",
        charts.source_note(2026, lab, int(t2["base"].max()),
                           "KnowAgentDelegate parmi ceux qui font la tâche (RoleFunctions), 30 derniers jours"),
        highlight=[x for x in t2["label_n"] if x.startswith(("Écrire du code", "Écrire des tests", "Déboguer", "Documenter"))])
    components.show_figure(fig, "Dénominateur juste : quelqu'un qui ne déploie jamais n'est pas compté comme « ne délègue pas le déploiement ».")
else:
    t2["group"] = t2["group"].astype(str)
    fig = charts.heatmap_share(t2, "label", "group", "share", f"Taux de délégation selon « {dim_label.lower()} »",
                               charts.source_note(2026, lab, "voir chaque case (≥ 30)", "délèguent parmi ceux qui font la tâche"))
    components.show_figure(fig)
components.masked_groups_notice(t2.attrs.get("masked_groups", []), config.MIN_N)

# --- F3 : utilité vs satisfaction par phase -----------------------------------------
st.subheader("3 · Utile n'est pas toujours satisfaisant : le cas de l'implémentation")
t3 = ax.usefulness_vs_satisfaction(pop26)
c1, c2 = st.columns(2)
with c1:
    fig = charts.scatter_claim(
        t3, "useful", "improved", "phase",
        "L'implémentation est jugée utile, mais c'est là que la satisfaction baisse le plus souvent",
        charts.source_note(2026, lab, f"{int(t3['base'].min())}-{int(t3['base'].max())}",
                           "AIImpact (hors « Not applicable ») et AISat"),
        highlight="Implémentation", xlabel="Jugent l'IA utile ou très utile", ylabel="Satisfaction en hausse avec l'IA")
    components.show_figure(fig)
with c2:
    t4 = t3.rename(columns={"decreased": "share"})
    t4["label"] = t4["phase"] + " (n = " + t4["base_s"].astype(str) + ")"
    impl = t4[t4["phase"] == "Implémentation"]
    fig = charts.barh_claim(
        t4, "label", "share",
        f"{impl['share'].iloc[0]:.0%} disent que l'IA a fait baisser leur satisfaction en implémentation",
        charts.source_note(2026, lab, int(t4["base_s"].max()), "AISat, « Somewhat / Greatly decreased »"),
        highlight=list(impl["label"]), ci=False)
    components.show_figure(fig, "Piste d'accompagnement : préserver la part de conception et de résolution de "
                                "problème dans le travail des développeurs.")

st.info("**2025 : non comparable.** La question 2025 sur les tâches (`AITool…`) utilisait d'autres modalités "
        "(HARMONISATION.md). Cet axe montre 2026 seulement.")

components.explore_block(pop26, {
    "Tâches où l'IA est déjà utilisée": ("AIWorkCurrentlyUse", True),
    "Tâches où ils en veulent plus": ("AIWorkExpectMore", True),
    "Tâches qu'ils n'envisagent pas": ("AIWorkDoNotPlanToUse", True),
    "Tâches déléguées (30 jours)": ("KnowAgentDelegate", True),
    "Utilité : implémentation": ("AIImpact_2", False),
}, lab, "ax3", labels={**ax.TASK_FR, **ax.FUNCTION_FR})

components.question_expander(list(ax.STATUS_COLUMNS) + ["KnowAgentDelegate", "RoleFunctions", "AIImpact_2", "AISat_2"])
components.limits_box()
