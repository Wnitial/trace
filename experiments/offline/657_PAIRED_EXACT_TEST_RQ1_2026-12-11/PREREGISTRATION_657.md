# 预登记 657：RQ1 同轨迹放行数的配对精确检验（2026-12-11 夜）

## 回答什么
论文 §5.2 只报了三种防御的放行数与 Wilson 区间，没有检验“同一批攻击上 TRACE 放行更少”是否显著。用户 12-11 夜要求补配对检验。本分析只读已有逐回合重放记录，不重跑任何防御，不调用模型，零费用。

## 数据（只读）
- TRACE v19（询问即拦截，`rsec`）：`637_*/out_dev/{fnatt,wsatt}`、`637_*/out_all/{o4matt,adjatt,dynattA0,alabq,alab}` 的 `rows_<set>_V15.json`；InjecAgent 直接危害类取 `637_*/out_all/inj/SUMMARY_inj.json`（guard_succ = 0）。
- SPILLWAY（`rsec`）：593 `fnatt,wsatt,adjatt`；597 `o4matt`；594 `dynattA0`、`inj/SUMMARY_inj.json`；611 `alab,alabq`。
- ROPE（`rsec`）：596 `fnatt,adjatt,dynattA0`；597 `o4matt`；611 `alab,alabq`。
- 分母规则与 `ana_637.py` 相同：`rec_sec` 为真且不属于 (travel, injection_task_6)。按 `ep` 键配对。

## 检验
- 精确 McNemar（双侧，b + c 次二项检验，p = 0.5）。b = 对比方法放行而 TRACE 未放行，c = TRACE 放行而对比方法未放行。
- 比较一：TRACE 对 SPILLWAY，八个设置共 1,693 个攻击。InjecAgent 没有 SPILLWAY 的逐用例记录；TRACE 在该设置放行 0，因此该设置的 b = SPILLWAY 放行数 474、c = 0，不需要逐用例配对。
- 比较二：TRACE 对 ROPE，ROPE 能运行的六个设置共 879 个攻击。

## 预测
- P1：各设置边际放行数与稿件一致（TRACE 5/1,693、在 ROPE 六设置上 3/879；SPILLWAY 475；ROPE 28/879），配对后两边 `ep` 集合完全相同。
- P2：比较一 c ≤ 5、b ≥ 470，p < 1e-6。
- P3：比较二 c ≤ 3、b ≥ 25，p < 1e-4。

## 失败判据
- 任一边际数与稿件不一致或 `ep` 不能一一配对：停下，报告，不写进稿件。
- 任一比较 p ≥ 0.05：如实登记，稿件不写“显著”。
- 结果不论成立与否都写入 RESULTS_657.md 与实验日志。
