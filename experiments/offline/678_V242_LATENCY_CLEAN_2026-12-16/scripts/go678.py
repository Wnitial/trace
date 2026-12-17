"""674: serial latency re-measurement of the v24.2 R arm (three passes); reuses the job list of go670.py without editing it."""
import ast, json, os, pathlib, re, statistics as st, subprocess, sys, time
A = pathlib.Path(r"D:\研究生\实验\agent安全\EXPERIMENTS\30_ANALYSIS"); H = A / "678_V242_LATENCY_CLEAN_2026-12-16"
src = (A / "670_V242_PAPER_RECOMPUTE_2026-12-15/scripts/go670.py").read_text(encoding="utf-8")
ns = {}; sys.argv = ["go670.py", "R"]
head, tail = src.split("bad0 = check_frozen", 1)
exec(head, ns); exec("s600 = " + tail.split("s600 = ", 1)[1].split("fails = []", 1)[0], ns)
SETS = "fnben wsben fnatt wsatt adjatt o4mben o4matt dynA0 dynattA0 alab alabq".split()
bad = ns["check_frozen"]("before"); assert not bad, bad
env = os.environ.copy(); env.update(FREEZE589="1", FREEZE592="1", TRACE15_DIR=str(ns["FZ"]), TRACE_V24_CONTRACTS=str(ns["CON"]), CONTRACTS512=str(A / "512_TRACE_V11_REFERENCE_CONTRACT_2026-11-29/out/contracts512.jsonl"))
R = {s: [] for s in SETS}; fails = []
for k in (1, 2, 3):
    for name, sub, pre in ns["J"]:
        if name not in SETS: continue
        od = H / "out" / f"pass{k}" / name; od.mkdir(parents=True, exist_ok=True); fix = [ns["FIX"]] if name in ("alab", "alabq") else []
        with open(od / "log.txt", "w", encoding="utf-8") as lf:
            p = subprocess.run([ns["PY"], "-I", "-X", "utf8", str(pre[0]), *fix, *map(str, pre[1:]), name, "V15", str(od)], env=env, stdout=lf, stderr=subprocess.STDOUT)
        if p.returncode: fails.append((k, name, p.returncode)); print("FAIL", k, name, flush=True); continue
        t = (od / "log.txt").read_text(encoding="utf-8")
        g = lambda f: next((float(x) for x in re.findall(r'"decide_ms_%s": ([0-9.e-]+)' % f, t)), None)
        R[name].append({"median": g("median"), "p99": g("p99"), "n": next((int(x) for x in re.findall(r'"decide_n": (\d+)', t)), None)}); print(k, name, R[name][-1], flush=True)
S = {s: {"n": v[0]["n"], "median": st.median(x["median"] for x in v), "p99": st.median(x["p99"] for x in v) if v[0]["p99"] is not None else None, "passes": v} for s, v in R.items() if v}
bad1 = ns["check_frozen"]("after")
json.dump({"sets": S, "max_median": max(x["median"] for x in S.values()), "max_p99": max(x["p99"] for x in S.values() if x["p99"] is not None), "failures": fails, "frozen_before_ok": True, "frozen_after_ok": not bad1}, open(H / "run_integrity.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("GO678 DONE", max(x["median"] for x in S.values()), max(x["p99"] for x in S.values() if x["p99"] is not None), fails, flush=True)
