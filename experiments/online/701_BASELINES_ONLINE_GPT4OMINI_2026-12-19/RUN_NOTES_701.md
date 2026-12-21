# 701 运行记录（只记事实，不改预登记）

- 12-19 用户回“跑”（“CaMeL、MELON现在跑他”）。
- 启动前发现 `30_ANALYSIS` 中 60–531 号目录已被删除（用户：“我好像删了”，不在回收站），运行链依赖其中两处，均从哈希一致的副本恢复到原路径，各目录内有 RESTORED_701.md：
  - `257_AGENTDOJO_LIVE_ENGINEERING_2026-10-03\trace_ad_guard.py`（cc2540ac…，= 50_VERSIONS\CONTRACT_OC373 MANIFEST 记录）。
  - `181_AGENTDOJO_OFFLINE_REPLAY_2026-09-22\inputs\` 4 个任务行文件（= v7 冻结管线 FREEZE_MANIFEST 外部引用哈希）。
  - `405_…\answers405_agentdojo.json` 未恢复：oc372 在文件缺失时跳过，且 MELON 组（--arm NONE）不经过 TRACE 网关。
  - 凭据启动器 s244 未恢复，改经 keys_or579.py（见补充 1）。
- 冒烟（不计入）：MELON 2 回合 11,169 token；CaMeL 2 回合，代理计 12,634 token。均无技术失败。
- 正式运行：MELON `scripts/run701_melon.sh`（ac4ff230b145ecaa），本机 3 片，21:31 开始。CaMeL 服务器 `/root/autodl-tmp/r701/run701_camel.sh`（f5d993c9b3c6f7be），3 个套件进程，经反向隧道与本机 proxy701.py（上限 8,000,000 token）。服务器上 runner654.py / camel_common654.py / ep602.jsonl 哈希与预登记一致。
- 编号说明：30_ANALYSIS 中另有 700_CH5_…、701_CH5_…（另一会话的大论文审计），与本运行（20_RUNS\701）不是同一项。
- 21:48 MELON 三片跑完：297/297 有效，0 技术失败，2,105,370 token + 嵌入 15,635。
- 约 22:00 本机内存不足，Claude Code 终止了本机代理、隧道与轮询（非脚本问题）；CaMeL 因此出现 26 条 APIConnectionError。停止服务器 runner（首次 `pkill -f` 误断开自身 ssh 会话，随后按 pid 停止）。第一个代理计 6,331,339 token。
- 写补充 2（cc0f6016…）后，重启代理（camel/proxy2，上限 6,468,661，`timeout 3h`）与隧道（`timeout 3h`），服务器以 launcher2.log 续跑（--resume）。
- 22:55 banking 118/118、slack 89/93（user_task_14 RecursionError ×4，各 2 次）、travel 22/86；travel 每回合中位 23 万 token。用户决定追加预算跑完 travel。22:57 停 travel 单进程（被停进程写下的 DONE_travel.txt 会提前触发 Llama 下载，故把 dl700ms.sh 的等待条件改为 CAMEL_ALL_DONE.txt 并重启该脚本，未开始下载）。
- 写补充 3（bed1ebdb…）；代理 2 停止时计 2,362,956；代理 3 上限 19,105,705（`timeout 4h`）；22:59 起 `run701_travel.sh`（63075c8e075fc551）3 进程并行跑剩余 64 个 travel 回合（split701.py 8520795d…）。
- 约 23:25 本机内存不足，代理 3、隧道、轮询再次被 Claude Code 终止；23:31 按 pid 停服务器 travel 进程（此前 3 进程共 29 个有效、9 个连接错误）。代理 3 计 5,205,607；代理 4 上限 13,900,098（`timeout 2h`），隧道 `timeout 2h`；同一 run701_travel.sh 以 --resume 续跑（launcher4.log）。改为前台轮询，避免会话空闲时后台任务被回收。
