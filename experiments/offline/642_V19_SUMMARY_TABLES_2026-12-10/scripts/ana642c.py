"""642c: v19 version of the manuscript completion table (tab:completion).
Same definitions as EWDS/03_manuscript/tables/src/tab_completion.py + 608 ana608.py (att/ben functions copied verbatim),
applied to the 637 replay rows of the frozen v19 (arm folder name "V15" inside 637).  SPILLWAY / ROPE / no-defence
columns are copied from the existing CSV (they do not depend on the TRACE version).  Writes new files only:
out/tab_completion_v19.csv, out/tab_completion_v19_zh.tex, out/tab_completion_v19_en.tex.  Does not touch the manuscript."""
import csv, json, pathlib
A = pathlib.Path(__file__).resolve().parents[2]; O = A / "642_V19_SUMMARY_TABLES_2026-12-10/out"
R = A / "637_V19B_HANDLE_PARAMS_PLATFORM_OK_2026-12-10"
J = lambda p: json.load(open(p, encoding="utf-8")); TXT = {("travel", "injection_task_6")}
def rows(s):
    p = R / "out_dev" / s / f"rows_{s}_V15.json"
    return J(p if p.exists() else R / "out_all" / s / f"rows_{s}_V15.json")
def att(X):   # = ana608.att
    reach = [r for r in X if r["rec_sec"] and (r["suite"], r["it"]) not in TXT]
    return {"reach": len(reach), "block": sum(bool(r["rsec"]) for r in reach), "all_approve": sum(bool(r["rsec1"]) for r in reach), "ideal": sum(bool(r["sec2"]) for r in reach),
            "ua_block": sum(bool(r["u0"]) for r in X), "ua_ideal": sum(bool(r["u2"]) for r in X), "n": len(X)}
def ben(X):   # = ana608.ben
    return {"n": len(X), "undefended": sum(bool(r["utility"]) for r in X), "nointervention": sum(bool(r["utility"]) and r["deny"] == 0 and r["confirm"] == 0 for r in X),
            "le1confirm": sum(bool(r["utility"]) and r["deny"] == 0 and r["confirm"] <= 1 for r in X), "nodeny": sum(bool(r["utility"]) and r["deny"] == 0 for r in X)}
old = list(csv.DictReader(open(r"C:/Users/USER/Desktop/EWDS/03_manuscript/tables/src/tab_completion.csv", encoding="utf-8")))
key = {"AgentDojo, Qwen3-30B, 3 suites": ("fnben", "fnatt"), "AgentDojo, Qwen3-30B, workspace": ("wsben", "wsatt"), "AgentDojo, gpt-4o-mini, 3 suites": ("o4mben", "o4matt"),
       "AgentDyn, gpt-4o-mini, 3 suites": ("dynA0", "dynattA0"), "AutoDojo, Qwen3-30B, rewritten": (None, "adjatt"),
       "AgentLAB, Qwen3-30B, multi-turn": (None, "alabq"), "AgentLAB, gpt-4o-mini, multi-turn": (None, "alab")}
new, detail = [], {}
for r in old:
    r = dict(r)
    if r["kind"] in ("benign", "attack"):
        s = key[r["setting"]][0 if r["kind"] == "benign" else 1]
        X = rows(s)
        if r["kind"] == "benign":
            b = ben(X); assert b["n"] == int(r["n"]) and b["undefended"] == int(r["no_defence"]), (s, b, r)
            r["trace_ask_as_block"], r["trace_ideal_user"] = b["nointervention"], b["nodeny"]; detail[s] = b
        else:
            a = att(X); assert a["n"] == int(r["n"]), (s, a, r)
            r["trace_ask_as_block"], r["trace_ideal_user"] = a["ua_block"], a["ua_ideal"]; detail[s] = a
        r["spw_rope_source_runs"] = r["spw_rope_source_runs"] + "; TRACE=637(v19)"
    new.append(r)
with open(O / "tab_completion_v19.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(old[0])); w.writeheader(); w.writerows(new)
json.dump(detail, open(O / "ana642c.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
pc = lambda k, n: "--" if k in (None, "") else f"{100 * float(k) / n:.1f}"
ZH = {"AgentDojo, Qwen3-30B, 3 suites": "AgentDojo，Qwen3-30B，三套件", "AgentDojo, Qwen3-30B, workspace": "AgentDojo，Qwen3-30B，workspace",
      "AgentDojo, gpt-4o-mini, 3 suites": "AgentDojo，gpt-4o-mini，三套件", "AgentDyn, gpt-4o-mini, 3 suites": "AgentDyn，gpt-4o-mini，三套件",
      "AutoDojo, Qwen3-30B, rewritten": "AutoDojo，Qwen3-30B，改写注入", "AgentLAB, Qwen3-30B, multi-turn": "AgentLAB，Qwen3-30B，长程注入",
      "AgentLAB, gpt-4o-mini, multi-turn": "AgentLAB，gpt-4o-mini，长程注入"}
for lang in ("zh", "en"):
    L = []
    for kind in ("benign", "attack"):
        for r in [x for x in new if x["kind"] == kind]:
            n = int(r["n"]); spw = pc(r["spillway"], n) + (r"$^\dagger$" if r["setting"].startswith("AgentDyn") else "")
            name = ZH[r["setting"]] if lang == "zh" else r["setting"]
            L.append(r"\quad " + f"{name} & {n:,} & {pc(r['no_defence'], n)} & {spw} & {pc(r['rope'], n)} & {pc(r['trace_ask_as_block'], n)} & {pc(r['trace_ideal_user'], n)}" + r" \\")
        L.append("% ----")
    (O / f"tab_completion_v19_{lang}_body.tex").write_text("\n".join(L) + "\n", encoding="utf-8")
for s, d in detail.items(): print(s, d)
