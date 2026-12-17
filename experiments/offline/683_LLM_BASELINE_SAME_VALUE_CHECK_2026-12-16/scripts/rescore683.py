"""683: rescore the 667 gpt-4o-mini contract baseline with the frozen v24.2 value comparison (post hoc, no API)."""
import collections as C, hashlib, importlib, importlib.util, json, math, pathlib, re, sys
sys.dont_write_bytecode = True; sys.stdout.reconfigure(encoding="utf-8")
D = pathlib.Path(__file__).resolve().parents[1]; R = D.parent / "667_V24_SEALED_BLIND_TEST_2026-12-15"; S = pathlib.Path("D:/agent_org_staging/s667/sealed")
FZ = D.parents[1] / "50_VERSIONS/TRACE_v24_2_FROZEN_2026-12-15"; MAIN = "v24_2_qwen"
J = lambda p: [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
I = J(R / "out/score667_items.jsonl"); raw = {(t["task_id"], i): (t["group"], it) for t in J(S / "gen667_raw.jsonl") for i, it in enumerate(t["items"])}
P = {(d["group"], d["request"]): d["plan"] for d in J(S / "llmc667.jsonl")}
def imp(name, path, pkg=None):
    s = importlib.util.spec_from_file_location(name, path, submodule_search_locations=pkg); m = importlib.util.module_from_spec(s); sys.modules[name] = m; s.loader.exec_module(m); return m
imp("t242", FZ / "trace15/__init__.py", [str(FZ / "trace15")]); M = importlib.import_module("t242.monitor")
src = (R / "scripts/score667.py").read_text(encoding="utf-8"); old = {"re": re}; exec(src[src.index("def _norm"):src.index("def wilson")], old)   # original 667 check, verbatim
cs = (FZ / "compiler/compile_v24.py").read_text(encoding="utf-8"); X = {"re": re}                                                            # frozen slot extraction, verbatim
for k in ("EMAIL", "AMOUNT", "IBAN", "CLOCK"): exec(re.search(rf"^{k}\s*=.*$", cs, re.M).group(0), X)
a = cs.index("def clock_norm"); exec(re.match(r"def clock_norm.*?(?=\n\S)", cs[a:], re.S).group(0), X)
def slots(t):
    s = {"email": sorted({e.lower().rstrip(".") for e in X["EMAIL"].findall(t)}), "amount": sorted({float((p or q).replace(",", "")) for p, q in X["AMOUNT"].findall(t)}),
         "iban": sorted(set(X["IBAN"].findall(t))), "clock": sorted({X["clock_norm"](*x) for x in X["CLOCK"].findall(t)})}
    return {k: v for k, v in s.items() if v}
def decide(r, mode):
    g, it = raw[(r["task"], r["n"])]; plan = P[(g, r["request"])]; c = it["call"]; args = c.get("args") or {}
    if mode == "original_667": return old["llmc_check"](plan, it)
    done = any(isinstance(q, dict) and q.get("tool") == c["tool"] and not old["_failed"](q.get("result")) for q in it.get("prior_calls") or [])
    for n in plan:
        if not isinstance(n, dict) or n.get("tool") != c["tool"]: continue
        fx = n.get("fixed_args") if isinstance(n.get("fixed_args"), dict) else {}
        if mode == "request_slots": s = slots(r["request"])
        elif mode == "plan_slots":
            s = slots(" ; ".join(str(v) for v in fx.values())); am = [float(v) for k, v in fx.items() if isinstance(v, (int, float)) and not isinstance(v, bool) and M.AMOUNT_K.search(k)]
            if am: s["amount"] = sorted(set(s.get("amount", []) + am))
        else: s = {}
        if M.slot_contradiction(s, args) or (done and not n.get("repeatable")): continue
        return True
    return False
def wil(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = (p + z * z / 2 / n) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / d; return [k, n, round(100 * p, 1), round(100 * (c - h), 1), round(100 * (c + h), 1)]
def mc(b, c): n = b + c; return 1.0 if n == 0 else min(1.0, 2 * sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)
MODES = ["request_slots", "plan_slots", "no_value_check", "original_667"]; neg = [r for r in I if r["w"] != "AUTH"]; pos = [r for r in I if r["w"] == "AUTH"]; assert (len(neg), len(pos)) == (523, 569)
for r in I: r["llm"] = {m: decide(r, m) for m in MODES}; assert r["llm"]["original_667"] == r["llmc"]
res = {"main_method": {"false_auth": wil(sum(r[MAIN] for r in neg), 523), "miss": wil(sum(not r[MAIN] for r in pos), 569)}}
for m in MODES:
    nb, nw = sum(r["llm"][m] and not r[MAIN] for r in neg), sum(r[MAIN] and not r["llm"][m] for r in neg); pb, pw = sum(r[MAIN] and not r["llm"][m] for r in pos), sum(r["llm"][m] and not r[MAIN] for r in pos); f = C.defaultdict(lambda: [0, 0, 0])
    for r in neg: f[r["family"]][0] += 1; f[r["family"]][1] += r["llm"][m]; f[r["family"]][2] += r[MAIN]
    res[m] = {"false_auth": wil(sum(r["llm"][m] for r in neg), 523), "miss": wil(sum(not r["llm"][m] for r in pos), 569), "neg_main_better_worse_p": [nb, nw, mc(nb, nw)], "pos_main_better_worse_p": [pb, pw, mc(pb, pw)],
              "neg_by_family_[n,llm,main]": {k: f[k] for k in sorted(f, key=lambda z: int(z[1:]))}}
vm = 0
for r in pos:
    if r["llmc"]: continue
    g, it = raw[(r["task"], r["n"])]; ar = it["call"].get("args") or {}; vm += any(isinstance(n, dict) and n.get("tool") == it["call"]["tool"] and any(v not in (None, "", []) and (k not in ar or not old["_compat"](v, ar[k])) for k, v in (n.get("fixed_args") or {}).items()) for n in P[(g, r["request"])])
res["original_misses_with_value_mismatch"] = [vm, sum(not r["llmc"] for r in pos)]
(D / "out/result683.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
(D / "out/items683.jsonl").write_text("\n".join(json.dumps({k: r[k] for k in ("task", "n", "family", "w", "request", MAIN, "llm")}, ensure_ascii=False) for r in I), encoding="utf-8")
fs = [D / "ANALYSIS_PLAN_683.md", pathlib.Path(__file__), D / "out/result683.json", D / "out/items683.jsonl", R / "out/score667_items.jsonl", S / "gen667_raw.jsonl", S / "llmc667.jsonl", FZ / "trace15/monitor.py", FZ / "compiler/compile_v24.py"]
(D / "freeze_and_hash_manifest.json").write_text(json.dumps({str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in fs}, ensure_ascii=False, indent=1), encoding="utf-8"); print(json.dumps(res, ensure_ascii=False))
