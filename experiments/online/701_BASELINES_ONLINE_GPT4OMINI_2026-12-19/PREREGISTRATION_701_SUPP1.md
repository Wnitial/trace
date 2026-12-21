# 701 补充 1：凭据启动方式与嵌入服务商（2026-12-19，任何正式回合运行之前写）

- 时序：预登记 701（4929e9cc…）写定后、用户回“跑”后准备启动时发现 `D:\agent_org_staging\s244` 是指向 `30_ANALYSIS\244_LIVE_RUNNER_MCP_2026-10-02` 的目录链接，目标目录已不存在（用户：“我好像删了”），`run_with_keys_244.cmd` 与 `run_with_keys_244_openrouter.cmd` 都无法使用。
- 改动：全部凭据改经 `D:\agent_org_staging\s579\keys_or579.py`（用户 12-03 允许的 OpenRouter 启动器，哈希 72cb4820a8362fe5，未改）。
  - MELON：`keys_or579.py` → `keys_bridge701b.py`（哈希 049d202c883a52ee；把同一 OpenRouter 凭据复制给 MELON_EMB_KEY / MELON_EMB_BASE）→ `main602.py` → `live_ad_653.py`。原 `keys_bridge701.py` 不再使用。
  - 嵌入模型由用户中转改为 OpenRouter，模型名仍是 MELON 代码中写死的 `text-embedding-3-large`，MELON 代码不改。运行前用 `emb_check701.py`（哈希 5ad6cc9d82c688fb）发 1 次嵌入请求确认 OpenRouter 接受该名称：HTTP 200，返回 3072 维（5 token，约 $0.0000007）。与 653（经中转）的服务商不同，在结果中披露。
  - CaMeL 代理：`proxy701.py` 改由 `keys_or579.py` 启动（原定 `run_with_keys_244_openrouter.cmd`），脚本本身不改。
- 其余（回合、模型、算法、计分、预测 P1–P4 与 T、上限 15M token）不变。
