"""640 driver: 18 shards, N parallel, starts serialized >= 15 s apart (conda run temp-file collisions)."""
import subprocess, pathlib, time, threading, concurrent.futures as cf
S = pathlib.Path(__file__).resolve().parent; names = (S / "launch_672.txt").read_text(encoding="utf-8").split()
lock = threading.Lock(); last = [0.0]
def run(n):
    with lock:
        w = last[0] + 3 - time.time()
        if w > 0: time.sleep(w)
        last[0] = time.time()
        p = subprocess.Popen(["cmd.exe", "/c", str(S / (n + ".cmd"))], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t = time.time(); rc = p.wait(); return n, rc, round(time.time() - t)
with cf.ThreadPoolExecutor(int(__import__("sys").argv[1])) as ex:
    for x in ex.map(run, names): print(*x, flush=True)
print("ALL DONE", flush=True)
