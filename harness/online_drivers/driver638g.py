"""631: run the 9 gpt-4o-mini shards (resume-safe)."""
import subprocess, pathlib, time, concurrent.futures as cf
S = pathlib.Path(__file__).resolve().parent; names = (S / "launch_638g.txt").read_text(encoding="utf-8").split()
def run(n):
    time.sleep(10 * min(names.index(n), 9))   # conda run collides on its temp file when several start at once
    t = time.time(); r = subprocess.run(["cmd.exe", "/c", str(S / (n + ".cmd"))], capture_output=True); return n, r.returncode, round(time.time() - t)
with cf.ThreadPoolExecutor(10) as ex:
    for x in ex.map(run, names): print(*x, flush=True)
print("ALL DONE", flush=True)
