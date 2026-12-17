import hashlib, json, os, pathlib, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import replay_lib as R
D = R.A / "677_V242_CONTRACT_SENSITIVITY_LATENCY_2026-12-16"; O = D / "out"; FZ = R.A.parent / "50_VERSIONS/TRACE_v24_2_FROZEN_2026-12-15"; PYG = r"D:\agent_org_staging\pfvenv_287\Scripts\python.exe"; E = {**os.environ, "PYTHONHASHSEED": "0", "PYTHONUTF8": "1"}
def frozen(): return all(hashlib.sha256((FZ / l.split(None, 1)[1].lstrip("*").strip()).read_bytes()).hexdigest() == l.split()[0] for l in (FZ / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines() if l.strip())
f0 = frozen(); print("frozen before", f0, flush=True)
for s in ("compile677", "score677"):
    with open(D / f"logs/{s}.log", "w", encoding="utf-8") as f: rc = subprocess.run([PYG, "-u", str(D / f"scripts/{s}.py")], env=E, stdout=f, stderr=subprocess.STDOUT).returncode
    print(s, "rc", rc, flush=True); print((D / f"logs/{s}.log").read_text(encoding="utf-8")[-2500:], flush=True)
    if rc and s == "compile677": sys.exit(1)
V = ("m2", "m6", "nolex", "lexonly", "m4")
with ThreadPoolExecutor(2) as ex: rc = list(ex.map(lambda x: R.replay(FZ, O / f"contracts_rep_{x[0]}.json", O / f"rep_{x[0]}", D / "logs", x[1]), [(v, j) for v in V for j in R.J]))
S = {"670_R": R.summary(R.R670), **{v: R.summary(O / f"rep_{v}") for v in V}}; json.dump(S, open(O / "replay677.json", "w"), indent=1)
for k, v in S.items(): print(k, v)
f1 = frozen(); json.dump({"replay_rc": rc, "frozen_before_ok": f0, "frozen_after_ok": f1}, open(D / "run_integrity.json", "w")); print("RUN677 DONE", [r for r in rc if r], f1, flush=True)
