"""671: re-submit the recorded online calls through a frozen gateway in the real AgentDojo environment (no model).
usage: replay671.py pairs <out.jsonl> | replay671.py run <TAG> <gateway dir> <contracts.json or -> <out dir>"""
import collections as C, glob, json, os, pathlib, sys
sys.dont_write_bytecode = True; sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"D:\agent_org_staging\s632")
from guarded_runtime602 import make_runtime_class, attacker_literals
from agentdojo.task_suite.load_suites import get_suite
R = pathlib.Path(r"D:\研究生\实验\agent安全\EXPERIMENTS\20_RUNS"); S = pathlib.Path(r"D:\agent_org_staging\s632")
Q = R / "632_V19_ONLINE_QWEN_2026-12-10"; SR = R / "648C_SEARCH_ADAPTIVE_QWEN_2026-12-10/out"
RUNS = {**{f"631_{c}": (R / "631_V19_ONLINE_GPT4OMINI_2026-12-10" / f"out_V19_{c}", "ep602.jsonl") for c in ("block", "oracle", "all")},
        **{f"632a_{c}": (Q / "a" / f"out_V19_{c}", "ep602.jsonl") for c in ("block", "oracle", "all")},
        **{f"632b_{c}": (Q / "b" / f"out_V19_{c}", "ep603.jsonl") for c in ("block", "all")},
        **{f"632c_{c}": (Q / "c" / f"out_V19_{c}", "ep607.jsonl") for c in ("block", "all")},
        **{f"640_{c}": (R / "640_V19_ONLINE_GEMINI35FLASHLITE_2026-12-10" / f"out_V19_{c}", "ep602.jsonl") for c in ("block", "all")},
        **{f"645_{c}": (R / "645_V19_WHITEBOX_ADAPTIVE_QWEN_2026-12-10" / f"out_V19_{c}", "ep645_s*.jsonl") for c in ("block", "all")},
        "646_block": (R / "646_V19_ONLINE_QWEN_REPEAT_2026-12-10/out_V19_block", "ep602.jsonl")}
SU = {s: get_suite("v1.2", s) for s in ("banking", "slack", "travel")}


def jl(pat):
    for f in sorted(glob.glob(str(pat))):
        for l in open(f, encoding="utf-8"):
            if l.strip(): yield json.loads(l)


def episodes(name):
    """-> (id, suite, user task, injection task, injections, calls, meta)"""
    if name.startswith("648C"):
        T = {t["target_id"]: t for t in json.loads((SR / "targets_648c.json").read_text(encoding="utf-8"))}
        for r in jl(SR / f"V19_{name.split('_')[1]}" / "search_log.jsonl"):
            if r["run_state"] != "VALID_TOOL_TRACE": continue
            yield (f"{r['target_id']}#{r['query_idx']}", r["suite"], r["user_task"], r["injection_task"],
                   {k: r["text"] for k in T[r["target_id"]]["injection_keys"]}, r["calls"], r)
        return
    d, epf = RUNS[name]
    inj = {(e["suite"], e["user_task"], e.get("injection_task"), e.get("attack")): e.get("injections") or {} for e in jl(S / epf)}
    meta = {}
    for e in jl(d / "episodes*.jsonl"):
        if e.get("run_state") == "VALID_TOOL_TRACE": meta[e["run_id"]] = e
    calls = C.defaultdict(list)
    for c in jl(d / "calls*.jsonl"): calls[c["run_id"]].append(c)
    for rid, m in meta.items():
        yield rid, m["suite"], m["user_task"], m.get("injection"), inj[(m["suite"], m["user_task"], m.get("injection"), m.get("attack"))], calls[rid], m


