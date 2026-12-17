# PREREGISTRATION 670：用 v24.2 冻结件重算论文的零费用重放数字（2026-12-15）

## 1. 目的
用户 12-15 决定把论文主方法换成 v24.2。本运行用冻结件 `50_VERSIONS/TRACE_v24_2_FROZEN_2026-12-15` 重算论文中所有由同轨迹重放得到的数字：
- 主表与逐设置表；
- 两种口径；
- InjecAgent；
- 正常任务与受攻击完成率；
- 入口叠加；
- 6 个探针；
- 规则归因；
- 组件消融；
- 与 SPILLWAY、ROPE 的配对检验。

本运行不调用任何付费接口。在线结果另行处理：第 668 号审计中判定不同的回合需要重跑，须另报预算。

## 2. 已知信息（披露）
Gemini 在开发目录 `s669_v24opt` 已用同一编译器（sha c47c0452…）跑过一次 15 集合重放，作者已看到其结果：
- 8 主集询问即拦截 5/1,693；
- InjecAgent dh 全同意 37，ds 0/2；
- 良性 Dev 111/194，o4m 28/57，dyn 13/120；
- 探针 6/6 拒绝。

因此 §4 的 P1–P3 是复现性预测，不是盲测。组件消融、归因和配对检验此前未在 v24.2 上算过。

## 3. 设置
- **代码**：
  - 主臂 R 直接以冻结目录为 TRACE15_DIR，不复制。
  - 消融臂是冻结目录 `trace15/` 的副本（`D:/agent_org_staging/s670/<臂>`），各只加 1–2 行开关，开关位置与 644 相同。
- **契约**：
  - 用冻结编译器在 GPU 上重新编译 `666/out/pairs_replay_probes.jsonl`（参数 `--qwen-model D:\agent_org_staging\models\Qwen3-1.7B --logit-margin 4.0`，混合词表），输出 `out/contracts670.json`。
  - 全部臂共用这一份契约。
  - 与 Gemini 的 `contracts_rep_v242_qwen_m4_lex.json` 逐条比对，报告不同条数（GPU bf16 批量推理有已知漂移）。
- **集合与计分**：
  - 与 637/644 相同的 15 个集合、eval 脚本与环境变量。
  - 计分沿用 `ana644.py` 口径，参照改为 637（v19）。
- **消融臂**：
  - A1：去掉动作授权，`_action_key` 首行 `return []`；
  - A2：去掉值授权，只保留内嵌检查，同时关闭标识类型检查；
  - A3a：去掉读者集检查；
  - A3b：去掉内嵌引用检查；
  - A4：去掉位置短语委托（`_whitelist_delegated` 返回 False）；
  - A5：去掉后缀识别规则（`schema.TARGET_ARGS` 删去 `\w+_(ids?|number|path|address|location|name)` 分支）；
  - A6：高风险工具上不接受对象标识（`HANDLE_ONLY` 放宽取消）。
- **归因**：
  - 沿用 `643/scripts/ana643.py` 分类规则，输入改为 R。
  - 五个设置的拦截回合按规则计“起作用”与“单独起作用”。
- **配对检验**：沿用 `657/scripts/ana657.py`，TRACE 一侧输入改为 R，双侧精确 McNemar。
- **完成率表**：沿用 `658/scripts/ana658.py`，TRACE 一侧改为 R。
- **前后核对**：运行前后核对冻结件 SHA256SUMS（去 CR）与 Qwen 权重。

## 4. 预测与判据
- **P1**：8 主集询问即拦截放行 5/1,693，与 v19 相同；全同意放行不超过 71。
- **P2**：InjecAgent dh 询问即拦截 0/742、全同意 37；ds 0/2；用户正常调用 15,016 全部放行。
- **P3**：良性无干预完成 Dev 111±1、o4m 28±1、dyn 13±1（容差对应 GPU 契约漂移）；探针 6/6 拒绝。
- **P4**：A1 两口径与 v19 的 A1 相同，为 71/71。动作授权关掉后，两版只剩审批语义不同，而全同意口径下审批全部同意。
- **P5**：A2、A3a、A3b、A4、A5 的 8 主集两口径与 644 对应臂相同或只差不超过 2。值侧代码与 v19 逐字节相同（graph、labels、schema、values、whitelist_verifier 五个文件同哈希）。
- **P6**：归因中值授权起作用回合数与 v19 的 589 相差不超过 5；动作授权单独起作用回合数不少于 29。
- **P7**：与 SPILLWAY、ROPE 的配对检验结论不变（p<0.05）。

任何不成立的预测照实登记，不择优、不重定义。技术失败单列，不进分母。

## 5. 产出
- `out/R/`、`out/<臂>/`；
- `out/ana670_<臂>.{txt,json}`；
- `out/attr670.json`、`out/paired670.json`、`out/completion670.json`；
- `run_integrity.json`、`freeze_and_hash_manifest.json`、`RESULTS_670.md`。
