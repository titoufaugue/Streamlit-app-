# Axis 3 · Uses and tasks (M3)

**Claire's decision 3:** code generation everywhere (A) or 3 to 5 targeted tasks (B)?
**Question:** which tasks is AI used for, where do they want more, where do they refuse it?

## What the axis says (matrix base: 333 respondents)

| Task | Already use it | Want more | Do not plan to use |
|---|---|---|---|
| Code in a familiar area | 71% | 25% | 14% |
| Debugging and refactoring | 65% | 31% | 13% |
| Writing tests | 61% | 33% | 11% |
| Documentation | 53% | 32% | 19% |
| **Security (finding, fixing)** | 29% | **40% (the most wanted)** | 16% |
| Emails and communication | 20% | 17% | 51% |
| Production (deploying, operating) | 14% | 17% | 37% |

| Delegation rate (among those who do the task) | Figure | Base |
|---|---|---|
| Writing code / debugging / writing tests / documenting | 66% / 58% / 58% / 50% | 458 / 428 / 286 / 317 |
| Deploying / coordinating teams | 9% / 7% | 278 / 136 |

| Phase | Rated useful | Satisfaction down |
|---|---|---|
| Implementation | 78% (n = 328) | **25%** (n = 321), the largest drop |
| Communication | 38% (n = 243) | 13% |

**Recommendation (option B):** build the offers around 4 tasks that are already adopted (debugging, code in a
familiar area, tests, documentation) and pilot security, where appetite exceeds use. Leave production and
communication aside. Watch out: implementation is useful but lowers satisfaction for a quarter of respondents.

## Code

| Function (`src/soai/axes/usages.py`) | Role |
|---|---|
| `matrix_respondents(pop)` | Shared base: at least one answer in the 5 `AIWork…` columns |
| `task_matrix(pop)` | 19 tasks × 5 statuses, n, base, share |
| `deployment_map(pop)`, `shortlist(pop, k)` | Use × appetite map, potential, shortlist |
| `delegation_rate(pop, by=None)` | Delegate **among those who do the task** (fair denominator) |
| `phase_usefulness(pop)`, `phase_satisfaction(pop)`, `usefulness_vs_satisfaction(pop)` | `AIImpact_i`, `AISat_i` |

**Page `pages/3_Uses_and_tasks.py`**: axis filters: statuses (`ax3_status`), tasks (`ax3_tasks`), breakdown
(`ax3_dim`). Charts: F1 deployment map (scatter) + matrix; F2 delegation rate; F3 usefulness × satisfaction;
explore freely. 2025 not comparable (different answers).

**Tests `tests/test_axis3.py`**: delegation denominator on a hand-made case, base 333, shortlist, security.

## Axis-specific decisions

- Potential = "already use it" + "want more"; tasks refused by more people than use them are set aside.
- Usefulness per phase: "Not applicable" excluded from the denominator.
- Phase names read from the `sub` column of the schema, shortened in `PHASES`.

## To be able to explain in the oral defense

The denominator of the delegation rate (example: someone who never deploys); the matrix base; why security is a
special case (strong appetite, low use); the implementation paradox.
