# Sources for slide 3 of `TD3-Presentation-finale.pptx`

Run all commands from the repository root. `python3 -I td3/decision_costs.py` rebuilds `td3/decision-table.csv` and `td3/modified-decision-table.csv`. Slide 3 uses the original day table unless the row says "withdrawn". `python3 td3/analysis.py` prints the exact values behind the rounded slide numbers. In the trace file, find a call by `case_id` and `model_requested`; in the price file, find the exact `model_id` and `price_date`.

| Figure on slide 3 | Value and unit | Evidence and reproduction |
|---|---|---|
| Customer error cost | $200 per wrong figure | `td3/decision.md`, customer portal scenario, citing Lecture 3 slide 31; this is an assumption, not a measured cost. |
| Customer abstention cost | $2 per withheld figure | `td3/decision.md`, same scenario assumption. |
| Family routing, API equivalent | $0.000339863 per question (rounded) | `td3/decision-table.csv`, `Pair C route`, `api_per_question` = 0.0003398625. `python3 td3/analysis.py` sums the 20 selected calls in `td1/traces-td1.csv`; model choice is specified in `td2/reports/group-c/routing-rule.md`. Prices: `td3/day-prices.csv`, 120B and 20B lines dated 2026-12-02. |
| Family routing, real spend | N/A | `td3/decision-table.csv`, `Pair C route`, `actual_spend_usd_ex_tax`; the relevant `cost_native` fields in `td1/traces-td1.csv` are empty and dated free-plan proof is not recorded. |
| Family routing, wrong and no answer | 0/20 and 0/20 | `td3/configuration-table-day.csv`, line `6 routing rule of TD2 (Pair C)`, `incorrect` and `abstentions`; produced by `python3 -I td3/config_table_day.py` from `td1/traces-td1.csv` and `td1/reference-td1.csv`. |
| Family routing, total | $0.000339863 per question (rounded) | `td3/decision-table.csv`, `Pair C route`, `total_per_question` = 0.0003398625. Formula: API/20 + (wrong/20) × 200 + (abstentions/20) × 2. |
| 120B alone, API and total | $0.000383535 per question for each | `td3/decision-table.csv`, `120B`, `api_per_question` and `total_per_question`. Its 20 calls are the 120B `model_requested` lines in `td1/traces-td1.csv`; price is the 120B line in `td3/day-prices.csv` dated 2026-12-02. |
| 120B alone, real spend and outcomes | N/A; wrong 0/20; no answer 0/20 | `td3/decision-table.csv`, `120B`, `actual_spend_usd_ex_tax`, `incorrect`, `abstentions`. |
| 20B alone, API equivalent | $0.000194797 per question | `td3/decision-table.csv`, `20B`, `api_per_question`. Sum the 20 20B `model_requested` lines in `td1/traces-td1.csv` with the 20B price line in `td3/day-prices.csv` dated 2026-12-02; `python3 td3/analysis.py` prints $0.00389594 / 20. |
| 20B alone, real spend and outcomes | N/A; wrong 2/20; no answer 0/20 | `td3/decision-table.csv`, `20B`, `actual_spend_usd_ex_tax`, `incorrect`, `abstentions`; wrong cases C02 and C09 in `td1/traces-td1.csv` and `td1/reference-td1.csv`. |
| 20B alone, total | $20.000194797 per question | `td3/decision-table.csv`, `20B`, `total_per_question`; $0.000194797 + 2/20 × $200. |
| Routing versus 20B tipping point | $0.001450655 per wrong figure | `td3/analysis.md`, tipping-point equation; `python3 td3/analysis.py` prints the value from the two exact API call totals and wrong counts. |
| Routing error frequency and interval | 0 wrong in 20; 95% Wilson interval 0–16.1% | `td3/configuration-table-day.csv`, routing line; `td3/analysis.py`, `wilson(0, 20, 1.96)`; run `python3 td3/analysis.py`. |
| Upper-bound error term | About $32.20 per question as shown; $32.2260 using the unrounded Wilson bound | `td3/analysis.py`: `wilson(0,20,1.96)[1] × $200`. The slide uses 16.1% rounded before multiplying. The full pre-check total with exact bound is $32.2264. |
| Withdrawn 120B, refused calls | 17 calls | `td3/modified-case-table.csv`, routing line, `access_failures` = 17; `td3/config_table_day.py` and `td3/modified-case-en.md` apply HTTP 404 to each 120B-first question. |
| Withdrawn route, fallback and outcomes | 20B or Qwen next; 20 correct out of 20 | `td2/reports/group-c/routing-rule.md`, first/next model per family; `td3/config_table_day.py`, `FAM` and `CF`; `td3/modified-case-table.csv`, routing line `correct` = 20, `incorrect` = 0, `abstentions` = 0. |
| Withdrawn route, total | $0.000346991 per question | `python3 td3/analysis.py` sums the 20 fallback calls from `td1/traces-td1.csv` at the 20B/Qwen prices in `td3/day-prices.csv`, dated 2026-12-02; `td3/modified-case-table.csv` rounds this to 0.0003470. |

| One cost traced to its tokens | $0.00028225 for one call | `td1/traces-td1.csv`, cell `groq:openai/gpt-oss-120b:C01` (the first call of the routing rule on C01): 638 input and 101 output tokens. Price line: `td3/day-prices.csv`, `openai/gpt-oss-120b`, 0.33 / 0.71 USD per million tokens, dated 2026-12-02. (638 × 0.33 + 101 × 0.71) / 1,000,000. Same calculation in `td3/README.md`. |
| Withdrawn route, all lines | total per question of six configurations | `td3/modified-decision-table.csv` and `td3/modified-case.md`; rebuild with `python3 -I td3/decision_costs.py`. |

The slide's limits (same 20 related cases; unmeasured production traffic and verification cost) are explained in `td3/analysis.md`.
