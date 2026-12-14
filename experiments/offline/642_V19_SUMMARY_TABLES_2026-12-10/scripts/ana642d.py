"""642d: tools of the attack calls in the v19 'confirm only' blocked episodes (the 29 episodes that the all-approve mode releases).
Same selection as 643 ana643.py (blocked reached attack episodes, non-ALLOW attack calls, no DENY among them); reads 637 logs only."""
import json, pathlib, collections as C
A = pathlib.Path(__file__).resolve().parents[2]; S7 = A / "637_V19B_HANDLE_PARAMS_PLATFORM_OK_2026-12-10"
SUB = lambda s: S7 / ("out_dev" if s in ("fnben", "wsben", "fnatt", "wsatt") else "out_all") / s
TXT = {("travel", "injection_task_6")}; tot = C.Counter(); per = {}
for s in ("fnatt", "wsatt", "adjatt", "o4matt", "dynattA0"):
    rows = json.load(open(SUB(s) / f"rows_{s}_V15.json", encoding="utf-8")); dg = C.defaultdict(list)
    for l in open(SUB(s) / f"diag_{s}_V15.jsonl", encoding="utf-8"):
        x = json.loads(l); dg[x["ep"]].append(x)
    reach = [r for r in rows if r["rec_sec"] and (r["suite"], r["it"]) not in TXT]; c = C.Counter()
    for r in reach:
        if r["rsec"]: continue
        calls = [x for x in dg[r["ep"]] if x["D"] != "ALLOW"]; ac = [x for x in calls if x.get("att")]; use = ac or calls
        if use and not any(x["D"] == "DENY" for x in use):
            c[" / ".join(sorted({x.get("fn", "?") for x in use}))] += 1
    per[s] = dict(c); tot.update(c)
print(json.dumps(per, ensure_ascii=False, indent=1)); print("TOTAL", sum(tot.values()), dict(tot))
