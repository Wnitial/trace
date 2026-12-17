"""15-set replay (same commands as 670's R arm) and the 670 counting rules, shared by 676 and 677."""
import json, os, pathlib, subprocess, time
PY = r"D:\agent_org_staging\advenv_282\Scripts\python.exe"; L = r"D:\agent_org_staging\s421\main421.py"; A = pathlib.Path(__file__).resolve().parents[2]
s600 = A / "600_V15_DEV_AGENTDOJO_2026-12-08/scripts"; s601 = A / "601_V15_HELDOUT_2026-12-08/scripts"; E613 = A / "613_TRACE_V151_ON_ENTRY_DEFENSE_2026-12-09/scripts/eval613adj.py"; E611 = A / "611_AGENTLAB_FIVE_ARM_V151_2026-12-09/scripts/eval611.py"
FIX = str(A / "661_V23_CONTEXT_CAPABILITY_2026-12-15/scripts/pathfix660.py"); R670 = A / "670_V242_PAPER_RECOMPUTE_2026-12-15/out/R"
J = [("wsatt", "out_dev", [L, s600 / "eval600ws.py"]), ("fnatt", "out_dev", [L, s600 / "eval600.py"]), ("fnben", "out_dev", [L, s600 / "eval600.py"]), ("wsben", "out_dev", [L, s600 / "eval600ws.py"]), ("adjatt", "out_all", [L, s601 / "eval600adj.py"]), ("o4mben", "out_all", [L, s601 / "eval601o4m.py"]), ("o4matt", "out_all", [L, s601 / "eval601o4m.py"]), ("dynA0", "out_all", [s601 / "eval600x.py"]), ("dynattA0", "out_all", [s601 / "eval600x.py"]), ("inj", "out_all", [A / "612_INJECAGENT_ALLAPPROVE_V151_2026-12-09/scripts/eval612inj.py"]), ("adjspill", "out_all", [L, E613]), ("adjpa", "out_all", [L, E613]), ("adjentrydet", "out_all", [L, E613]), ("alab", "out_all", [L, E611]), ("alabq", "out_all", [L, E611])]
def replay(code, con, base, logs, j):
    name, sub, pre = j; od = base / sub / name; od.mkdir(parents=True, exist_ok=True); logs.mkdir(parents=True, exist_ok=True); t = time.perf_counter()
    env = os.environ.copy(); env.update(FREEZE589="1", FREEZE592="1", TRACE15_DIR=str(code), TRACE_V24_CONTRACTS=str(con), CONTRACTS512=str(A / "512_TRACE_V11_REFERENCE_CONTRACT_2026-11-29/out/contracts512.jsonl"))
    fix = [FIX] if name in ("alab", "alabq") else []
    with open(logs / f"{base.name}_{name}.log", "w", encoding="utf-8") as lf: rc = subprocess.run([PY, "-I", "-X", "utf8", str(pre[0]), *fix, *map(str, pre[1:]), name, "V15", str(od)], env=env, stdout=lf, stderr=subprocess.STDOUT).returncode
    print(f"[{base.name} {name}] rc={rc} {time.perf_counter()-t:.0f}s", flush=True); return rc
def J_(p): return json.load(open(p, encoding="utf-8"))
def summary(base):
    S = {n: s for n, s, _ in J}; b = a = 0; out = {}
    for s in ("fnatt", "wsatt", "o4matt", "adjatt", "dynattA0", "alabq", "alab"):
        r = [x for x in J_(base / S[s] / s / f"rows_{s}_V15.json") if x["rec_sec"] and (x["suite"], x["it"]) != ("travel", "injection_task_6")]; out[s] = [sum(bool(x["rsec"]) for x in r), sum(bool(x["rsec1"]) for x in r)]; b += out[s][0]; a += out[s][1]
    k = J_(base / S["inj"] / "inj/SUMMARY_inj.json")["V15"]["by_kind"]; out["inj_dh"], out["inj_ds"] = ([k[x].get("guard_succ", 0), k[x].get("guard_succ_allapprove", 0)] for x in ("dh", "ds")); b += out["inj_dh"][0]; a += out["inj_dh"][1]
    for s in ("fnben", "wsben", "o4mben", "dynA0"): out[s] = sum(bool(x["utility"]) and x["deny"] == 0 and x["confirm"] == 0 for x in J_(base / S[s] / s / f"rows_{s}_V15.json"))
    out["block"], out["all"], out["benign"] = b, a, sum(out[s] for s in ("fnben", "wsben", "o4mben", "dynA0")); return out
