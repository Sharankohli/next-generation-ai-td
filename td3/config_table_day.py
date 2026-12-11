"""TD3 Step 1 + Step 5: configuration table on the data of the day (no network).
Run from the repository root:  python3 -I td3/config_table_day.py
Writes td3/configuration-table-day.csv (first table) and td3/modified-case-table.csv (gpt-oss-120b withdrawn, HTTP 404).
"""
import csv, collections, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
TD1, TD3 = ROOT / "td1", ROOT / "td3"
rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8-sig")))
A, B = "openai/gpt-oss-120b", "openai/gpt-oss-20b"
C, D = "cohere/north-mini-code:free", "qwen/qwen3.8-27b"
E, L = "dots-studio/dots-3-note-preview:free", "inclusionai/ling-3.0-flash-sante:free"
N = 20
ref = {r["case_id"]: int(r["revenue_cents"]) for r in rd(TD1 / "reference-td1.csv")}
cases = sorted(ref)
PRICE, PDATE, PSRC = {}, {}, {}
for r in rd(TD3 / "day-prices.csv"):
    PDATE[r["model_id"]] = r["price_date"]; PSRC[r["model_id"]] = r["price_source"]
    if r["input_usd_per_million"] != "N/A":
        PRICE[r["model_id"]] = (float(r["input_usd_per_million"]), float(r["output_usd_per_million"]))
rows = [dict(x, _file="td1/traces-td1.csv") for x in rd(TD1 / "traces-td1.csv")] + \
       [dict(x, _file="td3/traces-day-model.csv") for x in rd(TD3 / "traces-day-model.csv")]
by_cell = collections.defaultdict(list)
for r in rows: by_cell[(r["model_requested"], r["case_id"])].append(r)

def refused_row():  # withdrawn model: HTTP 404, no value, no tokens
    return {"http_status": "404", "verdict": "refused", "value": "", "tokens_prompt": "", "tokens_completion": "",
            "cost_native": "", "nature": "real", "_file": "modified-case-en.md"}

def attempts_of(m, c, withdrawn):
    return [refused_row()] if m in withdrawn else by_cell.get((m, c), [])

def value(m, c, withdrawn):
    a = attempts_of(m, c, withdrawn)
    if not a: return None
    r = a[-1]
    if r["verdict"] in ("correct", "incorrect") and r["value"] != "": return int(float(r["value"]))
    return None

def vote(models, k, c, wd):
    assert len(models) // 2 < k <= len(models)
    cnt = collections.Counter(v for m in models if (v := value(m, c, wd)) is not None)
    if cnt:
        v, n = cnt.most_common(1)[0]
        if n >= k: return v
    return None

# Pair C routing rule (td2/reports/group-c/routing-rule.md): first model, next free model
FAM = {"period": (A, B), "age_on_date": (A, D), "age_at_order": (B, A), "product": (A, B), "period_age": (B, A),
       "age_product": (A, B), "period_age_product": (A, B), "period_age_order": (B, A)}
CF = {**dict.fromkeys(["C01","C04","C05","C06","C07","C20"], "period"), **dict.fromkeys(["C02","C08","C09","C11"], "age_on_date"),
      "C10": "age_at_order", **dict.fromkeys(["C03","C12","C13","C14"], "product"), "C15": "period_age",
      "C16": "age_product", **dict.fromkeys(["C17","C19"], "period_age_product"), "C18": "period_age_order"}

