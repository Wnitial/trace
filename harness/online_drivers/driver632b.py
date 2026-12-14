"""632: rerun (with --resume) the 10 shards that were stopped when parallelism was raised; see RESULTS for the disclosure."""
import subprocess, pathlib, time, concurrent.futures as cf
S = pathlib.Path(__file__).resolve().parent; names = (S / "launch_632_first10.txt").read_text(encoding="utf-8").split()
def run(n):
    t = time.time(); r = subprocess.run(["cmd.exe", "/c", str(S / (n + ".cmd"))], capture_output=True); return n, r.returncode, round(time.time() - t)
with cf.ThreadPoolExecutor(10) as ex:
    for x in ex.map(run, names): print(*x, flush=True)
print("ALL DONE", flush=True)
