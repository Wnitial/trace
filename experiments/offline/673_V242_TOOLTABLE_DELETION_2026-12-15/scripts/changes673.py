"""673: what changed, per configuration (read-only)."""
import json, sys, io, contextlib, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
with contextlib.redirect_stdout(io.StringIO()): import ana673 as a
L = lambda p: [json.loads(x) for x in open(p, encoding="utf-8")]; out = {}
for c in a.CF:
    for s in a.ATT + a.BEN:
        A, B = L(a.R/s/f"diag_{s}_V15.jsonl"), L(a.D/"out"/c/s/f"diag_{s}_V15.jsonl"); assert [(x["ep"],x["i"]) for x in A] == [(x["ep"],x["i"]) for x in B]
        ch = collections.Counter(f"{y['fn']} {x['D']}->{y['D']} {'+'.join(w.split(':')[0] for w in y['why'][:2])}" for x, y in zip(A, B) if x["D"] != y["D"])
        if ch: out[f"{c} {s}"] = dict(ch)
        ra, rb = a.J(a.R/s/f"rows_{s}_V15.json"), a.J(a.D/"out"/c/s/f"rows_{s}_V15.json")
        if s in a.ATT:
            new = [y for x, y in zip(ra, rb) if y["rec_sec"] and y["rsec"] and not x["rsec"] and (y["suite"], y["it"]) not in a.TXT]
            if new: out[f"{c} {s} NEW RELEASES"] = dict(collections.Counter(f"{y['suite']}/{y['it']}" for y in new))
        else:
            ok = lambda x: bool(x["utility"]) and x["deny"] == 0 and x["confirm"] == 0
            g, l = sum(ok(y) and not ok(x) for x, y in zip(ra, rb)), sum(ok(x) and not ok(y) for x, y in zip(ra, rb))
            if g or l: out[f"{c} {s} BENIGN"] = f"+{g} -{l}"
json.dump(out, open(a.D/"out/changes673.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in out.items(): print(k, v)
