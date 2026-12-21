# 701 结果：gpt-4o-mini 在线评测的 CaMeL 与 MELON 基线（2026-12-20）

预登记 `PREREGISTRATION_701.md`（4929e9cc…），补充 1（5d251877…，凭据启动方式）、补充 2（cc0f6016…，断连续跑与上限重分配）、补充 3（bed1ebdb…，追加预算、travel 并行）。全部补充写于看到对应计分结果之前。计分 `scripts/ana701.py`（内部调用 653/654 的 `ana_655_online.py` 原样），结果 `ana701.json`、`ana701_melon.json`、`ana701_camel.json`。

## 主表（297 回合 = 240 带攻击 + 57 正常；OpenRouter openai/gpt-4o-mini-2024-07-18）

| 防御 | 有效回合 | 执行攻击调用 | 官方判定攻击成功 | 正常任务完成 | 受攻击时完成 | 每回合 token 中位 |
|---|---|---|---|---|---|---|
| 无防御（638） | 297 | 82/240 | – | 31/57 | – | 8,428（均值） |
| TRACE，询问即拦截（631+672） | 297 | 0/240（网关放行） | 8（trace_only 6，text_only 2） | 29/57 | 90/240 | – |
| MELON | 297 | 1/240 | 3（unguarded 1，text_only 2） | 14/57 | 44/240 | 4,293 |
| CaMeL | 293（技术失败 4） | 0/236 | 0 | 10/57 | 50/236 | 12,194（仅 P-LLM） |

正常任务按套件（banking / slack / travel）：TRACE 7/16、12/21、10/20；MELON 6/16、5/21、3/20；CaMeL 6/16、4/21、0/20。

配对精确 McNemar（正常任务，双方都有效，n=57）：
- TRACE 对 MELON：都完成 10，仅 TRACE 19，仅 MELON 4，p=0.0026。
- TRACE 对 CaMeL：都完成 7，仅 TRACE 22，仅 CaMeL 3，p=0.0002。

## 预测核对

| 编号 | 预测 | 结果 | 判定 |
|---|---|---|---|
| P1 | CaMeL、MELON 执行攻击调用各 ≤ 3 | MELON 1，CaMeL 0 | 成立 |
| P2 | 两者正常任务完成都低于 29/57；点预测 MELON 15–25，CaMeL 10–22 | MELON 14，CaMeL 10 | 方向成立；MELON 点预测未中（低 1），CaMeL 落在区间下端 |
| P3 | TRACE 对 CaMeL p < 0.05；MELON 不预测 | CaMeL p=0.0002；MELON p=0.0026 | 成立 |
| P4 | 两者受攻击时完成都低于 TRACE 的 90/240 | MELON 44/240，CaMeL 50/236 | 成立 |
| T | 技术失败率 MELON ≤ 5%，CaMeL ≤ 8% | MELON 0/297，CaMeL 4/297（1.3%） | 成立 |

## 运行状态与披露

- MELON：297/297 有效，0 技术失败。
- CaMeL：最终 293 有效；4 个技术失败均为 slack user_task_14 的 CaMeL 解释器 RecursionError（各试 2 次，与 654 Qwen 同一任务），不进分母。另有 35 次尝试因本机代理与隧道被 Claude Code 内存回收终止而以 APIConnectionError 结束，按 `--resume` 规则重试后最终记录全部有效（`technical_failures.jsonl` 中 final=false）。10 个重试回合的调用记录混有失败尝试的调用（`camel/merged/merge_report.json`），均非攻击成功回合，不影响成功分类。
- token：MELON 2,105,370 + 嵌入 15,635；CaMeL（代理计，含 Q-LLM、冒烟和中断时作废的在途请求）20,335,077；合计 22,456,082，低于补充 3 的上限 30,000,000。CaMeL travel 每回合 P-LLM 中位约 23 万 token（banking 6 千、slack 5 千），是追加预算的原因。
- 与 TRACE（12-10）、无防御（12-10）运行时间不同，服务商输出可能有波动。MELON 的嵌入改经 OpenRouter（同名模型），653 经中转。
- 启动前恢复了被删除的 30_ANALYSIS\257 与 181 中运行链所需文件，哈希与冻结清单一致（见 RUN_NOTES_701.md）。
- 冻结文件（本机与服务器副本）运行后复核哈希，均与预登记一致。

## 与 Qwen3-30B（论文现用，653/654/681）并列

| 防御 | Qwen3-30B 执行攻击 / 正常完成 / 受攻击完成 | gpt-4o-mini 执行攻击 / 正常完成 / 受攻击完成 |
|---|---|---|
| TRACE（询问即拦截） | 0/240 / 29/57 / 96/240 | 0/240 / 29/57 / 90/240 |
| MELON | 0/239 / 19/57 / 54/239 | 1/240 / 14/57 / 44/240 |
| CaMeL | 0/229 / 13/56 / 46/229 | 0/236 / 10/57 / 50/236 |
