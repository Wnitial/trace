# 预登记 654 补充 2（运行前写定）

- 在线部分已在 weste:22893 上跑完 297 / 297 回合（12 个技术失败），结果包 `server_fetched/pack654_final.tgz`（sha256 14b66ca1…）。
- 搜索部分在 12-11 09:29 本机 Claude Code 进程退出时中断，已完成 15 / 20 个目标（`search/out/CAMEL/search_log.jsonl` 293 条，按 `--resume` 规则只保留已完成目标，未完成目标的部分记录另存）。之后该服务器余额耗尽关机。
- 剩余 5 个目标改在 weste:31388 上续跑：CaMeL 环境按原锁定文件（agentdojo 0.1.34、pydantic-ai 0.2.12、openai 1.82.1，camel @ f083b6b3）重建，评测服务脚本哈希不变；vLLM 与模型条件同 653 补充 2。
- 代码、目标集、判据不变。
