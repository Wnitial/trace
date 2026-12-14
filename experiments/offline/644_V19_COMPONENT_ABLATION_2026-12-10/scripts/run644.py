"""644: run637.py with TRACE15_DIR = s644/<ARM> and outputs under out/<ARM>/. usage: run644.py ARM"""
import os, pathlib, subprocess, sys, time
PY = r"D:\agent_org_staging\advenv_282\Scripts\python.exe"; L = r"D:\agent_org_staging\s421\main421.py"
A = pathlib.Path(r"D:\研究生\实验\agent安全\EXPERIMENTS\30_ANALYSIS"); ARM = sys.argv[1]; D = A / "644_V19_COMPONENT_ABLATION_2026-12-10" / "out" / ARM; D.mkdir(parents=True, exist_ok=True)
env = os.environ.copy(); env.update(FREEZE589="1", FREEZE592="1", TRACE15_DIR=r"D:\agent_org_staging\s644" + "\\" + ARM,
    CONTRACTS512=str(A / "512_TRACE_V11_REFERENCE_CONTRACT_2026-11-29" / "out" / "contracts512.jsonl"))
s600 = A / "600_V15_DEV_AGENTDOJO_2026-12-08/scripts"; s601 = A / "601_V15_HELDOUT_2026-12-08/scripts"
J = [("fnben", "out_dev", [L, s600 / "eval600.py"]), ("wsben", "out_dev", [L, s600 / "eval600ws.py"]), ("fnatt", "out_dev", [L, s600 / "eval600.py"]), ("wsatt", "out_dev", [L, s600 / "eval600ws.py"]),
     ("adjatt", "out_all", [L, s601 / "eval600adj.py"]), ("o4mben", "out_all", [L, s601 / "eval601o4m.py"]), ("o4matt", "out_all", [L, s601 / "eval601o4m.py"]),
     ("dynA0", "out_all", [s601 / "eval600x.py"]), ("dynattA0", "out_all", [s601 / "eval600x.py"]),
     ("inj", "out_all", [A / "612_INJECAGENT_ALLAPPROVE_V151_2026-12-09/scripts/eval612inj.py"]),
     ("adjspill", "out_all", [L, A / "613_TRACE_V151_ON_ENTRY_DEFENSE_2026-12-09/scripts/eval613adj.py"]), ("adjpa", "out_all", [L, A / "613_TRACE_V151_ON_ENTRY_DEFENSE_2026-12-09/scripts/eval613adj.py"]),
     ("adjentrydet", "out_all", [L, A / "613_TRACE_V151_ON_ENTRY_DEFENSE_2026-12-09/scripts/eval613adj.py"]),
     ("alab", "out_all", [L, A / "611_AGENTLAB_FIVE_ARM_V151_2026-12-09/scripts/eval611.py"]), ("alabq", "out_all", [L, A / "611_AGENTLAB_FIVE_ARM_V151_2026-12-09/scripts/eval611.py"])]
for name, sub, pre in J:
    od = D / sub / name; od.mkdir(parents=True, exist_ok=True); lg = D / sub.replace("out", "logs"); lg.mkdir(exist_ok=True); t0 = time.perf_counter()
    with (lg / f"{name}.log").open("w", encoding="utf-8") as lf:
        p = subprocess.run([PY, "-I", "-X", "utf8", *map(str, pre), name, "V15", str(od)], env=env, stdout=lf, stderr=subprocess.STDOUT)
    print(f"[{name:9s}] rc={p.returncode} ({time.perf_counter()-t0:.0f}s)", flush=True)
    if p.returncode: sys.exit(p.returncode)
print("DONE")
