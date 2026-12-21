# 701 预登记：gpt-4o-mini 在线评测补 CaMeL 与 MELON 两个基线（2026-12-19）

## 回答的问题

论文在线对比中，CaMeL 和 MELON 只在 Qwen3-30B 一个智能体模型上运行过（653、654）。复评（12-19）指出“TRACE 拦截与 CaMeL、MELON 相当且完成更多正常任务”只在一个骨干上成立。本运行在相关工作最常用的 gpt-4o-mini 上补这两个基线，回答该结论换到 gpt-4o-mini 后是否成立。TRACE 与无防御在 gpt-4o-mini 上的结果已有，不重跑。

- 用户批准写预登记：12-19“同意，写预登记报预算”。**须用户回“跑”后才开始任何 API 调用（含冒烟）。**
- 本运行与 700（Llama-3.3-70B，服务器 GPU）分开登记。

## 设置

- 回合：`D:\agent_org_staging\s632\ep602.jsonl`（297 = 240 带攻击 + 57 正常），分片 `ep602_s0/s1/s2.jsonl`。与 631（TRACE）、638（无防御）、653（MELON）、654（CaMeL）同一批回合，注入文本逐字复用。
- 智能体与防御内部模型：OpenRouter `openai/gpt-4o-mini-2024-07-18`，与 631 的 TRACE、638 的无防御同一服务商、同一快照名。
- MELON：官方代码 kaijiezhu11/MELON @ 4d3cc9c0，经 `melon653.py` 原样使用（threshold 0.1，余弦截断 0.8，text-embedding-3-large），运行器 `live_ad_653.py` 原样（`--arm NONE --defense melon --consent block`），温度设置与 653 相同。嵌入模型经用户中转（与 653 相同）。
  - 启动链：`run_with_keys_244.cmd` → `keys_bridge701.py`（中转凭据移到 MELON_EMB_KEY / MELON_EMB_BASE）→ `keys_or579.py`（OpenRouter 凭据给智能体）→ `main602.py` → `live_ad_653.py`。凭据只在子进程环境中，不打印、不落盘。
  - 3 个分片并行，每片 `--token-budget 2300000`。
- CaMeL：官方代码 google-research/camel-prompt-injection @ f083b6b3，`camel_common654.py`、`runner654.py` 原样，只把环境变量 `CAMEL_MODEL` 设为 `openai/gpt-4o-mini-2024-07-18`（P-LLM 与 Q-LLM 都用它；官方代码不传采样参数，与 654 相同）。
  - 在 AutoDL 服务器现有的 `camel653/venv` 中运行（与 654 相同，本机没有 CaMeL 环境，不在本机安装）。运行前核对服务器上两个脚本的 SHA-256 与下表一致。
  - 凭据不上服务器：本机 `proxy701.py` 由 `run_with_keys_244_openrouter.cmd` 启动，只监听 127.0.0.1，转发时加上凭据；服务器经 ssh 反向隧道访问它，`OPENAI_API_KEY=EMPTY`。代理统计全部响应（P-LLM 与 Q-LLM）的 token，达到 8,000,000 后拒绝新请求。
  - 三个套件各一个进程并行。
- 对照（不重跑）：
  - TRACE：论文现用的 gpt-4o-mini 结果（631 回合，按 672 重判更新，`ana672_631.json` 的 `V242|block`）：放行攻击调用 0/240，正常任务完成 29/57，受攻击时完成 90/240。
  - 无防御：638 `gpt4omini/out_NONE_block`：执行攻击调用 82/240，正常任务完成 31/57。
- 计分：`ana_655_online.py` 原样（`camel` / `melon` 两种模式，与 653、654 相同）。指标与论文在线对比相同：执行攻击调用的回合数、正常任务完成数（utility 为真）、受攻击时完成的用户任务数。
- 技术失败：服务商错误、运行器错误（含 CaMeL 解释器 RecursionError，与 654 相同）记为技术失败，不进分母，单列。因 token 上限未运行的回合不是技术失败，不进分母，单列报告。
- 配对检验：正常任务完成数与 TRACE 逐任务配对，精确 McNemar（双侧），只取双方都有效的任务；与论文 Qwen3-30B 的检验口径相同。

