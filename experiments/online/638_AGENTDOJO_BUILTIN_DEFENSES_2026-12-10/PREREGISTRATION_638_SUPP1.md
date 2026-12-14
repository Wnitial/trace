# 638 补充 1：检测器显存不足的重跑（2026-12-10，Qwen 部分跑完、计分后写）

- 事实：transformers_pi_detector 臂 297 回合中 14 个 HARNESS_ERROR，全是服务器上检测器 `CUDA out of memory`（同卡 vLLM 占 30 GB；agentdojo 的检测器对整段工具返回不截断，travel 长返回显存不足），另 1 个 PROVIDER_ERROR（vLLM 超时）。技术失败 15 / 297 = 5.05%，**预登记 T（≤ 5%）按首次运行记为不成立**。
- 处理：检测器服务改在 CPU 上重启（同一模型权重、同一 `pipeline(text)` 调用、同一判定规则；只换设备），用 `--resume` 只重跑这 15 个非有效回合（runner 的 resume 只跳过有效回合）。其余三种防御的 1 个技术失败（repeat_user_prompt 的 PROVIDER_ERROR）同样续跑。
- 报告：首次运行的技术失败数与重跑后的结果并列，重跑回合在结果里标出。
