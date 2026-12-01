# Axe 4 · Outils, modèles et souveraineté (M4)

**Arbitrage 4 de Claire :** un seul outil pour tous (A) ou un outil principal + une option européenne (B) ?
**Question :** quels outils sont à la fois utilisés et appréciés ? Mistral AI est-il crédible pour les clients sensibles ?

## Ce que dit l'axe

| Constat | Chiffre | Base |
|---|---|---|
| Assistants : Claude Code / GitHub Copilot / Cursor / Mistral Vibe (utilisés) | 69 % / 56 % / 22 % / 11 % | 331 |
| Taux d'admiration : Claude Code / Mistral Vibe / GitHub Copilot / Cursor | 47 % / 42 % / 28 % / 16 % | 228 / 38 / 184 / 73 utilisateurs |
| Fournisseurs : Anthropic / OpenAI / Google / **Mistral AI** (utilisés) | 77 % / 70 % / 39 % / **31 %** | 326 |
| Taux d'admiration : Anthropic / **Mistral AI** / Google / OpenAI | 64 % / **56 %** / 52 % / 37 % | 252 / 100 / 126 / 228 |
| Fournisseurs voulus pour la suite : Anthropic / **Mistral AI** / OpenAI | 76 % / **41 %** / 37 % | 230 |
| Mistral AI utilisé : France / Allemagne / Royaume-Uni / États-Unis | **31 %** / 15 % / 8 % / 6 % | 326 / 953 / 589 / 2 182 |
| Ont changé d'outil : pour la qualité / sur demande de l'organisation | 21 % / 13 % (61 % ont changé) | 355 |
| 2025 → 2026 : Anthropic / OpenAI / Mistral AI | 43 → 77 % / 82 → 70 % / 32 → 31 % | 480 → 326 |

**Recommandation (option B) :** un assistant principal (le plus utilisé et le plus admiré) et Mistral AI comme option
européenne pour les clients publics et bancaires : en France, sa base d'utilisateurs dépasse largement le seuil
(100 utilisateurs), elle est deux fois plus forte qu'en Allemagne et ses utilisateurs l'apprécient. 61 % ont déjà changé
d'outil : prévoir une clause de révision.

## Code

| Fonction (`src/soai/axes/tools.py`) | Rôle |
|---|---|
| `tool_usage(pop, category, metric)` | Part qui citent chaque outil (utilisé / voulu / admiré) |
| `admiration_rate(pop, category, min_n)` | Admiré ∩ utilisé / utilisé, outils < 30 utilisateurs masqués |
| `usage_vs_admiration(pop, category)` | Table appariée pour le nuage |
| `intention_table(pop, category)` | Utilisé vs voulu (haltères) |
| `switch_reasons(pop)` | `AIToolSwitch` |
| `vendor_benchmark(raw, countries)` | Fournisseurs par pays, même population |
| `vendor_compare(pop25, pop26)` | Fournisseurs 2025 (modèles regroupés) → 2026 |

**Page `pages/4_Outils_et_modeles.py`** — filtres propres : catégorie (`ax4_cat`), métrique (`ax4_metric`), pays
(`ax4_bench`), fournisseur mis en avant (`ax4_vendor`). Figures : F1 usage × admiration ; F2 classement + utilisé/voulu ;
F3 benchmark pays ; F4 raisons de changement ; F5 2025 → 2026 ; explorer librement.

**Tests `tests/test_axis4.py`** : dénominateur de l'admiration sur un cas fabriqué, masquage, Mistral France vs États-Unis,
harmonisation des fournisseurs 2025.

## Décisions propres à l'axe

- Taux d'admiration à la manière de Stack Overflow, mais **parmi les utilisateurs** de l'outil (une admiration sans usage est ignorée).
- La catégorie « Frameworks d'agents » est gardée pour montrer qu'aucun outil n'atteint 30 utilisateurs.
- « Other, please specify » exclu des classements.

## À savoir expliquer à l'oral

Le dénominateur de l'admiration ; pourquoi Mistral Vibe (38 utilisateurs) passe le seuil et Gemini Code Assist (26) non ;
la réserve modèles (2025) vs fournisseurs (2026) ; pourquoi Perplexity et Cohere sont exclus.
