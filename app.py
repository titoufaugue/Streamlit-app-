"""Tableau de bord principal : UN message pour Claire Lefèvre (CTO d'Altaïs Conseil).

Arc : hook (adoption) -> insight (capacité perçue x2) -> aha (avis en baisse, confiance
conditionnelle, code plausible mais faux) -> action (option B : vérification + formation,
licences par profil).
"""
import streamlit as st

import ui  # noqa: F401  (ajoute src/ au chemin si besoin)
from soai import charts, config
from soai.axes import dashboard as db
from ui import cache, components, state

st.set_page_config(page_title="IA & développeurs en France · Altaïs", layout="wide")
f = state.sidebar_filters()
pop26 = cache.get_population(2026, f["countries"], f["statuses"], f["industry"])
show25 = f["compare_2025"] and f["industry"] is None
pop25 = cache.get_population(2025, f["countries"], f["statuses"]) if show25 else None

st.title("L'IA paraît deux fois plus capable, mais séduit moins : financer la vérification avant les licences")
st.markdown(
    "**Pour Claire Lefèvre, CTO d'Altaïs Conseil · comité de direction du 14 janvier 2027 · "
    "« Plan IA Delivery 2027 »**  \n"
    "*Benchmark externe : ce que des développeurs français déclarent faire et penser de l'IA.*")
components.population_banner(pop26, 2026, f["label_2026"])
if pop25 is not None:
    st.caption(f"Comparaison : {f['label_2025']} · 2025 · n = {len(pop25):,}".replace(",", " ")
               + " · règles dans HARMONISATION.md.")
elif f["industry"] is not None:
    st.caption("Zoom ESN actif : pas de comparaison 2025 (pas de catégorie équivalente en 2025).")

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
    components.kpi("Utilisent au moins un outil d'IA au travail", f"{r['share']:.0%}", r["base"],
                   "Parmi les répondants à la question AISelect. 2025 : AISelect commence par « Yes ».",
                   _delta(k["uses_ai"]))
with c2:
    r = _row(k["complex"], 2026)
    components.kpi("Jugent l'IA bonne sur les tâches complexes", f"{r['share']:.0%}", r["base"],
                   "Utilisateurs d'IA, hors « je ne sais pas » (harmonisé).", _delta(k["complex"]))
with c3:
    r = _row(k["favorable"], 2026)
    components.kpi("Ont un avis favorable sur l'IA", f"{r['share']:.0%}", r["base"],
                   "Utilisateurs d'IA, avis en 3 classes harmonisées, hors « pas sûr ».", _delta(k["favorable"]))
with c4:
    v = k["verify"]
    components.kpi("Ne s'y fient que s'ils peuvent vérifier", f"{v['share']:.0%}", v["base"],
                   "AITrust 2026 : « I trust it when I can easily verify the output ». Non comparable à 2025.",
                   "non comparable à 2025")

st.divider()
left, right = st.columns([1.1, 1])
with left:
    st.subheader("1 · Capacité perçue en hausse, adhésion en baisse")
    cmp = db.capability_vs_sentiment(k)
    if not cmp.empty:
        note = charts.source_note("2025 et 2026", f["label_2026"],
                                  f"{cmp['n2025'].min()}-{cmp['n2025'].max()} (2025), "
                                  f"{cmp['n2026'].min()}-{cmp['n2026'].max()} (2026)",
                                  "harmonisé (HARMONISATION.md)")
        fig = charts.dumbbell(cmp, "indicator", "y2025", "y2026",
                              "Chez les utilisateurs, la capacité perçue a presque doublé, mais l'avis favorable recule",
                              note, "2025", "2026")
        components.show_figure(fig)
    else:
        st.info("Cochez « Comparer avec 2025 » (hors zoom ESN) pour voir l'évolution.")
with right:
    st.subheader("2 · Une confiance conditionnelle")
    t = db.trust_table(pop26)
    fig = charts.barh_claim(t, "label", "share",
                            "La moitié des utilisateurs ne se fient à l'IA que s'ils peuvent vérifier le résultat",
                            charts.source_note(2026, f["label_2026"], int(t["base"].iloc[0]), "AITrust"),
                            highlight=db.TRUST_FR[db.VERIFY])
    components.show_figure(fig)

