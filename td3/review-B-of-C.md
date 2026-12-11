# TD3 cross-review of Pair C by Pair B

- **Reviewer** — Xinyu Zhu
- **Reviewing pair** — B
- **Reviewed pair** — C
- **Reviewed commit** — `a3c11d07793e5639327a7a03757c107a42ad4653`

The [TD3 assignment](enonce-td3-en.md) specifies the session report and evidence requirements. It gives no separate Step 4 rubric or cross-review path. This review checks the customer-portal decision and records the trace evidence for its costs, outcomes and limitations.

## What we checked and how

I selected calls using the [TD2 family rule](../td2/reports/group-c/routing-rule.md) and independently summed token costs from [TD1 traces](../td1/traces-td1.csv) using the [2 December price sheet](day-prices.csv). I counted errors by comparing returned cents against the [reference CSV](../td1/reference-td1.csv) and counted questions without an answer as abstentions. Each selected cell had one successful recorded attempt.

API equivalent in USD excluding tax is the sum of `(input tokens × input price + output tokens × output price) / 1,000,000` over the calls. The saved Groq Developer input/output rates per million tokens are $0.33/$0.71 for 120B and $0.17/$0.36 for 20B. Routing uses 120B on 17 cases (10,877 input and 3,637 output tokens) and 20B on C10, C15 and C18 (1,937 input and 823 output tokens). Standalone 20B uses 12,814 input and 4,771 output tokens.

| Configuration | API equivalent for 20 | API equivalent per question | Correct | Wrong | Abstained |
|---|---:|---:|---:|---:|---:|
| Family routing | $0.00679725 | $0.0003398625 | 20/20 | 0/20 | 0/20 |
| 20B alone | $0.00389594 | $0.000194797 | 18/20 | 2/20 (10%) | 0/20 |

The two 20B errors are C02 (362,580 vs 590,320 cents) and C09 (369,240 vs 487,980 cents). Both rows agree with the [configuration table](configuration-table-day.csv) at its displayed precision and the [decision table](decision-table.csv) at full precision. Actual spend is listed separately as N/A because the selected traces lack native charges and the tables cite no dated free-plan proof.

## Tipping point and reproducibility

With error cost `E` and abstention cost `A`, the pre-verification total per question is `API batch cost / 20 + (wrong / 20) × E + (abstained / 20) × A`. Both abstention counts are zero, so the assumed $2 charge drops out. Equating the two totals gives `E = (0.0003398625 − 0.000194797) / (2/20) = $0.001450655` per wrong figure.

At equality the totals tie. Below it, 20B costs less on this batch. Above it, routing costs less. At the assumed $200 per error, routing costs $0.0003398625 per question, 20B costs $20.000194797 and 120B alone costs $0.000383535. This supports routing among the fully priced rows. The quorum rows with unknown complete API costs cannot be ranked by full cost.

| Check | Expected from Pair C | Observed |
|---|---|---|
| Original threshold and $200 comparison | $0.001450655 and the routing/20B totals above | Exact agreement from independent calculation and `python3 -I td3/analysis.py`, which exited successfully offline |
| Routing sensitivity at $200 | 95% Wilson upper endpoint of about 16.113% and upper-endpoint total of $32.2264 per question | 16.1130% and $32.2264, above 20B's observed total with its rate held fixed |
| Simulated 120B withdrawal | 17 refusals and $0.000346991 per question | Script matched. Independently pricing and scoring the 16 selected 20B and four Qwen calls from saved traces gave $0.00693982 over 20 questions, with 20 correct and zero errors or abstentions |

The [analysis](analysis.md) and [slide evidence](slide3-sources.md) give the correct break-even interpretation. The slide evidence explains why multiplying the rounded Wilson endpoint gives $32.20 instead of the $32.2260 error term calculated before rounding.

## Findings and verdict

- **Required reproducibility correction.** [The decision note](decision.md) tells readers to run `python td3/decision_costs.py`, which is absent from the reviewed commit. Point readers to `python3 -I td3/analysis.py` for the tipping-point check. That script recalculates costs and checks saved outcome counts. The independent cents comparison above verifies the counts directly.
- **Limits.** The router was designed using these same 20 related cases. The observed frequencies and Wilson sensitivity do not establish production performance. The $200 and $2 penalties are scenario assumptions. The decision requires independent read-only SQL verification before publication, including after fallback. Its costs, post-check outcomes and manual handling were unmeasured.

**Final verdict** — The tipping point, its direction and the observed recommendation pass. Correct the reproduction command. No numerical correction is needed for the original comparison.

**AI assistance** — OpenAI Codex inspected the repository, ran the offline calculations and existing analysis script, and drafted this review for Xinyu Zhu.
