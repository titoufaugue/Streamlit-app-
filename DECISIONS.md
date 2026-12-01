# Décisions

Chaque choix qui change un chiffre ou un graphique est écrit ici, avec sa raison. Les décisions propres à chaque axe
sont dans `docs/axes/axe_N.md`.

## Population

| Décision | Valeur | Pourquoi |
|---|---|---|
| Pays | `Country == "France"` (modifiable dans la barre latérale) | Sponsor français ; benchmark possible |
| Qui code (2026) | `CodeMain` ∈ {crée du code comme partie principale, crée du code occasionnellement} | Les consultants d'Altaïs produisent du code ; on exclut managers purs et relecteurs |
| Qui code (2025) | `MainBranch` ∈ {développeur de métier, écrit du code parfois au travail} | Équivalent le plus proche (HARMONISATION.md) |
| Statut | `Employment` ∈ {Employed, Independent contractor…} | Salariés et sous-traitants ; on exclut étudiants, retraités, sans-emploi |
| Résultat | 2026 : **n = 612** (sur 794) ; 2025 : **n = 1 127** (sur 1 409) | Vérifié par `tests/test_population.py` |
| Zoom ESN | `Industry == "IT services, consulting…"` (2026 seulement) | Exploratoire ; pas de catégorie équivalente en 2025, donc pas de comparaison |

## Calculs

| Décision | Valeur | Pourquoi |
|---|---|---|
| Dénominateur | Personnes ayant répondu à la question (non-NA) | La non-réponse n'est pas un « non » |
| Choix multiples | `str.split(";")`, une personne compte une fois par modalité ; base = personnes | Le total dépasse 100 %, c'est écrit dans la note |
| Seuil | `MIN_N = 30` (`config.py`) | En dessous, l'intervalle de confiance dépasse ±18 points ; groupes masqués et listés |
| Intervalles | Wilson à 95 % | Fiable pour des petits n et des parts proches de 0 ou 1 (contrairement à Wald) |
| `AIToolCount` | Borné à [0, 30], au-delà NaN | Valeurs aberrantes jusqu'à 10¹⁵ dans le fichier mondial |
| `WorkExp` | Tranches 0-2, 3-5, 6-10, 11-20, 21+ ans | Lisible, et chaque tranche dépasse 30 en France |
| Groupes de rôles | 8 groupes (`population.ROLE_GROUPS`), à partir du 1er rôle cité | 30+ rôles en anglais, beaucoup sous le seuil |
| Taille d'organisation | 8 tranches ordonnées, « Je ne sais pas » exclu | Ordre logique, pas alphabétique |
| « Je ne sais pas » | Exclu du dénominateur pour `AIComplex`, `AITrust`, `AISentiment` | On ne compte pas l'absence d'avis comme un avis |

## Affichage (les « 5 gestes »)

| Décision | Valeur | Pourquoi |
|---|---|---|
| Titre | Une conclusion, jamais un sujet | Le lecteur retient le constat |
| Couleurs | Gris `#B8B8B8` + une couleur `#C8102E` ; 2025 en `#7A7A7A` | Une seule chose attire l'œil |
| Annotation | Écart en points, point mis en avant | Montrer directement ce qui compte |
| Étiquettes | Valeurs écrites sur les barres, axe des valeurs supprimé | Pas besoin de lire une graduation |
| Note de source | Source, population, année, n, « volontaires » sur chaque figure | Exigence n° 1 et n° 3 de la consigne |
| Axe des barres | Toujours à 0 (testé) | Ne pas exagérer les écarts |
| Tri | Barres triées par valeur, sauf catégories ordonnées (heures, tranches) | Lecture rapide ; l'ordre naturel prime quand il existe |
| Graphiques | `barh` (parts), haltères (avant/après), empilé 100 % (répartitions), nuage (deux mesures), carte de chaleur (exploration) | Le bon graphique pour la structure des données |
| Libellés | Français dans l'app, question anglaise exacte dans « Questions exactes du sondage » | Lisible pour Claire, traçable pour le jury |

## Interface

| Décision | Valeur | Pourquoi |
|---|---|---|
| Cache | `ui/cache.py` seulement : `cache_resource` pour les données brutes (une copie partagée, colonnes utiles), `cache_data` pour les populations | Charger une fois, mémoire < 1 Go pour le déploiement, arguments hashables (tuples) |
| Filtres globaux | Dans `st.session_state`, définis une seule fois (`ui/state.py`) | Synchronisés entre pages |
| Réinitialiser | Patron `filters_version` | Recréer les widgets avec leurs valeurs par défaut |
| Clés d'axe | Préfixe `ax1_` … `ax5_` + version | Pas de collision entre pages |
| Logique | Aucun import de Streamlit dans `src/soai/` (testé) | Testable sans l'app, réutilisable en notebook |

## Décisions par axe

Voir `docs/axes/axe_1.md` à `docs/axes/axe_5.md`.
