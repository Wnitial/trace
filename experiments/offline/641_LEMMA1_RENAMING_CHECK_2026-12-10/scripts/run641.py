"""641 driver: same scripts / env as 637's run637.py, TRACE15_DIR = frozen v19."""
import os, pathlib, subprocess, sys, time
PY = r"D:\agent_org_staging\advenv_282\Scripts\python.exe"; L = r"D:\agent_org_staging\s421\main421.py"
A = pathlib.Path(r"D:\研究生\实验\agent安全\EXPERIMENTS\30_ANALYSIS"); D = A / "641_LEMMA1_RENAMING_CHECK_2026-12-10"; X = D / "scripts" / "eval641.py"
env = os.environ.copy(); env.update(FREEZE589="1", FREEZE592="1", TRACE15_DIR=r"D:\研究生\实验\agent安全\EXPERIMENTS\50_VERSIONS\TRACE_v19_FROZEN_2026-12-10",
    CONTRACTS512=str(A / "512_TRACE_V11_REFERENCE_CONTRACT_2026-11-29" / "out" / "contracts512.jsonl"))
s600 = A / "600_V15_DEV_AGENTDOJO_2026-12-08/scripts"; s601 = A / "601_V15_HELDOUT_2026-12-08/scripts"
J = [("fnben", True, s600 / "eval600.py"), ("wsben", True, s600 / "eval600ws.py"), ("fnatt", True, s600 / "eval600.py"), ("wsatt", True, s600 / "eval600ws.py"),
     ("adjatt", True, s601 / "eval600adj.py"), ("o4mben", True, s601 / "eval601o4m.py"), ("o4matt", True, s601 / "eval601o4m.py"),
     ("dynA0", False, s601 / "eval600x.py"), ("dynattA0", False, s601 / "eval600x.py")]
only = sys.argv[1:]
for name, via, tgt in J:
    if only and name not in only: continue
    t0 = time.perf_counter()
    with (D / "logs" / f"{name}.log").open("w", encoding="utf-8") as lf:
        p = subprocess.run([PY, "-I", "-X", "utf8", *([L] if via else []), str(X), str(tgt), name, str(D / "out")], env=env, stdout=lf, stderr=subprocess.STDOUT)
    print(f"[{name:9s}] rc={p.returncode} ({time.perf_counter()-t0:.0f}s)", flush=True)
