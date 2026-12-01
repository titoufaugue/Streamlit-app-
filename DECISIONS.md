# Decisions

Every choice that changes a figure or a chart is written down here, with its reason. The decisions specific to each
axis are in `docs/axes/axe_N.md`.

## Population

| Decision | Value | Why |
|---|---|---|
| Country | `Country == "France"` (can be changed in the sidebar) | French sponsor; benchmark available |
| Who codes (2026) | `CodeMain` ∈ {creates code as a primary part of the job, creates code occasionally} | Altaïs consultants produce code; pure managers and reviewers are excluded |
| Who codes (2025) | `MainBranch` ∈ {developer by profession, writes code sometimes at work} | Closest equivalent (HARMONISATION.md) |
| Status | `Employment` ∈ {Employed, Independent contractor…} | Employees and subcontractors; students, retirees and the unemployed are excluded |
| Result | 2026: **n = 612** (out of 794); 2025: **n = 1,127** (out of 1,409) | Checked by `tests/test_population.py` |
| IT services zoom | `Industry == "IT services, consulting…"` (2026 only) | Exploratory; no equivalent category in 2025, hence no comparison |

## Calculations

| Decision | Value | Why |
|---|---|---|
| Denominator | People who answered the question (non-NA) | Non-response is not a "no" |
| Multi-select | `str.split(";")`, a person counts once per answer; base = people | The total exceeds 100%, which the note says |
| Threshold | `MIN_N = 30` (`config.py`) | Below that, the confidence interval exceeds ±18 points; groups are hidden and listed |
| Intervals | 95% Wilson | Reliable for small n and shares close to 0 or 1 (unlike Wald) |
| `AIToolCount` | Capped at [0, 30], NaN above | Outliers up to 10¹⁵ in the worldwide file |
| `WorkExp` | Bands 0-2, 3-5, 6-10, 11-20, 21+ years | Readable, and every band exceeds 30 in France |
| Role groups | 8 groups (`population.ROLE_GROUPS`), based on the first role listed | 30+ roles, many below the threshold |
| Organization size | 8 ordered bands, "I don't know" excluded | Logical order, not alphabetical |
| "I don't know" | Excluded from the denominator for `AIComplex`, `AITrust`, `AISentiment` | No opinion is not counted as an opinion |

## Display (the "5 moves")

| Decision | Value | Why |
|---|---|---|
| Title | A conclusion, never a topic | The reader remembers the finding |
| Colors | Grey `#B8B8B8` + one color `#C8102E`; 2025 in `#7A7A7A` | Only one thing draws the eye |
| Annotation | Gap in points, highlighted point | Show what matters directly |
| Labels | Values written on the bars, value axis removed | No need to read a scale |
| Source note | Source, population, year, n, "volunteers" on every chart | Requirements 1 and 3 of the brief |
| Bar axis | Always starts at 0 (tested) | Do not exaggerate gaps |
| Sorting | Bars sorted by value, except ordered categories (hours, bands) | Fast reading; the natural order wins when there is one |
| Chart types | `barh` (shares), dumbbell (before/after), 100% stacked (distributions), scatter (two measures), heatmap (exploration) | The right chart for the shape of the data |
| Language | App, charts, docs and notebooks in English (code identifiers unchanged); exact survey wording in "Exact survey questions" | Project language; traceable for the jury |

## Interface

| Decision | Value | Why |
|---|---|---|
| Cache | `ui/cache.py` only: `cache_resource` for the raw data (one shared copy, useful columns), `cache_data` for the populations | Load once, memory < 1 GB for deployment, hashable arguments (tuples) |
| Global filters | In `st.session_state`, defined once (`ui/state.py`) | Synchronized across pages |
| Reset | `filters_version` pattern | Recreate the widgets with their default values |
| Axis keys | Prefix `ax1_` … `ax5_` + version | No collision between pages |
| Logic | No Streamlit import in `src/soai/` (tested) | Testable without the app, reusable in notebooks |

## Decisions per axis

See `docs/axes/axe_1.md` to `docs/axes/axe_5.md`.
