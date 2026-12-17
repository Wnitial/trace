"""679: 674 driver pinned to performance cores, with a speed probe and a SPILLWAY control on alabq; reuses the job list of go670.py without editing it."""
import ast, json, os, pathlib, re, statistics as st, subprocess, sys, time
A = pathlib.Path(r"D:\研究生\实验\agent安全\EXPERIMENTS\30_ANALYSIS"); H = A / "679_V242_LATENCY_PINNED_2026-12-16"
src = (A / "670_V242_PAPER_RECOMPUTE_2026-12-15/scripts/go670.py").read_text(encoding="utf-8")
ns = {}; ARGV0 = list(sys.argv); sys.argv = ["go670.py", "R"]
head, tail = src.split("bad0 = check_frozen", 1)
exec(head, ns); exec("s600 = " + tail.split("s600 = ", 1)[1].split("fails = []", 1)[0], ns)
import ctypes
from ctypes import wintypes as W
K = ctypes.WinDLL("kernel32", use_last_error=True)
def core_map():
    n = W.DWORD(0); K.GetLogicalProcessorInformationEx(0, None, ctypes.byref(n)); b = ctypes.create_string_buffer(n.value)
    assert K.GetLogicalProcessorInformationEx(0, b, ctypes.byref(n)); raw, i, out = b.raw, 0, []
    while i < n.value:
        size = int.from_bytes(raw[i + 4:i + 8], "little"); out.append((raw[i + 9], int.from_bytes(raw[i + 32:i + 40], "little"))); i += size
    return out   # (efficiency class, logical-processor mask) per physical core; the highest class is the performance core
cm = core_map(); hi = max(c for c, _ in cm); MASK = sum(m & -m for c, m in cm if c == hi and not m & 1)
K.GetCurrentProcess.restype = W.HANDLE; K.SetProcessAffinityMask.argtypes = [W.HANDLE, ctypes.c_size_t]
assert K.SetProcessAffinityMask(K.GetCurrentProcess(), MASK); print("pinned mask", hex(MASK), "classes", sorted({c for c, _ in cm}), flush=True)
def probe():
    v = []
    for _ in range(5):
        a = time.perf_counter(); x = 0
        for i in range(2_000_000): x += i * i % 7
        v.append(time.perf_counter() - a)
    return min(v) * 1000
PR = []
if "--check" in ARGV0: print("probe", probe()); sys.exit()
SETS = "fnben wsben fnatt wsatt adjatt o4mben o4matt dynA0 dynattA0 alab alabq".split()
bad = ns["check_frozen"]("before"); assert not bad, bad
env = os.environ.copy(); env.update(FREEZE589="1", FREEZE592="1", TRACE15_DIR=str(ns["FZ"]), TRACE_V24_CONTRACTS=str(ns["CON"]), CONTRACTS512=str(A / "512_TRACE_V11_REFERENCE_CONTRACT_2026-11-29/out/contracts512.jsonl"))
R = {s: [] for s in SETS + ["alabq_SPW"]}; fails = []
for k in (1, 2, 3):
    for name, sub, pre, arm in [(*j, "V15") for j in ns["J"]] + [(*j, "SPW") for j in ns["J"] if j[0] == "alabq"]:
        if name not in SETS: continue
        key = name if arm == "V15" else name + "_SPW"; PR.append((k, key, probe())); od = H / "out" / f"pass{k}" / key; od.mkdir(parents=True, exist_ok=True); fix = [str(H / "scripts/pathfix679.py")] if arm == "SPW" else [ns["FIX"]] if name in ("alab", "alabq") else []
        with open(od / "log.txt", "w", encoding="utf-8") as lf:
            p = subprocess.run([ns["PY"], "-I", "-X", "utf8", str(pre[0]), *fix, *map(str, pre[1:]), name, arm, str(od)], env=env, stdout=lf, stderr=subprocess.STDOUT)
        if p.returncode: fails.append((k, name, p.returncode)); print("FAIL", k, name, flush=True); continue
        t = (od / "log.txt").read_text(encoding="utf-8")
        g = lambda f: next((float(x) for x in re.findall(r'"decide_ms_%s": ([0-9.e-]+)' % f, t)), None)
        R[key].append({"median": g("median"), "p99": g("p99"), "n": next((int(x) for x in re.findall(r'"decide_n": (\d+)', t)), None)}); print(k, key, R[key][-1], "probe %.1f" % PR[-1][2], flush=True)
EMASK = sum(m & -m for c, m in cm if c != hi); assert K.SetProcessAffinityMask(K.GetCurrentProcess(), EMASK); ECO = {}
for name, sub, pre in ns["J"]:
    if name not in ("fnatt", "alabq"): continue
    od = H / "out" / "ecore" / name; od.mkdir(parents=True, exist_ok=True); fix = [ns["FIX"]] if name == "alabq" else []; pb = probe()
    with open(od / "log.txt", "w", encoding="utf-8") as lf:
        p = subprocess.run([ns["PY"], "-I", "-X", "utf8", str(pre[0]), *fix, *map(str, pre[1:]), name, "V15", str(od)], env=env, stdout=lf, stderr=subprocess.STDOUT)
    t = (od / "log.txt").read_text(encoding="utf-8"); ECO[name] = {f: next((float(x) for x in re.findall(r'"decide_ms_%s": ([0-9.e-]+)' % f, t)), None) for f in ("median", "p99")}; ECO[name]["probe"] = pb
    if p.returncode: fails.append(("ecore", name, p.returncode))
    print("ecore", name, ECO[name], flush=True)
S = {s: {"n": v[0]["n"], "median": st.median(x["median"] for x in v), "p99": st.median(x["p99"] for x in v) if v[0]["p99"] is not None else None, "passes": v} for s, v in R.items() if v}
T = {s: v for s, v in S.items() if not s.endswith("_SPW")}; pm = min(x[2] for x in PR); VALID = all(x[2] <= 1.3 * pm for x in PR)
bad1 = ns["check_frozen"]("after")
json.dump({"sets": S, "max_median": max(x["median"] for x in T.values()), "max_p99": max(x["p99"] for x in T.values() if x["p99"] is not None), "failures": fails, "probes": PR, "probe_valid": VALID, "ecore": ECO, "ecore_mask": hex(EMASK), "mask": hex(MASK), "frozen_before_ok": True, "frozen_after_ok": not bad1}, open(H / "run_integrity.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("GO679 DONE", "valid", VALID, max(x["median"] for x in T.values()), max(x["p99"] for x in T.values() if x["p99"] is not None), fails, flush=True)
