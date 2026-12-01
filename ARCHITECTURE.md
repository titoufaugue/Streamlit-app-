# Architecture

## Principle

The **logic** (download, population, harmonization, calculations, charts) lives in `src/soai/` and **never imports
Streamlit** (checked by `tests/test_data.py`). The **interface** lives in `app.py`, `pages/` and `ui/`. The whole
analysis can therefore be tested and reused without running the app (notebooks, tests).

## Tree

```
Streamlit-app-/
├── app.py                          # DASHBOARD: one message for Claire
├── pages/1_Adoption.py … 5_Organization_and_buy_in.py   # one axis = one decision
├── ui/                             # Streamlit only
│   ├── cache.py                    # cache: get_raw (cache_resource), get_population (cache_data)
│   ├── state.py                    # global filters, session_state, reset
│   └── components.py               # population banner, figure, KPI, boxes, explore freely
├── src/soai/                       # pure logic, no Streamlit
│   ├── config.py                   # paths, URLs, MIN_N, colors, constants
│   ├── data.py                     # GitHub CSV -> data/raw -> Parquet
│   ├── schema.py                   # exact question wording
│   ├── harmonize.py                # 2025 <-> 2026 rules
│   ├── population.py               # reference population, bands, groups, breakdowns
│   ├── metrics.py                  # shares, n, base, Wilson, hiding groups < 30, year comparison
│   ├── charts.py                   # 6 chart types with the 5 moves
│   └── axes/                       # dashboard.py + one module per axis
├── scripts/download_data.py
├── notebooks/                      # 00 (exploration), 01 (framing), 01..05_explo_<axis>
├── docs/CADRAGE.md (framing), docs/SOUTENANCE.md (oral notes), docs/axes/axe_N.md
└── tests/                          # pytest: logic and key figures on the real data
```

## Data flow

```
GitHub CSV (Git LFS)
  └─ data.download() ──> data/raw/survey_{year}.csv
       └─ data.load_survey(year) ──> data/processed/so_{year}.parquet (read back afterwards)
            └─ population.build_population(raw, year, countries, statuses, industry)
                 ├─ harmonize.add_harmonised_columns()   (uses_ai, ai_sentiment_3, ai_complex_pos…)
                 └─ exp_band, role_group, org_size, ai_tool_count
                      └─ metrics.* / axes/*.py  ──> tables [answer|group, n, base, share, ci_low, ci_high]
                           └─ charts.*  ──> Matplotlib Figure (+ source note)
                                └─ ui.components.show_figure()  ──> Streamlit page
```

## Features → files and functions

| Feature | Where |
|---|---|
| Download the data (fresh clone) | `scripts/download_data.py`, `data.download`, `data.load_survey` |
| Population (612 / 1,127) | `population.build_population`, `population.population_label` |
| 2025/2026 comparison | `harmonize.*`, `metrics.compare_years`, `HARMONISATION.md` |
| Right denominator, multi-select | `metrics.share_single`, `metrics.share_multi` |
| Hide groups < 30 | `metrics.share_by`, `metrics.rate_by` (`attrs["masked_groups"]`), `components.masked_groups_notice` |
| Confidence intervals | `metrics.wilson_ci` |
| Charts with the "5 moves" | `charts.barh_claim`, `compare_bars`, `stacked_100`, `dumbbell`, `scatter_claim`, `heatmap_share`, `source_note` |
| Dashboard (message, 4 KPIs, 3 charts, brief) | `app.py`, `axes/dashboard.py` |
| Global filters (country, status, industry, 2025, reset) | `ui/state.sidebar_filters` |
| Claire's decision box | `components.arbitrage_box` |
| Explore freely (question × breakdown) | `components.explore_block`, `population.BREAKDOWNS` |
| Exact questions, limitations | `components.question_expander` (+ `schema.question_text`), `components.limits_box` |
| Axis 1 · Adoption | `axes/adoption.py`, `pages/1_Adoption.py` (details: `docs/axes/axe_1.md`) |
| Axis 2 · Trust | `axes/confidence.py`, `pages/2_Capability_and_trust.py` (`docs/axes/axe_2.md`) |
| Axis 3 · Tasks | `axes/usages.py`, `pages/3_Uses_and_tasks.py` (`docs/axes/axe_3.md`) |
| Axis 4 · Tools | `axes/tools.py`, `pages/4_Tools_and_models.py` (`docs/axes/axe_4.md`) |
| Axis 5 · Organization | `axes/organisation.py`, `pages/5_Organization_and_buy_in.py` (`docs/axes/axe_5.md`) |

## Cache and session

- **Cache** (in `ui/cache.py` only): keeps what is **expensive to compute** in memory.
  `get_raw(year)` uses `st.cache_resource`: a single copy of the raw responses, shared without duplication (it is
  never modified) and reduced to the useful columns (`population.useful_columns`) so that it fits in the memory of a
  free deployment. `get_population(year, countries, statuses, industry)` uses `st.cache_data`: each call gets its
  own copy. Arguments are **tuples** (hashable). The axis functions are fast and are not cached.
- **`st.session_state`** (in `ui/state.py`): keeps the **user's choices**: `countries`, `statuses`,
  `industry`, `compare_2025`, `filters_version`. Every page calls `state.sidebar_filters()` first: the filters stay
  the same from one page to the next.
- **Reset**: each widget has a key `name_{filters_version}`. The button restores the default values and increases
  `filters_version`; on the rerun, Streamlit creates new widgets with the default values.
- Axis-specific widgets have a prefixed key (`ax1_…` to `ax5_…`) with the version as a suffix.

## Skeleton of an axis page

```python
f = state.sidebar_filters()                                   # 1. global filters
pop26 = cache.get_population(2026, f["countries"], f["statuses"], f["industry"])
pop25 = cache.get_population(2025, ...) if f["compare_2025"] and f["industry"] is None else None
st.title("<finding>")                                         # 2. title = conclusion
components.arbitrage_box(N, "<recommendation>")                # 3. Claire's decision
components.population_banner(pop26, 2026, f["label_2026"])    # 4. population
# 5. axis filters (ax{N}_…)  6. main / nuance / form figures  7. 2025 comparison
components.explore_block(...)                                 # 8. explore freely
components.question_expander([...]); components.limits_box()  # 9. traceability and limitations
```

## Tests

`uv run pytest`: 54 tests. Small hand-made DataFrames (denominators, hiding small groups, traps) + key figures on the
real data (skipped when the data has not been downloaded).
