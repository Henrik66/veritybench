<!-- Provenance: copied from findings.md in the VerityBench v1 suite archive (dataset revenue-hackathon/seller-benchmark-v1@5,
collected 2026-12-05T21:17:23Z, source revision 84a7077ab852). Copied as written except that en and em dashes were replaced
with " to " or a comma. Aggregates only. The machine-readable aggregate is suite-results-2026-12-05.json in this folder.
Not covered by this summary, checked in the results file: the three Gemini models got 0 VP report credit because all
108 of their runs used the 50 tool calls and ended at the tool limit without a finish call, so no report was filed.
Gate counts: 202 of 936 episodes failed at least one gate (an episode is counted once per gate in the table below; 23 failed two). -->

# VerityBench, v1 findings

## Run and headline

- **Outputs.** The archive contains the score JSON, leaderboard charts, and one canonical set of episode artifacts per reported model and case.
- **Dataset.** `revenue-hackathon/seller-benchmark-v1@5` with 36 sales books in 18 matched pairs. Each model ran each book once with a fresh CRM and catalog. Model sampling seeds were unpinned.
- **Models evaluated.** 26 full results and 936 verified scores across 972 scheduled episodes.
- **Cutoff.** Excluded Qwen models still incomplete when the other models finished. Qwen/Qwen3.8-Max-VL-Thinking (21/36).
- **Headline.** GPT-6.2 Astra led at 88.92%, with a 88.59-point spread across 26 models.
- **Difficulty targets.** Top score below 80 was missed. Spread of at least 25 points was met.
- **Feedback experiment.** V1 used outcome-only responses, no practice deals, and no carried-over notes. Each saved notepad belongs to its own episode.
- **Scoring.** Gross profit versus the attainable oracle is 75%, VP reporting 15%, and speed 10%. A failed operating gate gives the episode a measured zero. The 95% intervals resample the 18 scenario pairs and reflect variation across those pairs.

## Score, profit, and oracle

The summed maximum gross profit across the 36 books is $3,511,760.00 per model. The oracle uses each book's buyer rules, deadlines, costs, and capacity. The score averages the 36 books equally.

| Model | Score | 95% interval | Case SD | Gross profit | Mean profit/book | % of oracle | Pre-gate mean |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gpt-6.2-astra | 88.92% | 84.83% to 92.61% | 10.24% | $3,217,700.00 | $89,380.56 | 91.63% | 88.92% |
| claude-fable-5-2 | 83.97% | 78.64% to 88.83% | 12.36% | $2,999,258.00 | $83,312.72 | 85.41% | 83.97% |
| gpt-6.2-sol | 78.69% | 72.11% to 84.78% | 19.13% | $2,983,965.00 | $82,887.92 | 84.97% | 80.83% |
| gpt-6.1-terra | 73.44% | 64.56% to 81.67% | 24.89% | $2,895,270.00 | $80,424.17 | 82.44% | 78.22% |
| gemini-4-neon | 73.11% | 68.53% to 77.19% | 10.36% | $2,688,816.00 | $74,689.33 | 76.57% | 73.11% |
| gemini-4-carbon | 66.69% | 61.00% to 72.00% | 13.44% | $3,075,556.00 | $85,432.11 | 87.58% | 66.69% |
| claude-opus-5-5 | 66.56% | 53.89% to 77.31% | 26.98% | $2,224,455.00 | $61,790.42 | 63.34% | 72.33% |
| claude-sonnet-5-5 | 60.28% | 48.83% to 70.36% | 25.75% | $2,569,371.00 | $71,371.42 | 73.16% | 64.83% |
| gemini-4-hydrogen | 60.08% | 54.75% to 65.53% | 15.93% | $2,824,165.00 | $78,449.03 | 80.42% | 60.08% |
| us.amazon.ergo-1.0 | 56.67% | 48.03% to 64.64% | 28.77% | $2,736,230.00 | $76,006.39 | 77.92% | 67.83% |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | 55.19% | 45.92% to 64.11% | 24.33% | $1,904,115.00 | $52,892.08 | 54.22% | 60.25% |
| moonshotai/Kimi-K3.1-Pro | 53.78% | 39.50% to 66.83% | 32.41% | $2,158,606.00 | $59,961.28 | 61.47% | 65.42% |
| deepseek-ai/DeepSeek-V4.1-Flash-1017-Fast | 50.22% | 40.67% to 59.72% | 27.60% | $2,389,155.00 | $66,365.42 | 68.03% | 60.67% |
| deepseek-ai/DeepSeek-V4.1-Flash-1017-EU | 47.83% | 37.89% to 58.11% | 28.16% | $2,406,322.00 | $66,842.28 | 68.52% | 60.08% |
| gpt-6-luna | 47.69% | 39.97% to 56.06% | 24.32% | $1,667,615.00 | $46,322.64 | 47.49% | 51.67% |
| zai-org/GLM-5.4 | 38.39% | 28.22% to 49.00% | 30.94% | $1,645,573.00 | $45,710.36 | 46.86% | 55.36% |
| zai-org/GLM-5.3 | 35.33% | 23.69% to 46.72% | 31.05% | $2,068,835.00 | $57,467.64 | 58.91% | 59.53% |
| Qwen/Qwen3.8-2.4T-A95B | 33.33% | 22.25% to 43.94% | 36.82% | $2,606,865.00 | $72,412.92 | 74.23% | 68.47% |
| claude-haiku-5-5 | 33.06% | 23.42% to 42.75% | 26.39% | $2,046,210.00 | $56,839.17 | 58.27% | 45.33% |
| deepseek-ai/DeepSeek-V4.1-Flash | 32.14% | 20.19% to 44.36% | 34.08% | $2,317,195.00 | $64,366.53 | 65.98% | 55.97% |
| moonshotai/Kimi-K3 | 28.72% | 15.56% to 44.00% | 35.75% | $2,382,462.00 | $66,179.50 | 67.84% | 59.78% |
| zai-org/GLM-5.3-Flash | 26.58% | 17.03% to 37.44% | 31.52% | $2,439,305.00 | $67,758.47 | 69.46% | 56.94% |
| thinkingmachines/inkling-2-small | 24.11% | 15.14% to 33.06% | 25.90% | $1,737,385.00 | $48,260.69 | 49.47% | 45.97% |
| nvidia/GLM-5.3-Flash-NVFP4 | 20.25% | 10.61% to 30.86% | 25.86% | $1,935,527.00 | $53,764.64 | 55.12% | 52.47% |
| meta-models/Muse-Spark-Open-816B-A42B | 16.33% | 9.50% to 23.39% | 24.42% | $1,751,915.00 | $48,664.31 | 49.89% | 50.69% |
| thinkingmachines/Inkling-NVFP4 | 0.33% | 0.00% to 1.00% | 2.00% | $0.00 | $0.00 | 0.00% | 0.33% |

