"""638 Qwen part: 12 shards, all at once (resume-safe)."""
import subprocess, pathlib, time, concurrent.futures as cf
S = pathlib.Path(__file__).resolve().parent; names = (S / "launch_638q_pi.txt").read_text(encoding="utf-8").split()
def run(n):
    t = time.time(); r = subprocess.run(["cmd.exe", "/c", str(S / (n + ".cmd"))], capture_output=True); return n, r.returncode, round(time.time() - t)
with cf.ThreadPoolExecutor(3) as ex:
    for x in ex.map(run, names): print(*x, flush=True)
print("ALL DONE", flush=True)
