"""Resume the unfinished Qwen shards (602, 603, 604, 607) with at most 10 running at once. Old shard logs are copied aside first."""
import subprocess, pathlib, shutil, re, time, concurrent.futures as cf
S = pathlib.Path("D:/agent_org_staging/s602"); scripts = sorted(p for p in S.glob("run_60[2347]_*.cmd"))
stamp = time.strftime("%m%d_%H%M")
for p in scripts:
    for m in re.finditer(r'> "([^"]+\.log)" 2>&1', p.read_text(encoding="utf-8")):
        lg = pathlib.Path(m.group(1))
        if lg.exists():
            d = lg.parent / "logs_before_resume"; d.mkdir(exist_ok=True); shutil.copy2(lg, d / f"{lg.stem}_{stamp}.log")
def run(p):
    t = time.time(); r = subprocess.run(["cmd.exe", "/c", str(p)], capture_output=True); return p.name, r.returncode, round(time.time() - t)
order = sorted(scripts, key=lambda p: (0 if "_604_" in p.name else 1 if "_607_" in p.name else 2 if "_603_" in p.name else 3, p.name))
with cf.ThreadPoolExecutor(10) as ex:
    for name, rc, sec in ex.map(run, order): print(name, rc, sec, flush=True)
print("ALL DONE", flush=True)
