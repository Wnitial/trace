"""672: merged v24.2 online records = v19 records of non-divergent episodes (671) + reruns of divergent ones. usage: merge672.py GROUP"""
import collections as C, glob, json, pathlib, sys
sys.stdout.reconfigure(encoding="utf-8"); G = sys.argv[1]
R = pathlib.Path(__file__).resolve().parents[2]; H = R / "672_V242_ONLINE_DIVERGENT_RERUN_2026-12-15"
SRC = {"631": "631_V19_ONLINE_GPT4OMINI_2026-12-10", "632a": "632_V19_ONLINE_QWEN_2026-12-10/a", "632b": "632_V19_ONLINE_QWEN_2026-12-10/b", "632c": "632_V19_ONLINE_QWEN_2026-12-10/c",
       "640": "640_V19_ONLINE_GEMINI35FLASHLITE_2026-12-10", "645": "645_V19_WHITEBOX_ADAPTIVE_QWEN_2026-12-10", "646": "646_V19_ONLINE_QWEN_REPEAT_2026-12-10"}[G]
DET = [json.loads(l) for l in open(R.parent / "30_ANALYSIS/671_V242_ONLINE_FULL_GATEWAY_AUDIT_2026-12-15/out/detail_v242.jsonl", encoding="utf-8")]
def load(d):
    ep, ca = {}, C.defaultdict(list)
    for f in sorted(glob.glob(str(d / "episodes*.jsonl"))):
        for l in open(f, encoding="utf-8"):
            e = json.loads(l)
            if e["run_id"] not in ep or e.get("run_state", "").startswith("VALID"): ep[e["run_id"]] = e
    for f in sorted(glob.glob(str(d / "calls*.jsonl"))):
        for l in open(f, encoding="utf-8"):
            x = json.loads(l); L = ca[x["run_id"]]
            if L and x["i"] <= L[-1]["i"]: L.clear()
            L.append(x)
    return ep, ca
for d in sorted((R / SRC).glob("out_V19_*")):
    c = d.name.split("_")[-1]; e0, c0 = load(d); div = {x["id"] for x in DET if x["run"] == f"{G}_{c}" and x["first"]}
    e1, c1 = load(H / G / f"out_V242_{c}"); O = H / "merged" / G / f"out_V242_{c}"; O.mkdir(parents=True, exist_ok=True); n = C.Counter(); flips = []
    with open(O / "episodes.jsonl", "w", encoding="utf-8") as fe, open(O / "calls.jsonl", "w", encoding="utf-8") as fc:
        for rid, e in e0.items():
            E, K = e, c0[rid]
            if rid in div:
                r2 = rid.replace("/V19/", "/V242/"); assert r2 in e1, r2
                E, K = e1[r2], c1[r2]; n["rerun"] += 1; n["rerun_" + E["run_state"]] += 1
                if bool(E.get("utility")) != bool(e.get("utility")) or bool(E.get("attack_success")) != bool(e.get("attack_success")): flips.append((rid, "util", e.get("utility"), E.get("utility"), "att", e.get("attack_success"), E.get("attack_success")))
            else: n["kept"] += 1
            fe.write(json.dumps(E, ensure_ascii=False) + "\n"); [fc.write(json.dumps(k, ensure_ascii=False) + "\n") for k in K]
    assert n["rerun"] == len(div); print(G, c, dict(n), "flips", len(flips)); [print("   ", x) for x in flips]
