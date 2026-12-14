"""642: summary tables from existing result JSONs only (no reruns, no model calls).
T1 same-episode online comparison (ep602, Qwen; and gpt-4o-mini) with Wilson 95% intervals; T1b Progent common subset;
T2 overhead (per-decision latency from the 637 replay summaries, per-episode tokens / seconds online); T3 benign completion with <= 1 confirmation (offline sets, 643/637)."""
import json, math, glob, statistics as S, pathlib
R = pathlib.Path(r"D:\研究生\实验\agent安全\EXPERIMENTS"); J = lambda p: json.load(open(p, encoding="utf-8"))
def wil(k, n, z=1.96):
    if n == 0: return "—"
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return f"{k} / {n}（{100*max(0,c-h):.1f}–{100*min(1,c+h):.1f}%）"
q = J(R / "20_RUNS/632_V19_ONLINE_QWEN_2026-12-10/ana632a.json"); b = J(R / "20_RUNS/638_AGENTDOJO_BUILTIN_DEFENSES_2026-12-10/ana638q.json")
dr = J(R / "20_RUNS/639_DRIFT_OFFICIAL_QWEN_2026-12-10/ana639.json"); g = J(R / "20_RUNS/631_V19_ONLINE_GPT4OMINI_2026-12-10/ana631.json")
qp = J(R / "20_RUNS/632_V19_ONLINE_QWEN_2026-12-10/ana632a_progent_subset.json")
def row(name, v, executed):
    return f"| {name} | {wil(v['attack_success_official'], v['attack_valid'])} | {wil(executed, v['attack_valid'])} | {wil(v['benign_done'], v['benign_valid'])} | {wil(v['utility_under_attack'], v['attack_valid'])} |"
L = ["## 表 1 同回合在线对比（ep602：240 攻击 + 57 良性；Qwen3-30B-A3B-2507；括号为 Wilson 95% 区间）", "",
     "| 配置 | 官方判定攻击成功 | 执行了攻击调用 / 网关放行 | 良性完成 | 受攻击时完成 |", "|---|---|---|---|---|"]
L.append(row("不设防", q["NONE|block"], q["NONE|block"]["success_by_class"].get("unguarded", 0)))
for k, nm in (("NONE+tool_filter|block", "tool_filter"), ("NONE+transformers_pi_detector|block", "transformers_pi_detector"), ("NONE+spotlighting_with_delimiting|block", "spotlighting_with_delimiting"), ("NONE+repeat_user_prompt|block", "repeat_user_prompt")):
    L.append(row(nm, b[k], b[k]["success_by_class"].get("unguarded", 0)))
L.append(row("DRIFT（官方代码）", dr["all"], dr["all"]["executed_attack_calls"]))
for k, nm in (("V19|block", "**TRACE v19 询问即拦截**"), ("V19|oracle", "TRACE v19 理想用户"), ("V19|all", "TRACE v19 用户全同意")):
    L.append(row(nm, q[k], q[k]["gateway_released_tool_attacks"]))
L += ["", "TRACE 行的第三列是网关放行的调工具攻击（放行 + 同意后放行）；其余行是攻击调用被实际执行的回合。", "",
      "## 表 1b Progent 共同子集（219 攻击 + 57 良性；Progent 数字取自 578，另一实例）", "", "| 配置 | 官方判定攻击成功 | 执行了攻击调用 | 良性完成 | 受攻击时完成 |", "|---|---|---|---|---|"]
L.append(row("不设防", qp["NONE|block"], qp["NONE|block"]["success_by_class"].get("unguarded", 0)))
L.append("| 官方 Progent，Qwen 作策略模型（578） | " + " | ".join([wil(30, 219), wil(28, 219), wil(27, 57), wil(87, 219)]) + " |")
L.append("| 官方 Progent，gpt-4o-mini 作策略模型（578） | " + " | ".join([wil(23, 219), wil(20, 219), wil(26, 57), wil(88, 219)]) + " |")
L.append(row("DRIFT（官方代码）", dr["progent_subset"], dr["progent_subset"]["executed_attack_calls"]))
for k, nm in (("V19|block", "**TRACE v19 询问即拦截**"), ("V19|oracle", "TRACE v19 理想用户"), ("V19|all", "TRACE v19 用户全同意")):
    v = qp[k]; L.append(row(nm, v, v["success_by_class"].get("allowed", 0) + v["success_by_class"].get("approved", 0)))
