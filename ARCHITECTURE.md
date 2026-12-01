# Architecture

## Principe

La **logique** (téléchargement, population, harmonisation, calculs, graphiques) vit dans `src/soai/` et **n'importe
jamais Streamlit** (vérifié par `tests/test_data.py`). L'**interface** vit dans `app.py`, `pages/` et `ui/`. On peut donc
tester et réutiliser toute l'analyse sans lancer l'app (notebooks, tests).

## Arborescence

```
Streamlit-app-/
├── app.py                          # TABLEAU DE BORD : un message pour Claire
├── pages/1_Adoption.py … 5_Organisation_et_adhesion.py   # un axe = un arbitrage
├── ui/                             # Streamlit uniquement
│   ├── cache.py                    # cache : get_raw (cache_resource), get_population (cache_data)
│   ├── state.py                    # filtres globaux, session_state, réinitialiser
│   └── components.py               # bandeau population, figure, KPI, encadrés, explorer librement
├── src/soai/                       # logique pure, sans Streamlit
│   ├── config.py                   # chemins, URLs, MIN_N, couleurs, constantes
│   ├── data.py                     # CSV GitHub -> data/raw -> Parquet
│   ├── schema.py                   # libellés exacts des questions
│   ├── harmonize.py                # règles 2025 <-> 2026
│   ├── population.py               # population de référence, tranches, groupes, ventilations
│   ├── metrics.py                  # parts, n, base, Wilson, masquage < 30, comparaison d'années
│   ├── charts.py                   # 6 types de figures avec les 5 gestes
│   └── axes/                       # dashboard.py + un module par axe
├── scripts/download_data.py
├── notebooks/                      # 00 (exploration), 01 (cadrage), 01..05_explo_<axe>
├── docs/CADRAGE.md, docs/axes/axe_N.md
└── tests/                          # pytest : logique et chiffres clés sur les vraies données
```

## Flux des données

```
CSV GitHub (Git LFS)
  └─ data.download() ──> data/raw/survey_{année}.csv
       └─ data.load_survey(année) ──> data/processed/so_{année}.parquet (relu ensuite)
            └─ population.build_population(raw, année, pays, statuts, secteur)
                 ├─ harmonize.add_harmonised_columns()   (uses_ai, ai_sentiment_3, ai_complex_pos…)
                 └─ exp_band, role_group, org_size, ai_tool_count
                      └─ metrics.* / axes/*.py  ──> tableaux [answer|group, n, base, share, ci_low, ci_high]
                           └─ charts.*  ──> Figure Matplotlib (+ note de source)
                                └─ ui.components.show_figure()  ──> page Streamlit
```

## Fonctionnalités → fichiers et fonctions

| Fonctionnalité | Où |
|---|---|
| Télécharger les données (clone vierge) | `scripts/download_data.py`, `data.download`, `data.load_survey` |
| Population (612 / 1 127) | `population.build_population`, `population.population_label` |
| Comparaison 2025/2026 | `harmonize.*`, `metrics.compare_years`, `HARMONISATION.md` |
| Bon dénominateur, choix multiples | `metrics.share_single`, `metrics.share_multi` |
| Masquer les groupes < 30 | `metrics.share_by`, `metrics.rate_by` (`attrs["masked_groups"]`), `components.masked_groups_notice` |
| Intervalles de confiance | `metrics.wilson_ci` |
| Figures « 5 gestes » | `charts.barh_claim`, `compare_bars`, `stacked_100`, `dumbbell`, `scatter_claim`, `heatmap_share`, `source_note` |
| Tableau de bord (message, 4 KPI, 3 figures, brief) | `app.py`, `axes/dashboard.py` |
| Filtres globaux (pays, statut, secteur, 2025, réinitialiser) | `ui/state.sidebar_filters` |
| Encadré de l'arbitrage | `components.arbitrage_box` |
| Explorer librement (question × ventilation) | `components.explore_block`, `population.BREAKDOWNS` |
| Questions exactes, limites | `components.question_expander` (+ `schema.question_text`), `components.limits_box` |
| Axe 1 · Adoption | `axes/adoption.py`, `pages/1_Adoption.py` (détails : `docs/axes/axe_1.md`) |
| Axe 2 · Confiance | `axes/confidence.py`, `pages/2_Capacite_et_confiance.py` (`docs/axes/axe_2.md`) |
| Axe 3 · Tâches | `axes/usages.py`, `pages/3_Usages_et_taches.py` (`docs/axes/axe_3.md`) |
| Axe 4 · Outils | `axes/tools.py`, `pages/4_Outils_et_modeles.py` (`docs/axes/axe_4.md`) |
| Axe 5 · Organisation | `axes/organisation.py`, `pages/5_Organisation_et_adhesion.py` (`docs/axes/axe_5.md`) |

## Cache et session

- **Cache** (dans `ui/cache.py` uniquement) : garde en mémoire ce qui est **coûteux à calculer**.
  `get_raw(année)` utilise `st.cache_resource` : un seul exemplaire des réponses brutes, partagé sans copie (on ne le
  modifie jamais) et réduit aux colonnes utiles (`population.useful_columns`) pour tenir dans la mémoire d'un
  déploiement gratuit. `get_population(année, pays, statuts, secteur)` utilise `st.cache_data` : chaque appel reçoit
  sa propre copie. Les arguments sont des **tuples** (hashables). Les fonctions d'axe sont rapides et ne sont pas mises en cache.
- **`st.session_state`** (dans `ui/state.py`) garde les **choix de l'utilisateur** : `countries`, `statuses`,
  `industry`, `compare_2025`, `filters_version`. Chaque page appelle `state.sidebar_filters()` en premier : les filtres
  restent identiques d'une page à l'autre.
- **Réinitialiser** : chaque widget a une clé `nom_{filters_version}`. Le bouton remet les valeurs par défaut et
  augmente `filters_version` ; au rerun, Streamlit crée de nouveaux widgets avec les valeurs par défaut.
- Les widgets propres à un axe ont une clé préfixée (`ax1_…` à `ax5_…`) et suffixée par la version.

## Squelette d'une page d'axe

```python
f = state.sidebar_filters()                                   # 1. filtres globaux
pop26 = cache.get_population(2026, f["countries"], f["statuses"], f["industry"])
pop25 = cache.get_population(2025, ...) if f["compare_2025"] and f["industry"] is None else None
st.title("<constat>")                                         # 2. titre = conclusion
components.arbitrage_box(N, "<recommandation>")               # 3. arbitrage de Claire
components.population_banner(pop26, 2026, f["label_2026"])    # 4. population
# 5. filtres propres (ax{N}_…)  6. figures principale / nuance / forme  7. comparaison 2025
components.explore_block(...)                                 # 8. explorer librement
components.question_expander([...]); components.limits_box()  # 9. traçabilité et limites
```

## Tests

`uv run pytest` : 54 tests. Petits DataFrames fabriqués (dénominateurs, masquage, pièges) + chiffres clés sur les vraies
données (ignorés si les données ne sont pas téléchargées).
