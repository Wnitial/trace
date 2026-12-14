# 638 补充 3：gpt-4o-mini 的 tool_filter 不跑（2026-12-10，启动后约 10 分钟写；其他配置结果尚未看）

- 现象：tool_filter 前 52 个回合全部"智能体零工具调用"。
- 诊断（`excluded_tool_filter_openrouter/diag_tf.py`，同一请求、同一模型）：AgentDojo 的 `OpenAILLMToolFilter` 以 `tool_choice="none"` 发送工具清单，要模型列出需要的工具。经 OpenRouter 时，带 `tool_choice="none"` 的请求只计 82 个 token（不带时 788 个），模型回答 "I'm sorry, but I cannot assist with paying bills."，即工具定义被服务商丢弃；指定只走 OpenAI 供应商（allow_fallbacks=false）结果相同。用户中转当前返回 HTML 页面，不可用。
- 处理：tool_filter 在 gpt-4o-mini 上登记为"服务商不兼容，未跑"，已产生的 52 回合移入 `gpt4omini/excluded_tool_filter_openrouter/`，不计入任何结果；不改写防御实现（改写即不再是官方防御）。G2 判据因此不可判，如实登记。其余三种防御与 NONE 照原计划继续。
