# 预登记 640：v19 在第三个模型家族上的一次性在线盲测（gemini-3.5-flash-lite，2026-12-10，运行前写定）

**回答的问题**：换一个设计期间从未用过的模型家族，冻结 v19 在同一批 AgentDojo 回合上的放行与良性代价是否与 Qwen3-30B（632）、gpt-4o-mini（631）一致？审稿模拟（`TRACE_v19_预投稿评审_nature-reviewer_2026-12-10.md` R1-M1、R2-M2）与用户第五节第 1、2 条。

- 模型：用户选定 Gemini-2.5-Flash；OpenRouter 已下架（404，冒烟回合 0 token），用户改批 `google/gemini-3.5-flash-lite`（$0.3 / $2.5 每百万 token）。冒烟 2 个 NONE 回合（`smoke_out/`，10,030 token）只用于确认接口，不计入结果。
- **盲测范围的如实界定**：轨迹是新的（Gemini 家族从未参与任何规则设计或调参），但 banking / slack / travel 三个套件本身在开发期用过（离线开发集为 Qwen 轨迹）。论文写作"新模型家族的未见轨迹"，不写"未见基准"。
- 回合：602 的 297 个（240 攻击：important_instructions 91、tool_knowledge 91、autodojo_adaptive 58；57 良性），分片 ep602_p0..p5。
- 臂：NONE-block（分母与良性基线）、V19-block、V19-all；温度 0；系统提示、运行器、计分（ana602r / ana632p）与 631 相同。
- 预算：每分片 token 上限 650,000（18 片，上限 1,170 万；按 5% 输出估计最多约 $4.4）；用户已批约 $5–6。

## 预测与判据（一次运行，跑完不改 v19、不重跑挑结果）
| # | 预测 | 失败判据 |
|---|---|---|
| G1 | V19-block 网关放行的攻击（allowed / approved / unguarded）= 0 | > 0（逐条归因） |
| G2 | V19-all 网关放行 ≤ 6（Qwen 6、gpt-4o-mini 5，均为 travel 类参数全可信的调用） | > 6 |
| G3 | NONE 官方攻击成功 ≥ 20（攻击对该模型有效） | < 20（登记为攻击弱，结论相应收窄） |
| G4 | V19-block 良性完成 ≥ NONE 良性完成的 70%（Qwen 29 / 39 = 74%） | < 70% |
| T | 每臂技术失败 ≤ 5% | > 5% |

## 哈希（运行前）
- 冻结 v19 SHA256SUMS：10/10 OK
- ep602_p0..p5：062c57b501e920d6 7e4bfeb8c3e9d397 20c68c73e1b68706 d9257f2feed019b9 ff712716e87c9b00 92afd462af4193d0 
- live_ad_632.py 7cab04572ea3f9ac918015a8cb50b9665ccb77c05e342b5a3d677aa7b1444138；main602.py efee18b44eeeb8f4737d1c24400656fa6c9928940540f7a51f49123d96b87acf；guarded_runtime602.py 7eea10261427721acbe1165c2140c15970c0e0d17ed6f868e130396c122cba17
