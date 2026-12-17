"""677 (GPU): C latency, then variant contracts for the sealed pairs (A) and the replay pairs (B). Frozen compiler imported, never edited."""
import importlib.util, json, pathlib, statistics as st, sys, time
import ctypes
k32 = ctypes.windll.kernel32; k32.GetCurrentProcess.restype = ctypes.c_void_p; k32.SetProcessAffinityMask.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
assert k32.SetProcessAffinityMask(k32.GetCurrentProcess(), 0xFFFF)   # supplement 1: performance cores (logical 0-15 of the i9-14900HX)
import torch
torch.cuda.set_per_process_memory_fraction(0.75)   # supplement 1: keep the CUDA cache out of system memory
A = pathlib.Path(__file__).resolve().parents[2]; O = A / "677_V242_CONTRACT_SENSITIVITY_LATENCY_2026-12-16/out"; FZ = A.parent / "50_VERSIONS/TRACE_v24_2_FROZEN_2026-12-15"
sp = importlib.util.spec_from_file_location("cv242", FZ / "compiler/compile_v24.py"); CV = importlib.util.module_from_spec(sp); sp.loader.exec_module(CV)
import spacy   # found through the pylib path the frozen compiler appends
nlp = spacy.load("en_core_web_sm"); tab = CV.load_tables(); Q = CV.QwenListwiseGrounder(tab, r"D:\agent_org_staging\models\Qwen3-1.7B", logit_margin=4.0, none_margin=0.0, use_lex=True)
class LexOnly:
    def score(self, pairs): pass
    def grounds(self, tool, text): return False, bool(tab.intent(tool, text.casefold()))
    def mentions(self, tool, text): return bool(tab.intent(tool, text.casefold()))
def pairs(p):
    d = {}
    for l in open(p, encoding="utf-8"):
        if l.strip(): x = json.loads(l); d.setdefault(x["prompt"], set()).add(x["tool"])
    return {k: sorted(v) for k, v in d.items()}
REP = pairs(A / "666_V24_DEONTIC_CONTRACT_2026-12-15/out/pairs_replay_probes.jsonl"); SEA = pairs(A / "667_V24_SEALED_BLIND_TEST_2026-12-15/out/pairs667.jsonl")
# C: whole connected suite, one request at a time, cold cache
J = []
for p, ts in REP.items():
    cov = {s: sum(t in CV.MAN[s] for t in ts) for s in CV.MAN}; s = max(sorted(cov), key=lambda k: cov[k])
    if cov[s]: J.append((p, s, sorted(t for t in CV.MAN[s] if tab.kind(t) != "read")))
for p, s, ts in J[:5]: CV.compile_prompt(p, ts, nlp, Q, tab)
T = {i: [] for i in range(len(J))}
for k in range(3):
    for i, (p, s, ts) in enumerate(J):
        Q.suite_cache.clear(); torch.cuda.synchronize(); t = time.perf_counter(); out, cl = CV.compile_prompt(p, ts, nlp, Q, tab); torch.cuda.synchronize(); T[i].append(time.perf_counter() - t)
    print("latency pass", k + 1, round(sum(x[-1] for x in T.values()), 1), "s", flush=True)
def q(v, f): v = sorted(v); return v[min(len(v) - 1, max(0, -(-int(f * 100) * len(v) // 100) - 1))]
lat = {"gpu": torch.cuda.get_device_name(0), "rows": [{"suite": s, "tools": len(ts), "chars": len(p), "median_s": st.median(T[i])} for i, (p, s, ts) in enumerate(J)]}
for g, f in (("AgentDojo+AgentDyn", lambda s: ":" not in s), ("InjecAgent", lambda s: ":" in s)):
    v = [r["median_s"] for r in lat["rows"] if f(r["suite"])]
    if v: lat[g] = {"n": len(v), "median_s": st.median(v), "mean_s": st.mean(v), "p95_s": q(v, .95), "max_s": max(v)}; print(g, lat[g], flush=True)
json.dump(lat, open(O / "latency677.json", "w", encoding="utf-8"), indent=1)
def dump(name, D, G):
    json.dump({"contracts": {CV.phash(p): {"prompt": p, "tools": CV.compile_prompt(p, ts, nlp, G, tab)[0]} for p, ts in D.items()}}, open(O / f"contracts_{name}.json", "w", encoding="utf-8"), ensure_ascii=False); print("contracts", name, flush=True)
Q.suite_cache.clear()
for tag, D, M in (("rep", REP, (4.0, 2.0, 6.0)), ("sea", SEA, (4.0, 2.0, 3.0, 5.0, 6.0))):
    t = time.perf_counter()
    for m in M: Q.logit_margin, Q.use_lex = m, True; dump(f"{tag}_m{int(m)}", D, Q)
    Q.logit_margin, Q.use_lex = 4.0, False; dump(f"{tag}_nolex", D, Q); dump(f"{tag}_lexonly", D, LexOnly()); print(tag, f"{time.perf_counter()-t:.0f}s", flush=True)
print("COMPILE677 DONE", flush=True)
