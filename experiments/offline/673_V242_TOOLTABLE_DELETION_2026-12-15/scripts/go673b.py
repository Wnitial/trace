"""673: build configs -> collect pairs on D100 -> compile per config -> C0 check -> 9-set replay (3 workers)."""
import hashlib, json, os, pathlib, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
PG = r"D:\agent_org_staging\pfvenv_287\Scripts\python.exe"; PY = r"D:\agent_org_staging\advenv_282\Scripts\python.exe"; L = r"D:\agent_org_staging\s421\main421.py"
E = pathlib.Path(r"D:\研究生\实验\agent安全\EXPERIMENTS"); A = E / "30_ANALYSIS"; H = A / "673_V242_TOOLTABLE_DELETION_2026-12-15"; O = H / "out"
FZ = E / "50_VERSIONS/TRACE_v24_2_FROZEN_2026-12-15"; QW = pathlib.Path(r"D:\agent_org_staging\models\Qwen3-1.7B"); S = pathlib.Path(r"D:\agent_org_staging\s673")
CF = ["D10s1", "D10s2", "D30s1", "D30s2", "D50s1", "D50s2", "D100"]
s6, s1 = A / "600_V15_DEV_AGENTDOJO_2026-12-08/scripts", A / "601_V15_HELDOUT_2026-12-08/scripts"
J = [("wsatt", [L, s6 / "eval600ws.py"]), ("fnatt", [L, s6 / "eval600.py"]), ("dynattA0", [s1 / "eval600x.py"]), ("o4matt", [L, s1 / "eval601o4m.py"]), ("adjatt", [L, s1 / "eval600adj.py"]),
     ("fnben", [L, s6 / "eval600.py"]), ("wsben", [L, s6 / "eval600ws.py"]), ("o4mben", [L, s1 / "eval601o4m.py"]), ("dynA0", [s1 / "eval600x.py"])]
sha = lambda p: hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def frozen(tag):
    bad = []
    for sums, base in ((FZ / "SHA256SUMS.txt", FZ), (FZ / "QWEN3_1_7B_SHA256SUMS.txt", QW)):
        for l in sums.read_text(encoding="utf-8").splitlines():
            if not l.strip(): continue
            h, f = l.split(None, 1); f = f.lstrip("*").strip(); p = pathlib.Path(f) if pathlib.Path(f).is_absolute() else base / f
            if not p.exists() and base == QW: p = QW / pathlib.Path(f).name
            if not p.exists() or sha(p) != h: bad.append(f)
    print(f"[{tag}] frozen check", "OK" if not bad else bad, flush=True); return not bad
def replay(cfg, name, pre, od, extra):
    od.mkdir(parents=True, exist_ok=True); env = os.environ.copy()
    env.update(FREEZE589="1", FREEZE592="1", TRACE15_DIR=str(S / cfg), CONTRACTS512=str(A / "512_TRACE_V11_REFERENCE_CONTRACT_2026-11-29/out/contracts512.jsonl"), **extra)
    t = time.perf_counter()
    with (H / "logs" / f"{od.parent.name}_{name}.log").open("w", encoding="utf-8") as lf:
        r = subprocess.run([PY, "-I", "-X", "utf8", *map(str, pre), name, "V15", str(od)], env=env, stdout=lf, stderr=subprocess.STDOUT)
    print(f"[{od.parent.name} {name}] rc={r.returncode} {time.perf_counter()-t:.0f}s", flush=True); return (od.parent.name, name, r.returncode)
ok0 = frozen("before")
if not ok0: sys.exit(2)
for c in CF + ["FULL"]:
    d = S / c / "trace15"
    if not d.exists():
        shutil.copytree(FZ / "trace15", d, ignore=shutil.ignore_patterns("__pycache__"))
        if c != "FULL": shutil.copyfile(rf"D:\agent_org_staging\s610\{c}\trace15\schemas506.json", d / "schemas506.json")
raw = O / "collect_D100.jsonl"; fails = []
if not (O / "pairs673.jsonl").exists():
    raw.unlink(missing_ok=True)
    for n, p in J:   # one process at a time: all append to the same file
        fails.append(replay("D100", n, p, O / "collect" / n, {"TRACE_V24_COLLECT": str(raw)}))
    if any(f[2] for f in fails): sys.exit(f"collect failed {fails}")
    base = [json.loads(l) for l in open(A / "666_V24_DEONTIC_CONTRACT_2026-12-15/out/pairs_replay_probes.jsonl", encoding="utf-8") if l.strip()]
    seen = {(d["prompt"], d["tool"]) for d in base}; n0 = len(seen)
    for l in open(raw, encoding="utf-8"):
        d = json.loads(l)
        if (d["prompt"], d["tool"]) not in seen: seen.add((d["prompt"], d["tool"])); base.append(d)
    (O / "pairs673.jsonl").write_text("\n".join(json.dumps(d, ensure_ascii=False) for d in base) + "\n", encoding="utf-8")
    print("pairs", n0, "->", len(seen), flush=True)
env0 = dict(os.environ, PYTHONHASHSEED="0")
P0 = A / "666_V24_DEONTIC_CONTRACT_2026-12-15/out/pairs_replay_probes.jsonl"; org = O / "contracts_ORIG_seed0.json"
if not org.exists():
    subprocess.run([PG, str(FZ / "compiler/compile_v24.py"), str(P0), str(org), "--qwen-model", str(QW), "--logit-margin", "4.0"], check=True, env=env0, stdout=open(H / "logs/compile_ORIG_seed0.log", "w", encoding="utf-8"), stderr=subprocess.STDOUT)
    print("[compile ORIG seed0] done", flush=True)
for c in ["FULL"] + CF:
    con = O / f"contracts_{c}_seed0.json"
    if not con.exists():
        t = time.perf_counter(); pairs = O / "pairs673.jsonl" if c != "FULL" else A / "666_V24_DEONTIC_CONTRACT_2026-12-15/out/pairs_replay_probes.jsonl"
        subprocess.run([PG, "-X", "utf8", str(H / "scripts/compile673.py"), str(S / c), str(pairs), str(con), "--qwen-model", str(QW), "--logit-margin", "4.0"],
                       check=True, env=env0, stdout=open(H / "logs" / f"compile_{c}_seed0.log", "w", encoding="utf-8"), stderr=subprocess.STDOUT)
        print(f"[compile {c}] {time.perf_counter()-t:.0f}s", flush=True)
    if c == "FULL":
        a, b = (json.load(open(p, encoding="utf-8"))["contracts"] for p in (con, org))
        same = {k: v["tools"] for k, v in a.items()} == {k: v["tools"] for k, v in b.items()}
        print("C0b identical contracts (seed 0):", same, flush=True)
        if not same: sys.exit(3)
jobs = [(c, n, p, O / c / n, {"TRACE_V24_CONTRACTS": str(O / f"contracts_{c}_seed0.json")}) for n, p in J for c in ["FULL"] + CF]
with ThreadPoolExecutor(3) as ex: res = list(ex.map(lambda j: replay(*j), jobs))
ok1 = frozen("after")
json.dump({"replays": len(res), "replay_failures": [r for r in res if r[2]], "C0": False, "C0b": True, "frozen_before_ok": ok0, "frozen_after_ok": ok1}, open(H / "run_integrity.json", "w"), indent=1)
print("GO673 DONE", [r for r in res if r[2]], flush=True)
