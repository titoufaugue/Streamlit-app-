# Axis 5 · Organization, buy-in and training (M5)

**Claire's decision 5:** a usage charter alone (A) or charter + peer training + AI champions in each office (B)?
**Question:** why is enthusiasm falling? Is a charter enough? How do they learn?

## What the axis says

| Finding | Figure | Base |
|---|---|---|
| Favorable sentiment among AI users, 2025 → 2026 (harmonized) | 72.1% → 57.4% | 761 → 378 |
| Same figure without restricting to AI users (misleading) | ~55% → 57% | all respondents |
| Decline elsewhere: Germany / United Kingdom / United States | 64 → 60% / 71 → 57% / 70 → 63% | 1,096 / 720 / 2,492 (2026) |
| AI use "left up to individuals" / approved tools + guidance | 32% / 23% | 456 |
| Favorable sentiment by governance mode | 51% to 63% (overlapping intervals) | 30 to 112 per mode |
| Learn AI from colleagues or on the job / from online courses | **47.8%** / 9.7% | 435 |
| Top reason to avoid AI: fear of losing one's skills | 21.6% | 450 |
| Most common cost measure: usage caps | 38% | 386 |

**Recommendation (option B):** governance alone does not create buy-in (favorable sentiment varies little from one
mode to another); colleagues are the first learning channel, far ahead of online courses. Hence a charter **plus**
peer training with AI champions in each office, which also addresses the fear of losing one's skills.

## Code

| Function (`src/soai/axes/organisation.py`) | Role |
|---|---|
| `governance(pop)`, `governance_by(pop, by)` | `AIUse` (excluding "not sure") by group |
| `sentiment_compare(pop25, pop26)` | Sentiment in 3 classes, AI users, 2025 and 2026 |
| `favorable_compare(pop25, pop26, users_only)` | Harmonized version and misleading version |
| `sentiment_benchmark(raw25, raw26, countries)` | The decline per country |
| `sentiment_by_governance(pop)` | Favorable sentiment × governance (honest result) |
| `avoidance_reasons(pop)`, `learning_channels(pop)`, `cost_controls(pop)`, `tool_strategy(pop)` | `AIAvoid`, `LearnAIHow`, `AIToken`, `AITry` |

**Page `pages/5_Organization_and_buy_in.py`**: axis filters: breakdown (`ax5_dim`, organization size by
default), highlighted governance mode (`ax5_gov`), AI-users toggle (`ax5_users`), training / barriers / costs view
(`ax5_view`). Charts: F1 governance by size; F2 sentiment 2025 → 2026 + 4-country benchmark; F3 sentiment ×
governance; F4 training / barriers / costs; explore freely.

**Tests `tests/test_axis5.py`**: the sentiment trap, 3 classes = 100%, small gap across governance modes,
colleagues first.

## Axis-specific decisions

- Sentiment compared on **AI users only** (in 2026, almost only they answer).
- "Not sure" excluded from `AIUse` in the distributions; groups < 30 hidden.
- Sentiment benchmark limited to 4 countries with large numbers.

## To be able to explain in the oral defense

Why the comparison without restriction hides the decline; why 51% vs 63% is not a real gap (overlapping Wilson
intervals, bases of 30 to 112); the link between colleagues and AI champions in each office.
