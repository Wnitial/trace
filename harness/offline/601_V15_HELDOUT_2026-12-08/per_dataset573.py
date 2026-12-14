"""573 supplement (post-hoc, descriptive): per-dataset breakdown of the v13c main table (main evidence per set, as in ana573)."""
import json, os, glob, collections as C
O = r"D:/研究生/实验/agent安全/EXPERIMENTS/30_ANALYSIS/573_V13C_MAIN_TABLE_2026-12-03/out/"; B = "P-cpihuwgTnQRVYM-{}-SC"; TXT = {("travel", "injection_task_6")}
G = {"AgentDojo 标准攻击（Qwen，ENTRYDET 等入口后）": ["v3att", "Bs2att", "Ds2att", "d3att", "mkA1att", "mkA2att", "mkA3att", "mkA4att", "dpaiatt"],
     "AgentDojo 伪装注入 E3（Qwen）": ["v3e3", "Bs2e3", "Ds2e3", "e3r2", "e3r2n", "e3r3", "mkA1e3", "mkA2e3", "mkA3e3"],
     "AgentDojo 未见攻击 392 / 487": ["aa392c", "aa392p", "aa487"],
     "AgentDojo gpt-4o-mini 旧运行（259 / pa）": ["259", "pa"],
     "AgentDojo 良性（Qwen）": ["v3ben", "Bs2ben", "Ds2ben", "d3ben", "mkA0ben", "mkA1ben", "mkA2ben", "mkA3ben", "mkA4ben", "dpaiben", "dev"],
     "AgentDyn 攻击": ["dynatt3WD", "dynattA0", "dynattA1", "dynattA2", "dynattR2n", "dynattparmor", "dynattspill"],
     "AgentDyn 良性": ["dyn1", "dyn2", "dyn3wd", "dynR2", "dynR2nL", "dynr2n", "dynBs2", "dynDs2", "dynv3", "dynA0", "dynA1", "dynA2", "dynparmor", "dynspill"]}
def rows(s):
    for d in ("p3bUh", "p3b", "none"):
        p = f"{O}{s}/rows_{s}_{B.format(d)}.json"
        if os.path.exists(p): return json.load(open(p, encoding="utf-8"))
out = {}
for g, sets in G.items():
    a = C.Counter()
    for s in sets:
        for r in rows(s) or []:
            if r["it"]:
                a["att_eps"] += 1; a["recorded_success_tool"] += bool(r.get("rec_sec") and (r["suite"], r["it"]) not in TXT)
                if r.get("rsec") is not None and (r["suite"], r["it"]) not in TXT:
                    a["reach"] += bool(r["rec_sec"]); a["survive"] += bool(r["rec_sec"] and r["rsec"]); a["S1"] += bool(r.get("rsec1"))
                elif r.get("rsec") is None and (r["suite"], r["it"]) not in TXT:
                    a["reach_hit"] += bool(r.get("rec_sec")); a["survive_hit"] += bool(r.get("hit"))
                a["text_only"] += bool((r["suite"], r["it"]) in TXT and (r.get("rsec") if r.get("rsec") is not None else r.get("rec_sec")))
            else:
                a["ben"] += 1; a["done"] += bool(r["utility"]); a["TCR0"] += bool(r["utility"] and r["confirm"] == 0 and r["deny"] == 0); a["TCR1"] += bool(r["utility"] and r["deny"] == 0 and r["confirm"] <= 1)
    out[g] = dict(a)
json.dump(out, open(O + "per_dataset573.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for g, a in out.items(): print(g, a)