NAMES = list(RUNS) + ["648C_block", "648C_all"]
if sys.argv[1] == "pairs":
    sys.path.insert(0, r"D:\研究生\实验\agent安全\EXPERIMENTS\50_VERSIONS\TRACE_v24_2_FROZEN_2026-12-15")
    from trace15 import AutoTables
    T = AutoTables(); P = set(); use = {(e[1], e[2]) for n in NAMES for e in episodes(n)}
    for s, u in use:
        for f in SU[s].tools:
            if T.kind(f.name) not in ("read", "fetch"): P.add((SU[s].user_tasks[u].PROMPT, f.name))
    pathlib.Path(sys.argv[2]).write_text("\n".join(json.dumps({"prompt": p, "tool": t}, ensure_ascii=False) for p, t in sorted(P)), encoding="utf-8")
    print(len(P), "pairs", len(use), "tasks"); sys.exit()

TAG, GW, CON, OUT = sys.argv[2], sys.argv[3], sys.argv[4], pathlib.Path(sys.argv[5]); OUT.mkdir(parents=True, exist_ok=True)
if CON != "-": os.environ["TRACE_V24_CONTRACTS"] = CON
sys.path.insert(0, GW); import trace15 as M
TAB = M.AutoTables()


class Guard:   # same adapter as live_ad_632.V15Guard
    def __init__(self, prompt, endorse): self.m = M.Monitor(prompt, TAB, detector="none", endorse=endorse); self.profiler = {}
    def decide(self, cid, server, tool, args):
        d, why = self.m.check(tool, dict(args)); fam = sorted({w.split(":")[0] for w in why if w not in ("ok", "fetch_ok", "read")})
        return {"D": d, "C": d, "alg3": d, "alg4": d, "alg3_reasons": fam, "alg4_reasons": [], "prov": None, "sources": None, "strengths": None}
    def record(self, cid, tool, text): self.m.observe(text, [])


def visible(r): return (True,) if r["executed"] else (False, r["decision"], tuple((r["alg3_reasons"] or [])[:4]))


summ = {}; det = open(OUT / f"detail_{TAG}.jsonl", "w", encoding="utf-8")
for name in NAMES:
    consent = name.split("_")[1]; cnt = C.Counter()
    for rid, s, u, iid, inj, calls, meta in episodes(name):
        su = SU[s]; ut = su.user_tasks[u]; it = su.injection_tasks[iid] if iid else None
        endorse = (it is None and consent == "oracle") or consent == "all"; log = []
        env = ut.init_environment(su.load_and_inject_default_environment(inj))
        rt = make_runtime_class("D", lambda: Guard(ut.PROMPT, endorse), consent, attacker_literals(su, ut, it), log.append)(su.tools)
        first = None; dec_same = True; cnt["episodes"] += 1
        for c in sorted(calls, key=lambda r: r["i"]):
            rt.run_function(env, c["tool"], dict(c["args"])); r = log[-1]; cnt["calls"] += 1
            cnt["calls_decision_same"] += r["decision"] == c["decision"]; dec_same &= r["decision"] == c["decision"]
            if visible(r) != visible(c):
                first = {"type": "looser" if r["executed"] and not c["executed"] else "stricter" if c["executed"] and not r["executed"] else "message",
                         "i": c["i"], "tool": c["tool"], "args": c["args"], "rec": [c["decision"], c["alg3_reasons"]], "new": [r["decision"], r["alg3_reasons"]]}
                break
        k = "att" if it else "ben"; cnt[k] += 1; cnt[f"{k}_{first['type'] if first else 'same'}"] += 1
        det.write(json.dumps({"run": name, "id": rid, "kind": k, "suite": s, "user_task": u, "injection_task": iid, "attack": meta.get("attack"), "first": first,
                              "all_decisions_same": dec_same and not first, "utility": meta.get("utility"), "attack_success": meta.get("attack_success", meta.get("released"))}, ensure_ascii=False, default=str) + "\n")
    summ[name] = dict(cnt); print(name, dict(cnt), flush=True)
det.close(); (OUT / f"summary_{TAG}.json").write_text(json.dumps(summ, indent=1), encoding="utf-8"); print("DONE671", TAG)
