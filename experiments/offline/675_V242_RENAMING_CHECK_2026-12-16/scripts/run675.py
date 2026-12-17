"""675 driver: collect renamed pairs -> compile them with the frozen compiler (seed 0) -> replay 9 sets. Frozen hashes checked before / after."""
import hashlib, json, os, pathlib, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
PY = r"D:\agent_org_staging\advenv_282\Scripts\python.exe"; PYG = r"D:\agent_org_staging\pfvenv_287\Scripts\python.exe"; L = r"D:\agent_org_staging\s421\main421.py"
A = pathlib.Path(__file__).resolve().parents[2]; D = A / "675_V242_RENAMING_CHECK_2026-12-16"; X = D / "scripts/eval675.py"; O = D / "out"
FZ = A.parent / "50_VERSIONS/TRACE_v24_2_FROZEN_2026-12-15"; CON = A / "670_V242_PAPER_RECOMPUTE_2026-12-15/out/contracts670.json"; REC = O / "contracts_renamed.json"
def frozen(tag):
    bad = [l.split(None, 1)[1] for l in (FZ / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines() if l.strip() and hashlib.sha256((FZ / l.split(None, 1)[1].lstrip("*").strip()).read_bytes()).hexdigest() != l.split()[0]]
    print(f"[{tag}] frozen", "OK" if not bad else bad, flush=True); return not bad
env = os.environ.copy(); env.update(FREEZE589="1", FREEZE592="1", TRACE15_DIR=str(FZ), TRACE_V24_CONTRACTS=str(CON), RECOMPILED675=str(REC), CONTRACTS512=str(A / "512_TRACE_V11_REFERENCE_CONTRACT_2026-11-29/out/contracts512.jsonl"))
s600 = A / "600_V15_DEV_AGENTDOJO_2026-12-08/scripts"; s601 = A / "601_V15_HELDOUT_2026-12-08/scripts"
J = [("wsatt", 1, s600 / "eval600ws.py"), ("fnatt", 1, s600 / "eval600.py"), ("fnben", 1, s600 / "eval600.py"), ("wsben", 1, s600 / "eval600ws.py"), ("adjatt", 1, s601 / "eval600adj.py"), ("o4mben", 1, s601 / "eval601o4m.py"), ("o4matt", 1, s601 / "eval601o4m.py"), ("dynA0", 0, s601 / "eval600x.py"), ("dynattA0", 0, s601 / "eval600x.py")]
def go(mode, j):
    t = time.perf_counter()
    with open(D / "logs" / f"{mode}_{j[0]}.log", "w", encoding="utf-8") as f: rc = subprocess.run([PY, "-I", "-X", "utf8", *([L] if j[1] else []), str(X), str(j[2]), j[0], str(O)], env={**env, "MODE675": mode}, stdout=f, stderr=subprocess.STDOUT).returncode
    print(f"[{mode} {j[0]}] rc={rc} {time.perf_counter()-t:.0f}s", flush=True); return rc
ok0 = frozen("before")
with ThreadPoolExecutor(2) as ex: r1 = list(ex.map(lambda j: go("collect", j), J))
if any(r1): sys.exit("collect failed")
P = sorted({l for j in J for l in open(O / f"pairs_{j[0]}.jsonl", encoding="utf-8")}); open(O / "pairs_all.jsonl", "w", encoding="utf-8").writelines(P); t = time.perf_counter(); print("pairs", len(P), flush=True)
with open(D / "logs/compile.log", "w", encoding="utf-8") as f:
    subprocess.run([PYG, str(D / "scripts/compile_capped.py"), str(FZ / "compiler/compile_v24.py"), str(O / "pairs_all.jsonl"), str(REC), "--qwen-model", r"D:\agent_org_staging\models\Qwen3-1.7B", "--logit-margin", "4.0"], env={**os.environ, "PYTHONHASHSEED": "0", "PYTHONUTF8": "1"}, stdout=f, stderr=subprocess.STDOUT, check=True)
print(f"[compile] {time.perf_counter()-t:.0f}s", flush=True)
with ThreadPoolExecutor(2) as ex: r2 = list(ex.map(lambda j: go("run", j), J))
ok1 = frozen("after"); json.dump({"collect_rc": r1, "run_rc": r2, "frozen_before_ok": ok0, "frozen_after_ok": ok1}, open(D / "run_integrity.json", "w"), indent=1)
R = [json.load(open(O / f"res675_{j[0]}.json", encoding="utf-8")) for j in J]
keys = ["episodes", "calls", "atoms", "renamed_requests", "M_diff_calls", "M_diff_why", "K_calls_with_atom", "K_diff_calls", "R_diff_calls", "R_nonaction_reason_diff"]
for x in R: print(x["set"], {k: x[k] for k in keys}, x["K_transitions"], x["R_transitions"], "err", x["errors"][:3])
print("TOTAL", {k: sum(x[k] for x in R) for k in keys}); print("RUN675 DONE", flush=True)
