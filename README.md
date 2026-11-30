# so-ai-esn : Stack Overflow 2026 × IA

Application Streamlit qui analyse le **Stack Overflow Developer Survey 2026** (comparaison harmonisée avec 2025)
pour **Claire Lefèvre, directrice technique et innovation d'Altaïs Conseil** (ESN française fictive, 3 000 consultants).
Elle doit présenter au comité de direction du 14 janvier 2027 son plan de déploiement de l'IA dans les équipes de développement.

> Les répondants sont des **volontaires** d'un sondage en ligne : les parts présentées valent pour eux,
> pas pour l'ensemble des développeurs.

## Lancer le projet depuis un clone vierge

Prérequis : [uv](https://docs.astral.sh/uv/) et Git.

```bash
git clone https://github.com/<org>/so-ai-esn.git && cd so-ai-esn
uv sync --locked
uv run python scripts/download_data.py      # ~260 Mo, une seule fois (CSV -> Parquet dans data/)
uv run streamlit run app.py
uv run pytest                                # tests
```

Les données ne sont **jamais commitées** (`data/` est ignoré par Git) : le script les télécharge depuis
le dépôt officiel `StackExchange/Survey`, et l'app les télécharge aussi au premier lancement si besoin.

## Explorer

```bash
uv run jupyter lab notebooks/
```

`notebooks/00_premieres_analyses.ipynb` : volumétrie, population de référence, non-réponse, premiers constats.

## Documentation

- `ARCHITECTURE.md` : fonctionnalités -> fichiers et fonctions, flux de données, cache, session.
- `DECISIONS.md` : population, seuils, choix d'analyse et de visuels.
- `HARMONISATION.md` : correspondances 2025 <-> 2026.

## Sources

- Résultats officiels : https://survey.stackoverflow.co/2026 et https://survey.stackoverflow.co/2025
- Données : https://github.com/StackExchange/Survey
