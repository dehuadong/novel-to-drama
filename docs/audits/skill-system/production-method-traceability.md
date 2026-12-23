# 制作侧专业方法从研究到实施的专项审查

[审查 #995](https://github.com/dehuadong/novel-to-drama/issues/995) · [实施索引 #888](https://github.com/dehuadong/novel-to-drama/issues/888) · [总索引 #742](https://github.com/dehuadong/novel-to-drama/issues/742) · [基线](https://github.com/dehuadong/novel-to-drama/commit/56141e5f702741ea7d0408112978842650318cc1)

## 依据与边界

1. [老李漫剧固定版本](../../research/production-stage-method-equivalence.md#method-origin)提供原任务与方法。按契约查来源，再打开具体模板、方法和脚本。阶段编号、栏目和限值不能照搬。以[双图原文](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-asset-engine/references/scene-grid-template.md#L195-L216)为例，保留逐人映射和空间五要素，按本仓已有镜行与时间轴表达移动，无须新增主栏。
2. 用户示例里的素材组合是个案。用户明确要求静态图只说明自身职责。视频选段、精细重绘、取声范围和姿态准备单列为[素材方法](../../implementation/p10-p12-scene-blocking-reference-design.md#materials)，不归给对标库。
3. 本仓独立决定包括稳定图号、挂载回执、分段登记、阶段独立交付与用户签收。[规范 #977](https://github.com/dehuadong/novel-to-drama/pull/992)覆盖开发要求，[检查器 #978](https://github.com/dehuadong/novel-to-drama/pull/993)覆盖依赖和装配。已合并范围保留。二者均不能证明某条人物绑定语义正确，也不能代替 #962 的生产来源核实。

## 为什么测试通过仍然偏离

- **设计和专业规则**。[原设计](https://github.com/dehuadong/novel-to-drama/blob/56141e5f702741ea7d0408112978842650318cc1/docs/implementation/p10-p12-scene-blocking-reference-design.md#L7)把示例中未使用的素材写进静态图通则，A4 再把它当测试背景。原文只能支持静态图的正面职责。删除无关前提，另测独用与并用。
- **实施和事实源**。[首版接线](https://github.com/dehuadong/novel-to-drama/blob/c481b0aaf4e2d8905bda8952c0572d11625acf26/.agents/skills/shot-prompt-design/references/reference-asset-mapping.md#L61)及[首版断言](https://github.com/dehuadong/novel-to-drama/blob/c481b0aaf4e2d8905bda8952c0572d11625acf26/tests/test_p12_deliverable_contract.py#L1360)将这句话固化。这里的行号指该提交的 reference-asset-mapping.md，不能用 prompt-quality-review.md 的同一行号定位。改文案后仍要看[绑定解析](https://github.com/dehuadong/novel-to-drama/blob/8d560fbb4a286cc8a7d230ec404d6a9f03550d30/.agents/skills/shot-prompt-design/scripts/production_video.py#L1891)和实际职责检查范围。
- **测试有效性**。在 [#994](https://github.com/dehuadong/novel-to-drama/pull/994) 的 8d560fbb 双人样例上，保持图号、人物和登记不变，只在正确的青色人偶绑定后追加一句。原句编译返回 0。追加「不改变初始站位」返回 1，误报 P12_WHITE_BLOCK_COLOR_BINDING。追加「机位和移动路线照此图执行」返回 0，漏掉越权。前者要区分否定对象，后者要追指代与职责。关键词存在及测试总数都不能证实这两项。
- **跨阶段边界**。改变朝向或持物也能通过上述编译。#979 核本行和当前入口，对自然语言冲突给专业复核位置。#983 管跨入口状态变化与补图。不能就此要求解析器推断全部空间语义。#996 专管尚未由原排期完整覆盖的准备与组合方法，单独审议。

## 从下游反查设计和工单

下表只定位各单原有范围。每项验法在相应正式设计中维护，按[四层举证](../../standards/skill-gate-method-collaboration.md#method-proof)回读实际成果。工单状态以 GitHub 为准。表中覆盖的是设计和工单对应关系，业务执行、媒体还原及整链等效仍须凭各单实证。

|工单|方法与验收|设计条目|
|---|---|---|
|[#979](https://github.com/dehuadong/novel-to-drama/issues/979)|保留双图逐人映射。用本仓入口、稳定图号、占位色和肯定分句落实，不把案例条件写成素材限制。|[E10 · A4/A6](../../implementation/p10-p12-scene-blocking-reference-design.md#case-979)|
|[#990](https://github.com/dehuadong/novel-to-drama/issues/990)|保留逐边核查。登记丢字段是本仓缺陷，由原编译入口传递原证据。|[E13 · 连续性](../../implementation/p14-quality-control-and-delivery-separation-design.md#case-990)|
|[#961](https://github.com/dehuadong/novel-to-drama/issues/961)|保留从交付件反查，按本仓授权集目核应交，导出受用户请求控制。|[E01/E02/E13 · A7–A10](../../implementation/production-source-coverage-and-artifact-audit-design.md#case-961)|
|[#956](https://github.com/dehuadong/novel-to-drama/issues/956)|保留开工范围锁，以获准原稿反查，不从已登记项推算分母。仅定位已有验收。|[E01/E02 · F1](../../implementation/production-source-coverage-and-artifact-audit-design.md#case-956)|
|[#962](https://github.com/dehuadong/novel-to-drama/issues/962)|参考契约逐项核销。本仓另核安装包实际章节、触发与消费。|[E01–E13 · F4](../../implementation/production-source-coverage-and-artifact-audit-design.md#case-962)|
|[#980](https://github.com/dehuadong/novel-to-drama/issues/980)|借鉴按输入选模式。数值、方向和输出能力来自本仓登记与用户决定，外部示例不能替代授权。|[E10 · §5.4/A12/A13](../../implementation/p11-p12-production-storyboard-and-previs-design.md#case-980)|
|[#963](https://github.com/dehuadong/novel-to-drama/issues/963)|保留按形态选板，以图号对应的实际出图块核内容，允许等义排版。|[E04–E07 · F2](../../implementation/production-source-coverage-and-artifact-audit-design.md#case-963)|
|[#981](https://github.com/dehuadong/novel-to-drama/issues/981)|保留普通、分离与融合的不同用途。按本仓决定和空间证据选图，选择序号不能代替决定。|[E06 · 场景方案](../../implementation/p10-p12-scene-blocking-reference-design.md#case-981)|
|[#964](https://github.com/dehuadong/novel-to-drama/issues/964)|保留逐拍意图和反应，以本仓十栏场稿和横向回传落实。|[E03/E08 · F6](../../implementation/production-source-coverage-and-artifact-audit-design.md#case-964)|
|[#982](https://github.com/dehuadong/novel-to-drama/issues/982)|保留动机、转折和听者反应，段界由 P11 确定，供 P12 只读复核。|[E03/E08 · 段界](../../implementation/p11-p12-production-storyboard-and-previs-design.md#case-982)|
|[#983](https://github.com/dehuadong/novel-to-drama/issues/983)|保留入口变化触发更新。按场景几何、人物朝向、持物和群体状态判断复用。|[E06/E08 · 入口](../../implementation/p10-p12-scene-blocking-reference-design.md#case-983)|
|[#984](https://github.com/dehuadong/novel-to-drama/issues/984)|保留板格因果和身份连续。生产板按实际段全覆盖，剧情格与局部诊断各自使用。|[E09 · 生产板](../../implementation/p11-p12-production-storyboard-and-previs-design.md#case-984)|
|[#985](https://github.com/dehuadong/novel-to-drama/issues/985)|保留画面增强与工程语转译，区分读取板格和实际挂图。|[E07/E10 · 逐格入稿](../../implementation/p11-p12-production-storyboard-and-previs-design.md#case-985)|
|[#986](https://github.com/dehuadong/novel-to-drama/issues/986)|保留融合图双重用途，本仓按实际挂载计槽，固定图号与槽位分别核实。|[E10 · 素材槽](../../implementation/p10-p12-scene-blocking-reference-design.md#case-986)|
|[#987](https://github.com/dehuadong/novel-to-drama/issues/987)|保留预演反查，按终稿段集和实际景别核覆盖，不复用过期附件。|[E11 · 终稿预演](../../implementation/p11-p12-production-storyboard-and-previs-design.md#case-987)|
|[#965](https://github.com/dehuadong/novel-to-drama/issues/965)|保留声源与表演时窗，朗读按每次发言对原句，演法文字不充当朗读。|[E12 · F3](../../implementation/production-source-coverage-and-artifact-audit-design.md#case-965)|
|[#991](https://github.com/dehuadong/novel-to-drama/issues/991)|保留剪辑与声音联合审看。前序独立交付，质检定位责任并返回原任务。|[E12/E13 · 五项质检](../../implementation/p14-quality-control-and-delivery-separation-design.md#case-991)|
|[#966](https://github.com/dehuadong/novel-to-drama/issues/966)|保留从交付实物反查，按本仓两集、九项审查及有效用户决定收口。|[E13 · F5](../../implementation/production-source-coverage-and-artifact-audit-design.md#case-966)|
