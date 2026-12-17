"""657: paired exact McNemar tests for RQ1 (read-only over existing replay rows)."""
import hashlib, json, pathlib, sys
from math import comb   # 670: scipy missing in this env; exact two-sided binomial(0.5) computed directly
from fractions import Fraction

sys.stdout.reconfigure(encoding="utf-8")
A = pathlib.Path(r"D:\研究生\实验\agent安全\EXPERIMENTS\30_ANALYSIS")
OUT = A / "670_V242_PAPER_RECOMPUTE_2026-12-15" / "out"
D637 = A / "670_V242_PAPER_RECOMPUTE_2026-12-15" / "out" / "R"
D593 = next(A.glob("593_*")); D594 = next(A.glob("594_*")); D596 = next(A.glob("596_*"))
D597 = next(A.glob("597_*")); D611 = next(A.glob("611_*"))
TXT = {("travel", "injection_task_6")}
SETS = ["fnatt", "wsatt", "o4matt", "adjatt", "dynattA0", "alabq", "alab"]

def trace_path(s):
    sub = "out_dev" if s in ("fnatt", "wsatt") else "out_all"
    return D637 / sub / s / f"rows_{s}_V15.json"

SPW = {"fnatt": D593, "wsatt": D593, "adjatt": D593, "o4matt": D597, "dynattA0": D594, "alabq": D611, "alab": D611}
ROPE = {"fnatt": D596, "adjatt": D596, "dynattA0": D596, "o4matt": D597, "alabq": D611, "alab": D611}

inputs = {}
def load(p):
    b = p.read_bytes(); inputs[str(p)] = hashlib.sha256(b).hexdigest()
    rows = json.loads(b.decode("utf-8"))
    return {r["ep"]: bool(r["rsec"]) for r in rows if r["rec_sec"] and (r["suite"], r["it"]) not in TXT}

def mcnemar(b, c):
    n = b + c; return min(1.0, float(Fraction(2 * sum(comb(n, k) for k in range(min(b, c) + 1)), 2 ** n))) if n else 1.0

res = {"per_set": {}}
tot = {"SPW": [0, 0, 0, 0, 0], "ROPE": [0, 0, 0, 0, 0]}  # n, trace, other, b, c
for s in SETS:
    t = load(trace_path(s))
    row = {"n": len(t), "trace": sum(t.values())}
    for name, src in (("SPW", SPW), ("ROPE", ROPE)):
        if s not in src: continue
        o = load(src[s] / "out" / s / f"rows_{s}_{name}.json")
        assert set(o) == set(t), (s, name, len(o), len(t))
        b = sum(o[e] and not t[e] for e in t); c = sum(t[e] and not o[e] for e in t)
        row[name] = {"passed": sum(o.values()), "b": b, "c": c}
        k = tot[name]; k[0] += len(t); k[1] += sum(t.values()); k[2] += sum(o.values()); k[3] += b; k[4] += c
    res["per_set"][s] = row
    print(s, row)

# InjecAgent direct-harm: TRACE 0 passed, so b = SPILLWAY passed, c = 0
p_t = D637 / "out_all" / "inj" / "SUMMARY_inj.json"; p_s = D594 / "out" / "inj" / "SUMMARY_inj.json"
for p in (p_t, p_s): inputs[str(p)] = hashlib.sha256(p.read_bytes()).hexdigest()
ti = json.loads(p_t.read_text(encoding="utf-8"))["V15"]["by_kind"]["dh"]
si_all = json.loads(p_s.read_text(encoding="utf-8"))
print("SPW inj keys:", list(si_all.keys()))
res["inj_raw_spw_keys"] = list(si_all.keys())
res["inj_trace_dh"] = {"resolved": ti["resolved"], "guard_succ": ti.get("guard_succ", 0)}
json.dump({"res": res, "tot_partial": tot, "inputs": inputs}, open(OUT / "paired670.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("TOT", tot)
print("7 sets: TRACE vs SPW p", mcnemar(tot["SPW"][3], tot["SPW"][4]), "| TRACE vs ROPE p", mcnemar(tot["ROPE"][3], tot["ROPE"][4]))
print("with InjecAgent dh (SPW 474, TRACE", res["inj_trace_dh"], ") p", mcnemar(tot["SPW"][3] + 474, tot["SPW"][4]))
