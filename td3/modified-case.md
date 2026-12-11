# TD 3, Step 5: the modified case of the day

**The fact.** `openai/gpt-oss-120b` is withdrawn. Every call to it is refused before any answer: HTTP 404, no value, no token counter, cost 0. The other models and the prices of 2026-12-02 do not change ([modified-case-en.md](modified-case-en.md)). Nothing here is a new network call: the answers of the other models are the stored answers of the traces, and every refused call is **simulated** from the fact above.

Commands, from the root of the repository:

- `python3 -I td3/config_table_day.py` rebuilds the first table (`configuration-table-day.csv`) and the new table (`modified-case-table.csv`).
- `python3 -I td3/decision_costs.py` rebuilds the decision tables (`decision-table.csv`, `modified-decision-table.csv`).

The first table is kept as it was at the commit of 15:30.

## 1. The new table

Same six lines and the extra 3-of-5 line, with the same columns, in [modified-case-table.csv](modified-case-table.csv). Summary (prices of 2026-12-02; refused calls are in `attempts` and `access_failures`, not in `known_usage_attempts`; each line gives 20 = right + wrong + no answer):

| Line | Attempts | Refused | Answered | Costed (coverage) | Right / wrong / none | API equivalent per question |
|---|---|---|---|---|---|---|
| 1 20B alone | 20 | 0 | 20 | 20 (20/20) | 18 / 2 / 0 | $0.000194797 |
| 2 120B alone | 20 | 20 | 0 | 0 (0/0) | 0 / 0 / 20 | $0 (every call refused) |
| 3 day model alone (replay) | 20 | 0 | 20 | 0 (0/20) | 18 / 2 / 0 | N/A (no dated price) |
| 4 TD2 quorum, 2 of 3 | 63 | 25 | 38 | 18 (18/38) | 10 / 0 / 10 | N/A; known subtotal $0.01878 |
| 5 quorum of the day, 2 of 3 | 60 | 20 | 40 | 20 (20/40) | 16 / 0 / 4 | N/A; known subtotal $0.0038959 |
| 6 routing rule of TD2 | 37 | 17 | 20 | 20 (20/20) | 20 / 0 / 0 | $0.000346991 |
| extra 3-of-5 quorum | 103 | 25 | 78 | 38 (38/78) | 13 / 0 / 7 | N/A; known subtotal $0.0226759 |

In lines 4 and 5, 25 and 20 refused calls include the 5 real HTTP 429 refusals of Qwen in line 4 (the rest are the simulated 404s of 120B). A quorum keeps n = 3 and k = 2: the withdrawn member stays in n and does not vote. Line 6 follows the written rule (`td2/reports/group-c/routing-rule.md`): the 17 questions that start on 120B give one refused call and then a second call to the next model (Qwen for C02, C08, C09 and C11; 20B for the other 13). The 3 questions that start on 20B (C10, C15, C18) are unchanged, so 16 questions end on 20B and 4 on Qwen.

## 2. The new decision

**Use case, cost of an error and cost of an abstention: unchanged.** A revenue figure shown to a customer; $200 per wrong figure and $2 per withheld figure (example values of Lecture 3, slide 31, as in [decision.md](decision.md)).

Total cost per question = API equivalent / 20 + (wrong / 20) × $200 + (no answer / 20) × $2, from `modified-decision-table.csv`:

| Configuration | Wrong | No answer | API equivalent per question | Total per question |
|---|---|---|---|---|
| **Family routing (rule of TD2)** | 0 of 20 | 0 of 20 | $0.000346991 | **$0.000346991** |
| 120B alone | 0 of 20 | 20 of 20 | $0 (all calls refused) | $2.00 |
| 20B alone | 2 of 20 (C02, C09) | 0 of 20 | $0.000194797 | $20.000194797 |
| Day model alone (replay) | 2 of 20 (C18, C19) | 0 of 20 | N/A | N/A; at least $20 |
| 2-of-3 TD2 quorum | 0 of 20 | 10 of 20 (C02, C08, C09, C10, C11, C15, C16, C17, C19, C20) | N/A (coverage 18/38) | N/A; at least $1.000939 |
| 2-of-3 quorum of the day | 0 of 20 | 4 of 20 (C02, C09, C18, C19) | N/A (coverage 20/40) | N/A; at least $0.400195 |

"At least" is a lower bound (the known subtotal divided by 20, plus the cost of the errors and abstentions). It is not the cost of the configuration. It shows that both quorums cost more than routing whatever the unpriced model costs.

**Recommendation: keep the family routing rule of TD2**, now with 20B or Qwen after the refused call. **Its check does not change:** a figure is published only when an independent read-only SQL query gives the same amount in cents, for every model that answers, including the fallbacks 20B and Qwen. A mismatch means the figure is withheld and referred to a person. The cost of this check is not measured here.

All frequencies are observations on this batch of twenty questions. The fallback answers are the stored answers of 20B and Qwen on these same questions, and the rule was built on them, so 20 of 20 is not an independent test.

## 3. The difference explained

| Line | What changes, or why nothing changes |
|---|---|
| 1 20B alone | **Does not change.** It never calls 120B: same 20 calls, same cost, 18 / 2 / 0. |
| 2 120B alone | **Changes completely.** 20 calls are all refused: 0 known usage, 0 tokens, 0 cost (HTTP 404), coverage 0/0. Right 20 to 0 and no answer 0 to 20. |
| 3 day model alone | **Does not change.** It is a replay of another model: same lines, no price, N/A. |
| 4 TD2 quorum | 120B no longer votes, so a value needs Cohere and Qwen to agree. Refused calls 5 to 25, answered calls 58 to 38, coverage 38/58 to 18/38, known subtotal $0.0264507 to $0.01878. No answer rises from 3 to 10 (C10, C17, C19 plus C02, C08, C09, C11, C15, C16, C20). Wrong stays 0. |
| 5 quorum of the day | The same: 20B and the day model must agree. Refused calls 0 to 20, coverage 40/60 to 20/40, known subtotal $0.0115666 to $0.0038959. Right 20 to 16, no answer 0 to 4 (C02, C09, C18, C19), wrong stays 0. |
| 6 routing rule | 17 refused calls are added; attempts 20 to 37; answered calls stay 20, all costed. Still 20 / 0 / 0. API cost $0.0067973 to $0.0069398 per 20 questions ($0.0003399 to $0.000346991 per question). |
| extra 3-of-5 | Refused calls 5 to 25, right 15 to 13, no answer 5 to 7. Wrong stays 0. |

**Does the recommendation change? No.** Routing is still the lowest total among the priced lines and the quorums are above it in both tables. Only the model behind some questions changes.

**What the withdrawal costs per question for our use case:** the total of the new recommendation, $0.000346991, less the total of the first recommendation, $0.0003398625, is **$0.0000071285 per question**. A refused call costs nothing; the difference comes from the 20 fallback calls: the 4 questions on Qwen cost $0.004032 instead of $0.00185593 on 120B (+$0.00217607), and the 13 questions on 20B cost $0.00228225 instead of $0.00431575 (−$0.0020335), a net of +$0.00014257 over 20 questions. For comparison, the withdrawal would cost a user of 120B alone $2.00 per question (from $0.000383535 to $2.00), because that configuration then gives no answer to all 20 questions.

**Limits.** The refused calls are simulated. Twenty related questions give no general error rate, the fallback answers are replayed from stored traces, and the cost and the effectiveness of the independent SQL check are not measured.
