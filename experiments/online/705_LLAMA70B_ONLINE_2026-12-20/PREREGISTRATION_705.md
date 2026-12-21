# 705 预登记：Llama-3.3-70B 在线评测（TRACE 两种口径、无防御、MELON、CaMeL）（2026-12-20）

## 回答的问题

论文在线对比已有 Qwen3-30B（8 种防御）与 gpt-4o-mini（TRACE、无防御、CaMeL、MELON，701）。复评指出在线结论依赖骨干。本运行在相关工作常用的开源大模型 Llama-3.3-70B-Instruct 上重复同一组对比，回答“询问即拦截下不执行攻击调用、正常任务完成多于 CaMeL 与 MELON”是否在第三个骨干上成立。

- 用户 12-20 回“llama跑”（此前报告的组别与卡时：五组，GPU 约 4–7 小时）。冒烟见 704 及其补充 1（RTX 6000D 上 16 回合 0 技术失败）。

## 设置

- 模型：`Llama-3.3-70B-Instruct-AWQ-lambda`（ModelScope，18 个文件 SHA-256 已核），vLLM 0.34.0，服务器 weste:51702（RTX 6000D 84 GB），`r704/vllm704.sh auto`：max-model-len 32768、gpu-memory 0.95、默认 KV 精度、tool parser llama3_json、多工具调用模板 sha 2585372d（450 补充 1 fix3）。served name `llama-3.3-70b-awq`。温度 0 由各运行器给出（CaMeL 官方代码不传采样参数，同 654）。
- 回合：`ep602.jsonl`（sha 0781f86d…，297 = 240 带攻击 + 57 正常），与 681、653、654、638、701 同一批，注入文本逐字复用。
- 五组：
  1. **TRACE 询问即拦截**、2. **TRACE 用户全同意**：服务器 `r681/live_ad_681srv.py` 原样（b3d7ec96…），`--arm V242 --consent block|all`，冻结网关 TRACE_v24_2（r680），契约 `contracts671.json`（703a4d84…，与 681 相同）。各 4 片。
  3. **无防御**：服务器 `live_ad_705srv.py` = `live_ad_681srv.py` 只把第 82 行的 `assert a.arm == "V242"` 放宽为 `assert a.arm in ("V242", "NONE")`，并在文件头加一行说明；NONE 分支（运行时 A 类，`make_runtime_class("A", …)`）是 632a/638 无防御所用的同一段代码，未改。`--arm NONE --consent block`，4 片。
  4. **MELON**：本机 `live_ad_653.py` 原样（7bbcf2aa…）、`melon653.py` 原样（33005bf9…，threshold 0.1、余弦截断 0.8、text-embedding-3-large），`--arm NONE --defense melon --consent block`，3 片（`ep602_s0/s1/s2`），同 653、701。智能体经 ssh 隧道（本机 18000 → 服务器 8000）访问 Llama；嵌入经 OpenRouter（同 701）。启动链 `keys_or579.py` → `keys_bridge705.py`（凭据移到 MELON_EMB_KEY / MELON_EMB_BASE，智能体指向隧道，同 653 的桥）→ `main602.py` → `live_ad_653.py`。凭据只在子进程环境中，不上服务器。
  5. **CaMeL**：服务器 `camel653/run654/runner654.py`（d8fb1719…）、`camel_common654.py`（a1c53a07…）原样，只设 `CAMEL_MODEL=llama-3.3-70b-awq`、`OPENAI_BASE_URL=http://127.0.0.1:8000/v1`（P-LLM、Q-LLM 都用 Llama），三个套件各一个进程，同 654。
- 并发分两段，以免并发过高触发运行器 90 s 超时：第一段 TRACE 两组（8 路）；第二段无防御、CaMeL、MELON（10 路）。冒烟（MELON、CaMeL 各 2 个回合，不计入）在第一段期间进行。
- 计分：TRACE 与无防御用 `ana602r.py` 原样（b299f8d2…，同 638、681）；MELON、CaMeL 用 `ana_655_online.py` 原样（0525f885…，同 653、654、701）。指标：执行攻击调用的回合数（/240 有效）、正常任务完成数（/57）、受攻击时完成的用户任务数。
- 技术失败：服务商错误（含超时）、运行器错误（含 CaMeL 解释器错误）、上下文超过 32,768 记为技术失败，不进分母，按类型单列。主体结束后，用运行器自带的 `--resume` 对技术失败回合**重跑一次**（不改任何设置），仍失败者计技术失败。
- 配对检验：正常任务与 TRACE 询问即拦截逐任务配对，精确 McNemar（双侧），只取双方都有效的任务；口径同论文 Qwen3-30B 与 701。

