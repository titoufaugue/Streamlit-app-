# Axe 5 · Organisation, adhésion et formation (M5)

**Arbitrage 5 de Claire :** charte d'usage seule (A) ou charte + formation par les pairs + référents IA par agence (B) ?
**Question :** pourquoi l'enthousiasme recule-t-il ? Une charte suffit-elle ? Comment apprennent-ils ?

## Ce que dit l'axe

| Constat | Chiffre | Base |
|---|---|---|
| Avis favorable des utilisateurs, 2025 → 2026 (harmonisé) | 72,1 % → 57,4 % | 761 → 378 |
| Même chiffre sans restreindre aux utilisateurs (trompeur) | ~55 % → 57 % | tous les répondants |
| Recul ailleurs : Allemagne / Royaume-Uni / États-Unis | 64 → 60 % / 71 → 57 % / 70 → 63 % | 1 096 / 720 / 2 492 (2026) |
| Usage « laissé libre à chacun » / outils approuvés + consignes | 32 % / 23 % | 456 |
| Avis favorable selon l'encadrement | 51 % à 63 % (intervalles qui se chevauchent) | 30 à 112 par mode |
| Apprennent l'IA par les collègues ou sur le poste / par des formations en ligne | **47,8 %** / 9,7 % | 435 |
| 1re raison d'éviter l'IA : peur de perdre ses compétences | 21,6 % | 450 |
| Mesure de coût la plus fréquente : plafonds d'usage | 38 % | 386 |

**Recommandation (option B) :** l'encadrement seul ne fait pas adhérer (l'avis favorable varie peu d'un mode à l'autre) ;
les collègues sont le premier canal d'apprentissage, loin devant les formations en ligne. D'où une charte **plus** une
formation par les pairs avec des référents IA par agence, qui répond aussi à la peur de perdre ses compétences.

## Code

| Fonction (`src/soai/axes/organisation.py`) | Rôle |
|---|---|
| `governance(pop)`, `governance_by(pop, by)` | `AIUse` (hors « ne sait pas ») par groupe |
| `sentiment_compare(pop25, pop26)` | Avis en 3 classes, utilisateurs, 2025 et 2026 |
| `favorable_compare(pop25, pop26, users_only)` | Version harmonisée et version trompeuse |
| `sentiment_benchmark(raw25, raw26, countries)` | Le recul par pays |
| `sentiment_by_governance(pop)` | Avis favorable × encadrement (résultat honnête) |
| `avoidance_reasons(pop)`, `learning_channels(pop)`, `cost_controls(pop)`, `tool_strategy(pop)` | `AIAvoid`, `LearnAIHow`, `AIToken`, `AITry` |

**Page `pages/5_Organisation_et_adhesion.py`** — filtres propres : ventilation (`ax5_dim`, taille d'organisation par
défaut), mode d'encadrement mis en avant (`ax5_gov`), bascule utilisateurs (`ax5_users`), vue formation / freins / coûts
(`ax5_view`). Figures : F1 encadrement par taille ; F2 avis 2025 → 2026 + benchmark 4 pays ; F3 avis × encadrement ;
F4 formation / freins / coûts ; explorer librement.

**Tests `tests/test_axis5.py`** : le piège de l'avis, 3 classes = 100 %, faible écart selon l'encadrement, collègues en tête.

## Décisions propres à l'axe

- Avis comparé sur les **seuls utilisateurs** (en 2026, presque seuls eux répondent).
- « Ne sait pas » exclu d'`AIUse` dans les répartitions ; groupes < 30 masqués.
- Benchmark de l'avis limité à 4 pays à gros effectifs.

## À savoir expliquer à l'oral

Pourquoi la comparaison sans restriction masque la baisse ; pourquoi un écart de 51 % à 63 % n'est pas significatif
(intervalles de Wilson qui se chevauchent, bases de 30 à 112) ; pourquoi « collègues » mène à « référents par agence ».
