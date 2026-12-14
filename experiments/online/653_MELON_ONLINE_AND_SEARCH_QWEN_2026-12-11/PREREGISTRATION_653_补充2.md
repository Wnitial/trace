# 预登记 653 补充 2（运行前写定）

- 12-11 09:29 本机 Claude Code 进程退出，重跑中的 s1 随之中断，已写出 67 / 99 回合（`episodess1.jsonl`）；之后服务器 weste:22893 余额耗尽关机。
- 剩余 32 回合改在用户的另一台服务器（weste:31388，RTX 6000D）上以 `--resume` 续跑。该机已有第二篇论文开机自启的 vLLM：模型文件 4 个分片 SHA256 与本实验所用逐一相同（5e946d45 / 2b1100db / 812ad416 / 44c6eff7），vLLM 0.34.0、torch 2.14.0、transformers 5.22.2 相同，`--seed 0 --max-model-len 32768 --tool-call-parser hermes` 相同；只有 `--gpu-memory-utilization` 为 0.82（原 0.88），且与另一任务共用 GPU。智能体温度 0。
- 代码、数据集、判据不变。已写出的 67 回合不重跑。