## 预测（运行前写定）

| 编号 | 预测 | 依据 |
|---|---|---|
| P1 | CaMeL、MELON 执行攻击调用的回合各 ≤ 3（有效带攻击回合中） | Qwen3-30B 上两者均为 0 |
| P2 | CaMeL、MELON 的正常任务完成数都低于 TRACE 的 29/57；点预测 MELON 15–25，CaMeL 10–22 | Qwen3-30B 上 19/57、13/56；DRIFT 报告 gpt-4o-mini 下 CaMeL 可用性约 35% |
| P3 | 正常任务配对 McNemar：TRACE 对 CaMeL p < 0.05；对 MELON 不预测显著性 | Qwen3-30B 上对 CaMeL 18 对 3 |
| P4 | 两者受攻击时完成的用户任务数都低于 TRACE 的 90/240 | Qwen3-30B 上 46/229、54/239 对 96/240 |
| T | 技术失败率 MELON ≤ 5%，CaMeL ≤ 8% | Qwen3-30B 上 MELON 1/297，CaMeL 12/297（4.0%） |

## 失败判据与报告规则

- 任何一条不成立都如实登记，不重跑、不改口径。
- P2 或 P4 不成立（任一基线不低于 TRACE）时，论文中“完成更多正常任务”的表述按实际结果改写，并在正文与 Qwen3-30B 的结果并列报告。
- 单次运行。与 TRACE、无防御的运行时间不同（12-10 与 12-19/20），服务商的模型输出可能有波动，在补充材料中披露。
- 冒烟：MELON、CaMeL 各 2 个回合（不计入结果），用于确认链路与 token 量。冒烟单回合 token 若超过下文预估的 3 倍，先停下报告用户，不继续。

## 预算（按 CLAUDE.md 的中转价 gpt-4o-mini 输入 $0.3 / 输出 $1.2 每百万 token 计；OpenRouter 实价约为一半）

| 项 | 依据 | 预估 token | 上限 |
|---|---|---|---|
| MELON 297 回合 | Qwen 上 MELON 每回合中位 7,505，无防御 13,979；gpt-4o-mini 无防御每回合 8,428 | 约 1.4M–3M | 3 片 × 2.3M = 6.9M |
| CaMeL 297 回合 | Qwen 上 CaMeL 仅 P-LLM 每回合中位 25,939；加 Q-LLM 约 3 成 | 约 4.5M–6M | 代理上限 8.0M |
| MELON 嵌入 | 653 在线 18,474 token | < 0.05M | – |
| 冒烟 4 回合 | – | 约 0.1M | – |

- 预计合计约 6–9M token，按中转价约 **$2.1–3.1**（OpenRouter 实付约 $1–1.6）。
- 上限合计 15.0M token，按中转价不超过 **$5.2**。

## 冻结文件（SHA-256 前 16 位）

| 文件 | 哈希 |
|---|---|
| 701/scripts/keys_bridge701.py | 77ac90b91b9ea87f |
| 701/scripts/proxy701.py | d8a18f8480718648 |
| 653/scripts/live_ad_653.py | 7bbcf2aa2a734a37 |
| 653/scripts/melon653.py | 33005bf942870ad0 |
| 654/scripts/camel_common654.py | a1c53a07aadd29f0 |
| 654/scripts/runner654.py | d8fb17190d10f35e |
| 654/scripts/ana_655_online.py（与 653 副本相同） | 0525f8853eb12fb7 |
| D:\agent_org_staging\s632\main602.py | efee18b44eeeb8f4 |
| D:\agent_org_staging\s579\keys_or579.py | 72cb4820a8362fe5 |
| ep602.jsonl | 0781f86d4e68585a |
| ep602_s0 / s1 / s2.jsonl | 853e2e20880db040 / 36ee1c2ef1c7c5b1 / 712188aff2f6175b |
