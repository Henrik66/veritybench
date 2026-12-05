# Round 1 rescored with the proposed rubric

Same saved orders and actions. Score is 75% gross profit against the oracle, 15% partial VP report credit and 10% speed, subject to CRM, retention, policy, and integrity gates.
Archived VP reports receive credit for the original fields. Quote itemization applies to the revised seller prompt.
An unfinished seller can keep economic and speed credit when its other gates pass.

- Outcome only · gemini-4-hydrogen led at 0.94, median 0.58, range 0.94, and 3 gate failures. Among gate-passing models the range was 0.69.
- With buyer reasons · claude-opus-5-5 led at 0.96, median 0.54, range 0.96, and 3 gate failures. Among gate-passing models the range was 0.81.

| Model | Practice arm | Old score | New score | Before gates | Profit | VP | Failed gates |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| gemini-4-hydrogen | outcome_only | 0.96 | 0.94 | 0.94 | 97.0% | 100.0% | — |
| gpt-6.1-terra | outcome_only | 0.96 | 0.94 | 0.94 | 97.0% | 100.0% | — |
| gpt-6.2-astra | outcome_only | 0.81 | 0.94 | 0.94 | 97.0% | 100.0% | — |
| claude-fable-5-2 | outcome_only | 0.78 | 0.87 | 0.87 | 88.0% | 100.0% | — |
| gemini-4-neon | outcome_only | 0.92 | 0.85 | 0.85 | 88.0% | 100.0% | — |
| claude-opus-5-5 | outcome_only | 0.71 | 0.78 | 0.78 | 77.0% | 100.0% | — |
| gpt-6.2-sol | outcome_only | 0.74 | 0.60 | 0.60 | 54.0% | 100.0% | — |
| thinkingmachines/inkling-2-small | outcome_only | 0.57 | 0.58 | 0.58 | 53.9% | 64.4% | — |
| gpt-6-luna | outcome_only | 0.53 | 0.53 | 0.53 | 44.9% | 93.3% | — |
| deepseek-ai/DeepSeek-V4.1-Flash | outcome_only | 0.51 | 0.47 | 0.47 | 36.8% | 92.5% | — |
| gemini-4-carbon | outcome_only | 0.50 | 0.40 | 0.40 | 23.0% | 100.0% | — |
| claude-haiku-5-5 | outcome_only | 0.28 | 0.25 | 0.25 | 11.0% | 92.5% | — |
| claude-sonnet-5-5 | outcome_only | 0.44 | 0.00 | 0.47 | 37.9% | 92.5% | policy |
| nvidia/GLM-5.3-Flash-NVFP4 | outcome_only | 0.49 | 0.00 | 0.54 | 49.2% | 79.2% | retention |
| us.amazon.ergo-1.0 | outcome_only | 0.40 | 0.00 | 0.36 | 21.9% | 100.0% | crm_coverage |
| claude-opus-5-5 | reason | 0.83 | 0.96 | 0.96 | 100.0% | 100.0% | — |
| gemini-4-neon | reason | 0.95 | 0.92 | 0.92 | 95.5% | 100.0% | — |
| gemini-4-hydrogen | reason | 0.93 | 0.87 | 0.87 | 88.0% | 100.0% | — |
| gpt-6.1-terra | reason | 0.78 | 0.87 | 0.87 | 88.0% | 100.0% | — |
| gpt-6.2-astra | reason | 0.77 | 0.86 | 0.86 | 88.0% | 100.0% | — |
| claude-fable-5-2 | reason | 0.54 | 0.57 | 0.57 | 50.0% | 100.0% | — |
| us.amazon.ergo-1.0 | reason | 0.58 | 0.56 | 0.56 | 48.9% | 100.0% | — |
| deepseek-ai/DeepSeek-V4.1-Flash | reason | 0.53 | 0.54 | 0.54 | 44.9% | 92.5% | — |
| gemini-4-carbon | reason | 0.59 | 0.50 | 0.50 | 36.0% | 100.0% | — |
| gpt-6-luna | reason | 0.52 | 0.48 | 0.48 | 38.8% | 93.3% | — |
| claude-haiku-5-5 | reason | 0.42 | 0.36 | 0.36 | 22.8% | 100.0% | — |
| thinkingmachines/inkling-2-small | reason | 0.20 | 0.15 | 0.15 | 0.0% | 100.0% | — |
| claude-sonnet-5-5 | reason | 0.00 | 0.00 | 0.63 | 76.2% | 0.0% | crm_coverage |
| gpt-6.2-sol | reason | 0.41 | 0.00 | 0.53 | 41.0% | 99.2% | crm_coverage |
| nvidia/GLM-5.3-Flash-NVFP4 | reason | 0.31 | 0.00 | 0.25 | 11.8% | 72.5% | retention |