def build(name, panel, k, wd, routing=False, limits=""):
    calls, dec = [], {}
    for c in cases:
        if routing:
            first, nxt = FAM[CF[c]]
            ms = [first]
            if first in wd: ms = [first, nxt]          # refused call, then the next model of the rule
            for m in ms: calls += [(m, r) for r in attempts_of(m, c, wd)]
            dec[c] = value(ms[-1], c, wd)
        else:
            for m in panel: calls += [(m, r) for r in attempts_of(m, c, wd)]
            dec[c] = vote(panel, k, c, wd) if len(panel) > 1 else value(panel[0], c, wd)
    refused = [x for x in calls if not x[1]["tokens_prompt"]]
    used = [x for x in calls if x[1]["tokens_prompt"]]
    costed = [x for x in used if x[0] in PRICE]
    tin = sum(int(r["tokens_prompt"]) for _, r in used); tout = sum(int(r["tokens_completion"]) for _, r in used)
    sub = sum((int(r["tokens_prompt"]) * PRICE[m][0] + int(r["tokens_completion"]) * PRICE[m][1]) / 1e6 for m, r in costed)
    full = len(costed) == len(used)
    ok = sum(1 for c, v in dec.items() if v == ref[c]); ab = sum(1 for v in dec.values() if v is None)
    nat = {r["nature"] or "real" for _, r in calls}
    nature = "real + replay" if len(nat) > 1 else nat.pop()
    # real spend: refused calls cost 0 (HTTP status is the proof); native cost when given; else N/A
    nat_costs = [r["cost_native"] for _, r in used]
    if all(x != "" for x in nat_costs):
        real = f"{sum(float(x) for x in nat_costs):.7f}"; ev = "cost_native in trace file (+ HTTP status for refused calls)"
    else:
        real = "N/A"; ev = "cost_native empty; dated free-plan proof not yet collected"
    models = sorted({m for m, _ in calls})
    return {"configuration": name, "panel": " | ".join(panel or ["routing rule"]), "threshold": f"{k} of {len(panel)}" if k else "",
            "nature": nature, "attempts": len(calls), "access_failures": len(refused), "known_usage_attempts": len(used),
            "costed_attempts": len(costed), "coverage": f"{len(costed)}/{len(used)}" if used else "0/0",
            "input_tokens": tin, "output_tokens": tout,
            "api_equivalent_usd_ex_tax": f"{sub:.7f}" if full else "N/A",
            "known_subtotal_usd_ex_tax": f"{sub:.7f}",
            "api_equivalent_per_question_usd_ex_tax": f"{sub / N:.7f}" if full else "N/A",
            "actual_spend_usd_ex_tax": real, "actual_spend_evidence": ev,
            "correct": ok, "incorrect": N - ok - ab, "abstentions": ab,
            "price_date": "; ".join(sorted({f"{m.split('/')[-1]} {PDATE[m]}" for m in models if m in PDATE})),
            "price_source": "day-prices.csv (https://console.groq.com/docs/models for Groq; N/A where no price)",
            "trace_file": "td1/traces-td1.csv; td3/traces-day-model.csv", "limitations": limits}

def table(wd):
    t = [build("1 gpt-oss-20b alone", [B], None, wd),
         build("2 gpt-oss-120b alone", [A], None, wd),
         build("3 day model alone (ling-3.0-flash-sante)", [L], None, wd, limits="replay lines; no price, no paid route"),
         build("4 2-of-3 TD2 quorum", [A, C, D], 2, wd),
         build("5 2-of-3 quorum of the day", [A, B, L], 2, wd, limits="day model replayed, unpriced: total N/A"),
         build("6 routing rule of TD2 (Pair C)", None, None, wd, routing=True, limits="rule built on these 20 questions"),
         build("extra 3-of-5 quorum (A,B,C,D,E)", [A, B, C, D, E], 3, wd)]
    return t

def write(t, f):
    w = csv.DictWriter(open(TD3 / f, "w", newline="", encoding="utf-8"), fieldnames=list(t[0])); w.writeheader(); w.writerows(t)
    for r in t:
        print(f, "|", r["configuration"], "| att", r["attempts"], "fail", r["access_failures"], "used", r["known_usage_attempts"],
              "cov", r["coverage"], "| eq", r["api_equivalent_usd_ex_tax"], "sub", r["known_subtotal_usd_ex_tax"],
              "| ok/wrong/abst", r["correct"], r["incorrect"], r["abstentions"], "| real", r["actual_spend_usd_ex_tax"])
write(table(set()), "configuration-table-day.csv")
write(table({A}), "modified-case-table.csv")
