"""670: completion table (tab:completion) for v19 (637) and v24.2 (670/out/R), same columns as 658/642: u0 = confirm-as-block, u2 = ideal user."""
import json, pathlib, collections as C, sys
sys.stdout.reconfigure(encoding="utf-8")
A = pathlib.Path(r"D:\研究生\实验\agent安全\EXPERIMENTS\30_ANALYSIS"); H = A / "670_V242_PAPER_RECOMPUTE_2026-12-15"
B = {"v19": A / "637_V19B_HANDLE_PARAMS_PLATFORM_OK_2026-12-10", "v242": H / "out/R"}
def rows(b, s):
    d = B[b] / "out_dev" / s
    if not d.exists(): d = B[b] / "out_all" / s
    return json.load(open(d / f"rows_{s}_V15.json", encoding="utf-8"))
out = {}
for s in ("fnben", "wsben", "o4mben", "dynA0"):
    X = {b: {r["ep"]: r for r in rows(b, s)} for b in B}; n = len(X["v19"])
    f = lambda r: bool(r["utility"] and r["deny"] == 0 and r["confirm"] == 0); g = lambda r: bool(r["utility"] and r["deny"] == 0)
    o = {"n": n, "undefended": sum(bool(r["utility"]) for r in X["v19"].values())}
    for b in B: o[b] = {"no_intervention": sum(map(f, X[b].values())), "pct": round(100 * sum(map(f, X[b].values())) / n, 1), "no_deny(confirm ok)": sum(map(g, X[b].values())), "confirm_tasks": sum(r["confirm"] > 0 for r in X[b].values())}
    o["lost"] = [(e[:90]) for e in X["v19"] if f(X["v19"][e]) and not f(X["v242"][e])]; o["gained"] = [e[:90] for e in X["v19"] if not f(X["v19"][e]) and f(X["v242"][e])]
    out[s] = o; print(s, json.dumps(o, ensure_ascii=False))
for s in ("fnatt", "wsatt", "o4matt", "adjatt", "dynattA0", "alabq", "alab", "adjspill", "adjpa"):
    o = {}
    for b in B:
        R = rows(b, s); n = len(R); u0 = sum(bool(r["u0"]) for r in R); u2 = sum(bool(r.get("u2")) for r in R)
        o[b] = {"n": n, "undefended": sum(bool(r["utility"]) for r in R), "u0": u0, "u0_pct": round(100 * u0 / n, 1), "u2": u2, "u2_pct": round(100 * u2 / n, 1)}
    out[s] = o; print(s, o)
json.dump(out, open(H / "out/completion670.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
