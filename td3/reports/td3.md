# TD3 report: quantify and decide

Sub-group 4 (DIA 1), session of 11 December 2026. Repository: https://github.com/Sharankohli/next-generation-ai-td. The hand-in commit hash is in our Moodle entry (the commit that holds this file). No new network call was made in TD3: everything comes from the stored TD1 traces, the TD1 references and the data of the day. Earlier reports: [TD1](../../td1/reports/td1.md), [TD2](../../td2/reports/td2.md).

## 1. Work attempted and completed

| Step | Pair | Attempted | Done | Where |
|---|---|---|---|---|
| 1. Configuration table on the data of the day | A | six lines and the extra 3-of-5, two cost columns, N/A and coverage, one call by hand | Yes | [configuration-table-day.csv](../configuration-table-day.csv), [config_table_day.py](../config_table_day.py), [README](../README.md) |
| 2. Outcomes and decision | B | customer-figure decision, three slides | Yes (open fixes in section 6) | [decision.md](../decision.md), [decision-table.csv](../decision-table.csv), [slides](../TD3-Presentation-finale.pptx) |
| 3. Analysis | C | tipping point, 95% interval, limits | Yes | [analysis.md](../analysis.md), [analysis.py](../analysis.py) |
| 4. Cross-review and commit of 15:30 | A, B, C | one review file per pair | Yes (see section 5) | `review-*.md` in [td3](..) |
| 5. Modified case (120B withdrawn) | A, B | new table, new decision, difference | Yes | [modified-case.md](../modified-case.md), [modified-case-table.csv](../modified-case-table.csv), [modified-decision-table.csv](../modified-decision-table.csv) |
| 6. Figures linked to evidence | C | one line per figure of slide 3 | Yes | [slide3-sources.md](../slide3-sources.md) |

Commands, from the root of the repository: `python3 -I td3/config_table_day.py` (both configuration tables), `python3 -I td3/decision_costs.py` (both decision tables), `python3 td3/analysis.py` (tipping point, interval, modified case).

## 2. Results (twenty questions, this batch only)

The prices are those of 2026-12-02 (`day-prices.csv`, identical to the file received). Total per question = API equivalent / 20 + (wrong / 20) × $200 + (no answer / 20) × $2.

| Configuration | Right / wrong / none | API equivalent per question | Total per question |
|---|---|---|---|
| Family routing rule of TD2 | 20 / 0 / 0 | $0.0003398625 | **$0.0003398625** |
| 120B alone | 20 / 0 / 0 | $0.000383535 | $0.000383535 |
| 20B alone | 18 / 2 / 0 (C02, C09) | $0.000194797 | $20.000194797 |
| Day model alone (replay) | 18 / 2 / 0 (C18, C19) | N/A | N/A, at least $20 |
| 2-of-3 quorum of TD2 | 17 / 0 / 3 (C10, C17, C19) | N/A (coverage 38/58) | N/A, at least $0.3013 |
| 2-of-3 quorum of the day | 20 / 0 / 0 | N/A (coverage 40/60) | N/A, at least $0.000578 |

- **Decision.** For a revenue figure shown to a customer, we recommend the family routing rule with a deterministic check: publish only when an independent read-only SQL query gives the same amount in cents, for every model including the fallbacks. The cost of an error ($200) and of an abstention ($2) are the example values of Lecture 3, not measured costs ([decision.md](../decision.md)).
- **Tipping point.** Routing against 20B alone: the two totals are equal at E = $0.001450655 per wrong figure. Below it 20B alone is cheaper, above it routing is. Our $200 is far above ([analysis.md](../analysis.md)).
- **Uncertainty.** 0 wrong of 20 gives a 95% Wilson interval of 0% to 16.1%. At the upper bound the error term alone is $32.23 per question, so the ranking is a sensitivity result, not a guarantee.
- **Modified case.** With 120B withdrawn, routing has 17 refused calls and falls back to 20B (16 questions) or Qwen (4 questions): still 20 of 20, $0.000346991 per question, that is $0.0000071285 more than before. 120B alone would give no answer on 20 of 20 questions ($2.00 per question). The recommendation does not change ([modified-case.md](../modified-case.md)).
- **Day model.** It is a replay with no dated paid price, so its API cost and the quorum totals that include it are N/A. We rank those lines with a labelled lower bound, never with a cost.

## 3. Causes and hypotheses