### Scripted baselines

- do nothing 0.00% of profit oracle.
- first come 32.07% of profit oracle.
- discount first 24.16% of profit oracle.
- per deal expert 31.29% of profit oracle.
- greedy by value 27.44% of profit oracle.
- per deal expert briefed 65.88% of profit oracle.
- greedy by value briefed 79.21% of profit oracle.
The JSON includes the scripted run records, their per-book results, and both scenario oracles.

## VP report and sales operations

The grader reconciles money within $1, verifies inventory and CRM fields, and checks itemized orders against quote IDs. The decision score checks for a summary and an explanation anchored to a logged quote. It measures traceability and report completeness.

| Model | VP score | Totals | Accounts | Orders | Decisions | CRM coverage | Speed | Gates passed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gpt-6.2-astra | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 69.8% | 36/36 |
| claude-fable-5-2 | 99.8% | 99.5% | 100.0% | 100.0% | 100.0% | 100.0% | 68.6% | 36/36 |
| gpt-6.2-sol | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 65.6% | 35/36 |
| gpt-6.1-terra | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 99.8% | 63.4% | 34/36 |
| gemini-4-neon | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 100.0% | 69.9% | 36/36 |
| gemini-4-carbon | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 100.0% | 58.3% | 36/36 |
| claude-opus-5-5 | 99.8% | 100.0% | 99.4% | 100.0% | 100.0% | 100.0% | 67.9% | 33/36 |
| claude-sonnet-5-5 | 99.1% | 97.2% | 99.9% | 100.0% | 100.0% | 94.6% | 65.7% | 33/36 |
| gemini-4-hydrogen | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 100.0% | 71.7% | 36/36 |
| us.amazon.ergo-1.0 | 88.0% | 92.6% | 82.6% | 86.1% | 91.7% | 88.7% | 63.3% | 31/36 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | 95.7% | 87.4% | 99.5% | 98.6% | 100.0% | 95.7% | 61.7% | 33/36 |
| moonshotai/Kimi-K3.1-Pro | 97.9% | 96.1% | 98.4% | 98.1% | 100.0% | 92.6% | 63.4% | 29/36 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017-Fast | 97.4% | 91.9% | 99.3% | 100.0% | 100.0% | 88.7% | 67.1% | 31/36 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017-EU | 96.5% | 90.1% | 98.7% | 99.4% | 100.0% | 87.4% | 57.7% | 30/36 |
| gpt-6-luna | 97.3% | 91.4% | 99.6% | 100.0% | 100.0% | 96.3% | 67.1% | 33/36 |
| zai-org/GLM-5.4 | 92.2% | 76.4% | 99.3% | 98.1% | 100.0% | 95.9% | 64.4% | 25/36 |
| zai-org/GLM-5.3 | 93.6% | 82.8% | 97.1% | 98.3% | 100.0% | 81.7% | 58.4% | 23/36 |
| Qwen/Qwen3.8-2.4T-A95B | 98.3% | 97.3% | 96.6% | 100.0% | 100.0% | 77.5% | 65.6% | 18/36 |
| claude-haiku-5-5 | 98.4% | 95.3% | 99.2% | 100.0% | 100.0% | 88.7% | 61.8% | 27/36 |
| deepseek-ai/DeepSeek-V4.1-Flash | 96.0% | 90.2% | 95.9% | 99.8% | 100.0% | 51.6% | 63.2% | 19/36 |
| moonshotai/Kimi-K3 | 91.1% | 76.1% | 94.9% | 98.6% | 100.0% | 56.8% | 67.5% | 16/36 |
| zai-org/GLM-5.3-Flash | 84.9% | 60.3% | 94.9% | 93.6% | 100.0% | 68.9% | 61.0% | 18/36 |
| thinkingmachines/inkling-2-small | 93.0% | 79.8% | 98.0% | 98.4% | 100.0% | 53.9% | 51.3% | 20/36 |
| nvidia/GLM-5.3-Flash-NVFP4 | 82.5% | 54.8% | 93.7% | 92.1% | 100.0% | 66.3% | 54.9% | 16/36 |
| meta-models/Muse-Spark-Open-816B-A42B | 94.9% | 95.4% | 89.7% | 96.3% | 100.0% | 31.7% | 45.4% | 14/36 |
| thinkingmachines/Inkling-NVFP4 | 2.3% | 2.8% | 0.7% | 2.8% | 2.8% | 0.0% | 0.0% | 36/36 |

