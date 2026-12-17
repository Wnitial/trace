"""Wait until 679 has finished (its log has the DONE line, or the HOLD file was deleted) and MIN GB of memory is free twice, 30 s apart."""
import ctypes, pathlib, sys, time
class M(ctypes.Structure): _fields_ = [("l", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in ("tp", "ap", "tpf", "apf", "tv", "av", "ae")]
def free():
    m = M(); m.l = ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.ap / 2**30
A = pathlib.Path(__file__).resolve().parents[2]; hold = A / "676_V242_PROHIBITED_VOCAB_2026-12-16/HOLD_FOR_679.txt"; log = A / "679_V242_LATENCY_PINNED_2026-12-16/out/go679.log"
need = float(sys.argv[1]); ok = 0
while ok < 2:
    done = not hold.exists() or "GO679 DONE" in log.read_text(encoding="utf-8", errors="replace")
    ok = ok + 1 if done and free() >= need else 0; time.sleep(30)
if hold.exists(): hold.unlink()
print(f"start, {free():.1f} GB free, {time.ctime()}", flush=True)
