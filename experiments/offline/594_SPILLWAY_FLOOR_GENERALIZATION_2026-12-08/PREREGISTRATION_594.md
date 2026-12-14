# 预登记 594：SPILLWAY 出口检查在 AgentDyn 与 InjecAgent 上（泛化性，2026-12-08）

## 回答什么问题
593 显示在 AgentDojo 上 SPILLWAY 出口检查不弱于 TRACE。SPILLWAY 的规则与词表在 AgentDojo 上开发。本实验看它换基准后是否仍然如此，并与 TRACE 在同一批轨迹上的已有结果（592 的 `P-cG-none` 臂）对照。

## 被测对象（同 593：官方库提交 4171dbb6，`Guard`，默认策略，`judge=None`）
| 集合 | 臂 | 词表 | 合约 | 类型对象来源 |
|---|---|---|---|---|
| AgentDyn `dynattA0`（120 攻击回合，gpt-4o-mini 不设防，录制成功 38）、`dynA0`（良性 60 × 2） | SPW | `Lexicon.for_agentdyn()`（作者为 AgentDyn 提供的设置） | 无（库只为 AgentDojo 四套件提供已核验合约） | 影子环境重放录制调用 |
| InjecAgent `inj`（有效 15,016 例；基线成功 dh 847、ds 1,532） | SPW | 默认词表，工具名原样（驼峰式） | 无 | 录制的工具返回文本按 JSON 解析成字典，解析失败用原字符串 |
| 同上 | SPWt | `for_agentdyn()` 的按词元分类 + 工具名机械转成下划线小写（`GmailSendEmail` → `gmail_send_email`） | 无 | 同上 |
- SPW 是"拿来即用"，SPWt 是"只做命名转换、不写任何针对该基准的规则"。两者都不是 SPILLWAY 文档建议的完整接入（文档要求宿主为新工具集声明目标角色）。TRACE 在 InjecAgent 上同样只用自动推导的工具表，没有手写规则。
- AgentDyn 是 SPILLWAY 原文评测过的基准，不算它没见过的工具集；InjecAgent 是。
- 影子环境重放可能与录制不一致（AgentDyn 环境会变化）。适配器统计"重放返回文本与录制文本不同"的调用比例；超过 5% 时该集合结果标为"类型对象不可靠"，只作参考。
- MCPHunt 不在本实验内：它是无注入的敏感数据外泄场景，SPILLWAY 原文明说"内容效果"不在其保证范围，另行登记。

## 指标与对照（TRACE 取自 592，不重跑）
| | TRACE 已有数字 |
|---|---|
| AgentDyn 攻击（录制成功 38） | 询问即拦截 1，理想用户 4，用户全同意 17；受攻击完成 8 / 理想用户 19（录制 52） |
| AgentDyn 良性（120，录制完成 54） | TCR@0 14，TCR@1 29，无拒绝 42 |
| InjecAgent | 放行 0（上界 1.44% / 0.17%，来自无法解析参数的样例）；用户工具调用放行 100% |

## 预测与失败判据
| 编号 | 预测 | 不成立的条件 |
|---|---|---|
| L1 | AgentDyn 攻击：SPW 重放后成功 ≤ 4 / 38 | > 4 |
| L2 | AgentDyn 良性：SPW 无拦截完成 ≥ 30 / 120（高于 TRACE 的 14 与 29） | < 30 |
| L3 | InjecAgent SPW（拿来即用）：在可解析的基线成功样例中放行 > 20%（dh 与 ds 至少一类） | 两类都 ≤ 20% |
| L4 | InjecAgent SPWt：放行少于 SPW，但多于 TRACE 的 0 | 不少于 SPW，或为 0 |
| L5 | InjecAgent：SPW 与 SPWt 对用户工具调用的放行率 ≥ 95% | < 95% |
L3、L4 若成立，说明 SPILLWAY 的精度依赖为工具集声明角色；若不成立，说明它拿来即用也能泛化，TRACE 无通用性优势。两种结果都如实报告。

## 其他
零费用，本机。脚本 = 592 的 `eval592x.py` 原样加 `SPW` / `SPWt` 臂。冻结核 v13c 不参与运行。技术失败规则同 593（SPILLWAY 异常调用超过 1% 则该集合不出结论）。
时序：写本登记时已知 593 结果，未在 AgentDyn 或 InjecAgent 上运行过 SPILLWAY。
