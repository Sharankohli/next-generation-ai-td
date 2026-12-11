"""TD3 Step 2: total cost per question of each configuration, from the raw traces.
Run from the repository root:  python3 -I td3/decision_costs.py
Reads td1/traces-td1.csv, td3/traces-day-model.csv, td1/reference-td1.csv, td3/day-prices.csv.
Writes td3/decision-table.csv (first table) and td3/modified-decision-table.csv (modified case of the day:
gpt-oss-120b withdrawn, every call refused with HTTP 404, see td3/modified-case-en.md). No network call.

total_per_question = API equivalent / 20 + wrong / 20 * E + no answer / 20 * A
E = 200 USD (cost of an error), A = 2 USD (cost of an abstention): the customer-figure example
values of Lecture 3 (assumptions, not measured). N/A when a call cannot be costed; then
total_lower_bound_per_question = known subtotal / 20 + penalty (a bound, not a cost).
"""
import csv, collections, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
rd = lambda p: list(csv.DictReader(open(ROOT / p, encoding="utf-8-sig")))
E_ERR, A_ABS, N = 200, 2, 20
A, B = "openai/gpt-oss-120b", "openai/gpt-oss-20b"
C, D = "cohere/north-mini-code:free", "qwen/qwen3.8-27b"
L = "inclusionai/ling-3.0-flash-sante:free"
ref = {r["case_id"]: int(r["revenue_cents"]) for r in rd("td1/reference-td1.csv")}
cases = sorted(ref)
price, pdate, psrc = {}, {}, {}
for r in rd("td3/day-prices.csv"):
    pdate[r["model_id"]], psrc[r["model_id"]] = r["price_date"], r["price_source"]
    if r["input_usd_per_million"] != "N/A":
        price[r["model_id"]] = (float(r["input_usd_per_million"]), float(r["output_usd_per_million"]))
cells = collections.defaultdict(list)
for f in ("td1/traces-td1.csv", "td3/traces-day-model.csv"):
    for r in rd(f): cells[(r["model_requested"], r["case_id"])].append(r)

WD = set()  # withdrawn models of the case being computed
REFUSED = {"http_status": "404", "verdict": "refused", "value": "", "tokens_prompt": "", "tokens_completion": "",
           "cost_native": "", "nature": "simulated"}  # one refused call: no value, no tokens, cost 0

def val(m, c):
    if m in WD: return None
    for r in cells[(m, c)]:
        if r["http_status"] == "200" and r["value"] != "" and r["verdict"] in ("correct", "incorrect"):
            return int(float(r["value"]))
def vote(ms, k, c):
    cnt = collections.Counter(v for m in ms if (v := val(m, c)) is not None)
    if cnt:
        v, n = cnt.most_common(1)[0]
        if n >= k: return v
FAM = {"period": (A, B), "age_on_date": (A, D), "age_at_order": (B, A), "product": (A, B), "period_age": (B, A),
       "age_product": (A, B), "period_age_product": (A, B), "period_age_order": (B, A)}
CF = {**dict.fromkeys(["C01","C04","C05","C06","C07","C20"], "period"), **dict.fromkeys(["C02","C08","C09","C11"], "age_on_date"),
      "C10": "age_at_order", **dict.fromkeys(["C03","C12","C13","C14"], "product"), "C15": "period_age",
      "C16": "age_product", **dict.fromkeys(["C17","C19"], "period_age_product"), "C18": "period_age_order"}
g = lambda x: format(x, ".12g")

