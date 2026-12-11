# TD 3: quantify, choose, present

Session of 11 December 2026. Assignment: [enonce-td3-en.md](enonce-td3-en.md) ([html](enonce-td3-en.html), [pdf](enonce-td3-en.pdf)). Main index: [../README.md](../README.md).

The session report `reports/td3.md` (in this folder) is still to be written before the Sunday deadline. TD 3 builds on the TD 1 traces and references in [../td1](../td1), and on the vote and the routing rule from [../td2](../td2).

## Step 1 (TD 3): files and command

- Data of the day, as received: `day-prices.csv`, `traces-day-model.csv`, `traces-day-model.jsonl`, `modified-case-en.md`.
- First table (prices of 02/12/2026): `configuration-table-day.csv`. Modified case (gpt-oss-120b withdrawn): `modified-case-table.csv`.
- Rebuild both, from the root of the repository: `python3 -I td3/config_table_day.py`
- Pair C analysis and reproducible figures: `analysis.md`; run `python3 td3/analysis.py` from the root. The third slide's figure-by-figure evidence is in `slide3-sources.md`.
- Pair C's cross-review of Pair A's 20B cost line: `review-C-of-A.md`.
- Decision (Step 2): `decision.md` and `decision-table.csv`; rebuild with `python3 -I td3/decision_costs.py`. Slides: `TD3-Presentation-finale.pptx`.
- Modified case (Step 5): `modified-case.md`, `modified-case-table.csv`, `modified-decision-table.csv`.
- Figures linked to evidence (Step 6): `slide3-sources.md`.
- Cross-reviews: `review-C-of-A.md`, `review-C-of-A-sharan.md`, `review-C-of-B.md`, `review-B-of-C.md`.

## One call by hand

Question C01 (revenue excluding VAT, 2026-03-01 to 2026-06-01), model openai/gpt-oss-120b, trace line `groq:openai/gpt-oss-120b:C01` in `td1/traces-td1.csv`: 638 input tokens, 101 output tokens (reasoning is already inside the output count).
Prices of the day (`day-prices.csv`, 2026-12-02): 0.33 USD per million input, 0.71 USD per million output.
Cost = (638 x 0.33 + 101 x 0.71) / 1,000,000 = (210.54 + 71.71) / 1,000,000 = 0.00028225 USD.
