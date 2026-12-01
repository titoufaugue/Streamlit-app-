# Axe 2 · Capacité, confiance et qualité (M2)

**Arbitrage 2 de Claire :** revue actuelle (A) ou revue renforcée du code généré + tests obligatoires (B) ?
**Question :** mes développeurs font-ils assez confiance à l'IA pour livrer son code ? Quelles erreurs craindre, que vérifient-ils ?

## Ce que dit l'axe

| Constat | Chiffre | Base |
|---|---|---|
| Jugent l'IA bonne sur les tâches complexes (utilisateurs, harmonisé) | 32,5 % → 60,8 % | 716 → 342 |
| Même chiffre sans harmonisation (le piège) | 22,4 % → 54,5 % | 1 080 → 382 |
| Ne font confiance que s'ils peuvent vérifier | 49,5 % (hors « ne sait pas ») | 380 |
| Font confiance pour des décisions importantes | 5,0 % | 380 |
| Erreur la plus coûteuse : code plausible mais faux / difficile à relire | 69,4 % / 60,3 % | 385 |
| Exécutent le code / le comparent au code existant / inspectent tests et sécurité / l'utilisent tel quel | 74,6 % / 63,3 % / 54,2 % / 9,3 % | 354 |
| **Paradoxe :** utilisent tel quel, selon la confiance | 0 % (méfiants, n = 61) → 15 % (« beaucoup de tâches », n = 52) | 335 |
| … inspectent tests et sécurité | 67 % (méfiants) → 40 % (« beaucoup de tâches ») | 335 |
| Zoom ESN (exploratoire) : utilisent tel quel | 17 % (n = 69) vs 3 % éditeurs (n = 67) | 166 |

**Recommandation (option B) :** la confiance est conditionnelle et, surtout, ceux qui font le plus confiance vérifient
le moins. La vérification ne peut pas reposer sur la méfiance individuelle : il faut l'inscrire dans le processus
(revue du code généré, tests obligatoires sur les projets clients).

## Code

| Fonction (`src/soai/axes/confidence.py`) | Rôle |
|---|---|
| `complex_compare(pop25, pop26, harmonised=True)` | Capacité perçue, harmonisée ou brute |
| `non_users_answering_complex(pop25, pop26)` | 301 non-utilisateurs en 2025, 2 en 2026 : la cause du piège |
| `trust_distribution(pop, by=None)` | `AITrust` hors « ne sait pas », éventuellement par groupe |
| `costly_errors(pop)`, `verification_practices(pop)` | `Disruption`, `AIWorkNext` (choix multiples) |
| `use_as_is_rate(pop, by=None)`, `verification_by(pop, by, practice)` | Taux d'une pratique, par groupe |
| `trust_vs_verification(pop)` | Niveau de confiance × pratiques (le paradoxe) |
| `accuracy_trust_2025(pop25)` | `AIAcc` 2025, montré à part (non comparable) |

**Page `pages/2_Capacite_et_confiance.py`** — filtres propres : bascule brute/harmonisée (`ax2_mode`), ventilation
(`ax2_dim`), erreur mise en avant (`ax2_err`). Figures : F1 capacité 2025 → 2026 ; F2 confiance par profil (empilé 100 %) ;
F3 erreurs et vérifications ; F4 paradoxe (haltères) ; zoom ESN ; `AIAcc` 2025 ; explorer librement.

**Tests `tests/test_axis2.py`** : les deux versions du piège, base 354 incluant « I do not use AI tools. », paradoxe.

## Décisions propres à l'axe

- `AITrust` : « Not sure / I do not use AI tools » exclu du dénominateur (380 au lieu de 382).
- `AIWorkNext` : la base garde les 7 personnes « I do not use AI tools. », qui n'apparaissent pas comme modalité.
- Le zoom ESN est présenté comme une **piste** (petits effectifs, intervalles larges), jamais comme un résultat.

## À savoir expliquer à l'oral

Le piège `AIComplex` (qui répond à la question chaque année) ; pourquoi `AITrust` ≠ `AIAcc` ; le paradoxe
confiance/vérification et pourquoi il plaide pour un processus imposé ; pourquoi le zoom ESN reste exploratoire.