- 20B alone is the cheapest per call and the most expensive per question: its 2 wrong answers on age questions cost $20 per question at $200 each. The cost of an error, not the price of the calls, decides.
- The quorums abstain more when a member is missing: the TD2 quorum goes from 3 to 10 questions with no answer when 120B is withdrawn, because the two remaining members must agree.
- The routing rule is robust to the withdrawal only because its fallback models (20B, Qwen) were right on the same questions in TD1. This is a hypothesis about this batch, not a property of the rule.
- On the third slide, 120B alone and routing differ by $0.0000437 per question and both have 0 of 20 wrong, so the choice between them rests on resilience, not on cost.

## 4. Limitations

- The twenty questions are related, are not independent, and are not real traffic. We have no general error rate and no permanent ranking of models.
- The reference values exist only on this test bench. In production there is none; our control is the independent SQL check, plus a random weekly sample verified by an exact query or a person, counted per model version.
- The routing rule was written from these same TD1 traces, so its 20 of 20 is not an independent test.
- A quorum can agree on a wrong value. The threshold k is not an error bound. An abstention is not a detected error.
- The $200 and $2 amounts are assumptions. The cost and the detection rate of the independent SQL check are not measured.
- Real spend is N/A on the priced routes: the `cost_native` fields are empty and we hold no dated free-plan proof.

## 5. Replayed and synthetic material

| Material | Nature |
|---|---|
| The twenty lines of the day model (`ling-3.0-flash-sante`) | Replay of an earlier run; not a consumption of the day |
| The refused calls to `gpt-oss-120b` in the modified case | Simulated from the modified case (HTTP 404, no tokens, cost 0) |
| The fallback answers of 20B and Qwen in the modified case | Stored answers of TD1 traces, replayed |
| The wrong-consensus example on slide 2 (values 0, 0, 100) | Synthetic, from the vote workshop; no cause is claimed for it |
| The $200 error and $2 abstention | Assumptions (Lecture 3 example values) |

All other lines are the real TD1 traces. Prompts are those of the TD1 skeleton, unchanged and identical for all models.

## 6. Cross-review: findings and fixes

Review files in [td3](..): [review-C-of-A.md](../review-C-of-A.md), [review-C-of-A-sharan.md](../review-C-of-A-sharan.md), [review-C-of-B.md](../review-C-of-B.md), [review-B-of-C.md](../review-B-of-C.md).

- **Pair B's decision.** Their outcomes and costs matched an independent recomputation from the traces on all six lines. The reviewers found that `decision_costs.py` was missing and that `decision.md` had no explicit recommendation or "x of 20" counts. These are fixed: the script now builds both decision tables and `decision.md` is rewritten.
- **Pair A's tables.** Counts and costs matched on 14 lines. Open findings (labels and rounding only, no number changes): the modified-case table labels simulated calls `real`; `price_source` is one generic text; the routing line changes in the seventh decimal when rebuilt; `limitations` is empty on several lines.
- **Pair B's slides.** Open: blank cells where "0 of 20" should be written, source links pinned to an old commit, and the byline of slide 3.
- **Pair C's analysis.** Checked by Pair B: the tipping point and its direction pass; the reproduction command was corrected.

## 7. Who did what

From the commit history of `td3/` (each member must confirm or correct their line before the hand-in):

| Member (GitHub) | What the history shows |
|---|---|
| Youssef Damak (JoeDmk) | first configuration table, `config_table_day.py`, `td3/README.md` (Pair A) |
| Ismael Charni (IsmaLeThug) | outcomes, decision and the three slides (Pair B) |
| Xinyu Zhu (xinyuzhu-ai) | review of Pair C's analysis (as Pair B) |
| Haoyu Song (Co1d3r) | tipping point, interval, limits and slide evidence (Pair C); review of Pair A's 20B line |
| Sharan Raj Janakiraman (Sharankohli) | reviews of Pairs A and B, `decision_costs.py`, rewrite of `decision.md`, `modified-case.md`, additions to `slide3-sources.md`, this report |
| Eliott Palethorpe (eliott-pltp) | one correction to the contributor list; other contribution to be added by the member |

## 8. AI assistance

AI assistance was used for code, recomputations and drafts: Claude Code (Anthropic) for the reviews, `decision_costs.py`, `modified-case.md` and this draft; OpenAI Codex, as stated in `review-B-of-C.md`. Every figure above was recomputed from the trace files by a member, and no amount from a model is used as a reference.

## 9. Next steps

Apply the open findings of section 6, rebuild the tables from a fresh clone, record the final commit hash, the repository URL and the link to this report in Moodle before Sunday 13/12/2026 at 23:59 (Paris time).
