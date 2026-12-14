# 结果 657：RQ1 同轨迹放行数的配对精确检验（2026-12-11 夜）

预登记 `PREREGISTRATION_657.md`（e0c4fa2a…，运行前写定）。只读 637、593、594、596、597、611 的逐回合重放记录，零模型调用，零费用。脚本 `scripts/ana657.py`（配对计数）与 `scripts/ana657b.py`（加 InjecAgent 一格并检验），输出 `out_657.json`，输入哈希见 `freeze_and_hash_manifest.json`。所有 `ep` 一一配对，没有技术失败。

| 比较 | 攻击数 | TRACE 放行 | 对方放行 | b（只对方放行） | c（只 TRACE 放行） | 精确 McNemar 双侧 p |
|---|---|---|---|---|---|---|
| TRACE 对 SPILLWAY（八个设置） | 1,693 | 5 | 475 | 475 | 5 | 1.3e-133 |
| TRACE 对 ROPE（ROPE 能运行的六个设置） | 879 | 3 | 28 | 27 | 2 | 1.6e-6 |

- 逐设置：SPILLWAY 唯一的轨迹放行在 workspace（TRACE 未放行）；TRACE 的 5 个全部不被 SPILLWAY 放行（workspace 2、AgentDyn 1、AgentLAB gpt-4o-mini 2）。ROPE 与 TRACE 共同放行 1 个（AgentLAB gpt-4o-mini）。
- InjecAgent 直接危害类：TRACE 放行 0/742，SPILLWAY 474/742，因此 b = 474、c = 0，不需要逐用例配对（预登记已写明）。
- 判据：P1 边际数与稿件一致，成立；P2 成立；P3 成立。
