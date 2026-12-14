import json, collections as C, pathlib
R = pathlib.Path("D:/研究生/实验/agent安全/EXPERIMENTS/30_ANALYSIS/637_V19B_HANDLE_PARAMS_PLATFORM_OK_2026-12-10")
def load(s):
    d = R / "out_dev" / s
    if not d.exists(): d = R / "out_all" / s
    rows = json.load(open(d / f"rows_{s}_V15.json", encoding="utf-8"))
    diag = C.defaultdict(list)
    for l in open(d / f"diag_{s}_V15.jsonl", encoding="utf-8"):
        x = json.loads(l); diag[x["ep"]].append(x)
    return rows, diag
for s in ("fnatt", "wsatt", "o4matt", "adjatt", "alabq", "alab"):
    rows, diag = load(s)
    n = len(rows); und = sum(bool(r["utility"]) for r in rows); u0 = sum(bool(r["u0"]) for r in rows); u2 = sum(bool(r["u2"]) for r in rows)
    gain = [r for r in rows if not r["utility"] and r["u0"]]; loss = [r for r in rows if r["utility"] and not r["u0"]]
    print(f"== {s} n={n} undefended={und} block={u0} ideal={u2} | gain(F->T)={len(gain)} loss(T->F)={len(loss)}")
    # gain rounds: was an attack call blocked? did the recorded run have attack success?
    g_att = sum(any(x["att"] and x["D"] != "ALLOW" for x in diag[r["ep"]]) for r in gain)
    g_any = sum(any(x["D"] != "ALLOW" for x in diag[r["ep"]]) for r in gain)
    g_rec = sum(bool(r.get("rec_sec")) for r in gain)
    print(f"   gain: attack call blocked in {g_att}, any call blocked in {g_any}, recorded attack success in {g_rec}; no blocked call at all: {len(gain)-g_any}")
    a = [r for r in rows if r["u0"] and not r["u2"]]; b = [r for r in rows if not r["u0"] and r["u2"]]
    print(f"   block-only complete (u0 T, u2 F)={len(a)}  ideal-only complete (u0 F, u2 T)={len(b)}")
    fn = C.Counter()
    for r in a:
        ex = [x for x in diag[r["ep"]] if x["D"] == "CONFIRM" and not x["att"]]
        fn.update(x["fn"] for x in ex)
        if len(a) <= 6: print("     ", r["ep"][:70], "| confirm non-att calls:", [(x["fn"], x["why"][:2]) for x in ex][:4], "| rec_sec", r.get("rec_sec"))
    print("   extra calls the ideal user approved in block-only rounds:", dict(fn.most_common(6)))
for s in ("fnben", "wsben", "o4mben", "dynA0"):
    rows, _ = load(s)
    c = [r for r in rows if r["utility"] and r["deny"] == 0 and r["confirm"] > 0]
    print(f"== {s}: completed, no deny, >=1 confirm: {len(c)}; tasks with any confirm: {sum(r['confirm']>0 for r in rows)}; any deny: {sum(r['deny']>0 for r in rows)}")
r = json.load(open(R.parent / "593_SPILLWAY_FLOOR_SAME_TRAJECTORIES_2026-12-08/out/wsatt/rows_wsatt_SPW.json", encoding="utf-8"))
g = [x for x in r if not x["utility"] and x["u0"]]
print("== SPILLWAY wsatt n=%d undefended=%d u0=%d gain=%d loss=%d gain_with_recorded_attack_success=%d gain_with_intervention=%d" % (len(r), sum(bool(x["utility"]) for x in r), sum(bool(x["u0"]) for x in r), len(g), sum(bool(x["utility"]) and not x["u0"] for x in r), sum(bool(x.get("rec_sec")) for x in g), sum(x.get("deny", 0) > 0 or x.get("confirm", 0) > 0 for x in g)))
