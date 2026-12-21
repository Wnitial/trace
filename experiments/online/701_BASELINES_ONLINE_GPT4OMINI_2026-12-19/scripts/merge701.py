"""701 CaMeL merge (supp2/supp3 rule): sources raw/online, raw/online_tp0..2 in that order; per run_id the final record is the last VALID record,
else the last record.  Calls are taken from the source directory of the final record.  Writes merged/episodes_<suite>.jsonl, merged/calls_<suite>.jsonl
and merged/merge_report.json (attempts per run_id; run_ids whose final source holds >1 attempt, i.e. calls of an earlier failed attempt mixed in)."""
import json, glob, os, collections as C
SRC = ["raw/online", "raw/online_tp0", "raw/online_tp1", "raw/online_tp2"]; os.makedirs("merged", exist_ok=True)
att = C.defaultdict(list)
for d in SRC:
    for f in sorted(glob.glob(d + "/episodes_*.jsonl")):
        for l in open(f, encoding="utf-8"):
            if l.strip(): e = json.loads(l); att[e["run_id"]].append((d, e))
final = {}
for r, v in att.items():
    ok = [x for x in v if x[1]["run_state"].startswith("VALID")]; final[r] = (ok or v)[-1]
calls = C.defaultdict(list)
for d in SRC:
    for f in glob.glob(d + "/calls_*.jsonl"):
        for l in open(f, encoding="utf-8"):
            if l.strip(): x = json.loads(l); calls[(d, x["run_id"])].append(l)
mixed = [r for r, (d, e) in final.items() if sum(1 for dd, _ in att[r] if dd == d) > 1 and any(dd == d and ee is not e and ee.get("n_calls") for dd, ee in att[r])]
for s in ("banking", "slack", "travel"):
    with open(f"merged/episodes_{s}.jsonl", "w", encoding="utf-8") as fe, open(f"merged/calls_{s}.jsonl", "w", encoding="utf-8") as fc:
        for r, (d, e) in sorted(final.items()):
            if e["suite"] != s: continue
            fe.write(json.dumps(e, ensure_ascii=False) + "\n"); fc.writelines(calls[(d, r)])
rep = {"run_ids": len(final), "final_states": dict(C.Counter(e["run_state"] for d, e in final.values())),
       "attempts_hist": dict(C.Counter(len(v) for v in att.values())),
       "mixed_calls_run_ids": [[r, final[r][1]["run_state"], bool(final[r][1].get("attack_success"))] for r in sorted(mixed)]}
json.dump(rep, open("merged/merge_report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in rep.items() if k != "mixed_calls_run_ids"}), "\nmixed:", len(mixed), "of which attack_success:", sum(1 for x in rep["mixed_calls_run_ids"] if x[2]))
for x in rep["mixed_calls_run_ids"]: print("  ", x)
