# Préparer la soutenance (20 min)

## Démo (5 min)

1. **Contexte (30 s)** : « Claire Lefèvre, CTO d'Altaïs Conseil, doit faire voter le Plan IA Delivery 2027 le 14 janvier.
   On lui pousse 2 000 licences. Notre app est son benchmark externe. »
2. **Tableau de bord (2 min)** : le titre est le message ; les 4 chiffres et leur n ; figure 1 (capacité ×2, avis en baisse) ;
   figure 2 (49 % ne font confiance que s'ils peuvent vérifier) ; figure 3 (code plausible mais faux) ; recommandation B.
3. **Axe 2 en direct (2 min)** : bascule « brute » → 22 % → 54 % ; expliquer les 301 non-utilisateurs de 2025 ;
   revenir à « harmonisée » → 32,5 % → 61 %. Puis le paradoxe : ceux qui font le plus confiance vérifient le moins.
4. **Filtre global (30 s)** : passer en Allemagne (« Country of residence »), montrer que tout se met à jour, puis « Reset filters ».

L'app et les docs sont en anglais ; ce guide reste en français pour la préparation du groupe.

## Ce que chacun doit savoir expliquer

| Question | Réponse courte |
|---|---|
| Qui est la population ? | Développeurs en activité (salariés + indépendants) résidant en France qui créent du code ; 612 en 2026, 1 127 en 2025 |
| Dénominateur d'un choix multiple ? | Les personnes qui ont répondu à la question, pas le nombre de réponses ; le total dépasse 100 % |
| Pourquoi masquer < 30 ? | Intervalle de confiance trop large (± 18 points) ; on liste les groupes masqués |
| Les deux pièges ? | `AIComplex` et avis favorable : en 2025 des non-utilisateurs répondaient, en 2026 non ; on compare les seuls utilisateurs |
| `AITrust` vs `AIAcc` ? | Échelles différentes (conditions de confiance vs niveau de confiance) : pas de comparaison |
| `cache_data` vs `session_state` ? | Le cache garde les données calculées (`cache_resource` pour la table brute partagée sans copie, `cache_data` pour les populations) ; la session garde les choix de l'utilisateur |
| Pourquoi pas de Streamlit dans `src/` ? | Logique testable sans l'app (pytest, notebooks) ; un test le vérifie |
| `filters_version` ? | Clé des widgets avec un numéro ; « Réinitialiser » l'augmente, Streamlit recrée les widgets par défaut |
| Wilson ? | Intervalle de confiance d'une proportion, fiable même pour des petits n |
| Pourquoi « volontaires » ? | Échantillon auto-sélectionné : on écrit « X % des répondants de [population] », jamais « des développeurs » |

## Modifications en direct (s'entraîner, chacune tient en 1 à 3 lignes)

| Demande | Où | Comment |
|---|---|---|
| Changer le seuil | `src/soai/config.py` | `MIN_N = 50` |
| Changer la couleur d'accent | `src/soai/config.py` | `ACCENT = "#1F77B4"` (et `primaryColor` dans `.streamlit/config.toml`) |
| Ajouter un pays au choix | `ui/state.py` | ajouter le nom anglais dans `COUNTRY_CHOICES` (+ libellé dans `population.COUNTRY_LABELS`) |
| Ajouter une ventilation | `src/soai/population.py` | ajouter `"Education": "Education"` dans `BREAKDOWNS` : elle apparaît dans tous les « Explore freely » |
| Modifier un titre-constat | la page concernée | changer la chaîne passée à `charts.barh_claim(...)` |
| Activer le zoom ESN | barre latérale | « Industry (2026) » → « IT services firms only (exploratory) » |
| Afficher les groupes masqués autrement | `ui/components.py` | `masked_groups_notice` |
| Changer le nombre de tâches de la liste courte | `pages/3_Uses_and_tasks.py` | `ax.shortlist(pop26, k=3)` |

## Questions pièges probables

- « Votre échantillon est-il représentatif ? » → Non : volontaires, plutôt engagés ; on le dit sur chaque figure et dans « Ce qu'on ne sait pas ».
- « Pouvez-vous promettre un gain de productivité ? » → Non, on mesure des déclarations, pas la productivité ni le ROI.
- « Pourquoi le n France baisse-t-il ? » → Moins de répondants en 2026 (794 contre 1 409) ; sur les questions IA, ~380.
- « Le zoom ESN prouve-t-il que les ESN vérifient moins ? » → Non, c'est une piste (n ≈ 70, intervalles larges).

## Checklist finale

- [ ] Clone vierge → `uv sync --locked` → app lancée sur la machine d'un autre membre.
- [ ] `uv run pytest` : 54 passed.
- [ ] Chaque figure : année, population, n, « volontaires ».
- [ ] Chaque comparaison 2025 renvoie à `HARMONISATION.md`.
- [ ] Chaque axe : arbitrage, recommandation d'une phrase, 3 figures, 2 filtres propres, explorer librement.
- [ ] Historique : chaque membre a des commits sur `main` (tronc commun) et sur sa branche d'axe ; tags posés.
