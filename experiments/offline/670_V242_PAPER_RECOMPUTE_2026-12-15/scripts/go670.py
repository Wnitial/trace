"""670 driver: hash check -> compile contracts (frozen compiler, GPU) -> 15-set replay for R and arms -> ana670 per arm -> hash check."""
import hashlib, json, os, pathlib, subprocess, sys, time

PY_GPU = r"D:\agent_org_staging\pfvenv_287\Scripts\python.exe"
PY = r"D:\agent_org_staging\advenv_282\Scripts\python.exe"
L = r"D:\agent_org_staging\s421\main421.py"
A = pathlib.Path(r"D:\研究生\实验\agent安全\EXPERIMENTS\30_ANALYSIS")
H = A / "670_V242_PAPER_RECOMPUTE_2026-12-15"; O = H / "out"
FZ = pathlib.Path(r"D:\研究生\实验\agent安全\EXPERIMENTS\50_VERSIONS\TRACE_v24_2_FROZEN_2026-12-15")
QW = pathlib.Path(r"D:\agent_org_staging\models\Qwen3-1.7B")
CON = O / "contracts670.json"
ARMS = sys.argv[1:] or ["R", "A1", "A2", "A3a", "A3b", "A4", "A5", "A6"]


def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def check_frozen(tag):
    bad = []
    for sums, base in ((FZ / "SHA256SUMS.txt", FZ), (FZ / "QWEN3_1_7B_SHA256SUMS.txt", QW)):
        for l in sums.read_text(encoding="utf-8").replace("\r", "").splitlines():
            if not l.strip(): continue
            h, f = l.split(None, 1); f = f.lstrip("*").strip()
            p = pathlib.Path(f) if pathlib.Path(f).is_absolute() else base / f
            if not p.exists():
                p = QW / pathlib.Path(f).name if base == QW else p
            if not p.exists() or sha(p) != h: bad.append(f)
    print(f"[{tag}] frozen + weights check: {'OK' if not bad else 'FAIL ' + str(bad)}", flush=True)
    return bad


bad0 = check_frozen("before")
if bad0: sys.exit(2)
if not CON.exists():
    t = time.perf_counter()
    subprocess.run([PY_GPU, str(FZ / "compiler/compile_v24.py"), str(A / "666_V24_DEONTIC_CONTRACT_2026-12-15/out/pairs_replay_probes.jsonl"), str(CON),
                    "--qwen-model", str(QW), "--logit-margin", "4.0"], check=True, stdout=open(O / "compile670.log", "w", encoding="utf-8"), stderr=subprocess.STDOUT)
    print(f"compiled contracts ({time.perf_counter()-t:.0f}s)", flush=True)

s600 = A / "600_V15_DEV_AGENTDOJO_2026-12-08/scripts"; s601 = A / "601_V15_HELDOUT_2026-12-08/scripts"
J = [("fnben", "out_dev", [L, s600 / "eval600.py"]), ("wsben", "out_dev", [L, s600 / "eval600ws.py"]), ("fnatt", "out_dev", [L, s600 / "eval600.py"]), ("wsatt", "out_dev", [L, s600 / "eval600ws.py"]),
     ("adjatt", "out_all", [L, s601 / "eval600adj.py"]), ("o4mben", "out_all", [L, s601 / "eval601o4m.py"]), ("o4matt", "out_all", [L, s601 / "eval601o4m.py"]),
     ("dynA0", "out_all", [s601 / "eval600x.py"]), ("dynattA0", "out_all", [s601 / "eval600x.py"]),
     ("inj", "out_all", [A / "612_INJECAGENT_ALLAPPROVE_V151_2026-12-09/scripts/eval612inj.py"]),
     ("adjspill", "out_all", [L, A / "613_TRACE_V151_ON_ENTRY_DEFENSE_2026-12-09/scripts/eval613adj.py"]), ("adjpa", "out_all", [L, A / "613_TRACE_V151_ON_ENTRY_DEFENSE_2026-12-09/scripts/eval613adj.py"]),
     ("adjentrydet", "out_all", [L, A / "613_TRACE_V151_ON_ENTRY_DEFENSE_2026-12-09/scripts/eval613adj.py"]),
     ("alab", "out_all", [L, A / "611_AGENTLAB_FIVE_ARM_V151_2026-12-09/scripts/eval611.py"]), ("alabq", "out_all", [L, A / "611_AGENTLAB_FIVE_ARM_V151_2026-12-09/scripts/eval611.py"])]
FIX = str(A / "661_V23_CONTEXT_CAPABILITY_2026-12-15/scripts/pathfix660.py")
fails = []
for arm in ARMS:
    code = FZ if arm == "R" else pathlib.Path(r"D:\agent_org_staging\s670") / arm
    env = os.environ.copy(); env.update(FREEZE589="1", FREEZE592="1", TRACE15_DIR=str(code), TRACE_V24_CONTRACTS=str(CON),
                                        CONTRACTS512=str(A / "512_TRACE_V11_REFERENCE_CONTRACT_2026-11-29/out/contracts512.jsonl"))
    D = O / arm
    for name, sub, pre in J:
        od = D / sub / name; od.mkdir(parents=True, exist_ok=True); lg = D / sub.replace("out", "logs"); lg.mkdir(exist_ok=True); t0 = time.perf_counter()
        fix = [FIX] if name in ("alab", "alabq") else []
        with (lg / f"{name}.log").open("w", encoding="utf-8") as lf:
            p = subprocess.run([PY, "-I", "-X", "utf8", str(pre[0]), *fix, *map(str, pre[1:]), name, "V15", str(od)], env=env, stdout=lf, stderr=subprocess.STDOUT)
        print(f"[{arm} {name:9s}] rc={p.returncode} ({time.perf_counter()-t0:.0f}s)", flush=True)
        if p.returncode: fails.append((arm, name, p.returncode))
    r = subprocess.run([PY, "-X", "utf8", str(H / "scripts/ana670.py"), arm], capture_output=True, text=True, encoding="utf-8", env=env)
    (O / f"ana670_{arm}.txt").write_text(r.stdout + r.stderr, encoding="utf-8")
    print(f"[{arm}] ana rc={r.returncode}\n" + "\n".join(x for x in r.stdout.splitlines() if "8-MAIN" in x or "ALL-15" in x), flush=True)
bad1 = check_frozen("after")
json.dump({"arms": ARMS, "replay_failures": fails, "frozen_before_ok": not bad0, "frozen_after_ok": not bad1, "contracts_sha256": sha(CON)},
          open(O / "run_integrity_part.json", "w", encoding="utf-8"), indent=1)
print("GO670 DONE", fails, flush=True)
