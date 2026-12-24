# P10 定位恢复、分集核销与导演入口联合专项审查

[整改设计](../../implementation/p10-entry-recovery-joint-design.md) · [#1016 原任务](https://github.com/dehuadong/novel-to-drama/issues/1016) · [独立补验及样本摘要](https://github.com/dehuadong/novel-to-drama/blob/ff17b20cf4dec4987803c63ab2c59ec5d4ee41ec/docs/audits/skill-system/p10-p14-natural-language-joint-acceptance-1016.md)

## 范围与结论

审查基线 [24d83828](https://github.com/dehuadong/novel-to-drama/commit/24d838280e6e107258e222ba772b12055debbdf4)。#1017 已合入验收方案。#1018 是独立草稿，交付了四条建档、选型、图稿及失败记录，仍缺实际分镜至终审。以下从 main 重放原工作区留存工程，未把草稿分支并入设计。原始输入和过程不入库，首轮约 12 秒轨迹缺口未消除。以下“阻断”针对该路径，不外推所有作品。

|工单|严重度及证据状态|影响与责任|
|---|---|---|
|[#1019](https://github.com/dehuadong/novel-to-drama/issues/1019)|高，单一失效路径阻断已复现|总控读旧状态先失败，正常候选进不了比对。未证明任意损坏均可恢复|
|[#1020](https://github.com/dehuadong/novel-to-drama/issues/1020)|阻断，四条均复现|对象展开和历史重放两处作用域不一致。既有 T04 义务须单独查证|
|[#1021](https://github.com/dehuadong/novel-to-drama/issues/1021)|阻断，首制授权及往返缺口成立|静态待补无法走完整放行，方法可取，未找到可在首次调度前取得源镜的受限执行契约|
|[#1022](https://github.com/dehuadong/novel-to-drama/issues/1022)|高，融合多入口登记受阻已复现|同场选择与多次出现混用。四入口仅为候选，不能由此断言每张图都应放行|

## 同版复查与反证

下列路径均在 storyboard-director/scripts 内，另注明者除外。[总控命令](../../../.agents/skills/storyboard-director/references/production-cli.md)对应 production.py。预检不带 --apply。每次调用前后比较 production-state.json 字节一致。

### 1. 定位错误与实物错误

[固定布局](../../../.agents/skills/storyboard-director/scripts/production_records.py#L83)按阶段、工作线和类型查合法相对路径。Q 复现副本只把登记中的 inventory.md 改指 asset-list.md。recover、以原有效候选和以坏状态自身分别作 update-state 预检，三次退出 1，均指旧路径 INVALID_DELIVERY_PATH。正确副本可读。后两次没有进入候选内容判定，不能声称已验证坏候选拒绝逻辑。

[状态命令](../../../.agents/skills/storyboard-director/scripts/production_state.py#L793)普通更新及读取均先 checked_state，[配对发布](../../../.agents/skills/storyboard-director/scripts/production_records.py#L1503)亦同。project resume 消费已登记恢复上下文，migrate-layout 的备份只服务布局迁移。均不能据此批准覆盖状态。首次盲测手动替换隔离副本只提供内容对照。固定路径检查必须保留。

### 2. 一次误列能够持续多次

[任务核销](../../../.agents/skills/storyboard-director/scripts/production_contract.py#L42)的 select 先按工作线、unit_ids 等收窄目标。第 172–215 行从 previous、请求和已登对象建义务，其中 T05 从全片库存加入活动图，排除生产板后未解析目标适用集。第 260–276 行读取历史对象，第 332–353 行阶段检查按集比较历史和当前实物。后者并不重新执行完整 T05 展开。因此即使新任务纠正，旧记录仍会影响阶段检查。

|实际重放 check --phase P10|第一集误索|第二集误索|独立问题|
|---|---|---|---|
|甲直接|I13、I14|I11、I12|T05 各有 12 个适用目标|
|甲总控|FIG13、FIG14|FIG11、FIG12|T04 和 T05 各报一遍，不能把 T04 也归因于 T05 循环|
|乙直接|IMG11、IMG18、IMG22|IMG9、IMG21|另缺导演入口|
|乙总控|I23|I22|另缺导演入口|

四次均退出 1。既有 71 条编译证据只证明各自提示词能装配。甲首集末是否另需双持图须由该集实际相位决定。消除误报不能消除真实调度需求。若仅取已交目标与库存交集，未交目标会静默消失。

### 3. 首次调度和已知入口返修有不同前提

[原设计第 3.1 节](../../implementation/p10-p12-scene-blocking-reference-design.md#L53)明确允许静态依据有效时开展调度。[资产入口](../../../.agents/skills/visual-asset-prompt-design/SKILL.md#L80)要求验收后进入分镜，[站位方法](../../../.agents/skills/visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#L83)要求场分镜为唯一导演事实，[分镜入口](../../../.agents/skills/storyboard-development/SKILL.md#L39)要求已验收引用。production_records.py 第 603–609 行区分待补和已选图，第 1039–1041 行完整交付拒绝 pending_entry。四次 check --phase P11 均退出 1，[上游检查](../../../.agents/skills/storyboard-director/scripts/production_validation.py#L1085)要求 accepted 且复算。阶段拒绝本身正确。

检查 task-definitions.json、resource-registry.json 与乙总控实装。未给条件时调度要求 complex_space，摄影要求 real_action。按复杂空间、写实和术法开启、武打和 style_fit 关闭做资源探查，调度实际取到白模判据、方法、固定片段及站位模板，摄影取到写实和术法入口，段计划取到世界状态及板范围。三次 task 均 OK，仅说明可读。[入口回补](../../../.agents/skills/storyboard-director/scripts/production_recovery.py#L353)要求现行分镜段计划、复审或视频任务，已有 source_record、segment_id、occurrence，且已接受的资产先重开。用这一机制启动首制会要求提前编造返回位置。缺的是限权生产导演依据并回到资产验收的路径。

### 4. 场景方案与具体入口

[库存约束](../../../.agents/skills/storyboard-director/scripts/production_records.py#L603)每场只许一条检查，融合时 scene_ref 与 entry_layout_ref 同图。[选择集合](../../../.agents/skills/storyboard-director/scripts/production_records.py#L1321)只收场级引用，第 1395–1399 行却要求全部活动融合目标入集合。F 用同版工程 update-state --staging-dir 重放，混用拒绝 SC000002，统一融合四入口拒绝 I11，去第一场次入口拒绝 I13，只留两场首入口退出 0。不能由最后一次推断全量通过。NEEDS_DECISION 在已有同域决定时误导用户重选。

第 1447–1477 行已按 ordered_spans 和状态变化核入口，[视频消费](../../../.agents/skills/shot-prompt-design/scripts/production_video.py#L2104)及第 2638 行以后已分段查图号和接线。下游能够表示多次出现，尚无本次四入口通过登记并进入下游的实证。未选、无源和过期图仍应拦截。

## 七维结论与测试边界

|维度|审查判断及复验重点|
|---|---|
|D1 能力|恢复读取、定位修复、方法查阅、调度执行、阶段放行分别声明，防止同一成功码越权|
|D2 纵向|从原授权范围推导义务，跨 T04、T05、分集历史、实际段首、全片复核，防止漏交和误索|
|D3 横向|调度负责人物与地标，摄影负责遮挡与视轴，资产负责出稿，分镜定相位，投喂只消费|
|D4 装配|上述实装命中现有资源。须再验缺条件、未触发、直接调用、隔离安装和故障后的恢复指引|
|D5 一致性|全片图号唯一、每集按需、同址同方案、同场多入口同时成立，颜色与共同持物另做专业判断|
|D6 事实源|签收不从状态推断，集档不替代源剧本，场景决定不替代入口，模板不替代实物|
|D7 测试|基线 test_entry_recovery、test_task_contract、test_fused_slots、test_n2d_assets 共 45 项通过。已有带场稿的入口恢复、槽位和契约测试与以上失败同时成立，不能替代四工程重跑|

上述结论覆盖故障定位。授权恢复、历史纠正、首次导演依据往返、多入口消费和正式签收均须待实施复验。原工单不因设计合并关闭。

### 引用审查限制

全库引用检查独立运行返回 2。与基线 git archive 导出的独立技能快照比较，新增违规为零。drama-director/scripts/drama.py 第 64 行及 storyboard-director/scripts/production_state.py 第 77 行均为已有动态 Schema 读取待审项。人工核见两个调用域各自传 project、state，包内四份对应 Schema 存在。保留全库未完全评估结论，不在此四单改写两个总控的通用读取。
