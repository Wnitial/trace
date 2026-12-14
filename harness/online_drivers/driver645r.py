"""645: run all shards, at most N at once (resume-safe: every shard uses --resume)."""
import subprocess, pathlib, sys, time, concurrent.futures as cf
S = pathlib.Path(__file__).resolve().parent; N = int(sys.argv[1]) if len(sys.argv) > 1 else 10
names = (S / "launch_645r.txt").read_text(encoding="utf-8").split()
def run(n):
    t = time.time(); r = subprocess.run(["cmd.exe", "/c", str(S / (n + ".cmd"))], capture_output=True); return n, r.returncode, round(time.time() - t)
with cf.ThreadPoolExecutor(N) as ex:
    for x in ex.map(run, names): print(*x, flush=True)
print("ALL DONE", flush=True)
