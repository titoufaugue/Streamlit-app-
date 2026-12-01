# Axe 3 · Usages et tâches (M3)

**Arbitrage 3 de Claire :** génération de code partout (A) ou 3 à 5 tâches ciblées (B) ?
**Question :** sur quelles tâches l'IA est-elle utilisée, où en veulent-ils plus, où la refusent-ils ?

## Ce que dit l'axe (base de la matrice : 333 répondants)

| Tâche | Utilisent déjà | En veulent plus | N'envisagent pas |
|---|---|---|---|
| Code dans un domaine connu | 71 % | 25 % | 14 % |
| Débogage et refactorisation | 65 % | 31 % | 13 % |
| Écriture de tests | 61 % | 33 % | 11 % |
| Documentation | 53 % | 32 % | 19 % |
| **Sécurité (détection, correction)** | 29 % | **40 % (la plus demandée)** | 16 % |
| E-mails et communication | 20 % | 17 % | 51 % |
| Production (déploiement, exploitation) | 14 % | 17 % | 37 % |

| Taux de délégation (parmi ceux qui font la tâche) | Chiffre | Base |
|---|---|---|
| Écrire du code / déboguer / écrire des tests / documenter | 66 % / 58 % / 58 % / 50 % | 458 / 428 / 286 / 317 |
| Déployer / coordonner les équipes | 9 % / 7 % | 278 / 136 |

| Phase | Jugée utile | Satisfaction en baisse |
|---|---|---|
| Implémentation | 78 % (n = 328) | **25 %** (n = 321), la plus forte baisse |
| Communication | 38 % (n = 243) | 13 % |

**Recommandation (option B) :** centrer les offres sur 4 tâches déjà adoptées (débogage, code dans un domaine connu,
tests, documentation) et piloter la sécurité, où l'envie dépasse l'usage. Laisser de côté production et communication.
Vigilance : l'implémentation est utile mais fait baisser la satisfaction d'un quart des répondants.

## Code

| Fonction (`src/soai/axes/usages.py`) | Rôle |
|---|---|
| `matrix_respondents(pop)` | Base commune : au moins une réponse dans les 5 colonnes `AIWork…` |
| `task_matrix(pop)` | 19 tâches × 5 statuts, n, base, part |
| `deployment_map(pop)`, `shortlist(pop, k)` | Carte usage × envie, potentiel, liste courte |
| `delegation_rate(pop, by=None)` | Délèguent **parmi ceux qui font la tâche** (dénominateur juste) |
| `phase_usefulness(pop)`, `phase_satisfaction(pop)`, `usefulness_vs_satisfaction(pop)` | `AIImpact_i`, `AISat_i` |

**Page `pages/3_Usages_et_taches.py`** — filtres propres : statuts (`ax3_status`), tâches (`ax3_tasks`), ventilation
(`ax3_dim`). Figures : F1 carte de déploiement (nuage) + matrice ; F2 taux de délégation ; F3 utilité × satisfaction ;
explorer librement. 2025 non comparable (modalités différentes).

**Tests `tests/test_axis3.py`** : dénominateur de délégation sur un cas fabriqué, base 333, liste courte, sécurité.

## Décisions propres à l'axe

- Potentiel = « utilisent déjà » + « en veulent plus » ; on écarte les tâches refusées par plus de monde qu'elles n'en utilisent.
- Utilité par phase : « Not applicable » exclu du dénominateur.
- Libellés de phase lus dans la colonne `sub` du schéma, traduits dans `PHASES`.

## À savoir expliquer à l'oral

Le dénominateur du taux de délégation (exemple : quelqu'un qui ne déploie jamais) ; la base de la matrice ; pourquoi la
sécurité est un cas à part (forte envie, faible usage) ; le paradoxe de l'implémentation.
