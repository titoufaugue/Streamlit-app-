# Axis 1 · Adoption and intensity (M1)

**Claire's decision 1:** licenses for all 2,000 developers (A) or targeting by profile with a gradual ramp-up (B)?
**Question:** which profiles already use AI every day, which are left behind, who should come first?

## What the axis says (2026, working developers living in France)

| Finding | Figure | Base |
|---|---|---|
| Use at least one AI tool at work | 77.5% (2025: 72.1%, harmonized) | 497 respondents to `AISelect` (1,087 in 2025) |
| … but use it every day | 56.7% | 497 |
| Coding assistants / general-purpose chat / agents / internal tools | 62.8% / 53.5% / 18.3% / 14.9% | 497 (multi-select) |
| Daily use: 0-2 years of experience vs 21+ years | 42% vs 66% | 36 and 98 |
| Daily use: organizations of 10,000+ vs 20-99 | 42% vs 61% | 66 and 98 |
| Daily users who spend 2 h or more a day with AI | 51% | 280 (`AIDaily`) |
| France vs Germany / United States / Spain | 77% vs 86% / 82% / 91% | 497; 1,299; 3,068; 287 |

**Recommendation (option B):** adoption varies little across profiles (64% to 86%), daily use a lot. Roll out
licenses in waves, starting with the profiles that already use AI daily (senior developers, architects), and coach
junior developers, who have the lowest daily use.

## Code

| Function (`src/soai/axes/adoption.py`) | Role |
|---|---|
| `daily_user(pop)` | At least one tool used "Daily" in `AIFreq_1..4`; NA if `AISelect` was not answered |
| `adoption_by_tool(pop)` | Share per type of tool, base = `AISelect` respondents |
| `adoption_rate_by(pop, by, tool=None)` | Adoption + daily use per group, Wilson, groups < 30 hidden |
| `frequency_by_tool(pop)` | Frequency per type of tool, among its users |
| `daily_hours(pop)`, `tool_count_distribution(pop)` | Intensity (hours per day, number of tools capped 0-30) |
| `adoption_benchmark(raw, countries)` | Same population, other countries |
| `adoption_compare(pop25, pop26)` | Harmonized `uses_ai` 2025 → 2026 |
| `priority_profiles(pop, by)` | Profiles ranked by daily use, adoption − daily gap |

**Page `pages/1_Adoption.py`**: axis filters: breakdown (`ax1_dim`), type of tool (`ax1_tool`), benchmark
countries (`ax1_bench`). Charts: F1 types of tools (bars); F2 adoption vs daily use by profile (dumbbell);
F3 intensity (hours, number of tools, frequency per tool); F4 country benchmark; F5 2025 → 2026; explore freely.

**Tests `tests/test_axis1.py`**: NA in `daily_user`, base 497, hidden groups, daily ⊂ users, benchmark.

## Axis-specific decisions

- "Daily use" = at least one type of tool ticked "Daily". Base = `AISelect` respondents: a person without any
  "Daily" counts as not a daily user (`AIFreq` is only asked to the users of each tool).
- Number of tools grouped as 0 / 1 / 2 / 3 / 4 / 5+ (very thin tail above 5).
- Benchmark: same population filters, only the country changes.

## To be able to explain in the oral defense

Why adoption alone cannot be used for targeting (it is high everywhere); why the base for daily use is `AISelect`;
why "Front-end & mobile" and "Data & AI" are hidden (n = 21 and 29); the caveat on `uses_ai` (2025: frequency;
2026: types of tools; higher non-response).
