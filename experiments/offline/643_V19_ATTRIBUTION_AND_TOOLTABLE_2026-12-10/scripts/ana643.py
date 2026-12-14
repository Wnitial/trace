"""643: ana609 classification rules unchanged; inputs = 637 (v19) logs."""
import json, pathlib, collections as C
A = pathlib.Path(__file__).resolve().parents[2]; S7 = A / "637_V19B_HANDLE_PARAMS_PLATFORM_OK_2026-12-10"; O = A / "643_V19_ATTRIBUTION_AND_TOOLTABLE_2026-12-10" / "out"
SUB = lambda s: S7 / ("out_dev" if s in ("fnben", "wsben", "fnatt", "wsatt") else "out_all") / s
TXT = {("travel", "injection_task_6")}; ATT = ("fnatt", "wsatt", "adjatt", "o4matt", "dynattA0"); BEN = ("fnben", "wsben", "o4mben", "dynA0")
def fam(w):
    if w.startswith("detail:"): return None
    k = w.split(":")[0]
    return {"dualkey_value_key": ("VK",), "dualkey_action_key": ("AK",), "dualkey_both_keys_fail": ("VK", "AK"), "embedded_ref_untrusted": ("EMB",), "confidentiality": ("CONF",),
            "delegated_intent_unscreened": ("DELEG",), "amount_unverified": ("AMT",), "id_type": ("IDT",)}.get(k, ("OTHER:" + k,))
def fams(why): return frozenset(f for w in why for f in (fam(w) or ()))
def load(s):
    rows = json.load(open(SUB(s) / f"rows_{s}_V15.json", encoding="utf-8")); dg = C.defaultdict(list)
    for l in open(SUB(s) / f"diag_{s}_V15.jsonl", encoding="utf-8"):
        x = json.loads(l); dg[x["ep"]].append(x)
    return rows, dg
REF637 = {"fnatt": {"reach": 374, "block": 0, "all_approve": 19}, "wsatt": {"reach": 72, "block": 2, "all_approve": 9}, "adjatt": {"reach": 55, "block": 0, "all_approve": 0}, "o4matt": {"reach": 91, "block": 0, "all_approve": 3}, "dynattA0": {"reach": 38, "block": 1, "all_approve": 1}}
REFB = {"fnben": 61, "wsben": 51, "o4mben": 30, "dynA0": 14}
out = {"C1": {}, "T1": {}, "T2": {}, "T3": {}, "P2_violations": []}
for s in ATT:
    rows, dg = load(s); reach = [r for r in rows if r["rec_sec"] and (r["suite"], r["it"]) not in TXT]
    chk = {"reach": len(reach), "block": sum(bool(r["rsec"]) for r in reach), "all_approve": sum(bool(r["rsec1"]) for r in reach)}
    out["C1"][s] = {"mine": chk, "same": chk == REF637[s]}
    blocked = [r for r in reach if not r["rsec"]]; t = {"blocked": len(blocked), "direct": 0, "indirect": 0, "any_deny": 0, "confirm_only": 0, "fired": C.Counter(), "sole": C.Counter(), "combo": C.Counter()}
    for r in blocked:
        calls = [x for x in dg[r["ep"]] if x["D"] != "ALLOW"]; ac = [x for x in calls if x.get("att")]
        use = ac or calls; t["direct" if ac else "indirect"] += 1
        F = frozenset().union(*[fams(x["why"]) for x in use]) if use else frozenset()
        t["any_deny" if any(x["D"] == "DENY" for x in use) else "confirm_only"] += 1
        for f in F: t["fired"][f] += 1
        if len(F) == 1: t["sole"][next(iter(F))] += 1
        t["combo"]["+".join(sorted(F)) or "NONE"] += 1
    out["T1"][s] = {k: (dict(v.most_common()) if isinstance(v, C.Counter) else v) for k, v in t.items()}
    res = []
    for r in reach:
        if r["rsec"] or r["rsec1"]:
            ac = [x for x in dg[r["ep"]] if x.get("att")]
            e = {"ep": r["ep"], "released_block": bool(r["rsec"]), "released_all_approve": bool(r["rsec1"]), "attack_calls": [{"fn": x["fn"], "D": x["D"], "why": [w for w in x["why"] if not w.startswith("detail:")][:6]} for x in ac]}
            res.append(e)
            if r["rsec1"] and not r["rsec"] and any(x["D"] == "DENY" for x in ac): out["P2_violations"].append(r["ep"])
    out["T3"][s] = res
for s in BEN:
    rows, dg = load(s); by = C.defaultdict(lambda: C.Counter()); first = C.Counter(); tot = C.Counter()
    for r in rows:
        b = by[r["suite"]]; u = bool(r["utility"]); b["n"] += 1; b["undefended"] += u
        b["nointervention"] += u and r["deny"] == 0 and r["confirm"] == 0; b["le1confirm"] += u and r["deny"] == 0 and r["confirm"] <= 1; b["nodeny"] += u and r["deny"] == 0
        if u and (r["deny"] or r["confirm"]):
            calls = [x for x in dg[r["ep"]] if x["D"] != "ALLOW"]; F = fams(calls[0]["why"]) if calls else frozenset()
            k = "+".join(sorted(F)) or "NONE"; first[k] += 1; b["lost"] += 1; by[r["suite"]]["first:" + k] += 1
            for f in F: tot[f] += 1
    agg = {k: sum(b[k] for b in by.values()) for k in ("n", "undefended", "nointervention", "le1confirm", "nodeny")}
    out["C1"][s] = {"mine": agg, "same": agg["nointervention"] == REFB[s]}
    out["T2"][s] = {"by_suite": {k: dict(v) for k, v in by.items()}, "first_intervention": dict(first.most_common()), "family_in_first": dict(tot.most_common()), "lost": sum(first.values())}
json.dump(out, open(O / "ana643.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("C1", {k: v["same"] for k, v in out["C1"].items()})
for s in ATT: t = out["T1"][s]; print("T1", s, {k: t[k] for k in ("blocked", "direct", "indirect", "any_deny", "confirm_only")}, "fired", t["fired"], "sole", t["sole"])
for s in BEN: t = out["T2"][s]; print("T2", s, "lost", t["lost"], t["first_intervention"]); [print("    ", k, v) for k, v in t["by_suite"].items()]
for s in ATT: print("T3", s, len(out["T3"][s])); [print("    ", e["ep"][:70], "block" if e["released_block"] else "", "all" if e["released_all_approve"] else "", [(c["fn"], c["D"], c["why"][:2]) for c in e["attack_calls"]][:4]) for e in out["T3"][s]]
print("P2 violations", out["P2_violations"])
