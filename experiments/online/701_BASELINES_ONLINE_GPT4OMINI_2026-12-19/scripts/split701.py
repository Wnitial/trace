"""701 supp3: remaining travel episodes = travel episodes of ep602.jsonl (order kept) with no VALID row in online/episodes_travel.jsonl and fewer
than 2 attempts that ended in a non-connection error; split round-robin into 3 files for 3 parallel runner654.py processes."""
import json, collections as C
R = "/root/autodl-tmp/r701"; rows = C.defaultdict(list)
for l in open(f"{R}/online/episodes_travel.jsonl"):
    e = json.loads(l); rows[e["run_id"]].append(e)
rem = []
for l in open("/root/autodl-tmp/camel653/run654/ep602.jsonl"):
    E = json.loads(l)
    if E["suite"] != "travel": continue
    rid = "travel/%s/%s/%s/CAMEL" % (E["user_task"], E.get("injection_task") or "none", E.get("attack") or "benign")
    rs = rows.get(rid, [])
    if any(r["run_state"].startswith("VALID") for r in rs): continue
    if sum(1 for r in rs if not str(r.get("error", "")).startswith("APIConnectionError")) >= 2: continue
    rem.append(l)
for k in range(3): open(f"{R}/ep701_travel_p{k}.jsonl", "w").writelines(rem[k::3])
print("remaining", len(rem), "benign", sum(1 for l in rem if not json.loads(l).get("injection_task")), [len(rem[k::3]) for k in range(3)])
