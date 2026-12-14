# 645 补充 2：运行中断与续跑（2026-12-10）

- 约 07:00 本机内存紧张，Claude Code 自动终止了全部后台命令（隧道、驱动、分片）。当时 V19-block 已完成 325 / 325，NONE-block 287（另 2 个 PROVIDER_ERROR），V19-all 113。用户随后重新开机服务器（容器重启，vLLM 与检测器进程不在），用户回复"已开机"后续跑。
- 续跑前看过的中期计分（`out/ana645_interim.json`）：V19-block 的 K1–K5 官方成功 0；B1 banking 放行 5（均为用户请求付款的任务）。判据与预测不因此改变。
- 续跑：vLLM 以完全相同的参数重启（`serve_q30.sh`，`--gpu-memory-utilization 0.88`，seed 0），同一运行器 `--resume`：只补跑未完成与非 VALID 的回合，计分时每个回合只取最后一次有效结果。并行度由 6 降为 3。
