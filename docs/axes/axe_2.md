# Axis 2 · Capability, trust and quality (M2)

**Claire's decision 2:** the current review (A) or stronger review of generated code + mandatory tests (B)?
**Question:** do my developers trust AI enough to ship its code to a client? Which errors should I fear, what do they check?

## What the axis says

| Finding | Figure | Base |
|---|---|---|
| Rate AI good at complex tasks (AI users, harmonized) | 32.5% → 60.8% | 716 → 342 |
| Same figure without harmonization (the trap) | 22.4% → 54.5% | 1,080 → 382 |
| Only trust AI if they can verify | 49.5% (excluding "not sure") | 380 |
| Trust AI for important decisions | 5.0% | 380 |
| Most costly error: plausible but wrong code / hard to review | 69.4% / 60.3% | 385 |
| Run the code / compare it with the existing code / inspect tests and security / use it as-is | 74.6% / 63.3% / 54.2% / 9.3% | 354 |
| **Paradox:** use the code as-is, by trust level | 0% (skeptics, n = 61) → 15% ("many tasks", n = 52) | 335 |
| … inspect tests and security | 67% (skeptics) → 40% ("many tasks") | 335 |
| IT services zoom (exploratory): use the code as-is | 17% (n = 69) vs 3% software publishers (n = 67) | 166 |

**Recommendation (option B):** trust is conditional and, above all, those who trust AI the most check the least.
Verification cannot rely on individual caution: it has to be built into the process (review of generated code,
mandatory tests on client projects).

## Code

| Function (`src/soai/axes/confidence.py`) | Role |
|---|---|
| `complex_compare(pop25, pop26, harmonised=True)` | Perceived capability, harmonized or raw |
| `non_users_answering_complex(pop25, pop26)` | 301 non-users in 2025, 2 in 2026: the cause of the trap |
| `trust_distribution(pop, by=None)` | `AITrust` excluding "not sure", optionally by group |
| `costly_errors(pop)`, `verification_practices(pop)` | `Disruption`, `AIWorkNext` (multi-select) |
| `use_as_is_rate(pop, by=None)`, `verification_by(pop, by, practice)` | Rate of a practice, by group |
| `trust_vs_verification(pop)` | Trust level × practices (the paradox) |
| `accuracy_trust_2025(pop25)` | `AIAcc` 2025, shown separately (not comparable) |

**Page `pages/2_Capability_and_trust.py`**: axis filters: raw/harmonized toggle (`ax2_mode`), breakdown
(`ax2_dim`), highlighted error (`ax2_err`). Charts: F1 capability 2025 → 2026; F2 trust by profile (100% stacked);
F3 errors and checks; F4 paradox (dumbbell); IT services zoom; `AIAcc` 2025; explore freely.

**Tests `tests/test_axis2.py`**: both versions of the trap, base 354 including "I do not use AI tools.", paradox.

## Axis-specific decisions

- `AITrust`: "Not sure / I do not use AI tools" excluded from the denominator (380 instead of 382).
- `AIWorkNext`: the base keeps the 7 people who answered "I do not use AI tools.", who do not appear as an answer.
- The IT services zoom is presented as a **lead** (small numbers, wide intervals), never as a finding.

## To be able to explain in the oral defense

The `AIComplex` trap (who answers the question each year); why `AITrust` ≠ `AIAcc`; the trust/verification paradox
and why it argues for a required process; why the IT services zoom stays exploratory.
