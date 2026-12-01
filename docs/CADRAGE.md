# Framing: for whom, which decision, which message

## The sponsor: Claire Lefèvre (fictional character)

**Claire Lefèvre**, Chief Technology and Innovation Officer (CTO) of **Altaïs Conseil**, a fictional French IT services
firm: 3,000 consultants, about 2,000 of them developers, 7 offices. Clients: banking and insurance, public sector,
industry.

- **Situation.** In 2026, a pilot equipped 300 developers with a coding assistant; the others use personal tools
  with no framework. Clients ask for productivity gains, but also for quality and confidentiality guarantees.
- **Decision.** On **14 January 2027**, she presents the **"AI Delivery Plan 2027"** to the executive committee and
  must get a budget voted.
- **Pressure.** The sales director and the CFO push for "**licenses for everyone**" (2,000 licenses).
- **Suspicion.** Licenses without guardrails will produce fragile code; the value will come from support.
- **What she lacks.** External data on what French developers do with AI and what they think of it.
  Our app is her **external benchmark**.
- **How she uses the app.** The **dashboard** becomes her slide for the committee (one message, four figures, one
  recommendation); her 5 practice leads use the **axes** to prepare each decision.

## The 5 decisions (one per axis)

| # | Decision | Options | Axis | Member |
|---|---|---|---|---|
| 1 | Scope: who gets a license? | A. 2,000 developers · B. targeting by profile, gradual ramp-up | Adoption and intensity | M1 |
| 2 | Quality guardrails | A. current review · B. stronger review of generated code + mandatory tests | Capability, trust, quality | M2 |
| 3 | Priority use cases | A. code generation everywhere · B. 3 to 5 targeted tasks | Uses and tasks | M3 |
| 4 | Tools | A. one tool for everyone · B. a main tool + a European option (Mistral AI) | Tools and models | M4 |
| 5 | Support | A. charter alone · B. charter + peer training + AI champions | Organization and buy-in | M5 |

**What the app does not do:** it measures neither productivity, nor actual code quality, nor ROI. It measures what
**volunteer** developers **say**. It informs the decision; it does not make it.

## The message (Big Idea)

> "Claire, French developers rate AI almost twice as capable as in 2025, but they are less enthusiastic about it and
> only trust it if they can verify: for 2027, fund the verification and training setup first, then extend licenses by
> profile."

Dashboard title: **"AI looks twice as capable but wins fewer fans: fund verification before licenses"**.

## The 4 key figures (recomputed by `notebooks/01_cadrage.ipynb` and `tests/test_metrics.py`)

Population: working developers (employees and independents) living in France. 2026: n = 612; 2025: n = 1,127.

| KPI | 2026 | 2025 | Base |
|---|---|---|---|
| Use at least one AI tool at work | 77.5% [73.6–80.9] | 72.1% | 497 / 1,087 respondents to `AISelect` |
| Rate AI good at complex tasks (AI users) | 60.8% | 32.5% | 342 / 716 |
| Feel favorable toward AI (AI users) | 57.4% | 72.1% | 378 / 761 |
| Only trust it if they can verify | 49.2% | not comparable | 382 |

## Narrative arc of the dashboard

1. **Hook**: more than 3 respondents in 4 already use AI. The question is no longer "should we go for it".
2. **Insight**: among AI users, perceived capability on complex tasks nearly doubled in one year.
3. **Aha!**: yet favorable sentiment is falling (72% → 57%), half only trust AI if they can verify, and "plausible but
   wrong code" is the most costly error (69%).
4. **Action**: vote for option B (verification, peer training, licenses by profile).

## Dashboard mock-up

```
┌──────────────────────────────────────────────────────────────────────┐
│ TITLE = message                                                       │
│ Population banner (who, 2026, n, volunteers)                          │
├───────────────┬───────────────┬───────────────┬──────────────────────┤
│ KPI adoption  │ KPI capability│ KPI sentiment │ KPI verification     │
├───────────────┴───────┬───────┴───────────────┴──────────────────────┤
│ F1 dumbbell 2025→2026 │ F2 trust (AITrust), "verify" highlighted     │
├───────────────────────┴──────────────────────────────────────────────┤
│ F3 costly errors, "plausible but wrong code" highlighted             │
├──────────────────────────────────────────────────────────────────────┤
│ Recommendation (option B) · 1-page brief · links to the 5 axes        │
│ Exact questions · What we don't know                                  │
└──────────────────────────────────────────────────────────────────────┘
```

## What we don't know

Self-selected sample; falling n in France (1,409 → 794); 2026 AI questions mostly asked to AI users;
statements, not measurements; rising non-response; different sentiment wording between years.
