# Stack Overflow 2026 × AI: a benchmark for the "AI Delivery Plan 2027"

**Live app:** https://trelavisualisation.streamlit.app

A Streamlit app that analyzes the **Stack Overflow Developer Survey 2026** (with a harmonized comparison to 2025)
for **Claire Lefèvre, CTO of Altaïs Conseil** (a fictional French IT services firm with 3,000 consultants). On
14 January 2027, she asks the executive committee to vote on her plan for rolling out AI in the development teams.

> **Message:** AI looks twice as capable but wins fewer fans: fund verification before licenses.
>
> Respondents are **volunteers** to an online survey: the shares shown hold for them,
> not for all developers.

## Run the project from a fresh clone

Requirements: [uv](https://docs.astral.sh/uv/) and Git.

```bash
git clone https://github.com/titoufaugue/Streamlit-app-.git && cd Streamlit-app-
uv sync --locked
uv run python scripts/download_data.py      # ~260 MB, once (CSV -> Parquet in data/)
uv run streamlit run app.py
uv run pytest                                # 54 tests
```

The data is **never committed** (`data/` is ignored by Git): the script downloads it from the official
`StackExchange/Survey` repository; the app also downloads it on first run if needed.

## What the app contains

| Page | What for | Claire's decision |
|---|---|---|
| Dashboard (`app.py`) | The message, 4 key figures, 3 charts, the recommendation, a one-page brief | All 5 |
| 1 · Adoption | Who uses AI every day, who to equip first | Scope of the licenses |
| 2 · Capability and trust | Conditional trust, errors, checks; the raw-comparison trap | Review and tests |
| 3 · Uses and tasks | Deployment map, delegation rate, usefulness per phase | Priority tasks |
| 4 · Tools and models | Use × admiration, Mistral AI in France vs elsewhere | Main tool + European option |
| 5 · Organization and buy-in | Falling sentiment, governance, learning channels | Charter and training |

Global filters (sidebar, shared by every page): country, status, industry (exploratory IT services zoom),
2025 comparison, reset. Every chart shows its source, population, year and n.

## Explore

```bash
uv run jupyter lab notebooks/
```

`00_premieres_analyses` (volume, population), `01_cadrage` (the figures behind the message), `01_explo_adoption` to
`05_explo_organisation` (exploration of each axis).

## Documentation

- `docs/CADRAGE.md`: sponsor, decisions, message, mock-up.
- `ARCHITECTURE.md`: features → files and functions, data flow, cache, session.
- `DECISIONS.md` and `docs/axes/axe_N.md`: population, thresholds, analysis and chart choices.
- `HARMONISATION.md`: 2025 ↔ 2026 mappings and what is not comparable.
- `docs/SOUTENANCE.md`: the team's oral-defense notes (in French).

## Deployment (Streamlit Community Cloud)

Main file: `app.py`. Dependencies are read from `requirements.txt`; the data is downloaded on first run.

## Sources

- Official results: https://survey.stackoverflow.co/2026 and https://survey.stackoverflow.co/2025
- Data: https://github.com/StackExchange/Survey
