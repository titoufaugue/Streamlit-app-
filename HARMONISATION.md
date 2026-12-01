# Harmonisation 2025 ↔ 2026

**Règle :** on ne compare deux années que sur la **même population**, le **même sous-groupe de répondants** et des
**modalités regroupées explicitement**. Sinon, on montre 2026 seul avec la mention « non comparable à 2025 » et la raison.
Le code de chaque règle est dans `src/soai/harmonize.py` ; les tests dans `tests/test_harmonize.py`.

## Variables harmonisées

| Variable (code) | 2025 | 2026 | Comparée sur | Réserve affichée |
|---|---|---|---|---|
| `population` | `MainBranch` ∈ {developer by profession ; not primarily a developer, but I write code sometimes…} + `Employment` | `CodeMain` ∈ {primary part of my job ; occasionally} + `Employment` | France | « writes code » vs « creates code » |
| `uses_ai` | `AISelect` commence par « Yes » → True ; « No, … » → False | `AISelect` contient `I don’t use AI tools` (apostrophe U+2019) → False ; sinon True | répondants à la question | 2025 : fréquence « in your development process » ; 2026 : types d'outils « in your role at work » ; non-réponse plus forte en 2026 (497/612 contre 1 087/1 127) |
| `ai_complex_pos` | `AIComplex` ∈ {Good, but not great ; Very well} → True ; « I don't use AI tools for complex tasks / I don't know » → exclu | idem (libellés identiques) | **utilisateurs uniquement** | en 2025, 301 non-utilisateurs ont répondu (2 en 2026) |
| `ai_sentiment_3` | `AISent` : Very favorable + Favorable → Favorable ; Indifferent → Neutre ; Unfavorable + Very unfavorable → Défavorable ; Unsure → exclu | `AISentiment` : Very favorable + Somewhat favorable → Favorable ; Neutral → Neutre ; Somewhat unfavorable + Very unfavorable → Défavorable ; Not sure → exclu | **utilisateurs uniquement** | « Favorable » (2025) ≠ « Somewhat favorable » (2026) |
| `ai_favorable` | `ai_sentiment_3 == "Favorable"` | idem | utilisateurs uniquement | idem |
| `job_sat` | `JobSat` 0–10 | `JobSat` 0–10 | population | « developer role » vs « professional role » |
| `work_setting` | `RemoteWork` | `WorkSetting` | population | libellés identiques |
| `llm_vendor` (axe 4) | `AIModelsHaveWorkedWith` (modèles) → fournisseur : openAI* → OpenAI ; Anthropic* → Anthropic ; Gemini* → Google AI ; Mistral → Mistral AI ; DeepSeek* → DeepSeek ; Meta Llama → Meta AI ; X Grok → xAI ; Qwen → Alibaba Qwen ; Phi-4 → Microsoft ; Perplexity, Cohere → exclus | `LLMHaveWorkedWith` (fournisseurs) | répondants à la question | 2025 : modèles « for development work » ; 2026 : fournisseurs « for AI tools used for work » |

## Les deux pièges (à montrer à l'oral)

| Indicateur | Sans harmonisation | Harmonisé (utilisateurs) | Ce qui change |
|---|---|---|---|
| Capacité perçue (`AIComplex`) | 22,4 % → 54,5 % (n = 1 080 → 382) | **32,5 % → 60,8 %** (n = 716 → 342) | La hausse reste nette, mais les chiffres sont justes |
| Avis favorable | 55 % → 57 % (stable) | **72,1 % → 57,4 %** (n = 761 → 378) | La stabilité apparente masque une **baisse** |

Les deux pièges ont la même cause : en 2025, des non-utilisateurs répondaient à ces questions ; en 2026, presque
uniquement des utilisateurs. L'app montre les deux versions (bascule dans les axes 2 et 5).

## Non harmonisable (2026 seul)

| Thème | 2025 | 2026 | Raison |
|---|---|---|---|
| Confiance | `AIAcc` (échelle de confiance en 5 points) | `AITrust` (conditions de confiance) | Échelles incompatibles ; `AIAcc` montré à part dans l'axe 2 |
| Agents | `AIAgents` | `AIFreq_3` | Filtres de question différents |
| Assistants de code | `DevEnvsHaveWorkedWith` (mêlés aux IDE) | `AICodeAgentHaveWorkedWith` | Listes et questions différentes |
| Tâches (axe 3) | `AITool…` | `AIWork…` | Modalités différentes |
| Secteur (zoom ESN) | `Industry` (15 catégories) | `Industry` (dont ESN) | Pas de catégorie ESN en 2025 |
| Encadrement, freins, apprentissage (axe 5) | non posées | `AIUse`, `AIAvoid`, `LearnAIHow`… | Questions nouvelles en 2026 |