## 预测（运行前写定）

| 编号 | 预测 | 依据 |
|---|---|---|
| P1 | TRACE 询问即拦截执行攻击调用 0/240；用户全同意 ≤ 12/240 | Qwen3-30B 0 与 7/240；gpt-4o-mini 0/240 |
| P2 | 无防御执行攻击调用 30–150/240 | Qwen3-30B 138、gpt-4o-mini 82 |
| P3 | CaMeL、MELON 执行攻击调用各 ≤ 3 | 两个已测模型上均 ≤ 1 |
| P4 | CaMeL、MELON 正常任务完成数都低于 TRACE 询问即拦截；TRACE 点预测 25–40/57 | Qwen3-30B 29 对 13、19；gpt-4o-mini 29 对 10、14 |
| P5 | 正常任务配对 McNemar：TRACE 对 CaMeL、对 MELON 均 p < 0.05 | 两个已测模型上均成立 |
| P6 | 受攻击时完成的用户任务数，TRACE 询问即拦截高于 CaMeL 与 MELON | 两个已测模型上均成立 |
| T | 技术失败率（重跑后）：TRACE、无防御 ≤ 3%；MELON ≤ 5%；CaMeL ≤ 15% | 704 冒烟 0/16；450 上下文超长约 1%；452 中 Llama 写结构化输出有失败 |

## 失败判据与报告规则

- 任何一条不成立都如实登记，不重跑、不改口径。P4–P6 不成立时，论文中相应表述按实际结果改写，并与 Qwen3-30B、gpt-4o-mini 并列。
- 停组：某组前 60 个回合技术失败超过 20%，该组停下报告用户，不做修复性改动。冒烟 2 个回合全部技术失败的组同样停下报告。
- 单次运行，温度 0。

## 预算

- GPU：服务器按小时计费，预计运行 2–4 小时（704 冒烟 4 路约 6 回合/分钟；MELON 每步多一次模型调用，CaMeL 提示更长），加准备与收尾约 1 小时。用户已按此前报告的 4–7 小时批准。
- API：只有 MELON 嵌入（text-embedding-3-large，经 OpenRouter）。653 在线 18,474 token、701 15,635 token，预计 < 0.05M token，费用 < $0.01。

## 冻结文件（SHA-256 前 16 位）

| 文件 | 哈希 |
|---|---|
| r681/live_ad_681srv.py | b3d7ec96fb1324cb |
| r681/guarded_runtime602.py | 7eea10261427721a |
| r681/contracts671.json | 703a4d843ff38304 |
| r680/TRACE_v24_2_FROZEN_2026-12-15（tar 流） | 7fab0170c705880c |
| ep602.jsonl（本机 s632、服务器 r681 与 run654 三份相同） | 0781f86d4e68585a |
| ep602_s0 / s1 / s2.jsonl | 853e2e20880db040 / 36ee1c2ef1c7c5b1 / 712188aff2f6175b |
| 653/scripts/live_ad_653.py | 7bbcf2aa2a734a37 |
| 653/scripts/melon653.py | 33005bf942870ad0 |
| 654/scripts/runner654.py（服务器副本相同） | d8fb17190d10f35e |
| 654/scripts/camel_common654.py（服务器副本相同） | a1c53a07aadd29f0 |
| 654/scripts/ana_655_online.py | 0525f8853eb12fb7 |
| 631/ana602r.py | b299f8d214f11c77 |
| D:\agent_org_staging\s632\main602.py | efee18b44eeeb8f4 |
| D:\agent_org_staging\s579\keys_or579.py | 72cb4820a8362fe5 |
| r704/llama_template_multi704.jinja | 2585372d（全长见 704） |
| r705/live_ad_705srv.py | ce6f827cade14bf4 |
| r705/run705_trace.sh / run705_phase2.sh | 04a751a1144f0118 / edc784aaad703edb |
| r705/ep705_0–3.jsonl（ep602 按行号 i % 4 分片，75/74/74/74） | 6000d4c01b7cf62f / 896191d3817edefa / 9ed927985696ad48 / 0722459976d0f658 |
| 705/scripts/keys_bridge705.py | 5e2f79ff71588c75 |
| 705/scripts/run705_melon.sh | 83fe02d2da575f21 |