st.subheader("3 · Ce qu'ils craignent : du code plausible mais faux")
t = db.costly_errors_table(pop26)
fig = charts.barh_claim(t, "label", "share",
                        "« Code plausible mais faux » : l'erreur d'IA jugée la plus coûteuse",
                        charts.source_note(2026, f["label_2026"], int(t["base"].iloc[0]),
                                           "Disruption, choix multiples (total > 100 %)"),
                        highlight=["Code plausible mais faux", "Code généré difficile à relire"])
components.show_figure(fig)

st.divider()
st.subheader("Recommandation pour le comité du 14 janvier : voter l'option B")
st.success(
    "1. **Financer d'abord la vérification** : revue renforcée du code généré et tests obligatoires sur les "
    "projets clients (arbitrage 2).  \n"
    "2. **Former par les pairs** avec des référents IA par agence, en plus d'une charte (arbitrage 5).  \n"
    "3. **Étendre les licences par profil**, avec montée en charge, plutôt que 2 000 licences d'un coup (arbitrage 1), "
    "sur 3 à 5 tâches ciblées (arbitrage 3) et avec une option européenne pour les clients sensibles (arbitrage 4).")

with st.expander("Brief pour Claire (1 page)"):
    st.markdown(f"""
**L'IA paraît deux fois plus capable, mais séduit moins : financer la vérification avant les licences.**

**En une phrase.** Les développeurs français interrogés utilisent déjà massivement l'IA et la jugent bien plus
capable qu'en 2025, mais leur enthousiasme recule et leur confiance dépend de la possibilité de vérifier :
la valeur viendra du dispositif de vérification et de formation, pas du nombre de licences.

**Ce qu'on sait.**
- Adoption : {_row(k['uses_ai'], 2026)['share']:.0%} des répondants de la population utilisent au moins un outil d'IA au travail (n = {int(_row(k['uses_ai'], 2026)['base'])}).
- Capacité perçue sur les tâches complexes, chez les utilisateurs : {_row(k['complex'], 2026)['share']:.0%} la jugent bonne (n = {int(_row(k['complex'], 2026)['base'])}), contre 33 % en 2025.
- Avis favorable des utilisateurs : {_row(k['favorable'], 2026)['share']:.0%} (n = {int(_row(k['favorable'], 2026)['base'])}), contre 72 % en 2025. Même recul en Allemagne, au Royaume-Uni et aux États-Unis.
- {k['verify']['share']:.0%} ne font confiance que s'ils peuvent vérifier (n = {k['verify']['base']}) ; le « code plausible mais faux » est l'erreur la plus citée.

**Ce qu'on ne sait pas.** L'échantillon est volontaire et non représentatif ; on mesure des déclarations,
pas la productivité ni la qualité réelle ; la non-réponse progresse en 2026 ; la formulation de l'avis change.

**Recommandations.** Option B sur les 5 arbitrages : vérification (revue + tests), formation par les pairs et référents,
licences par profil, tâches ciblées, option européenne. Chaque axe détaille son arbitrage.

**Source et méthode.** {config.SOURCE} 2025 et 2026, développeurs en activité résidant en France ; comparaisons
harmonisées (HARMONISATION.md) ; intervalles de Wilson à 95 % ; groupes de moins de {config.MIN_N} masqués.
""")

st.subheader("Préparer chaque arbitrage : les 5 axes")
cols = st.columns(5)
links = [
    ("pages/1_Adoption.py", "1 · Adoption", "Qui équiper en premier ?"),
    ("pages/2_Capacite_et_confiance.py", "2 · Confiance", "Faut-il imposer revue et tests ?"),
    ("pages/3_Usages_et_taches.py", "3 · Tâches", "Sur quelles tâches pousser l'IA ?"),
    ("pages/4_Outils_et_modeles.py", "4 · Outils", "Quel outil, et Mistral AI ?"),
    ("pages/5_Organisation_et_adhesion.py", "5 · Organisation", "Charte seule ou formation ?"),
]
for col, (path, label, question) in zip(cols, links):
    with col:
        st.page_link(path, label=label)
        st.caption(question)

components.question_expander(["AISelect", "AIComplex", "AISentiment", "AITrust", "Disruption"])
components.limits_box()
