# Customer portal decision

**Use case.** A revenue figure (in euro cents) shown to a customer in the portal.

**Cost of an error and of an abstention.** $200 per wrong figure (a complaint, a refund or a lost customer) and $2 per withheld figure (a person answers by hand). These are the example values of Lecture 3 for "figure shown to a customer" (slide 31). They are assumptions of this bench: in a company, the business supplies its own amounts.

**Recommendation.** Use the **family routing rule of TD2** (Pair C) with a **deterministic check**: publish a figure only when an independently maintained read-only SQL query gives the same amount in cents. Apply this check to the first model and to every fallback model. When the two amounts differ, withhold the figure and refer it for manual resolution. The cost of this check is not measured here.

**Total cost per question** = API-equivalent cost / 20 + (wrong / 20) × $200 + (no answer / 20) × $2, before the check. Command, from the root of the repository: `python3 -I td3/decision_costs.py` (writes `td3/decision-table.csv`).

| Configuration | Wrong | No answer | API equivalent per question | Total per question |
|---|---|---|---|---|
| Family routing | 0 of 20 | 0 of 20 | $0.0003398625 | **$0.0003398625** |
| 120B alone | 0 of 20 | 0 of 20 | $0.000383535 | $0.000383535 |
| 20B alone | 2 of 20 (C02, C09) | 0 of 20 | $0.000194797 | $20.000194797 |
| Day model alone (replay) | 2 of 20 (C18, C19) | 0 of 20 | N/A (no dated price) | N/A; errors alone cost $20 |
| 2-of-3 TD2 quorum | 0 of 20 | 3 of 20 (C10, C17, C19) | N/A (coverage 38/58) | N/A; at least $0.3013 |
| 2-of-3 quorum of the day | 0 of 20 | 0 of 20 | N/A (coverage 40/60) | N/A; at least $0.000578 |

For the three rows with N/A, "at least" is a lower bound: the known subtotal of the priced calls divided by 20, plus the errors and abstentions. It is not the cost of the configuration. It shows that both quorums cost more than routing whatever the unpriced model costs: the day quorum has the same 0 errors and 0 abstentions as routing, and its priced calls alone already cost more, and the TD2 quorum's 3 abstentions alone cost $0.30.

**Real spend** is N/A on every priced route: the `cost_native` fields of the traces are empty and no dated free-plan proof is recorded. The day model's 0 comes from `cost_native` = 0 in its stored trace, a replay that is not a spend of today.

**How solid the choice is.** Routing and 120B alone both have 0 wrong answers out of 20 and differ by $0.0000437 per question, so on cost alone they are close. Routing differs from 120B only on C10, C15 and C18. The routing rule was built on these same 20 questions, so its 20 of 20 is not an independent test. The reason to prefer routing is resilience: if 120B is withdrawn, 120B alone gives no answer on 20 of 20 questions ($2.00 per question), while routing falls back to 20B or Qwen (see the modified case). The 95% interval of "0 of 20 wrong" is 0% to 16.1% (see `analysis.md`). All figures are observations on this batch of twenty questions, not general error rates.