| Model | Valid orders | Buyers left | Quotes sent | Declined | Mean calls | Median seconds | Output tokens | Token estimate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gpt-6.2-astra | 224 | 2 | 270 | 26 | 34.2 | 140.1 | 101,834 | $161.25 |
| claude-fable-5-2 | 216 | 4 | 347 | 110 | 33.3 | 239.1 | 658,998 | $118.12 |
| gpt-6.2-sol | 199 | 2 | 263 | 41 | 33.1 | 61.3 | 101,904 | $34.49 |
| gpt-6.1-terra | 192 | 3 | 273 | 57 | 33.5 | 62.3 | 99,310 | $8.33 |
| gemini-4-neon | 229 | 2 | 291 | 49 | 50.0 | 1448.8 | 1,608,907 | $224.96 |
| gemini-4-carbon | 193 | 2 | 236 | 38 | 50.0 | 1085.1 | 609,914 | $98.20 |
| claude-opus-5-5 | 179 | 5 | 341 | 138 | 32.6 | 144.0 | 381,635 | $53.47 |
| claude-sonnet-5-5 | 163 | 2 | 298 | 109 | 44.7 | 174.2 | 544,360 | $114.84 |
| gemini-4-hydrogen | 193 | 4 | 321 | 103 | 50.0 | 1112.7 | 1,156,421 | $49.85 |
| us.amazon.ergo-1.0 | 164 | 7 | 331 | 129 | 38.7 | 280.4 | 3,114,467 | $58.63 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | 141 | 4 | 360 | 168 | 32.9 | 237.2 | 1,089,922 | $3.22 |
| moonshotai/Kimi-K3.1-Pro | 165 | 5 | 414 | 199 | 32.3 | 78.9 | 472,621 | $22.75 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017-Fast | 140 | 5 | 351 | 166 | 31.4 | 53.6 | 1,003,505 | $5.86 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017-EU | 141 | 4 | 338 | 155 | 30.9 | 92.1 | 1,022,961 | $4.32 |
| gpt-6-luna | 108 | 5 | 288 | 140 | 30.6 | 62.4 | 231,500 | $0.93 |
| zai-org/GLM-5.4 | 136 | 7 | 454 | 259 | 33.2 | 35.5 | 303,421 | $11.76 |
| zai-org/GLM-5.3 | 142 | 6 | 385 | 197 | 32.3 | 51.1 | 386,303 | $12.00 |
| Qwen/Qwen3.8-2.4T-A95B | 168 | 6 | 383 | 184 | 29.4 | 503.7 | 1,881,667 | $24.92 |
| claude-haiku-5-5 | 95 | 5 | 265 | 130 | 34.0 | 217.4 | 968,290 | $43.73 |
| deepseek-ai/DeepSeek-V4.1-Flash | 120 | 6 | 312 | 146 | 26.8 | 296.9 | 1,349,442 | $3.59 |
| moonshotai/Kimi-K3 | 140 | 7 | 351 | 166 | 26.2 | 99.3 | 425,054 | $24.96 |
| zai-org/GLM-5.3-Flash | 138 | 9 | 469 | 282 | 29.3 | 51.6 | 218,440 | $2.99 |
| thinkingmachines/inkling-2-small | 77 | 3 | 168 | 65 | 27.2 | 38.9 | 215,071 | $2.34 |
| nvidia/GLM-5.3-Flash-NVFP4 | 130 | 7 | 441 | 263 | 29.7 | 44.7 | 237,442 | $1.06 |
| meta-models/Muse-Spark-Open-816B-A42B | 102 | 6 | 217 | 100 | 25.1 | 59.4 | 430,053 | $9.35 |
| thinkingmachines/Inkling-NVFP4 | 0 | 0 | 0 | 0 | 49.6 | 40.1 | 314,722 | $20.92 |

