# TD3 cross-review of Pair A by Pair C (second review, lines 4 to 6 and the modified case)

- **Reviewing pair**: C
- **Reviewer**: Sharan Raj Janakiraman
- **Reviewed pair**: A (Step 1: configuration table, modified-case table, README)
- **Reviewed commit**: `dc7e343` (origin/main, 11/12/2026 15:11)
- **Files reviewed**: `td3/configuration-table-day.csv`, `td3/modified-case-table.csv`, `td3/config_table_day.py`, `td3/README.md`, `td3/day-prices.csv`
- **Relation to the other review**: `review-C-of-A.md` (Haoyu Song) recomputed line 1, the 20B line. This review covers the other lines, so the two do not overlap.

## What we recomputed, and how

We rebuilt both tables from the raw files only (`td1/traces-td1.csv`, `td3/traces-day-model.csv`, `td1/reference-td1.csv`, `td3/day-prices.csv`) with our own script, without reading `config_table_day.py`. We then compared line by line: attempts, access failures, known-usage attempts, costed attempts, coverage, input and output tokens, known subtotal, right, wrong and no-answer counts, and whether the API-equivalent total is N/A.

| Table | Lines checked | Counts and costs | Result |
|---|---|---|---|
| First table (prices of 2026-12-02) | 7 (six required lines and the extra 3-of-5) | e.g. line 4: 63 attempts, 5 refused (Qwen HTTP 429), 38 of 58 costed, subtotal $0.0264507, 17 / 0 / 3 | **0 differences** |
| Modified case (120B withdrawn, HTTP 404) | 7 | e.g. 120B alone: 20 refused, 0 / 0 / 20; routing: 37 attempts, 17 refused, 20 right, $0.0069398 ($0.000347 per question); day quorum 16 / 0 / 4; TD2 quorum 10 / 0 / 10 | **0 differences** |

Each line sums to 20 and the cost per question is divided by 20. N/A is kept where a price is missing (the day model, Cohere, Dots) and never replaced by 0. Refused calls are in `attempts` and `access_failures` and not in `known_usage_attempts`. The two updated prices (120B at 0.33 / 0.71 and 20B at 0.17 / 0.36, dated 2026-12-02) and the data of the day are identical to the published files. The hand calculation in `td3/README.md` is exact: question C01, 120B, 638 input and 101 output tokens, (638 × 0.33 + 101 × 0.71) / 1,000,000 = $0.00028225, and those token counts are on that trace line.

**Verdict on the numbers: no numerical error found in Pair A's tables.**

## Findings

**A1. Should fix: the modified-case table labels simulated calls as "real".** In `modified-case-table.csv`, the withdrawn-model refusals are not real calls: 20 in lines 2, 4, 5 and the 3-of-5 line, and 17 in line 6. They come from the modified case ("every call is refused, HTTP 404"), not from a provider. The `nature` column still says `real` (line 5: `real + replay`). Use `simulated` for line 2 and `real + simulated` for the mixed lines, and say so in `limitations`. The brief asks to keep real, replayed and simulated lines distinct.

**A2. Should fix: `price_source` is one generic text on every line.** It always points to the Groq documentation page, including for lines whose models are not on Groq. The real sources are in `day-prices.csv`: the OpenRouter endpoint page for the day model (2026-12-02) and the kit, `methode-cout-en.md`, step 2 (2026-10-14) for Cohere and Dots. Pair B's `decision-table.csv` already writes the source per model; do the same.

**A3. Minor: the committed table does not rebuild byte for byte.** We ran `python3 -I td3/config_table_day.py` from a fresh clone. One line changed against the committed file: line 6, routing, `0.0067972` became `0.0067973`. The exact value is $0.00679725, a tie at seven decimals, so the result depends on floating-point rounding. Fix: write more decimals (for example nine) or round with `Decimal`, so the rebuild gives the same file.

**A4. Minor: evidence wording on withdrawn lines.** The modified table gives 120B alone an API equivalent of 0 and a real spend of 0 with the evidence "cost_native in trace file". The 0 is right (refused calls cost 0), but its proof is the HTTP 404 of `modified-case-en.md`, not a `cost_native` field. Also say that coverage 0/0 means "no call returned an answer".

**A5. Minor: `limitations` is empty on lines 1, 2, 4 and the 3-of-5 line.** Line 4 should say that 5 of 63 calls were refused (HTTP 429) and that Cohere has no price. In the modified table, each line should say that the refusals are simulated.

**A6. Repository, not the table: `td3/README.md` is out of date.** It still says "Work to come" and that the report will be `reports/td3.md`, which does not exist yet. It does not list `decision.md`, `decision-table.csv` or the command `python3 -I td3/decision_costs.py`, nor the review files. The rebuild command for the table is correct.

## What passed

- Six required lines plus the extra 3-of-5 line, each with its calls, coverage, two cost columns, a sum of 20 and a cost per question divided by 20.
- N/A and known subtotal handled as the method requires, never projected.
- Real spend kept apart from API equivalent; the day model's 0 comes from `cost_native` = 0 in its replay trace.
- The modified case follows the rules: refused calls counted in attempts and access failures, quorum keeps n = 3 and k = 2, routing calls the next model of the written rule.
- The routing line uses the same rule as `td2/reports/group-c/routing-rule.md`: 17 questions to 120B first, 3 to 20B first.

## Fixes

None applied by this review. A1 to A5 are for Pair A to apply in `config_table_day.py` and then rebuild both tables. They change labels and rounding only, not any count or cost.

**AI assistance**: Claude Code ran the recomputation and drafted this review, and the reviewer checked it.