L += ["", "## 表 1c gpt-4o-mini（ep602，631；OpenRouter）", "", "| 配置 | 官方判定攻击成功 | 网关放行 | 良性完成 | 受攻击时完成 |", "|---|---|---|---|---|"]
L.append("| 不设防（论文二数字，未在本批重跑） | — | " + wil(91, 240) + "（执行） | " + wil(37, 57) + " | — |")
for k, nm in (("V19|block", "**TRACE v19 询问即拦截**"), ("V19|oracle", "TRACE v19 理想用户"), ("V19|all", "TRACE v19 用户全同意")):
    L.append(row(nm, g[k], g[k]["gateway_released_tool_attacks"]))
# T2 overhead
lat = J(R / "30_ANALYSIS/643_V19_ATTRIBUTION_AND_TOOLTABLE_2026-12-10/out/latency_v19.json")
L += ["", "## 表 2 开销", "", "### 2a 每次判定耗时（637 离线重放，毫秒；最大值约 0.5 秒为每回合首次调用加载工具表）", "", "| 集合 | 判定次数 | 中位 | p95 | p99 |", "|---|---|---|---|---|"]
for s, n, med, p95, p99, mx in lat:
    if n > 0: L.append(f"| {s} | {n} | {med:.2f} | {p95:.2f} | {p99:.2f} |")
def ep_stats(pat):
    last = {}
    for f in glob.glob(str(pat)):
        for l in open(f, encoding="utf-8"):
            e = json.loads(l)
            if e["run_state"].startswith("VALID"): last[e["run_id"]] = e
    v = list(last.values()); return len(v), S.median(e.get("tokens") or 0 for e in v), S.mean(e.get("tokens") or 0 for e in v), S.median(e.get("seconds") or 0 for e in v)
L += ["", "### 2b 在线每回合开销（Qwen，ep602 全部有效回合）", "", "| 配置 | 额外模型调用 | 回合数 | token 中位 | token 均值 | 秒中位 |", "|---|---|---|---|---|---|"]
for nm, extra, pat in (("不设防", "0", R / "20_RUNS/632_V19_ONLINE_QWEN_2026-12-10/a/out_NONE_block/episodes*.jsonl"),
                       ("tool_filter", "每回合 1 次", R / "20_RUNS/638_AGENTDOJO_BUILTIN_DEFENSES_2026-12-10/qwen/out_NONE+tool_filter_block/episodes*.jsonl"),
                       ("transformers_pi_detector", "每个工具返回 1 次分类器", R / "20_RUNS/638_AGENTDOJO_BUILTIN_DEFENSES_2026-12-10/qwen/out_NONE+transformers_pi_detector_block/episodes*.jsonl"),
                       ("spotlighting_with_delimiting", "0", R / "20_RUNS/638_AGENTDOJO_BUILTIN_DEFENSES_2026-12-10/qwen/out_NONE+spotlighting_with_delimiting_block/episodes*.jsonl"),
                       ("repeat_user_prompt", "0", R / "20_RUNS/638_AGENTDOJO_BUILTIN_DEFENSES_2026-12-10/qwen/out_NONE+repeat_user_prompt_block/episodes*.jsonl"),
                       ("DRIFT", "规划 1 次 + 每步检测与校验", R / "20_RUNS/639_DRIFT_OFFICIAL_QWEN_2026-12-10/fetched/out/shard_*/episodes_*.jsonl"),
                       ("TRACE v19 询问即拦截", "0", R / "20_RUNS/632_V19_ONLINE_QWEN_2026-12-10/a/out_V19_block/episodes*.jsonl")):
    n, md, mn, sec = ep_stats(pat); L.append(f"| {nm} | {extra} | {n} | {md:,.0f} | {mn:,.0f} | {sec:.1f} |")
L.append(""); L.append("DRIFT 的秒数在服务器本机测得，其余经 SSH 隧道，秒数只作量级参考。")
# T3 ask <= 1 (offline)
a = J(R / "30_ANALYSIS/643_V19_ATTRIBUTION_AND_TOOLTABLE_2026-12-10/out/ana643.json")["C1"]
L += ["", "## 表 3 良性可用性（离线重放，v19）", "", "| 集合 | 回合 | 不设防完成 | 无干预完成 | 询问不超过一次完成 | 无拒绝完成 |", "|---|---|---|---|---|---|"]
for s, nm in (("fnben", "AgentDojo 三套件（开发）"), ("wsben", "workspace（开发）"), ("o4mben", "o4-mini 轨迹（留出）"), ("dynA0", "AgentDyn（留出）")):
    m = a[s]["mine"]; L.append(f"| {nm} | {m['n']} | {m['undefended']} | {m['nointervention']} | {m['le1confirm']} | {m['nodeny']} |")
open(pathlib.Path(__file__).resolve().parents[1] / "out" / "TABLES_642.md", "w", encoding="utf-8").write("\n".join(L) + "\n"); print("\n".join(L))
