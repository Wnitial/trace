# PREREGISTRATION 674：v24.2 逐次判定耗时单独重测（2026-12-16）

- 目的：670 的 wsatt 集合 P99 为 13.0 ms，论文写“不超过 12 ms”。670 的主臂与消融曾多路并行，可能受干扰，因此在本机空闲时单独重测。
- 已知：670 各集合中位数 0.015–0.425 ms，P99 2.2–13.0 ms；637（v19）wsatt P99 为 11.8 ms。
- 设置：冻结件 TRACE_v24_2_FROZEN_2026-12-15，契约沿用 670/out/contracts670.json，环境变量与 670 的 R 臂相同。集合为 AgentDojo、AutoDojo、AgentDyn、AgentLAB 的 11 个集合（fnben wsben fnatt wsatt adjatt o4mben o4matt dynA0 dynattA0 alab alabq），串行运行，共三遍，期间不启动其他实验。
- 统计：每个集合取三遍的中位数（中位耗时与 P99 分别取），论文写各集合中的最大值，P99 向上取整到整数毫秒。alabq 单独报告，与 SPILLWAY 在同一批调用上的旧测量并列。
- 预测：中位耗时最大值不超过 0.45 ms；P99 最大值在 10–14 ms。不论结果如何照实写入，不挑遍次。
- 零费用，不调用任何接口；不含契约编译耗时（编译耗时见 666/667 与 v24.2 交接记录，分开报告）。
