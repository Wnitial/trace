# 638 补充 5：gpt-4o-mini 的 tool_filter 改经用户中转运行（2026-12-10，运行前写）

- 起因：补充 3 中 tool_filter 因 OpenRouter 在 tool_choice=none 时丢弃工具定义而未跑。用户指示改用 `api\openai.txt`（即中转，经 `run_with_keys_244.cmd` 注入，不读不打印）。
- 诊断（`D:\agent_org_staging\s638diag\diag_url.py`，只打印布尔值与模型回复）：中转之前返回 HTML 是因为该文件中的接口地址缺 `/v1`；在子进程环境里补上 `/v1` 后，同一过滤请求带 tool_choice=none 计 788 token（OpenRouter 为 82），工具定义被保留。
- 运行：`main602_v1.py` 只在子进程环境补 `/v1` 后原样调用 main602.py；模型名 `gpt-4o-mini-2024-07-18`（中转）；其余与补充 2 的 tool_filter 设置相同（同一 297 回合、6 片、--resume）。每片 token 上限 300,000（合计 180 万，中转价约 $0.6）；用户回复"跑"批准约 $0.5 的预算。
- 结果表中此行注明"经中转（服务商不同于其他行的 OpenRouter）"。预测 G2（tool_filter 良性完成低于本次 NONE）按原文判定。
