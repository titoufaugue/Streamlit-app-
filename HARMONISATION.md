# Harmonization 2025 ↔ 2026

**Rule:** two years are compared only on the **same population**, the **same subgroup of respondents** and
**answers grouped explicitly**. Otherwise, 2026 is shown alone with the note "not comparable to 2025" and the reason.
The code for each rule is in `src/soai/harmonize.py`; the tests in `tests/test_harmonize.py`.

## Harmonized variables

| Variable (code) | 2025 | 2026 | Compared on | Caveat shown |
|---|---|---|---|---|
| `population` | `MainBranch` ∈ {developer by profession; not primarily a developer, but I write code sometimes…} + `Employment` | `CodeMain` ∈ {primary part of my job; occasionally} + `Employment` | France | "writes code" vs "creates code" |
| `uses_ai` | `AISelect` starts with "Yes" → True; "No, …" → False | `AISelect` contains `I don’t use AI tools` (apostrophe U+2019) → False; otherwise True | respondents to the question | 2025: frequency "in your development process"; 2026: types of tools "in your role at work"; higher non-response in 2026 (497/612 vs 1,087/1,127) |
| `ai_complex_pos` | `AIComplex` ∈ {Good, but not great; Very well} → True; "I don't use AI tools for complex tasks / I don't know" → excluded | same (identical wording) | **AI users only** | in 2025, 301 non-users answered (2 in 2026) |
| `ai_sentiment_3` | `AISent`: Very favorable + Favorable → Favorable; Indifferent → Neutral; Unfavorable + Very unfavorable → Unfavorable; Unsure → excluded | `AISentiment`: Very favorable + Somewhat favorable → Favorable; Neutral → Neutral; Somewhat unfavorable + Very unfavorable → Unfavorable; Not sure → excluded | **AI users only** | "Favorable" (2025) ≠ "Somewhat favorable" (2026) |
| `ai_favorable` | `ai_sentiment_3 == "Favorable"` | same | AI users only | same |
| `job_sat` | `JobSat` 0–10 | `JobSat` 0–10 | population | "developer role" vs "professional role" |
| `work_setting` | `RemoteWork` | `WorkSetting` | population | identical answers |
| `llm_vendor` (axis 4) | `AIModelsHaveWorkedWith` (models) → vendor: openAI* → OpenAI; Anthropic* → Anthropic; Gemini* → Google AI; Mistral → Mistral AI; DeepSeek* → DeepSeek; Meta Llama → Meta AI; X Grok → xAI; Qwen → Alibaba Qwen; Phi-4 → Microsoft; Perplexity, Cohere → excluded | `LLMHaveWorkedWith` (vendors) | respondents to the question | 2025: models "for development work"; 2026: vendors "for AI tools used for work" |

## The two traps (to show in the oral defense)

| Indicator | Without harmonization | Harmonized (AI users) | What changes |
|---|---|---|---|
| Perceived capability (`AIComplex`) | 22.4% → 54.5% (n = 1,080 → 382) | **32.5% → 60.8%** (n = 716 → 342) | The rise remains clear, but the figures are right |
| Favorable sentiment | 55% → 57% (stable) | **72.1% → 57.4%** (n = 761 → 378) | The apparent stability hides a **decline** |

Both traps have the same cause: in 2025, non-users answered these questions; in 2026, almost only AI users did.
The app shows both versions (toggle in axes 2 and 5).

## Not harmonizable (2026 only)

| Theme | 2025 | 2026 | Reason |
|---|---|---|---|
| Trust | `AIAcc` (5-point trust scale) | `AITrust` (conditions of trust) | Incompatible scales; `AIAcc` shown separately in axis 2 |
| Agents | `AIAgents` | `AIFreq_3` | Different question filters |
| Coding assistants | `DevEnvsHaveWorkedWith` (mixed with IDEs) | `AICodeAgentHaveWorkedWith` | Different lists and questions |
| Tasks (axis 3) | `AITool…` | `AIWork…` | Different answers |
| Industry (IT services zoom) | `Industry` (15 categories) | `Industry` (including IT services) | No IT services category in 2025 |
| Governance, barriers, learning (axis 5) | not asked | `AIUse`, `AIAvoid`, `LearnAIHow`… | New questions in 2026 |
