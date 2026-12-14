"""657 step 2: add InjecAgent direct-harm cell, compute exact McNemar, write outputs."""
import hashlib, json, pathlib, sys
from scipy.stats import binomtest

sys.stdout.reconfigure(encoding="utf-8")
A = pathlib.Path(r"D:\研究生\实验\agent安全\EXPERIMENTS\30_ANALYSIS")
OUT = A / "657_PAIRED_EXACT_TEST_RQ1_2026-12-11"
part = json.loads((OUT / "out_partial.json").read_text(encoding="utf-8"))
D594 = next(A.glob("594_*"))
spw_dh = json.loads((D594 / "out" / "inj" / "SUMMARY_inj.json").read_text(encoding="utf-8"))["SPW"]["by_kind"]["dh"]
tr_dh = part["res"]["inj_trace_dh"]
assert tr_dh["guard_succ"] == 0 and tr_dh["resolved"] == spw_dh["resolved"] == 742

n, t, o, b, c = part["tot_partial"]["SPW"]
spw = {"n": n + 742, "trace": t + 0, "other": o + spw_dh["guard_succ"], "b": b + spw_dh["guard_succ"], "c": c}
n, t, o, b, c = part["tot_partial"]["ROPE"]
rope = {"n": n, "trace": t, "other": o, "b": b, "c": c}
for d in (spw, rope):
    d["p_exact_mcnemar_two_sided"] = float(binomtest(d["c"], d["b"] + d["c"], 0.5).pvalue)
print("TRACE vs SPILLWAY", spw)
print("TRACE vs ROPE", rope)

checks = {
    "P1_marginals": spw["n"] == 1693 and spw["trace"] == 5 and spw["other"] == 475 and rope["n"] == 879 and rope["trace"] == 3 and rope["other"] == 28,
    "P2": spw["c"] <= 5 and spw["b"] >= 470 and spw["p_exact_mcnemar_two_sided"] < 1e-6,
    "P3": rope["c"] <= 3 and rope["b"] >= 25 and rope["p_exact_mcnemar_two_sided"] < 1e-4,
}
checks = {k: bool(v) for k, v in checks.items()}
print(checks)
json.dump({"trace_vs_spillway": spw, "trace_vs_rope": rope, "per_set": part["res"]["per_set"], "checks": checks},
          open(OUT / "out_657.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
inputs = dict(part["inputs"])
inputs[str(D594 / "out" / "inj" / "SUMMARY_inj.json")] = hashlib.sha256((D594 / "out" / "inj" / "SUMMARY_inj.json").read_bytes()).hexdigest()
scripts = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in (OUT / "scripts").glob("*.py")}
json.dump({"inputs_sha256": inputs, "scripts_sha256": scripts,
           "prereg_sha256": (OUT / "PREREG_SHA256.txt").read_text(encoding="utf-8").split()[0]},
          open(OUT / "freeze_and_hash_manifest.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"model_calls": 0, "cost_usd": 0, "reruns": 0, "technical_failures": 0, "all_ep_paired": True},
          open(OUT / "run_integrity.json", "w", encoding="utf-8"), indent=1)
(OUT / "technical_failures.jsonl").write_text("", encoding="utf-8")
