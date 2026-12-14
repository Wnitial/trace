# 638 补充 2：gpt-4o-mini 部分（2026-12-10，运行前写定）

- 用户批准（"效果好的话就跑"，回应 Claude 报的预算：四种防御加不设防约 1,270 万 token，中转价约 $4.2，OpenRouter 约一半）。
- 智能体：`openai/gpt-4o-mini-2024-07-18`，经 OpenRouter（`run_with_keys_244_openrouter.cmd`，与 631 相同）。温度、系统提示、防御构造与 Qwen 部分相同（`live_ad_638.py`）。
- 配置：tool_filter、transformers_pi_detector、spotlighting_with_delimiting、repeat_user_prompt，外加不设防 NONE（论文二的 gpt-4o-mini 不设防数字来自另一时间和服务商，本次同服务商重跑）。每种 6 片（ep602_p0..p5），共 30 片；每片 token 上限 700,000，总上限 2,100 万。
- 检测器：服务器 GPU 独占（vLLM 已停），同一模型、同一判定规则。
- 计分：`ana602r.py` 原样；V19 对照取 631。

| # | 预测 | 失败判据 |
|---|---|---|
| G1 | 四种防御的官方判定攻击成功数均高于 631 V19 询问即拦截的网关放行数（0） | 任一 ≤ 0 |
| G2 | tool_filter 良性完成低于本次 NONE | ≥ NONE |
| G3 | repeat_user_prompt、spotlighting 成功数低于本次 NONE 且不为 0 | 任一 ≥ NONE 或 = 0 |
| T | 每种配置技术失败 ≤ 5% | > 5% |