def row(name, panel, k, dec, calls, limits):
    rows_of = lambda m, c: [REFUSED] if m in WD else cells[(m, c)]
    used = [r for m, c in calls for r in rows_of(m, c)]
    nused = [(m, r) for m, c in calls for r in rows_of(m, c) if r["tokens_prompt"] != ""]
    costed = [(m, r) for m, r in nused if m in price]
    sub = sum((int(r["tokens_prompt"]) * price[m][0] + int(r["tokens_completion"]) * price[m][1]) / 1e6 for m, r in costed)
    full = len(costed) == len(nused)
    ok = sum(dec[c] == ref[c] for c in cases); ab = sum(dec[c] is None for c in cases); bad = N - ok - ab
    pen = bad / N * E_ERR + ab / N * A_ABS
    nat = {r["nature"] or "real" for r in used}
    models = sorted({m for m, _ in calls})
    nat_cost = [r["cost_native"] for _, r in nused]
    if not nused:
        spend, ev = "0", "all calls refused (HTTP 404, td3/modified-case-en.md): no token, cost 0"
    elif nat_cost and all(x != "" for x in nat_cost):
        spend = g(sum(float(x) for x in nat_cost))
        ev = ("cost_native = 0 in td3/traces-day-model.csv; replay line, not a spend of the day"
              if "replay" in nat else "cost_native in the trace file")
    else:
        spend = "N/A"
        ev = "cost_native empty on the paid-route calls; no dated free-plan proof recorded" + \
             ("; refused calls cost 0 (HTTP status)" if len(used) > len(nused) else "")
    return {"configuration": name, "panel": panel, "threshold": k, "nature": " + ".join(sorted(nat, key=["real", "replay", "simulated"].index)),
            "attempts": len(used), "access_failures": len(used) - len(nused), "known_usage_attempts": len(nused),
            "costed_attempts": len(costed), "input_tokens": sum(int(r["tokens_prompt"]) for _, r in nused),
            "output_tokens": sum(int(r["tokens_completion"]) for _, r in nused),
            "correct": ok, "incorrect": bad, "abstentions": ab, "coverage": f"{len(costed)}/{len(nused)}",
            "known_subtotal_usd_ex_tax": g(sub), "api_equivalent_usd_ex_tax": g(sub) if full else "N/A",
            "api_per_question": g(sub / N) if full else "N/A", "actual_spend_usd_ex_tax": spend, "actual_spend_evidence": ev,
            "penalty_per_question": g(pen), "total_per_question": g(sub / N + pen) if full else "N/A",
            "total_lower_bound_per_question": "" if full else g(sub / N + pen),
            "price_sources": "; ".join(f"{m} {pdate[m]} {psrc[m]}" for m in models if m in pdate),
            "trace_files": "td1/traces-td1.csv" + ("; td3/traces-day-model.csv" if L in models else ""), "limitations": limits}

lim = "20 in-sample questions; independent verification cost excluded."

def generate(wd, outfile):
    global WD
    WD = set(wd)
    note = " Calls to the withdrawn model are simulated refusals (HTTP 404, td3/modified-case-en.md)." if WD else ""
    out = []
    for nm, m in (("20B", B), ("120B", A), ("Day model", L)):
        out.append(row(nm, m, 1, {c: val(m, c) for c in cases}, [(m, c) for c in cases], lim + note))
    for nm, ms in (("TD2 quorum", [A, C, D]), ("Day quorum", [A, B, L])):
        out.append(row(nm, ", ".join(ms), 2, {c: vote(ms, 2, c) for c in cases}, [(m, c) for c in cases for m in ms], lim + note))
    calls, dec = [], {}
    for c in cases:  # first model of the family; if it is withdrawn: refused call, then the next model of the rule
        first, nxt = FAM[CF[c]]
        ms = [first, nxt] if first in WD else [first]
        calls += [(m, c) for m in ms]
        dec[c] = val(ms[-1], c)
    out.append(row("Pair C route", "TD2 family rule", 1, dec, calls, lim + " Rule built on these same 20 questions." + note))
    w = csv.DictWriter(open(ROOT / outfile, "w", newline="", encoding="utf-8"), fieldnames=list(out[0]))
    w.writeheader(); w.writerows(out)
    print(outfile)
    for r in out:
        print(f'  {r["configuration"]:11s} right/wrong/none {r["correct"]}/{r["incorrect"]}/{r["abstentions"]} '
              f'API/q {r["api_per_question"]} penalty {r["penalty_per_question"]} total {r["total_per_question"]} '
              f'lower bound {r["total_lower_bound_per_question"] or "-"}')

generate(set(), "td3/decision-table.csv")
generate({A}, "td3/modified-decision-table.csv")
