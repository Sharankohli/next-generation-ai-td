# TD3 cross-review of Pair B by Pair C

- **Reviewing pair**: C
- **Reviewer**: Sharan Raj Janakiraman
- **Reviewed pair**: B (Step 2: outcomes, decision, three slides)
- **Reviewed commit**: `59ac2c5` (origin/main, 11/12/2026 15:00)
- **Files reviewed**: `td3/decision.md`, `td3/decision-table.csv`, `td3/TD3-Presentation-finale.pptx` (slides and notes)

## What we recomputed, and how

We rebuilt Pair B's outcomes and costs from the raw files only (`td1/traces-td1.csv`, `td3/traces-day-model.csv`, `td1/reference-td1.csv`, `td3/day-prices.csv`), with our own script. We did not read Pair A's `config_table_day.py` or Pair B's table while computing. We compared afterwards.

| Line | Our result | Pair B's table |
|---|---|---|
| 20B alone | 18 right / 2 wrong (C02, C09) / 0 none; calls $0.00389594; $0.000194797 per question; total $20.000194797 | match |
| 120B alone | 20 / 0 / 0; $0.0076707; $0.000383535 per question | match |
| Day model alone (replay) | 18 / 2 wrong (C18, C19) / 0; API N/A, coverage 0/20; penalty $20 | match |
| 2-of-3 TD2 quorum | 17 / 0 / 3 none (C10, C17, C19); 63 attempts, 5 refused (Qwen HTTP 429); known subtotal $0.0264507; penalty $0.30 | match |
| 2-of-3 day quorum | 20 / 0 / 0; known subtotal $0.01156664 (40 of 60 calls costed); penalty $0 | match |
| Routing rule | 17 questions to 120B, 3 (C10, C15, C18) to 20B; 20 / 0 / 0; $0.00679725; $0.0003398625 per question | match |

Each line sums to 20. The day-model files in `td3/` have the same content as the files published for the day. The $200 error and $2 abstention are the "figure shown to a customer" example values of Lecture 3. The C09 vote on slide 2 is exact: 120B 487,980; 20B 369,240; Cohere 0; Qwen 487,980; Dots 0. The 3-of-5 quorum abstains on C02, C09, C10, C17 and C19, so it scores 15 / 0 / 5. Slide 3's fallback claim is also exact: Qwen takes C02, C08, C09 and C11, and 20B takes the other 16 questions.

**Verdict on the numbers: no numerical error found in Pair B's table, decision or slides.**

## Findings

**F1. Required: the command in `decision.md` does not exist.** `decision.md` and the notes of slide 3 say `python td3/decision_costs.py`. That file is not in the repository or in its history. Nothing generates `decision-table.csv`, so its figures are pasted values. Xinyu's review noticed the same problem and it was still open at `59ac2c5`. Fix: add a script that builds `decision-table.csv` from `configuration-table-day.csv` with E = 200 and A = 2, or point to the real command. This matters for C1.3(b) and C2.2.

**F2. Required: `decision.md` is not yet the decision the brief asks for.**
- No sentence says "we recommend X". The reader has to infer routing from "lowest total".
- Frequencies are not written "x of 20" (C1.2(b)). For example, "20B: 2 of 20 wrong, 0 of 20 no answer" is missing.
- The cost of an error is called "illustrative", but its origin is only "Lecture 3 slide 31". Say that it is the lecture's example value for a customer figure, and that a real business would supply its own.
- The limit that the routing rule was built on these same 20 questions is on slide 3 but not in `decision.md`.

Fix: add a short table to `decision.md` with the three priced configurations and their "x of 20" counts, then one explicit recommendation line with its check.

**F3. Should fix: the evidence column of actual spend is boilerplate.** Every row has "No charge asserted for documented refusals; usage requires native charges or dated plan evidence." Most rows have no refusal. On the day-model row it contradicts the value 0 next to it. The 0 is legitimate because `cost_native` = 0 in `traces-day-model.csv`. The cell should say so, and that the line is a replay, not a spend of the day. For 20B and 120B the N/A is right (`cost_native` is empty), and the cell should say that.

**F4. Should fix: the ranking can use the N/A rows as lower bounds.** The decision says the quorum rows cannot be ranked. A lower bound does rank them, if it is labelled as a bound and not as a cost:
- Day quorum: it has the same penalty ($0) as routing. Its known calls alone cost $0.01156664 / 20 = $0.000578 per question, and the unpriced day model adds at least 0. So its total is at least $0.000578, above routing's $0.000340.
- TD2 quorum: the 3 abstentions alone cost $0.30 per question, far above routing.

This makes "routing is cheapest" hold across all five priced or bounded lines, not only the three fully priced ones.

**F5. Should fix: say how thin the routing advantage is.** Routing and 120B alone both have 0 of 20 wrong. They differ by $0.0000437 per question (11%), and only on 3 questions. Routing was tuned on these 20 questions. The stronger argument is resilience: if 120B is withdrawn, 120B alone gives 20 of 20 no answer, which is $2.00 per question, while routing keeps 20 of 20 right through its fallbacks. `decision.md` should argue that, not "lowest total" alone.

**F6. Minor, slides.**
- Slide 3 leaves the "wrong / 20" and "no answer / 20" cells blank for routing and 120B. Write "0 of 20".
- The source links of slides 1 and 2 are pinned to commit `8647eb2`, and slide 1 cites `td3/configuration-table.md`, which no longer exists. Point them to `td3/configuration-table-day.csv`.
- Slide 1 gives the TD1 failure causes but not the cause of the day model's two wrong answers (C18, C19).
- The slide 3 byline lists "Sharan Janakiraman & Ismael Charni". Check that the reviewers are not authors of the reviewed slides.

**F7. Repository state, not Pair B's fault.** `td3/README.md` and the root `README.md` still say "work to come". `reports/td3.md` is absent, and `modified-case.md` and its decision are not there yet (Step 5, after 15:30).

## What passed

- Use case named (customer portal), with $200 per error and $2 per abstention.
- Three or more configurations costed, with N/A handled correctly: penalty part shown, total N/A.
- Check named, and applied to the fallback model too: independent read-only SQL, "including after a fallback".
- The slides cover models compared, quorum and consensus, and the recommendation. The wrong consensus is honestly labelled synthetic ("No panel accepted a wrong value on these 20 questions").
- The README hand calculation is exact: C01, 120B, 638 input and 101 output tokens, $0.00028225.

## Fixes

Applied by the reviewer (Pair C) in the post-review commit:
- F1: added `td3/decision_costs.py`. It rebuilds `decision-table.csv` from the raw traces. Its output equals Pair B's previous figures on every count and cost.
- F2 and F5: rewrote `td3/decision.md` with the use case, the origin of the $200 and $2, an explicit recommendation and check, "x of 20" frequencies, and the caveat that routing was built on these 20 questions and is close to 120B alone.
- F3: the evidence text of actual spend is now specific to each row.
- F4: the table has a new column `total_lower_bound_per_question`, and `decision.md` uses it to show that both quorums cost more than routing.

Not applied: the slide edits of F6 (blank cells, old source links, byline). Pair B should make them in the pptx.

**AI assistance**: Claude Code ran the recomputation and drafted this review, and the reviewer checked it.
