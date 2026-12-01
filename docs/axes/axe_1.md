# Axe 1 · Adoption et intensité (M1)

**Arbitrage 1 de Claire :** licences pour les 2 000 développeurs (A) ou ciblage par profil avec montée en charge (B) ?
**Question :** quels profils utilisent déjà l'IA chaque jour, lesquels restent à l'écart, par qui commencer ?

## Ce que dit l'axe (2026, développeurs en activité résidant en France)

| Constat | Chiffre | Base |
|---|---|---|
| Utilisent au moins un outil d'IA au travail | 77,5 % (2025 : 72,1 %, harmonisé) | 497 répondants à `AISelect` (1 087 en 2025) |
| … mais l'utilisent chaque jour | 56,7 % | 497 |
| Assistants de code / chat généraliste / agents / outils internes | 62,8 % / 53,5 % / 18,3 % / 14,9 % | 497 (choix multiples) |
| Usage quotidien : 0-2 ans d'expérience vs 21 ans et + | 42 % vs 66 % | 36 et 98 |
| Usage quotidien : organisations de 10 000 et + vs 20-99 | 42 % vs 61 % | 66 et 98 |
| Utilisateurs quotidiens qui y passent 2 h ou plus par jour | 51 % | 280 (`AIDaily`) |
| France vs Allemagne / États-Unis / Espagne | 77 % vs 86 % / 82 % / 91 % | 497 ; 1 299 ; 3 068 ; 287 |

**Recommandation (option B) :** l'adoption varie peu selon le profil (64 % à 86 %), l'usage quotidien beaucoup.
Étendre les licences par vagues en partant des profils déjà quotidiens (seniors, architectes), et accompagner les
juniors, chez qui l'usage quotidien est le plus faible.

## Code

| Fonction (`src/soai/axes/adoption.py`) | Rôle |
|---|---|
| `daily_user(pop)` | Au moins un outil « Daily » dans `AIFreq_1..4` ; NA si pas de réponse à `AISelect` |
| `adoption_by_tool(pop)` | Part par type d'outil, base = répondants à `AISelect` |
| `adoption_rate_by(pop, by, tool=None)` | Adoption + usage quotidien par groupe, Wilson, groupes < 30 masqués |
| `frequency_by_tool(pop)` | Fréquence par type d'outil, parmi ses utilisateurs |
| `daily_hours(pop)`, `tool_count_distribution(pop)` | Intensité (heures/jour, nombre d'outils borné 0-30) |
| `adoption_benchmark(raw, countries)` | Même population, autres pays |
| `adoption_compare(pop25, pop26)` | `uses_ai` harmonisé 2025 → 2026 |
| `priority_profiles(pop, by)` | Profils classés par usage quotidien, écart adoption − quotidien |

**Page `pages/1_Adoption.py`** — filtres propres : ventilation (`ax1_dim`), type d'outil (`ax1_tool`), pays du benchmark
(`ax1_bench`). Figures : F1 types d'outils (barres) ; F2 adoption vs quotidien par profil (haltères) ; F3 intensité
(heures, nombre d'outils, fréquence par outil) ; F4 benchmark pays ; F5 2025 → 2026 ; explorer librement.

**Tests `tests/test_axis1.py`** : NA de `daily_user`, base 497, masquage, quotidien ⊂ utilisateurs, benchmark.

## Décisions propres à l'axe

- « Usage quotidien » = au moins un type d'outil coché « Daily ». Base = répondants à `AISelect` : une personne sans
  « Daily » compte comme non quotidienne (les `AIFreq` ne sont posées qu'aux utilisateurs de chaque outil).
- Nombre d'outils regroupé en 0 / 1 / 2 / 3 / 4 / 5 et + (queue très fine au-delà de 5).
- Benchmark : mêmes filtres de population, seul le pays change.

## À savoir expliquer à l'oral

Pourquoi l'adoption seule ne suffit pas à cibler (elle est haute partout) ; pourquoi la base de l'usage quotidien est
`AISelect` ; pourquoi « Front-end & mobile » et « Data & IA » sont masqués (n = 21 et 29) ; la réserve sur `uses_ai`
(2025 : fréquence ; 2026 : types d'outils ; non-réponse plus forte).
