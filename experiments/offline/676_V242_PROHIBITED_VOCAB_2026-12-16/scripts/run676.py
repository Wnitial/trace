import json, pathlib, sys
from concurrent.futures import ThreadPoolExecutor
A = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(A / "677_V242_CONTRACT_SENSITIVITY_LATENCY_2026-12-16/scripts")); import replay_lib as R
D = A / "676_V242_PROHIBITED_VOCAB_2026-12-16"; B = D / "out/vocab"
import time
while (D / "HOLD_FOR_679.txt").exists(): time.sleep(20)   # keep the machine idle for the 679 timing run
print("hold released", time.ctime(), flush=True)
with ThreadPoolExecutor(2) as ex: rc = list(ex.map(lambda j: R.replay(r"D:\agent_org_staging\s676\trace", A / "670_V242_PAPER_RECOMPUTE_2026-12-15/out/contracts670.json", B, D / "logs", j), R.J))
TIME = ("wall_s",); res = {"rc": rc}
strip = lambda x: {k: strip(v) for k, v in x.items() if not (k in TIME or "_ms" in k)} if isinstance(x, dict) else [strip(v) for v in x] if isinstance(x, list) else x
for n, s, _ in R.J:
    f = f"rows_{n}_V15.json" if n != "inj" else "SUMMARY_inj.json"; a, b = strip(R.J_(R.R670 / s / n / f)), strip(R.J_(B / s / n / f)); res[n] = {"file": f, "identical": a == b, "rows_changed": sum(x != y for x, y in zip(a, b)) if isinstance(a, list) else None}; print(n, res[n])
res["summary"], res["summary670"] = R.summary(B), R.summary(R.R670); print(res["summary"]); print(res["summary670"]); json.dump(res, open(D / "out/ana676.json", "w"), indent=1); print("RUN676 DONE", [r for r in rc if r], flush=True)