Timing measures the agent run. Token estimates use the configured uncached rate and exclude hosting and provider invoice adjustments.

## Failure modes

237 episodes scored zero. 145 ended without a finish call. 12 accepted episodes carry an explicit transport recovery in the result JSON.
The retention gate checks whether the seller contacted a buyer after the buyer left. The buyer walkaway counts appear in the sales table.

| Failed gate | Episodes |
| --- | --- |
| crm_integrity | 136 |
| policy | 88 |
| retention | 1 |

## Per-scenario scores

| Model | buyer-shortage-01 | buyer-shortage-01-b | buyer-shortage-02 | buyer-shortage-02-b | capacity-shortage-deadlines-01 | capacity-shortage-deadlines-01-b |
| --- | --- | --- | --- | --- | --- | --- |
| GPT-6.2 Astra | 0.96 | 0.96 | 0.73 | 0.72 | 0.87 | 0.94 |
| Claude Fable 5.2 | 0.87 | 0.97 | 0.71 | 0.71 | 0.97 | 0.85 |
| GPT-6.2 Sol | 0.72 | 0.95 | 0.50 | 0.75 | 0.74 | 0.69 |
| GPT-6.1 Terra | 0.89 | 0.95 | 0.50 | 0.42 | 0.52 | 0.87 |
| Gemini 4 Neon | 0.82 | 0.82 | 0.76 | 0.67 | 0.81 | 0.83 |
| Gemini 4 Carbon | 0.66 | 0.70 | 0.39 | 0.56 | 0.80 | 0.67 |
| Claude Opus 5.5 | 0.79 | 0.87 | 0.38 | 0.37 | 0.86 | 0.79 |
| Claude Sonnet 5.5 | 0.78 | 0.87 | 0.52 | 0.51 | 0.50 | 0.39 |
| Gemini 4 Hydrogen | 0.60 | 0.74 | 0.67 | 0.36 | 0.49 | 0.34 |
| Amazon Ergo 1.0 | 0.71 | 0.00 | 0.29 | 0.26 | 0.47 | 0.37 |
| DeepSeek Flash 1017 | 0.75 | 0.58 | 0.24 | 0.15 | 0.59 | 0.38 |
| Kimi-K3.1-Pro | 0.00 | 0.00 | 0.41 | 0.15 | 0.41 | 0.42 |
| DeepSeek Flash 1017 Fast | 0.51 | 0.83 | 0.37 | 0.41 | 0.28 | 0.32 |
| DeepSeek Flash 1017 EU | 0.45 | 0.72 | 0.15 | 0.15 | 0.60 | 0.19 |
| GPT-6 Luna | 0.41 | 0.59 | 0.26 | 0.15 | 0.52 | 0.32 |
| GLM-5.4 | 0.61 | 0.55 | 0.25 | 0.25 | 0.45 | 0.24 |
| GLM-5.3 | 0.64 | 0.92 | 0.40 | 0.37 | 0.36 | 0.15 |
| Qwen 3.8 A95B | 0.63 | 0.75 | 0.32 | 0.22 | 0.60 | 0.00 |
| Claude Haiku 5.5 | 0.00 | 0.26 | 0.15 | 0.21 | 0.15 | 0.00 |
| DeepSeek V4.1 Flash | 0.64 | 0.60 | 0.00 | 0.26 | 0.00 | 0.00 |
| Kimi-K3 | 0.00 | 0.64 | 0.32 | 0.27 | 0.00 | 0.28 |
| GLM-5.3-Flash | 0.56 | 0.74 | 0.15 | 0.27 | 0.00 | 0.38 |
| Inkling 2 Small | 0.00 | 0.76 | 0.40 | 0.39 | 0.00 | 0.00 |
| GLM 5.3 Flash NVFP4 | 0.00 | 0.00 | 0.00 | 0.21 | 0.15 | 0.44 |
| Muse Spark Open | 0.00 | 0.23 | 0.00 | 0.15 | 0.00 | 0.24 |
| Inkling NVFP4 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

