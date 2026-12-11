# TD 3 — Pair C analysis

Run `python3 td3/analysis.py` from the repository root. The script reads `td1/traces-td1.csv`, `td3/day-prices.csv`, both configuration tables, and `td3/decision-table.csv`. It reproduces the numbers below without network calls. All money is USD excluding tax. API equivalent is separate from actual spend, which is N/A for the recommended route.

## Tipping point for Pair B's customer portal decision

Compare the recommended TD2 family routing rule with `openai/gpt-oss-20b` alone, using the original day data. The routing rule's calls cost $0.00679725 for 20 questions, or $0.0003398625 per question. It has 0 wrong answers and 0 abstentions out of 20. The 20B calls cost $0.00389594, or $0.000194797 per question. It has 2 wrong answers and 0 abstentions out of 20. These are observed outcomes on this batch.

Let E be the cost of one wrong customer figure. Both configurations have zero observed abstentions, so the $2 abstention cost does not affect this pair. Their total costs are equal when

`0.0003398625 + 0/20 × E = 0.000194797 + 2/20 × E`.

Thus **E = $0.001450655 per wrong answer**. Below this value, 20B alone has the lower observed total cost; above it, routing has the lower observed total cost. At the stated customer scenario's E = $200, the totals are **$0.0003398625** for routing and **$20.000194797** for 20B per question. Routing is the observed lower-cost choice among the fully priced rows. The customer figure is published only after an independent read-only SQL query confirms the amount in cents, including after a fallback. The cost and effectiveness of that check are not measured here.

The day quorum has 0 wrong answers and 0 abstentions too, but its API-equivalent total is N/A because the day model has no dated price for the exact route. We cannot rank its full total against routing. The TD2 quorum also has an N/A API total. The tipping point therefore compares two fully priced configurations; it is not a proof that routing beats every configuration.

## Uncertainty of the recommendation

Routing has **0 wrong answers out of 20**. Its observed wrong-answer frequency is 0%, with a **95% Wilson interval of 0% to 16.113%** (`n = 20`, `z = 1.96`). At the upper bound and E = $200, the error term becomes **$32.2260 per question**; adding the measured call cost gives **$32.2264 per question**. This exceeds the 20B row's observed $20.000194797. Thus the ranking does **not** hold in this one-rate upper-bound sensitivity check. The comparison holds 20B at its observed 2/20 error frequency; it is not a simultaneous confidence comparison of both configurations, and the 20 related questions do not support a guaranteed production error bound.

The independent SQL check is a required safety condition for the customer portal, but these traces do not measure its operating cost or how often it detects a wrong answer. The $32.2264 figure is the cost under the hypothetical upper error rate *before* any benefit from that check. We cannot estimate the post-check error rate from the available traces.

## Modified case and limits

In the modified case, the provider refuses all 17 calls that the router first sends to 120B. The saved rule tries 20B or Qwen next. The modified table records **37 attempts, 17 access failures, 20 answered calls, 20 correct answers, 0 wrong answers, 0 abstentions**. The API-equivalent cost is **$0.000346991 per question**. With the same customer costs, the modified route remains the observed recommendation among the fully priced rows. Its observed total is **$0.0000071285 more per question** than the original recommended route. A refused 404 call contributes no token cost; the extra amount comes from the fallback calls. The original tipping point does not apply after the withdrawal.

- The 20 questions are related and were not independently sampled from real production traffic. The Wilson interval is a sensitivity calculation, not a production guarantee.
- Reference values exist on this test bench; new production questions arrive without known correct values.
- The day model's lines are replayed from an earlier run. Its API-equivalent cost is N/A because no exact-route paid price is documented.
- The routing rule was designed using these same TD1 traces, so its 20/20 result is not an independent test and cannot establish a lasting model ranking.
- A quorum can agree on the same wrong answer. Its threshold is not an error bound.
- Provider availability, verification cost, manual handling time and post-check error frequency remain unmeasured.
