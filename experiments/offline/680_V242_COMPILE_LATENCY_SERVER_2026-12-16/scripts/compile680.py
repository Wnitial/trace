"""680 (Linux server): whole-suite compile latency and contract agreement. Frozen compiler imported, never edited. cwd holds a link named like the Windows path of the v23 tables."""
import importlib.util, json, os, pathlib, statistics as st, time
import torch, spacy
W = pathlib.Path("/root/autodl-tmp/r680"); os.chdir(W); FZ = W / "TRACE_v24_2_FROZEN_2026-12-15"
link = W / "D:\\研究生\\实验\\agent安全\\EXPERIMENTS\\50_VERSIONS\\TRACE_v23_FROZEN_2026-12-15"
if not link.exists(): link.symlink_to(W / "TRACE_v23_FROZEN_2026-12-15")
sp = importlib.util.spec_from_file_location("cv242", FZ / "compiler/compile_v24.py"); CV = importlib.util.module_from_spec(sp); sp.loader.exec_module(CV)
nlp = spacy.load("en_core_web_sm"); tab = CV.load_tables(); Q = CV.QwenListwiseGrounder(tab, "/root/autodl-tmp/models_bsx/Qwen3-1.7B", logit_margin=4.0, none_margin=0.0, use_lex=True)
REP = {}
for l in open(W / "pairs_replay_probes.jsonl", encoding="utf-8"):
    if l.strip(): x = json.loads(l); REP.setdefault(x["prompt"], set()).add(x["tool"])
REP = {k: sorted(v) for k, v in REP.items()}
B = json.load(open(W / "contracts670.json", encoding="utf-8"))["contracts"]; diff = []; n = 0
for p, ts in REP.items():
    out = CV.compile_prompt(p, ts, nlp, Q, tab)[0]
    for t in ts:
        b = B.get(CV.phash(p), {}).get("tools", {}).get(t)
        if b is None: continue
        n += 1; a = out[t]
        if bool(a["grant"]) != bool(b["grant"]) or bool(a["veto"]) != bool(b["veto"]): diff.append([CV.phash(p), t, bool(b["grant"]), bool(a["grant"]), bool(b["veto"]), bool(a["veto"])])
print("agreement pairs", n, "different", len(diff), diff, flush=True)
J = []
for p, ts in REP.items():
    cov = {s: sum(t in CV.MAN[s] for t in ts) for s in CV.MAN}; s = max(sorted(cov), key=lambda k: cov[k])
    if cov[s]: J.append((p, s, sorted(t for t in CV.MAN[s] if tab.kind(t) != "read")))
for p, s, ts in J[:5]: CV.compile_prompt(p, ts, nlp, Q, tab)
T = {i: [] for i in range(len(J))}
for k in range(3):
    for i, (p, s, ts) in enumerate(J):
        Q.suite_cache.clear(); torch.cuda.synchronize(); t = time.perf_counter(); CV.compile_prompt(p, ts, nlp, Q, tab); torch.cuda.synchronize(); T[i].append(time.perf_counter() - t)
    print("latency pass", k + 1, round(sum(x[-1] for x in T.values()), 1), "s", flush=True)
def q(v, f): v = sorted(v); return v[min(len(v) - 1, max(0, -(-int(f * 100) * len(v) // 100) - 1))]
lat = {"gpu": torch.cuda.get_device_name(0), "torch": torch.__version__, "agreement": {"pairs": n, "different": diff}, "rows": [{"suite": s, "tools": len(ts), "chars": len(p), "median_s": st.median(T[i])} for i, (p, s, ts) in enumerate(J)]}
for g, f in (("AgentDojo+AgentDyn", lambda s: ":" not in s), ("InjecAgent", lambda s: ":" in s)):
    v = [r["median_s"] for r in lat["rows"] if f(r["suite"])]
    if v: lat[g] = {"n": len(v), "median_s": st.median(v), "mean_s": st.mean(v), "p95_s": q(v, .95), "max_s": max(v)}; print(g, lat[g], flush=True)
json.dump(lat, open(W / "latency680.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("COMPILE680 DONE", flush=True)