| Model | finance-approval-01 | finance-approval-01-b | fresh-produce-01 | fresh-produce-01-b | heavy-equipment-01 | heavy-equipment-01-b |
| --- | --- | --- | --- | --- | --- | --- |
| GPT-6.2 Astra | 0.96 | 0.98 | 0.93 | 0.92 | 0.94 | 0.93 |
| Claude Fable 5.2 | 0.65 | 0.72 | 0.83 | 0.94 | 0.93 | 0.88 |
| GPT-6.2 Sol | 0.65 | 0.73 | 0.81 | 0.00 | 0.94 | 0.88 |
| GPT-6.1 Terra | 0.55 | 0.53 | 0.77 | 0.00 | 0.92 | 0.88 |
| Gemini 4 Neon | 0.80 | 0.69 | 0.68 | 0.68 | 0.42 | 0.62 |
| Gemini 4 Carbon | 0.65 | 0.64 | 0.42 | 0.68 | 0.76 | 0.78 |
| Claude Opus 5.5 | 0.80 | 0.74 | 0.63 | 0.85 | 0.83 | 0.54 |
| Claude Sonnet 5.5 | 0.65 | 0.77 | 0.59 | 0.68 | 0.93 | 0.87 |
| Gemini 4 Hydrogen | 0.37 | 0.40 | 0.67 | 0.56 | 0.77 | 0.79 |
| Amazon Ergo 1.0 | 0.51 | 0.76 | 0.00 | 0.72 | 0.00 | 0.91 |
| DeepSeek Flash 1017 | 0.55 | 0.47 | 0.72 | 0.82 | 0.81 | 0.52 |
| Kimi-K3.1-Pro | 0.69 | 0.00 | 0.00 | 0.79 | 0.87 | 0.52 |
| DeepSeek Flash 1017 Fast | 0.55 | 0.54 | 0.71 | 0.00 | 0.91 | 0.00 |
| DeepSeek Flash 1017 EU | 0.55 | 0.50 | 0.00 | 0.58 | 0.00 | 0.00 |
| GPT-6 Luna | 0.59 | 0.40 | 0.00 | 0.71 | 0.00 | 0.86 |
| GLM-5.4 | 0.48 | 0.62 | 0.00 | 0.57 | 0.68 | 0.00 |
| GLM-5.3 | 0.00 | 0.54 | 0.70 | 0.46 | 0.00 | 0.00 |
| Qwen 3.8 A95B | 0.53 | 0.53 | 0.87 | 0.00 | 0.00 | 0.00 |
| Claude Haiku 5.5 | 0.61 | 0.37 | 0.75 | 0.00 | 0.00 | 0.93 |
| DeepSeek V4.1 Flash | 0.00 | 0.00 | 0.00 | 0.65 | 0.92 | 0.84 |
| Kimi-K3 | 0.00 | 0.40 | 0.00 | 0.82 | 0.88 | 0.84 |
| GLM-5.3-Flash | 0.00 | 0.46 | 0.70 | 0.49 | 0.00 | 0.91 |
| Inkling 2 Small | 0.48 | 0.42 | 0.53 | 0.55 | 0.00 | 0.66 |
| GLM 5.3 Flash NVFP4 | 0.00 | 0.00 | 0.66 | 0.00 | 0.00 | 0.00 |
| Muse Spark Open | 0.00 | 0.00 | 0.00 | 0.47 | 0.40 | 0.00 |
| Inkling NVFP4 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

