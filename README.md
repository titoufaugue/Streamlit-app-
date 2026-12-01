# Stack Overflow 2026 × IA : benchmark pour le « Plan IA Delivery 2027 »

Application Streamlit qui analyse le **Stack Overflow Developer Survey 2026** (comparaison harmonisée avec 2025)
pour **Claire Lefèvre, CTO d'Altaïs Conseil** (ESN française fictive, 3 000 consultants). Le 14 janvier 2027, elle
fait voter au comité de direction son plan de déploiement de l'IA dans les équipes de développement.

> **Message :** l'IA paraît deux fois plus capable, mais séduit moins : financer la vérification avant les licences.
>
> Les répondants sont des **volontaires** d'un sondage en ligne : les parts présentées valent pour eux,
> pas pour l'ensemble des développeurs.

## Lancer le projet depuis un clone vierge

Prérequis : [uv](https://docs.astral.sh/uv/) et Git.

```bash
git clone https://github.com/titoufaugue/Streamlit-app-.git && cd Streamlit-app-
uv sync --locked
uv run python scripts/download_data.py      # ~260 Mo, une seule fois (CSV -> Parquet dans data/)
uv run streamlit run app.py
uv run pytest                                # 54 tests
```

Les données ne sont **jamais commitées** (`data/` est ignoré par Git) : le script les télécharge depuis le dépôt
officiel `StackExchange/Survey` ; l'app les télécharge aussi au premier lancement si besoin.

## Ce que contient l'app

| Page | Pour quoi | Arbitrage de Claire |
|---|---|---|
| Tableau de bord (`app.py`) | Le message, 4 chiffres clés, 3 figures, la recommandation, un brief d'une page | Les 5 |
| 1 · Adoption | Qui utilise l'IA chaque jour, par qui commencer | Périmètre des licences |
| 2 · Capacité et confiance | Confiance conditionnelle, erreurs, vérifications ; piège de la comparaison brute | Revue et tests |
| 3 · Usages et tâches | Carte de déploiement, taux de délégation, utilité par phase | Tâches prioritaires |
| 4 · Outils et modèles | Usage × admiration, Mistral AI en France vs ailleurs | Outil principal + option européenne |
| 5 · Organisation et adhésion | Recul de l'avis, encadrement, canaux d'apprentissage | Charte et formation |

Filtres globaux (barre latérale, partagés par toutes les pages) : pays, statut, secteur (zoom ESN exploratoire),
comparaison 2025, réinitialisation. Chaque figure indique sa source, sa population, son année et son n.

## Explorer

```bash
uv run jupyter lab notebooks/
```

`00_premieres_analyses` (volumétrie, population), `01_cadrage` (chiffres du message), `01_explo_adoption` à
`05_explo_organisation` (exploration de chaque axe).

## Documentation

- `docs/CADRAGE.md` : sponsor, arbitrages, message, maquette.
- `ARCHITECTURE.md` : fonctionnalités → fichiers et fonctions, flux de données, cache, session.
- `DECISIONS.md` et `docs/axes/axe_N.md` : population, seuils, choix d'analyse et de visuels.
- `HARMONISATION.md` : correspondances 2025 ↔ 2026 et ce qui n'est pas comparable.
- `docs/SOUTENANCE.md` : démo, questions probables, modifications en direct.

## Déploiement (Streamlit Community Cloud)

Fichier principal : `app.py`. Les dépendances sont lues dans `requirements.txt` ; les données sont téléchargées au
premier lancement.

## Sources

- Résultats officiels : https://survey.stackoverflow.co/2026 et https://survey.stackoverflow.co/2025
- Données : https://github.com/StackExchange/Survey
