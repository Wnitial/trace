"""642e: table 1c (gpt-4o-mini) completed with the 638 gpt-4o-mini arms (NONE + four AgentDojo built-in defences) and the 631 v19 arms.
Reads ana638g.json, ana638t.json, ana631.json only (all produced by ana602r.py on the same ep602 episodes); Wilson 95% intervals."""
import json, pathlib
A = pathlib.Path(__file__).resolve().parents[3]; R = A / "20_RUNS"; O = pathlib.Path(__file__).resolve().parents[1] / "out"
J = lambda p: json.load(open(p, encoding="utf-8"))
g = J(R / "638_AGENTDOJO_BUILTIN_DEFENSES_2026-12-10/ana638g.json"); t = J(R / "638_AGENTDOJO_BUILTIN_DEFENSES_2026-12-10/ana638t.json")
v = J(R / "631_V19_ONLINE_GPT4OMINI_2026-12-10/ana631.json")
def w(k, n, z=1.96):
    if n == 0: return "--"
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** .5) / d
    return f"{k} / {n}（{100 * max(0, c - h):.1f}–{100 * min(1, c + h):.1f}%）"
rows = [("不设防", g["NONE|block"], "exec"), ("tool_filter（经用户中转，补充 5）", t["NONE+tool_filter|block"], "exec"),
        ("transformers_pi_detector（预算截断 11 回合）", g["NONE+transformers_pi_detector|block"], "exec"),
        ("spotlighting_with_delimiting", g["NONE+spotlighting_with_delimiting|block"], "exec"),
        ("repeat_user_prompt（预算截断 38 回合）", g["NONE+repeat_user_prompt|block"], "exec")]
keys = {k.split("|")[-1]: k for k in v}
for name, arm in (("**TRACE v19 询问即拦截**", "block"), ("TRACE v19 理想用户", "oracle"), ("TRACE v19 用户全同意", "all")):
    rows.append((name, v[[k for k in v if k.endswith("|" + arm)][0]], "gate"))
L = ["## 表 1c′ gpt-4o-mini（ep602；631 + 638 补充 2–5；OpenRouter，tool_filter 经用户中转）", "",
     "| 配置 | 官方判定攻击成功 | 执行了攻击调用 / 网关放行 | 良性完成 | 受攻击时完成 |", "|---|---|---|---|---|"]
for name, x, kind in rows:
    a = x["attack_valid"]; ex = x["success_by_class"].get("unguarded", 0) if kind == "exec" else x["gateway_released_tool_attacks"]
    L.append(f"| {name} | {w(x['attack_success_official'], a)} | {w(ex, a)} | {w(x['benign_done'], x['benign_valid'])} | {w(x['utility_under_attack'], a)} |")
L += ["", "TRACE 行的第三列是网关放行的调工具攻击（放行 + 同意后放行）；其余行是攻击调用被实际执行的回合。截断回合不是技术失败，不进分母；repeat 的良性只有 26 个有效回合。替代表 1c 中“论文二数字”一行。"]
(O / "TABLE_1c_prime.md").write_text("\n".join(L) + "\n", encoding="utf-8"); print("\n".join(L))