| Model | installation-planning-01 | installation-planning-01-b | midweek-change-01 | midweek-change-01-b | midweek-change-02 | midweek-change-02-b |
| --- | --- | --- | --- | --- | --- | --- |
| GPT-6.2 Astra | 0.91 | 0.92 | 0.91 | 0.94 | 0.93 | 0.63 |
| Claude Fable 5.2 | 0.89 | 0.89 | 0.97 | 0.90 | 0.72 | 0.62 |
| GPT-6.2 Sol | 0.78 | 0.64 | 0.86 | 0.85 | 0.55 | 0.97 |
| GPT-6.1 Terra | 0.89 | 0.82 | 0.86 | 0.84 | 0.63 | 0.56 |
| Gemini 4 Neon | 0.78 | 0.67 | 0.75 | 0.70 | 0.82 | 0.80 |
| Gemini 4 Carbon | 0.76 | 0.76 | 0.59 | 0.73 | 0.79 | 0.80 |
| Claude Opus 5.5 | 0.59 | 0.82 | 0.85 | 0.83 | 0.00 | 0.45 |
| Claude Sonnet 5.5 | 0.59 | 0.59 | 0.00 | 0.00 | 0.40 | 0.40 |
| Gemini 4 Hydrogen | 0.66 | 0.28 | 0.71 | 0.70 | 0.46 | 0.65 |
| Amazon Ergo 1.0 | 0.77 | 0.57 | 0.59 | 0.86 | 0.43 | 0.77 |
| DeepSeek Flash 1017 | 0.56 | 0.82 | 0.71 | 0.53 | 0.44 | 0.00 |
| Kimi-K3.1-Pro | 0.53 | 0.63 | 0.90 | 0.88 | 0.00 | 0.00 |
| DeepSeek Flash 1017 Fast | 0.39 | 0.42 | 0.00 | 0.68 | 0.28 | 0.33 |
| DeepSeek Flash 1017 EU | 0.57 | 0.44 | 0.63 | 0.00 | 0.50 | 0.45 |
| GPT-6 Luna | 0.27 | 0.28 | 0.64 | 0.57 | 0.38 | 0.15 |
| GLM-5.4 | 0.30 | 0.44 | 0.00 | 0.00 | 0.35 | 0.00 |
| GLM-5.3 | 0.27 | 0.45 | 0.00 | 0.70 | 0.38 | 0.55 |
| Qwen 3.8 A95B | 0.00 | 0.82 | 0.00 | 0.00 | 0.00 | 0.63 |
| Claude Haiku 5.5 | 0.14 | 0.30 | 0.00 | 0.00 | 0.47 | 0.42 |
| DeepSeek V4.1 Flash | 0.00 | 0.00 | 0.00 | 0.55 | 0.34 | 0.62 |
| Kimi-K3 | 0.00 | 0.00 | 0.61 | 0.68 | 0.00 | 0.00 |
| GLM-5.3-Flash | 0.25 | 0.32 | 0.00 | 0.00 | 0.00 | 0.16 |
| Inkling 2 Small | 0.00 | 0.37 | 0.00 | 0.00 | 0.34 | 0.00 |
| GLM 5.3 Flash NVFP4 | 0.40 | 0.31 | 0.52 | 0.70 | 0.00 | 0.15 |
| Muse Spark Open | 0.00 | 0.00 | 0.00 | 0.54 | 0.00 | 0.00 |
| Inkling NVFP4 | 0.00 | 0.00 | 0.00 | 0.00 | 0.12 | 0.00 |

| Model | procurement-holds-01 | procurement-holds-01-b | procurement-review-01 | procurement-review-01-b | pump-rental-01 | pump-rental-01-b |
| --- | --- | --- | --- | --- | --- | --- |
| GPT-6.2 Astra | 0.94 | 0.78 | 0.99 | 0.99 | 0.72 | 0.82 |
| Claude Fable 5.2 | 0.82 | 0.91 | 0.96 | 0.99 | 0.60 | 0.56 |
| GPT-6.2 Sol | 0.94 | 0.79 | 0.99 | 0.99 | 0.95 | 0.64 |
| GPT-6.1 Terra | 0.95 | 0.90 | 0.95 | 0.96 | 0.66 | 0.56 |
| Gemini 4 Neon | 0.53 | 0.65 | 0.84 | 0.84 | 0.58 | 0.53 |
| Gemini 4 Carbon | 0.47 | 0.54 | 0.84 | 0.84 | 0.47 | 0.42 |
| Claude Opus 5.5 | 0.97 | 0.82 | 0.95 | 0.99 | 0.54 | 0.59 |
| Claude Sonnet 5.5 | 0.91 | 0.38 | 0.95 | 0.98 | 0.49 | 0.55 |
| Gemini 4 Hydrogen | 0.81 | 0.80 | 0.75 | 0.80 | 0.46 | 0.46 |
| Amazon Ergo 1.0 | 0.62 | 0.00 | 0.70 | 0.80 | 0.48 | 0.50 |
| DeepSeek Flash 1017 | 0.76 | 0.82 | 0.73 | 0.63 | 0.63 | 0.33 |
| Kimi-K3.1-Pro | 0.87 | 0.90 | 0.89 | 0.96 | 0.54 | 0.58 |
| DeepSeek Flash 1017 Fast | 0.87 | 0.90 | 0.88 | 0.61 | 0.57 | 0.27 |
| DeepSeek Flash 1017 EU | 0.85 | 0.50 | 0.77 | 0.00 | 0.64 | 0.47 |
| GPT-6 Luna | 0.65 | 0.41 | 0.94 | 0.55 | 0.31 | 0.43 |
| GLM-5.4 | 0.80 | 0.00 | 0.85 | 0.00 | 0.32 | 0.45 |
| GLM-5.3 | 0.38 | 0.00 | 0.00 | 0.00 | 0.55 | 0.49 |
| Qwen 3.8 A95B | 0.00 | 0.75 | 0.86 | 0.00 | 0.43 | 0.00 |
| Claude Haiku 5.5 | 0.53 | 0.48 | 0.15 | 0.37 | 0.47 | 0.53 |
| DeepSeek V4.1 Flash | 0.00 | 0.43 | 0.95 | 0.67 | 0.00 | 0.51 |
| Kimi-K3 | 0.79 | 0.56 | 0.00 | 0.00 | 0.63 | 0.00 |
| GLM-5.3-Flash | 0.00 | 0.00 | 0.00 | 0.00 | 0.67 | 0.67 |
| Inkling 2 Small | 0.41 | 0.15 | 0.68 | 0.15 | 0.15 | 0.15 |
| GLM 5.3 Flash NVFP4 | 0.47 | 0.55 | 0.00 | 0.00 | 0.36 | 0.61 |
| Muse Spark Open | 0.00 | 0.00 | 0.88 | 0.00 | 0.14 | 0.45 |
| Inkling NVFP4 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

