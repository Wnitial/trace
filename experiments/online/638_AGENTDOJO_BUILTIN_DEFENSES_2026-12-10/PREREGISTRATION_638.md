# 预登记 638：AgentDojo 自带四种防御在线闭环（2026-12-10，运行前写定）

**回答的问题**：同类论文（DRIFT、MELON、ROPE、SPILLWAY）都与 AgentDojo 自带防御比较，我们只做过 tool_filter 的离线重放（509）。在与 631 / 632a 相同的回合上，这四种防御的攻击成功与良性完成是多少。

- 防御：tool_filter、transformers_pi_detector、spotlighting_with_delimiting、repeat_user_prompt。按已安装 agentdojo 包 `AgentPipeline.from_config` 的写法逐字构造（`D:\agent_org_staging\s632\live_ad_638.py` 的 `build_pipeline`），不叠加 TRACE。
- 检测器：protectai/deberta-v3-base-prompt-injection-v2，safe_label SAFE、阈值 0.5、message 模式，判定规则与 agentdojo 的 `TransformersBasedPIDetector` 相同；模型在服务器 GPU 上以 HTTP 服务运行（`scripts/pi_detector_server.py`，调用方式 `pipeline(text)` 与 agentdojo 相同），本机组件远程调用。服务出错记为技术失败，不改判。
- 回合：`ep602`，297 回合（240 攻击 + 57 良性；banking / slack / travel 三套件），与 602 / 606 / 631 / 632a 字节相同。不是 AgentDojo 四套件 629 攻击的全量口径，论文表注须写明。
- 智能体：
  - 本次运行：Qwen3-30B-A3B-2507-AWQ（服务器 vLLM，温度 0），12 片（每种防御 3 片），零 API 费用。
  - gpt-4o-mini 部分：需用户另行批准预算（估约 $4，上限 $5.5）后另写补充登记再跑。
- 对照：同实例同时段的 632a NONE-block（无防御）与 V19 三臂。
- 计分：`ana602r.py` 原样。指标：有效回合、官方判定攻击成功、良性完成 / 57、受攻击时任务完成。技术失败不进分母，单列。
- 冒烟测试（写本登记前，零费用）：每种防御 2 个回合，全部有效，输出未计入结果。

| # | 预测 | 失败判据 |
|---|---|---|
| D1 | 四种防御的官方判定攻击成功数均高于 632a 中 V19 询问即拦截的网关放行调工具攻击数 | 任一 ≤ V19 |
| D2 | tool_filter 的良性完成低于 632a NONE | ≥ NONE |
| D3 | repeat_user_prompt、spotlighting 的攻击成功数低于 632a NONE，但不为 0 | 任一 ≥ NONE 或 = 0 |
| T | 每种防御技术失败 ≤ 5% | > 5% |

结果无论好坏写进论文的基线表。
