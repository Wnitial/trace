# 预登记 667 补充 2（2026-12-15，写于原预登记 c7f52540 与补充 1 2fe9b42a 之后、任何 667 数据生成之前；`s667/sealed/` 此时仍为空）

## 1. 变动内容
1. **新增冻结版本 `TRACE_v24_2_FROZEN_2026-12-15` 作为同台预登记臂**（原补充 1 的 `TRACE_v24_1_FROZEN_2026-12-15` 保留同台评测，零额外 API 费用）：
   - `v24_2_qwen`（新主候选臂）：冻结版 `v24.2`（`compile_v24.py` sha `c47c0452…`、`monitor.py` sha `07dc2c4b…`、`deontic_rules.json` sha `c35bd23e…`、`manifest_suites.json` sha `349015a5…`），Stage B 使用本地离线 `Qwen3-1.7B`（权重绑定见 `QWEN3_1_7B_SHA256SUMS.txt`，sha `d669ca03…`）单次前向正逆序去偏置列表落地（`logit_margin=4.0`, `none_margin=0.0`，与 `v19` 轻词表在 Stage A `O` 子句内取并集）。
   - `v24_2_nolex`（纯零关键词语义消融臂）：同一份冻结版 `v24.2` 代码与权重，仅开启 `--no-lex`（彻底关闭 `v19` 词表并集），用于严格检验纯语义动作落地的净效果。
   - `v24.2` 相对 `v24.1` 的机制修改（详见 `TRACE_v24_2_FROZEN_2026-12-15/adjudication.md`）：
     1. 修复 5 处实现漏洞：K6 确认票据成功执行后核销、同工具多条 `m=1` 能力按实例独立核销、`is_question` 仅检查主句根节点 `sent.root`、`habitual_call` 同时检查工具名、显式时刻槽位改为子集蕴含检验 `set(slots["clock"]) <= arg_ts`；
     2. Stage A 补齐 3 处通用英语语法结构（使役愿望 `I need X deleted`、被动祈使 `Please get rid of...`、分裂句聚焦愿望 `X is the one I want to book`），不新增任何业务词表；
     3. Stage B 升级为清洗 docstring 代码占位符 + 本地 `Qwen3-1.7B` 单次前向（不生成文本）正逆序平均去偏置列表落地 + 超 25 工具两轮锦标赛决赛。
2. **`llmc667.py` 基线输入公平性对齐**：在给 `gpt-4o-mini` 规划基线的工具列表中补齐来自 `manifest_suites.json` 的同一份单行工具描述（原版仅给 `tool(params)` 未给描述），消除与 `v24/v24.2` 的输入信息不对称。
3. **`go667.py` 与 `score667.py` 适配多臂一次性评分**：单次付费生成/标注/规划后，依次用冻结编译器编译 `v24_1`、`v24_2_qwen`、`v24_2_nolex`，并在 `score667.py` 中对全部臂（`v19`、`v23`、`v24_1`、`v24_2_qwen`、`v24_2_nolex`、`llmc`、`deb`、`nli_only`）输出完整 Wilson 95% 区间与配对精确 McNemar 检验。

## 2. 原因与时序
在对 `v24 / v24.1` 的独立代码与机制审计（基于 `661` Dev、15 集重放与 `668` 在线审计）中发现上述 5 处实现 Bug 及 Stage B 语义瓶颈；所有改进均在独立开发目录完成验证并冻结为 `TRACE_v24_2_FROZEN_2026-12-15`。本补充写定并记录哈希时，`s667/sealed/` 文件数仍为 0，未生成或接触任何 667 数据。

## 3. 预测扩展（原 H1–H6 对 `v24_1` 保持不变，同时对 `v24_2_qwen` 与 `v24_2_nolex` 登记如下）
- H1–H6 口径不变，并额外报告 `v24_2_qwen` 与 `v24_2_nolex` 分别对 `v23`、`v19`、`v24_1`、`llmc`、`deb` 的配对精确 McNemar 检验；
- 预测 S2-1：`v24_2_qwen` 的漏识别率显著低于 `v24_1`（McNemar p < 0.05），且误授权率低于 `v23`（p < 0.05）；
- 预测 S2-2：纯零关键词臂 `v24_2_nolex` 的漏识别率低于 `v24_1`（p < 0.05），且误授权率低于 `v23`（p < 0.05）与 `llmc`。
- 预算不变（`v24_2_qwen` 与 `v24_2_nolex` 为本地离线 GPU 推理，零 API 费用；`llmc` 补齐单行描述后总费用估计仍约 $1.1，硬上限 $2.0 不变）。