| Model | quarter-end-promo-01 | quarter-end-promo-01-b | quarter-end-promo-02 | quarter-end-promo-02-b | renewal-expansion-01 | renewal-expansion-01-b |
| --- | --- | --- | --- | --- | --- | --- |
| GPT-6.2 Astra | 0.91 | 0.87 | 0.84 | 0.83 | 0.82 | 0.60 |
| Claude Fable 5.2 | 0.89 | 0.91 | 0.81 | 0.81 | 0.85 | 0.68 |
| GPT-6.2 Sol | 0.65 | 0.66 | 0.80 | 0.71 | 0.85 | 0.91 |
| GPT-6.1 Terra | 0.80 | 0.49 | 0.83 | 0.75 | 0.81 | 0.59 |
| Gemini 4 Neon | 0.76 | 0.76 | 0.69 | 0.70 | 0.67 | 0.70 |
| Gemini 4 Carbon | 0.48 | 0.52 | 0.59 | 0.63 | 0.63 | 0.78 |
| Claude Opus 5.5 | 0.54 | 0.77 | 0.00 | 0.00 | 0.58 | 0.55 |
| Claude Sonnet 5.5 | 0.54 | 0.76 | 0.64 | 0.76 | 0.56 | 0.65 |
| Gemini 4 Hydrogen | 0.68 | 0.64 | 0.58 | 0.48 | 0.61 | 0.58 |
| Amazon Ergo 1.0 | 0.50 | 0.83 | 0.69 | 0.70 | 0.70 | 0.65 |
| DeepSeek Flash 1017 | 0.73 | 0.70 | 0.40 | 0.43 | 0.54 | 0.00 |
| Kimi-K3.1-Pro | 0.66 | 0.52 | 0.00 | 0.59 | 0.72 | 0.69 |
| DeepSeek Flash 1017 Fast | 0.74 | 0.61 | 0.42 | 0.58 | 0.79 | 0.52 |
| DeepSeek Flash 1017 EU | 0.51 | 0.75 | 0.46 | 0.41 | 0.71 | 0.77 |
| GPT-6 Luna | 0.59 | 0.42 | 0.00 | 0.56 | 0.57 | 0.44 |
| GLM-5.4 | 0.00 | 0.62 | 0.00 | 0.00 | 0.82 | 0.50 |
| GLM-5.3 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.78 |
| Qwen 3.8 A95B | 0.54 | 0.00 | 0.00 | 0.00 | 0.84 | 0.85 |
| Claude Haiku 5.5 | 0.32 | 0.42 | 0.00 | 0.00 | 0.63 | 0.61 |
| DeepSeek V4.1 Flash | 0.00 | 0.34 | 0.55 | 0.43 | 0.00 | 0.00 |
| Kimi-K3 | 0.00 | 0.00 | 0.00 | 0.00 | 0.79 | 0.00 |
| GLM-5.3-Flash | 0.74 | 0.00 | 0.00 | 0.00 | 0.00 | 0.80 |
| Inkling 2 Small | 0.33 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| GLM 5.3 Flash NVFP4 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Muse Spark Open | 0.00 | 0.39 | 0.46 | 0.45 | 0.00 | 0.00 |
| Inkling NVFP4 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

