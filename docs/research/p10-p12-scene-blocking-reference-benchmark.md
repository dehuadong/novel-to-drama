# 场景方案与静态站位图如何进入视频投喂

[专项工单 #975](https://github.com/dehuadong/novel-to-drama/issues/975) · [整改设计](../implementation/p10-p12-scene-blocking-reference-design.md) · 2026-12-23

## 1. 判定范围

[参考库](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/SKILL.md#L162-L164)给出场景选择。双图方案中，静态站位图绑定人物与入口空间关系，具体依据见第二节双图投喂。[本仓基线](https://github.com/dehuadong/novel-to-drama/blob/0788f32f030e701f5d6522f63edd2e235b55272b/AGENTS.md)已有分离图的出图、入口状态与颜色检查。最需要修复的是角色行写错站位图仍可通过，以及缺少实景融合图的完整独立路径。研究依据为模板、脚本、任务装配、合成测试和匿名登记。没有实拍输出、已上传的原图或平台回执，不能据此承诺生成效果。

承接已合并的[板与终稿设计](../implementation/p11-p12-production-storyboard-and-previs-design.md)、[全阶段研究](production-stage-method-equivalence.md)及[运行时规范设计](../implementation/skill-runtime-self-sufficiency-and-method-completeness-design.md)。这些是设计依据，尚未据此判定运行时已整改。对照 [P10 既有审查](../audits/skill-system/P10-figure-white-block-assembly-747.md)，保留已具备的模板和检查。

## 2. 从选择到使用的证据

|参考入口与任务|专业方法、产物及消费|迁移判断|
|---|---|---|
|[场景选择](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/SKILL.md#L30)与[三分支](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-asset-engine/references/scene-grid-template.md#L128-L156)|普通单张实景、五视图加独立站位、实景轴测融合三选一。开工确定同一场景的主方案。普通室内横屏中大型空间可用超宽空镜，其他空间按视野选择|锁定方案语义。开场卡和模板内部的分支序号不同，不能按旧序号转换|
|[母版和反打](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-asset-engine/references/scene-grid-template.md#L158-L166)|五视图左侧同室高角实景，右列四向，四墙功能、地砖、柱距、光向互证。单图反打看不到门后时从同版母版补反向图|五视图与补盲是不同路径。保留本仓室内、室外、自然街巷分类。旧九宫格检测不应决定新版版式|
|[独立白模](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-asset-engine/references/scene-grid-template.md#L168-L192)|先核实景和关键道具，沿用同一拓扑，45° 正交轴测灰白建筑，近端遮挡按需剖切。核心角色用高辨识度顺色人偶；模板另有彩色底座示例。地标、人数、姿态、占手和道具落点一并说明|本仓已有逐人不同色和空场中间稿。保留几何正本，避免空场与站位重复占槽。底座和人偶主体颜色需区分|
|[双图投喂](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-asset-engine/references/scene-grid-template.md#L195-L216)和[投喂职责](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-feed-engine/SKILL.md#L146)|场景图控制真实材质和背景。站位图控制拓扑与入口，核心人物逐行绑定真实外观图、占位色和位置，站位声明给出方位、依托、背后、朝向、手头事务和运动路径|本仓将关键道具并入已有正文结构，不直接增加主栏。静态图给入口状态，移动路线按镜行与时间轴表达|
|[融合图](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-asset-engine/references/scene-grid-template.md#L218-L236)|一张实景轴测图同时给建筑材质和人偶替换坐标。室内须重建完整高墙与屋顶，仰拍带顶材，禁止彩偶、剖面及露天泄漏|与纯白模表面要求互斥。节省的是当前段场景图片槽，不能从入册图数推断实际挂载数|
|[跨段更新](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-asset-engine/references/scene-grid-template.md#L153-L156)|人物大位移后从前版调整站位，不得把上一段入口当下一段入口|本仓已能按几何、姿态、持有和实例落点比较，沿用稳定图号和状态匹配，不照搬外部字母后缀|

生产登记交叉核对中，场景锁写的是单张实景轴测和彩色人偶，分集 CT2-SCN 同时登记三张五视图和三张轴测图。可证实同项目有构建依据和派生产物，无法证明实际双挂或单挂。原始条目还保留旧九宫格字样。故选择读语义，建图查引用，挂载查实际槽位，三者分别复核。未提交作品内容。

### 参考脚本的限制

对固定版本 [check_asset_blocks.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/check_asset_blocks.py#L96-L155) 直接调用 classify 和 check_block。统一在最小正文前写 16:9，只查单块，不推断整包合格。

|标题及输入差异|实测|对本仓的启示|
|---|---|---|
|轴测站位图，正文写灰白轴测空间站位|缺母版触发 A8，加入 @场景母版 后该错误消失|还要解引用到同场可用母版，不能只认文字|
|融合图，正文只有实景45°等轴测彩棋及比例|识别为场景融合图，单块零错误|缺人、地标和替换说明仍可能通过|
|同一正文，标题改为五宫格与白模融合图|先识别为五宫格，出现七个 A3|按明确类型和作用域查模板，不能靠标题猜|

[站位检查](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/validate_prompt.py#L6120)涉及手头事务等文字特征。未见由此即可证明图片人偶、真实角色和目标段身份匹配的依据。参考方案的生产职责应完整保留，已知漏检不作为验收标准。

## 3. 本仓七维追踪

|维度|规则、任务、装配和实物|结果|
|---|---|---|
|D1 职责|[视觉资产方法](https://github.com/dehuadong/novel-to-drama/blob/0788f32f030e701f5d6522f63edd2e235b55272b/.agents/skills/visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#L31-L75)将空场和带人入口分开。[模板 ID](https://github.com/dehuadong/novel-to-drama/blob/0788f32f030e701f5d6522f63edd2e235b55272b/.agents/skills/visual-asset-prompt-design/scripts/production_templates.py#L13)含 SCENE-MASTER、SCENE-5、WHITE-EMPTY、WHITE-BLOCK|已有纯白模，未见同等的实景融合模板和切换规则|
|D2 顺序|[总控登记](https://github.com/dehuadong/novel-to-drama/blob/0788f32f030e701f5d6522f63edd2e235b55272b/.agents/skills/storyboard-director/scripts/production_records.py#L906-L983)按入口相位求状态并比较，不将颜色当空间身份。新状态由 P11 提供，P10 按需回补|几何先行、站位后定，不能为过 P10 提前编造导演位置|
|D3 横向|[分镜入口](https://github.com/dehuadong/novel-to-drama/blob/0788f32f030e701f5d6522f63edd2e235b55272b/.agents/skills/storyboard-development/SKILL.md#L31-L44)接收调度与摄影；[场面调度](https://github.com/dehuadong/novel-to-drama/blob/0788f32f030e701f5d6522f63edd2e235b55272b/.agents/skills/scene-blocking-design/references/spatial-layout-and-paths.md)补空间事实|“换机位”先核世界状态，“跨柱换位并交物”回分镜复算，“换图号”回库存。自然语言为路由走查，未测独立会话|
|D4 装配|沿 [任务定义](https://github.com/dehuadong/novel-to-drama/blob/0788f32f030e701f5d6522f63edd2e235b55272b/.agents/skills/storyboard-director/references/task-definitions.json) 和 [资源注册](https://github.com/dehuadong/novel-to-drama/blob/0788f32f030e701f5d6522f63edd2e235b55272b/.agents/skills/storyboard-director/references/resource-registry.json) 执行下表分支|已装配空场与站位路径，融合需要独立适用条件和验收分支|
|D5 方法|[接线矩阵](https://github.com/dehuadong/novel-to-drama/blob/0788f32f030e701f5d6522f63edd2e235b55272b/.agents/skills/shot-prompt-design/references/reference-asset-mapping.md#L13)含移动路线，[详细规则](https://github.com/dehuadong/novel-to-drama/blob/0788f32f030e701f5d6522f63edd2e235b55272b/.agents/skills/shot-prompt-design/references/reference-asset-mapping.md#L60)排除后续动态|图可用于规划路线，不能表达每一拍运动。应统一正文、接线表及验收|
|D6 事实源|[记录解析](https://github.com/dehuadong/novel-to-drama/blob/0788f32f030e701f5d6522f63edd2e235b55272b/.agents/skills/storyboard-director/scripts/production_records.py#L1045-L1097)按场景和身份核颜色，[段间方法](https://github.com/dehuadong/novel-to-drama/blob/0788f32f030e701f5d6522f63edd2e235b55272b/.agents/skills/shot-prompt-design/references/segment-continuity-and-editing.md#L46-L52)要求跨场一致；[视频编译](https://github.com/dehuadong/novel-to-drama/blob/0788f32f030e701f5d6522f63edd2e235b55272b/.agents/skills/shot-prompt-design/scripts/production_video.py#L1996-L2062)分开查白模职责和角色行|单场唯一不证明跨场相同身份一致。角色图号与颜色同现不能证明本行指向正确站位图|
|D7 测试|[正反例](https://github.com/dehuadong/novel-to-drama/blob/0788f32f030e701f5d6522f63edd2e235b55272b/tests/test_p12_deliverable_contract.py#L1243-L1288)及 [布局测试](https://github.com/dehuadong/novel-to-drama/blob/0788f32f030e701f5d6522f63edd2e235b55272b/tests/test_p10_white_layout.py)|已有串色、职责、引用、旧入口与恢复断言。新增错站位图及含否定词的反例见下|

### 实际装配与反向定位

使用 test_task_contract.TaskContract 临时配置及 production_contract.assemble，未指定的 context_choices 取首项。下列模块标识为注册资源节选，未据此宣称全部跨包方法已读。

|任务及上下文|实测资源|
|---|---|
|visual-asset-prompt-design / N2D-P10-T04、N2D-P10-T05，scene_design 真，两白模标志假|white-check、场景母版、五视图及 m08，未取白模出图模板|
|上述入口只启用 empty_white 或 standing_white|各取 white-fixed 和对应 tpl-white-empty 或 tpl-white-block|
|storyboard-development / N2D-P11-T02，本次首选上下文|取 P10 的 white-check、m08、white-fixed 及站位模板|
|shot-prompt-design / N2D-P12-T02、N2D-P12-T03、N2D-P12-T04|分别取 m03，m05 与 m06，复核再取 m08 及相关方法。应先绑定再形成正文最后同版核对|

### 本仓反例复现

在 tests/test_p12_deliverable_contract.py 的 WhiteBlockContractTests 中，每次新建同一两角色样例。用 edit_prompt 只替换第一人行“@图片6 白模中对应青色人偶”，同步临时文件配对摘要，保持场景资产和接线不动。以该用例的 compile video 调用检查 p12-video 的 SEG000001。

|替换后的第一人绑定|当前退出码|设计要求|
|---|---|---|
|原样|0|通过|
|@图片6 白模中对应灰褐色人偶|1，P12_WHITE_BLOCK_COLOR_BINDING|保持失败|
|@图片1 白模中对应青色人偶|0|应报错误站位图|
|青色人偶|0|应报缺少站位图引用|
|@图片6 白模中对应灰褐色人偶，禁止青色人偶|0|应报肯定关系错误或歧义，不能拿否定词补齐|

原因是角色行查找颜色子串和候选人物图号，未在同一关系上核清入口站位图。结果仅证明该编译路径的漏检，不推断所有阶段均能放行。

## 4. 风险、验收与保留边界

|发现|严重度及依据|整改验收|
|---|---|---|
|F1 三方案尚无共同且明确的选择语义，融合能力缺口|S1，模板与装配|A1、A3|
|F2 角色绑定可错图、缺图或否定命中|S1，实测|A4、A5|
|F3 纯白模与真实材质、路线职责冲突|S1，模板和矩阵|A2、A3、A6|
|F4 跨场标记作用域与组内身份判据需统一|S2，记录及方法|A5、A7|
|F5 导演事实晚到、旧入口、素材槽与制作板去向需要联合验证|S1，现有局部检查可复用，整链待核|A6 至 A9|

按[设计的验收矩阵](../implementation/p10-p12-scene-blocking-reference-design.md)复核。实际出图颜色、遮挡和视频还原度待看图或观看生成结果，不计为机械通过。未对所有不同模型入口实测。
