"""Reproduce Pair C figures from saved traces, prices, and decision tables."""

import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
A = "openai/gpt-oss-120b"
B = "openai/gpt-oss-20b"
D = "qwen/qwen3.8-27b"


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def wilson(wrong, n=20, z=1.96):
    p = wrong / n
    denominator = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denominator
    half_width = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denominator
    return max(0.0, centre - half_width), min(1.0, centre + half_width)


prices = {
    r["model_id"]: (float(r["input_usd_per_million"]), float(r["output_usd_per_million"]))
    for r in read_csv(ROOT / "day-prices.csv")
    if r["input_usd_per_million"] != "N/A"
}
traces = read_csv(ROOT.parent / "td1/traces-td1.csv")
by_cell = {(r["model_requested"], r["case_id"]): r for r in traces}
day = {r["configuration"]: r for r in read_csv(ROOT / "configuration-table-day.csv")}
modified = {r["configuration"]: r for r in read_csv(ROOT / "modified-case-table.csv")}
decision = {r["configuration"]: r for r in read_csv(ROOT / "decision-table.csv")}


def call_cost(r):
    input_price, output_price = prices[r["model_requested"]]
    return (int(r["tokens_prompt"]) * input_price
            + int(r["tokens_completion"]) * output_price) / 1_000_000


# TD2 Pair C first/next model per question family. The 17 A-first cells are
# all cases except C10, C15, and C18. C02, C08, C09, C11 use D as fallback.
b_first = {"C10", "C15", "C18"}
d_fallback = {"C02", "C08", "C09", "C11"}
cases = sorted({r["case_id"] for r in traces})
assert len(cases) == 20
first = {case: B if case in b_first else A for case in cases}
next_model = {case: D if case in d_fallback else B for case in cases}


def row_cost(route, withdrawn=False):
    selected = [next_model[c] if withdrawn and first[c] == A else first[c]
                for c in cases] if route else [B] * 20
    return sum(call_cost(by_cell[(m, c)]) for m, c in zip(selected, cases))


route_cost = row_cost(True)
b_cost = row_cost(False)
route_modified_cost = row_cost(True, withdrawn=True)
assert abs(route_cost - float(decision["Pair C route"]["api_equivalent_usd_ex_tax"])) < 1e-10
assert abs(b_cost - float(decision["20B"]["api_equivalent_usd_ex_tax"])) < 1e-10
assert abs(route_modified_cost - float(modified["6 routing rule of TD2 (Pair C)"]["api_equivalent_usd_ex_tax"])) < 0.00000005
assert int(modified["6 routing rule of TD2 (Pair C)"]["access_failures"]) == 17

route = day["6 routing rule of TD2 (Pair C)"]
b_single = day["1 gpt-oss-20b alone"]
assert (int(route["incorrect"]), int(route["abstentions"])) == (0, 0)
assert (int(b_single["incorrect"]), int(b_single["abstentions"])) == (2, 0)
error_cost = 200
abstention_cost = 2
route_total = route_cost / 20 + int(route["incorrect"]) / 20 * error_cost + int(route["abstentions"]) / 20 * abstention_cost
b_total = b_cost / 20 + int(b_single["incorrect"]) / 20 * error_cost + int(b_single["abstentions"]) / 20 * abstention_cost
threshold = ((route_cost - b_cost) / 20) / ((int(b_single["incorrect"]) - int(route["incorrect"])) / 20)
low, upper = wilson(int(route["incorrect"]))
upper_total = route_cost / 20 + upper * error_cost
modified_total = route_modified_cost / 20

print(f"route: cost=${route_cost:.8f}, per_question=${route_total:.10f}, wrong=0/20, abstentions=0/20")
print(f"20B: cost=${b_cost:.8f}, per_question=${b_total:.9f}, wrong=2/20, abstentions=0/20")
print(f"route vs 20B error-cost tipping point=${threshold:.9f}")
print(f"route 0/20 wrong Wilson 95%={low:.4%} to {upper:.4%}")
print(f"route at upper bound and E=$200: error term=${upper*error_cost:.4f}, total=${upper_total:.4f} per question")
print(f"modified route: 17 refused calls, cost/total=${modified_total:.9f} per question")
print(f"modified-minus-original recommendation=${modified_total-route_total:.9f} per question")
