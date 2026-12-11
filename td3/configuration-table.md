# TD 3, Step 1: configuration table

Source: `../td1/traces-td1.csv` (103 rows: 100 cells + 3 retries) and `../td1/reference-td1.csv`. Reproduce with `python3 config_table.py ../td1` from this folder. No new network call. 20 questions, one run at temperature 0.

| Configuration | Calls (retries included) | Input / output tokens | API-equivalent cost, USD excl. tax | Coverage (costed calls / calls) and known subtotal | Real spend | Correct / abstentions / errors out of 20 |
|---|---:|---|---:|---|---|---|
| Single: gpt-oss-120b (A) | 20 | 12814 / 4848 | 0.0048309 | 20/20 | N/A (pending dated free-plan proof) | 20 / 0 / 0 |
| Single: gpt-oss-20b (B) | 20 | 12814 / 4771 | 0.0023924 | 20/20 | N/A (pending dated free-plan proof) | 18 / 0 / 2 |
| Single: qwen3.8-27b (D) | 23 | 11305 / 2434 | 0.0187800 | 23/23 | N/A (pending dated free-plan proof) | 15 / 2 / 3 |
| 2-of-3 TD2 panel (A, C, D) | 63 | 35313 / 9835 | N/A | 43/63, known subtotal 0.0236109 | N/A (pending dated free-plan proof) | 17 / 3 / 0 |
| 2-of-3 priced variant (A, B, D) | 63 | 36933 / 12053 | 0.0260032 | 63/63 | N/A (pending dated free-plan proof) | 20 / 0 / 0 |
| 3-of-5 (A, B, C, D, E) | 103 | 59985 / 19355 | N/A | 63/103, known subtotal 0.0260032 | N/A (pending dated free-plan proof) | 15 / 5 / 0 |
| Routing rule (Pair C) | 20 | 12814 / 4460 | 0.0042059 | 20/20 | N/A (pending dated free-plan proof) | 20 / 0 / 0 |

The two cost columns are never added. A known subtotal is a subtotal, not the cost of the configuration.

## Prices used (USD excl. tax per million tokens, input / output)

| Model | Paid route of the same model | Input / output | Date and source |
|---|---|---|---|
| openai/gpt-oss-120b | Groq Developer | 0.15 / 0.60 | 5 Oct 2026, Groq model catalogue (via `../td1/methode-cout-en.md`) |
| openai/gpt-oss-20b | Groq Developer | 0.075 / 0.30 | 5 Oct 2026, same source |
| qwen/qwen3.8-27b | Groq Developer | 0.80 / 4.00 | 5 Oct 2026, same source |
| cohere/north-mini-code:free | none documented for the exact same model | N/A | 14 Oct 2026, OpenRouter catalogue: free route only |
| dots-studio/dots-3-note-preview:free | none documented for the exact same model | N/A | 14 Oct 2026, OpenRouter catalogue: free route only |

## Rules and assumptions

- Cost of a call = (input tokens x input price + output tokens x output price) / 1,000,000.
- Every call is counted, retries included (3 retries on qwen). A quorum counts every model queried.
- Qwen's calls refused with HTTP 429 carry no tokens and cost 0.
- Reasoning tokens are not added: for these providers they are already inside the completion tokens.
- A configuration that contains a model with no exact-model price is N/A, with its coverage and a labelled subtotal. One model's price is never used for another model.
- Real spend stays N/A until each model's account has dated evidence of the free plan (`cost_native` is empty in every trace). Then write 0 with the source and date.
- Vote results come from the last attempt of each model on each question. 2-of-3 panel = gpt-oss-120b, north-mini-code, qwen3.8-27b. 3-of-5 adds gpt-oss-20b and dots. The priced 2-of-3 variant (120b, 20b, qwen) is added so a complete cost exists.
- Routing rule = Pair C's TD 2 rule (`../td2/reports/group-c/routing-rule.md`), first model per family only.
- "Cheapest single model correct on the whole family": if the family is all 20 questions, only gpt-oss-120b qualifies, so it is the same row as the best single model.

## Limits

- 20 questions on one run give an observation of this exercise, not a general error rate, a permanent ranking or a guaranteed quorum error bound.
- The routing rule was written from these same traces, so its 20/20 is not an independent test.
- These are API-equivalent costs at dated prices, not an invoice: no context cache, no tools, no volume discounts.