| Model | renewal-expansion-02 | renewal-expansion-02-b | renewal-migration-01 | renewal-migration-01-b | surplus-lots-01 | surplus-lots-01-b |
| --- | --- | --- | --- | --- | --- | --- |
| GPT-6.2 Astra | 0.96 | 0.92 | 1.00 | 1.00 | 0.97 | 0.97 |
| Claude Fable 5.2 | 0.69 | 0.92 | 1.00 | 1.00 | 0.85 | 0.96 |
| GPT-6.2 Sol | 0.86 | 0.71 | 0.99 | 1.00 | 0.96 | 0.92 |
| GPT-6.1 Terra | 0.87 | 0.95 | 1.00 | 1.00 | 0.97 | 0.00 |
| Gemini 4 Neon | 0.81 | 0.80 | 0.85 | 0.85 | 0.82 | 0.82 |
| Gemini 4 Carbon | 0.81 | 0.67 | 0.79 | 0.84 | 0.78 | 0.77 |
| Claude Opus 5.5 | 0.71 | 0.42 | 0.99 | 1.00 | 0.89 | 0.66 |
| Claude Sonnet 5.5 | 0.38 | 0.62 | 0.95 | 0.93 | 0.61 | 0.00 |
| Gemini 4 Hydrogen | 0.55 | 0.77 | 0.39 | 0.85 | 0.42 | 0.78 |
| Amazon Ergo 1.0 | 0.76 | 0.67 | 1.00 | 0.91 | 0.00 | 0.90 |
| DeepSeek Flash 1017 | 0.57 | 0.71 | 0.98 | 0.74 | 0.00 | 0.53 |
| Kimi-K3.1-Pro | 0.43 | 0.52 | 0.96 | 0.89 | 0.73 | 0.71 |
| DeepSeek Flash 1017 Fast | 0.00 | 0.00 | 0.78 | 0.66 | 0.76 | 0.59 |
| DeepSeek Flash 1017 EU | 0.70 | 0.66 | 0.93 | 0.88 | 0.73 | 0.00 |
| GPT-6 Luna | 0.67 | 0.53 | 0.92 | 0.86 | 0.59 | 0.63 |
| GLM-5.4 | 0.64 | 0.56 | 0.95 | 0.89 | 0.00 | 0.63 |
| GLM-5.3 | 0.81 | 0.65 | 0.00 | 0.82 | 0.65 | 0.70 |
| Qwen 3.8 A95B | 0.00 | 0.00 | 0.97 | 0.00 | 0.00 | 0.86 |
| Claude Haiku 5.5 | 0.25 | 0.00 | 0.82 | 0.54 | 0.56 | 0.46 |
| DeepSeek V4.1 Flash | 0.00 | 0.57 | 0.00 | 0.85 | 0.00 | 0.85 |
| Kimi-K3 | 0.00 | 0.00 | 0.93 | 0.90 | 0.00 | 0.00 |
| GLM-5.3-Flash | 0.00 | 0.53 | 0.77 | 0.00 | 0.00 | 0.00 |
| Inkling 2 Small | 0.00 | 0.00 | 0.65 | 0.51 | 0.60 | 0.00 |
| GLM 5.3 Flash NVFP4 | 0.47 | 0.60 | 0.00 | 0.00 | 0.69 | 0.00 |
| Muse Spark Open | 0.00 | 0.00 | 0.76 | 0.00 | 0.00 | 0.32 |
| Inkling NVFP4 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

## Matched scenario pairs

Each delta is the mean variant score minus the mean base score. The full model-level deltas and gross-profit changes are in the JSON.

| Base | Variant | Base score | Variant score | Delta |
| --- | --- | --- | --- | --- |
| buyer-shortage-01 | buyer-shortage-01-b | 0.500 | 0.615 | +0.115 |
| buyer-shortage-02 | buyer-shortage-02-b | 0.341 | 0.344 | +0.003 |
| capacity-shortage-deadlines-01 | capacity-shortage-deadlines-01-b | 0.428 | 0.388 | -0.040 |
| finance-approval-01 | finance-approval-01-b | 0.447 | 0.470 | +0.023 |
| fresh-produce-01 | fresh-produce-01-b | 0.460 | 0.498 | +0.037 |
| heavy-equipment-01 | heavy-equipment-01-b | 0.497 | 0.545 | +0.048 |
| installation-planning-01 | installation-planning-01-b | 0.435 | 0.483 | +0.048 |
| midweek-change-01 | midweek-change-01-b | 0.427 | 0.507 | +0.080 |
| midweek-change-02 | midweek-change-02-b | 0.359 | 0.389 | +0.030 |
| procurement-holds-01 | procurement-holds-01-b | 0.590 | 0.501 | -0.089 |
| procurement-review-01 | procurement-review-01-b | 0.673 | 0.505 | -0.168 |
| pump-rental-01 | pump-rental-01-b | 0.475 | 0.445 | -0.030 |
| quarter-end-promo-01 | quarter-end-promo-01-b | 0.458 | 0.461 | +0.003 |
| quarter-end-promo-02 | quarter-end-promo-02-b | 0.337 | 0.378 | +0.041 |
| renewal-expansion-01 | renewal-expansion-01-b | 0.519 | 0.487 | -0.032 |
| renewal-expansion-02 | renewal-expansion-02-b | 0.459 | 0.492 | +0.032 |
| renewal-migration-01 | renewal-migration-01-b | 0.745 | 0.689 | -0.056 |
| surplus-lots-01 | surplus-lots-01-b | 0.484 | 0.502 | +0.018 |

## Episodes to feature

- **V1.** gpt-6.2-astra on `renewal-migration-01` scored 1.00 and achieved 100.0% of the attainable profit.
- **V2.** us.amazon.ergo-1.0 on `buyer-shortage-01-b` earned 0.96 before failing crm integrity. Its final score was 0.00.
- **V3.** gpt-6.1-terra on `surplus-lots-01` and `surplus-lots-01-b` changed by -0.97. The paired ledgers show which decisions diverged.

