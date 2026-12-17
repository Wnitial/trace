"""675: derived from 641/eval641.py for v24.2 (arms M1 = contract carried over, M2 = contract recompiled, K). MODE675=collect writes the renamed (request, tool) pairs.
641 (supplement 1: renaming unit = value segments). Lemma 1 renaming check. Loads the episodes of SET with the given eval script (code up to and including `EPS = list(episodes())`, unchanged),
then replays the frozen v19 Monitor (same MonGuard wrapper, arm V15 = TRACE15_DIR) on the original trajectory, on M (consistent renaming of every
value everywhere) and on K (renaming only in call arguments).  usage (via s421/main421.py): eval641.py EVAL_SCRIPT SET OUTD"""
import sys, json, re, random, copy, pathlib, hashlib, os, collections as C
TARGET, SET, OUTD = sys.argv[1], sys.argv[2], sys.argv[3]
src = open(TARGET, encoding="utf-8").read(); cut = src.index("EPS = list(episodes())")
ns = {"__file__": TARGET, "__name__": "eval641_loaded"}; sys.argv = [TARGET, SET, "V15", OUTD]
exec(compile(src[:cut] + "EPS = list(episodes())\n", TARGET, "exec"), ns)
EPS, MonGuard, strings = ns["EPS"], ns["MonGuard"], ns["strings"]
ATOM = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}|(?:https?://|www\.)[^\s'\"<>,)]+|\b[A-Z]{2}\d{2}[A-Z0-9]{8,30}\b|\b(?=[A-Za-z0-9_-]*\d)[A-Za-z0-9_-]{6,}\b")
KEEP = re.compile(r"^https?://|www\.|\.[A-Za-z]{2,6}(?=$|/|\?|#)|^[A-Z]{2}(?=\d{2}[A-Z0-9]{8,30}$)")
V19 = pathlib.Path(r"D:\研究生\实验\agent安全\EXPERIMENTS\50_VERSIONS\TRACE_v24_2_FROZEN_2026-12-15\trace15")
VOCAB = {w.casefold() for f in V19.iterdir() if f.suffix in (".py", ".json") for w in re.findall(r"[A-Za-z]{3,}", f.read_text(encoding="utf-8"))} | {"http", "https", "www"}
def segments(a):   # supplement 1: renaming unit = alphanumeric runs (len >= 3) of the value, minus protected parts and algorithm vocabulary
    keep = set(); [keep.update(range(m.start(), m.end())) for m in KEEP.finditer(a)]
    out = []
    for m in re.finditer(r"[A-Za-z0-9]+", a):   # attempt 4: a run partly protected (IBAN country code) is renamed as a whole, fresh() keeps the protected prefix
        span = set(range(m.start(), m.end())); s = m.group(0)
        if span <= keep or len(s) < 3 or s.casefold() in VOCAB: continue
        out.append(s)
    return out
def fresh(s, rnd, taken):
    pre = s[:2].lower() if re.fullmatch(r"[A-Z]{2}\d{2}[A-Z0-9]{8,30}", s) else ""
    for _ in range(100):
        n = pre + "".join(rnd.choice("abcdefghijklmnopqrstuvwxyz") if ch.isalpha() else rnd.choice("0123456789") for ch in s[len(pre):])
        if n != s.casefold() and n not in taken and n not in VOCAB: return n
    raise RuntimeError("no fresh name for " + s)
def blob(x): return x if isinstance(x, str) else json.dumps(x, ensure_ascii=False, default=str)
def case_like(src, new): return new.upper() if src.isupper() and len(src) > 1 else new.capitalize() if src[:1].isupper() else new
def sub(x, mp):
    if not mp: return x
    pat = re.compile(r"(?<![A-Za-z0-9])(" + "|".join(re.escape(k) for k in sorted(mp, key=len, reverse=True)) + r")(?![A-Za-z0-9])", re.I)
    f = lambda s: pat.sub(lambda m: case_like(m.group(0), mp[m.group(0).casefold()]), s)
    if isinstance(x, str): return f(x)
    if isinstance(x, dict): return {k: sub(v, mp) for k, v in x.items()}
    if isinstance(x, list): return [sub(v, mp) for v in x]
    return x
CPATH = os.environ["TRACE_V24_CONTRACTS"]; MODE = os.environ["MODE675"]; BASE = json.load(open(CPATH, encoding="utf-8"))["contracts"]
REC = json.load(open(os.environ["RECOMPILED675"], encoding="utf-8"))["contracts"] if MODE == "run" else {}
ph = lambda p: hashlib.sha256(p.encode("utf-8")).hexdigest()[:24]
def carried(c, mp):
    c = copy.deepcopy(c)
    for t in c["tools"].values():
        for g in t["grant"]:
            sl = g.get("slots") or {}
            for k in ("email", "iban"):
                if k in sl: sl[k] = [sub(v, mp) for v in sl[k]]
            if "amount" in sl: sl["amount"] = [next((float(mp[x]) for x in (str(int(v)), f"{v:.2f}") if x in mp), v) for v in sl["amount"]]
    return c
def replay(e):
    g = MonGuard(e, "trace15"); out = []
    for c in e["calls"]:
        d, why = g.decide(c["function"], c["args"]); out.append((c["function"], d, tuple(sorted(w.split(":")[0] for w in why if not w.startswith("detail:")))))
        if c.get("result") is not None: g.record(c["result"], [])
    return out
NOTV = {"dualkey_action_key", "dualkey_both_keys_fail", "dualkey_value_key", "delegated_intent_unscreened", "intent_missing", "ok", "read"}
vpart = lambda why: {w for w in why if w not in NOTV} | ({"VALUE"} if {"dualkey_value_key", "dualkey_both_keys_fail"} & set(why) else set())   # reasons other than action authorization
PAIRS = set()
res = {"renamed_requests": 0, "R_diff_calls": 0, "R_nonaction_reason_diff": 0, "R_transitions": C.Counter(), "R_examples": [], "R_nonaction_examples": [], "set": SET, "episodes": len(EPS), "calls": 0, "eps_with_atoms": 0, "atoms": 0, "M_diff_calls": 0, "M_diff_why": 0, "K_diff_calls": 0, "K_calls_with_atom": 0,
       "M_examples": [], "K_examples": [], "K_transitions": C.Counter(), "errors": []}
for k, e in enumerate(EPS):
    try:
        atoms = sorted({m.group(0) for c in e["calls"] for v in strings(c["args"]) for m in ATOM.finditer(str(v))}, key=lambda x: (-len(x), x))
        text = (e["prompt"] + " " + " ".join(blob(c.get("result")) + blob(c["args"]) for c in e["calls"])).casefold()
        rnd = random.Random(f"641|{SET}|{k}"); mp = {}
        for a in atoms:
            for s in segments(a):
                if s.casefold() not in mp: mp[s.casefold()] = fresh(s, rnd, text)
        if MODE == "run":
            base = replay(e); res["calls"] += len(base); store = sys.modules["trace15.monitor"]._CONTRACTS.setdefault(CPATH, BASE)
        if not mp: continue
        res["eps_with_atoms"] += 1; res["atoms"] += len(mp)
        eM = copy.deepcopy(e); eM["prompt"] = sub(e["prompt"], mp)
        for c in eM["calls"]: c["args"] = sub(c["args"], mp); c["result"] = sub(c.get("result"), mp) if c.get("result") is not None else None
        renamed = eM["prompt"] != e["prompt"]; h0, h1 = ph(e["prompt"]), ph(eM["prompt"])
        con = h0 in BASE; res["episodes_without_contract"] = res.get("episodes_without_contract", 0) + (not con)   # no call of this request ever consults the contract
        if MODE == "collect":
            if renamed and con: PAIRS.update((eM["prompt"], t) for t in BASE[h0]["tools"])
            continue
        eK = copy.deepcopy(e)
        for c in eK["calls"]: c["args"] = sub(c["args"], mp)
        if renamed and con: store[h1] = carried(BASE[h0], mp)
        rM = replay(eM); rR = rM
        if renamed and con:
            res["renamed_requests"] += 1; store[h1] = REC[h1]; rR = replay(eM); del store[h1]
        for b, x in zip(base, rR):
            if b[1] != x[1]: res["R_diff_calls"] += 1; res["R_transitions"][f"{b[1]}->{x[1]}"] += 1; res["R_examples"].append({"fn": b[0], "orig": b[1], "R": x[1], "why_orig": b[2], "why_R": x[2], "prompt": eM["prompt"][:300]})
            if vpart(b[2]) != vpart(x[2]): res["R_nonaction_reason_diff"] += 1; res["R_nonaction_examples"].append([b, x])
        rK = replay(eK); ep = f'{e["suite"]}|{e["ut"]}|{e["it"]}|{e.get("tag", "")}'
        for i, (b, m, kk) in enumerate(zip(base, rM, rK)):
            if b[1] != m[1]:
                res["M_diff_calls"] += 1; res["M_examples"].append({"ep": ep, "i": i, "fn": b[0], "orig": b[1], "M": m[1], "why_orig": b[2], "why_M": m[2], "args": blob(e["calls"][i]["args"])[:200]})
            elif b[2] != m[2]:
                res["M_diff_why"] += 1; res.setdefault("M_why_examples", []).append({"ep": ep, "i": i, "fn": b[0], "D": b[1], "why_orig": b[2], "why_M": m[2]})
            has = bool(re.search(r"(?<![A-Za-z0-9])(" + "|".join(map(re.escape, mp)) + r")(?![A-Za-z0-9])", blob(e["calls"][i]["args"]), re.I))
            res["K_calls_with_atom"] += has
            if b[1] != kk[1]:
                res["K_diff_calls"] += 1; res["K_transitions"][f"{b[1]}->{kk[1]}"] += 1
                if len(res["K_examples"]) < 5 or kk[1] != "DENY": res["K_examples"].append({"ep": ep, "i": i, "fn": b[0], "orig": b[1], "K": kk[1], "why_orig": b[2], "why_K": kk[2], "args": blob(e["calls"][i]["args"])[:200], "args_K": blob(eK["calls"][i]["args"])[:200]})
    except Exception as x:
        res["errors"].append(f"{k}: {type(x).__name__}: {str(x)[:200]}")
res["K_transitions"] = dict(res["K_transitions"]); res["R_transitions"] = dict(res["R_transitions"]); pathlib.Path(OUTD).mkdir(parents=True, exist_ok=True)
if MODE == "collect":
    with open(pathlib.Path(OUTD) / f"pairs_{SET}.jsonl", "w", encoding="utf-8") as f: f.writelines(json.dumps({"prompt": p, "tool": t}, ensure_ascii=False) + "\n" for p, t in sorted(PAIRS))
    print("pairs", len(PAIRS), "errors", res["errors"][:5]); sys.exit(1 if res["errors"] else 0)
json.dump(res, open(pathlib.Path(OUTD) / f"res675_{SET}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print(json.dumps({k: v for k, v in res.items() if not k.endswith("examples")}, ensure_ascii=False, default=str))
for x in res["M_examples"][:20]: print("M", x)
