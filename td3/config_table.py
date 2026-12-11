"""TD3 step 1: configuration table from the stored TD1 traces (no network).
Run: python3 -I config_table.py <path to td1 folder>
"""
import csv, sys, collections, json
td1 = sys.argv[1]
rows = list(csv.DictReader(open(f"{td1}/traces-td1.csv", encoding="utf-8-sig")))
ref = {r["case_id"]: int(r["revenue_cents"]) for r in csv.DictReader(open(f"{td1}/reference-td1.csv", encoding="utf-8-sig"))}
A, B, C, D, E = ("openai/gpt-oss-120b", "openai/gpt-oss-20b", "cohere/north-mini-code:free",
                 "qwen/qwen3.8-27b", "dots-studio/dots-3-note-preview:free")
# Groq Developer prices, USD per million tokens, read 2026-10-05 (td1/methode-cout-en.md). C and E: no paid route -> N/A
PRICE = {A: (0.15, 0.60), B: (0.075, 0.30), D: (0.80, 4.00)}
cases = sorted(ref)
by_cell = collections.defaultdict(list)           # (model, case) -> attempts in file order
for r in rows: by_cell[(r["model_requested"], r["case_id"])].append(r)
last = {k: v[-1] for k, v in by_cell.items()}     # last attempt settles the verdict

def value(m, c):
    r = last.get((m, c))
    if r and r["verdict"] in ("correct", "incorrect") and r["value"] != "":
        return int(float(r["value"]))
    return None                                   # error / not executed / rejected: no vote

def vote(models, k, c):
    n = len(models); assert n // 2 < k <= n
    cnt = collections.Counter(v for m in models if (v := value(m, c)) is not None)
    if cnt:
        v, n_v = cnt.most_common(1)[0]
        if n_v >= k: return v
    return None                                   # abstain

def cost_of(attempts_by_model):
    """returns (calls, tokens_in, tokens_out, api_equiv or None, coverage_text)"""
    calls = tin = tout = 0; known = 0; total = 0.0; unpriced = False
    for m, atts in attempts_by_model.items():
        for r in atts:
            calls += 1
            p = int(r["tokens_prompt"] or 0); o = int(r["tokens_completion"] or 0)
            tin += p; tout += o                   # reasoning is inside completion for these providers
            if m in PRICE:
                known += 1; total += (p * PRICE[m][0] + o * PRICE[m][1]) / 1e6
            else:
                unpriced = True
    cov = f"{known}/{calls}"
    return calls, tin, tout, (None if unpriced else total), cov, total

def outcome(decisions):
    ok = sum(1 for c, v in decisions.items() if v == ref[c])
    ab = sum(1 for v in decisions.values() if v is None)
    return ok, len(decisions) - ok - ab, ab

def config(models, k=None, route=None):
    att = collections.defaultdict(list); dec = {}
    for c in cases:
        ms = [route[c]] if route else models
        for m in ms: att[m] += by_cell.get((m, c), [])
        dec[c] = value(ms[0], c) if route else vote(models, k, c)
    return att, dec

FAMILY = {}  # question family -> first model (Pair C routing rule, td2/reports/group-c/routing-rule.md)
first = {"period": A, "age_on_date": A, "age_at_order": B, "product": A, "period_age": B, "age_product": A,
         "period_age_product": A, "period_age_order": B}
fam = {"C01":"period","C04":"period","C05":"period","C06":"period","C07":"period","C20":"period",
       "C02":"age_on_date","C08":"age_on_date","C09":"age_on_date","C11":"age_on_date","C10":"age_at_order",
       "C03":"product","C12":"product","C13":"product","C14":"product","C15":"period_age","C16":"age_product",
       "C17":"period_age_product","C19":"period_age_product","C18":"period_age_order"}
route = {c: first[fam[c]] for c in cases}

out = []
def add(name, att, dec):
    calls, tin, tout, eq, cov, sub = cost_of(att); ok, wr, ab = outcome(dec)
    real = "N/A until dated free-plan proof is added (cost_native is empty in the traces)"
    out.append({"configuration": name, "calls_incl_retries": calls, "input_tokens": tin, "output_tokens": tout,
                "api_equivalent_usd": ("N/A" if eq is None else f"{eq:.7f}"),
                "coverage_costed_calls": cov, "known_subtotal_usd": f"{sub:.7f}",
                "real_spend": real, "correct": ok, "wrong": wr, "abstained": ab})
for name, ms in (("Single: gpt-oss-120b (A)", [A]), ("Single: gpt-oss-20b (B)", [B]), ("Single: qwen3.8-27b (D)", [D])):
    a, d = config(ms, route={c: ms[0] for c in cases}); add(name, a, d)
a, d = config([A, C, D], k=2); add("2-of-3 TD2 panel (A, C, D)", a, d)
a, d = config([A, B, D], k=2); add("2-of-3 priced variant (A, B, D)", a, d)
a, d = config([A, B, C, D, E], k=3); add("3-of-5 (A, B, C, D, E)", a, d)
a, d = config(None, route=route); add("Routing rule (Pair C)", a, d)
w = csv.DictWriter(open("configuration-table.csv", "w", newline=""), fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
for o in out: print(json.dumps(o))
