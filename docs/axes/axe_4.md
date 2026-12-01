# Axis 4 · Tools, models and sovereignty (M4)

**Claire's decision 4:** a single tool for everyone (A) or a main tool + a European option (B)?
**Question:** which tools are both used and liked? Is Mistral AI credible for sensitive clients?

## What the axis says

| Finding | Figure | Base |
|---|---|---|
| Assistants: Claude Code / GitHub Copilot / Cursor / Mistral Vibe (used) | 69% / 56% / 22% / 11% | 331 |
| Admiration rate: Claude Code / Mistral Vibe / GitHub Copilot / Cursor | 47% / 42% / 28% / 16% | 228 / 38 / 184 / 73 users |
| Vendors: Anthropic / OpenAI / Google / **Mistral AI** (used) | 77% / 70% / 39% / **31%** | 326 |
| Admiration rate: Anthropic / **Mistral AI** / Google / OpenAI | 64% / **56%** / 52% / 37% | 252 / 100 / 126 / 228 |
| Vendors wanted next: Anthropic / **Mistral AI** / OpenAI | 76% / **41%** / 37% | 230 |
| Mistral AI used: France / Germany / United Kingdom / United States | **31%** / 15% / 8% / 6% | 326 / 953 / 589 / 2,182 |
| Switched tools: for quality / at the organization's request | 21% / 13% (61% have switched) | 355 |
| 2025 → 2026: Anthropic / OpenAI / Mistral AI | 43 → 77% / 82 → 70% / 32 → 31% | 480 → 326 |

**Recommendation (option B):** one main assistant (the most used and most admired) and Mistral AI as a European
option for public-sector and banking clients: in France its user base is well above the threshold (100 users), it is
twice as strong as in Germany and its users like it. 61% have already switched tools: plan a review clause.

## Code

| Function (`src/soai/axes/tools.py`) | Role |
|---|---|
| `tool_usage(pop, category, metric)` | Share naming each tool (used / wanted / admired) |
| `admiration_rate(pop, category, min_n)` | Admired ∩ used / used, tools < 30 users hidden |
| `usage_vs_admiration(pop, category)` | Paired table for the scatter chart |
| `intention_table(pop, category)` | Used vs wanted (dumbbell) |
| `switch_reasons(pop)` | `AIToolSwitch` |
| `vendor_benchmark(raw, countries)` | Vendors per country, same population |
| `vendor_compare(pop25, pop26)` | 2025 vendors (models grouped) → 2026 |

**Page `pages/4_Tools_and_models.py`**: axis filters: category (`ax4_cat`), metric (`ax4_metric`), countries
(`ax4_bench`), highlighted vendor (`ax4_vendor`). Charts: F1 use × admiration; F2 ranking + used/wanted;
F3 country benchmark; F4 reasons for switching; F5 2025 → 2026; explore freely.

**Tests `tests/test_axis4.py`**: admiration denominator on a hand-made case, hidden tools, Mistral France vs United
States, harmonization of 2025 vendors.

## Axis-specific decisions

- Admiration rate in the Stack Overflow style, but **among the users** of the tool (admiration without use is ignored).
- The "Agent frameworks" category is kept to show that no tool reaches 30 users.
- "Other, please specify" excluded from the rankings.

## To be able to explain in the oral defense

The admiration denominator; why Mistral Vibe (38 users) passes the threshold and Gemini Code Assist (26) does not;
the caveat models (2025) vs vendors (2026); why Perplexity and Cohere are excluded.
