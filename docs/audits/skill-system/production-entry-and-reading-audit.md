# 制作独立入口、静态特效与专业任务送读联合审查

[整改设计](../../implementation/production-entry-and-reading-design.md) · [#1016](https://github.com/dehuadong/novel-to-drama/issues/1016) · [第六轮冻结报告](https://github.com/dehuadong/novel-to-drama/blob/f119f6170dadeeaf1b8d7558e9ed4d86e01884ba/docs/audits/skill-system/p10-p14-natural-language-joint-acceptance-1016.md#round-6) · [审查树 4333e620](https://github.com/dehuadong/novel-to-drama/tree/4333e62099d5238680f03d1e3928e852deb28d47)

## 1. 范围与结论

三处失效发生在不同位置。独立建档进入了尚未装配的分镜模块。独立特效编译已得到正文，却在命令返回时读取不存在的模板统计。预算器实计了重复发送的正文，重复来自送读构造。修复位置分别是初始化、图像结果和材料装配。任何一处修复都不能证明 P10 专业放行。

前序 [#1051](https://github.com/dehuadong/novel-to-drama/pull/1051) 的[七项设计](../../implementation/production-scope-evidence-design.md)已由 #1052 开工核销、#1053 原文范围、#1054 两板、#1055 风格、#1056 图域、#1057 分集核证、#1058 实际送读合入。保留这些实现和原有验收边界。第六轮 40 项开工、31 对文件和 59 张已登记图稿的正例，与独立入口和专业任务失败同时成立。#1018 为另支草稿，四路均无正式下游。

遵循[七维框架](../../standards/skill-system-comprehensive-audit-framework.md)和[四层协同](../../standards/skill-gate-method-collaboration.md)。下列脚本行号相对固定树[制作总控脚本](../../../.agents/skills/storyboard-director/scripts)。各问题均已复现，置信度高，待整改。甲乙为两份既有授权测试输入，直、总为独立阶段调用与总控调用。沿用真实自然语言冷启动及盲读，专项复演由审查者执行，未另计新会话成功。私有证据在 r6 原现场及 joint61 隔离审查目录，仓库仅收脱敏记录。

|编号及类型|严重度|追踪范围|首个差异与影响|
|---|---|---|---|
|[1059-A](https://github.com/dehuadong/novel-to-drama/issues/1059) 调用断链|S0|D1、D2、D3、D4、D6、D7|受限场稿使合法独立建档直接异常，无法核旧版或刷新|
|1059-B 诊断遗漏|S1|D1、D4、D6、D7|实际缺件时总控在命令处理前失败，独立入口报裸导入错误，无法区分安装缺失与未加载|
|[1060-A](https://github.com/dehuadong/novel-to-drama/issues/1060) 契约冲突|S1|D1、D2、D4、D5、D6、D7|无模板的单态图被要求给出模板统计，独立 JSON 与文本出口均失败|
|[1061-A](https://github.com/dehuadong/novel-to-drama/issues/1061) 重复供读|S1|D2、D3、D4、D5、D6、D7|同一物理源区间多次发送，三个首场请求可能因此受阻|
|1061-B 容量条件|阻断对应任务|D2、D3、D5、D6|五个专业与两个静态请求按候选格式仍超。真实限制单列，不认定为七个新脚本错误|

## 2. 从正式入口追到失败点

### 2.1 独立建档

[入口](../../../.agents/skills/storyboard-director/SKILL.md)第 65–69 行要求依据正式授权建档。[命令契约](../../../.agents/skills/storyboard-director/references/production-cli.md)第 189–196 行提供独立入口。N2D-P0B-T05 承接开工核销，受限场稿来自同文件 N2D-FIRST-ENTRY。命令无需先启动其他技能会话。

- audit_contract.py:1184–1216 在 --init 分支直接调用 initialize，406 起预览和应用均要 plan。plan:284 → production_state.py:513 → production_blocking.py:857 → scene_columns:294 从 production_storyboard 读场稿列。该模块属于 storyboard-development，实际存在。production_runtime.py:20,112–156 已按技能身份和内部文件注册并校验来源。
- production.py:9–11 在分派前加载；独立总审与任务执行分别在 audit_contract.py:1056、production_contract.py:1074 装配。独立 --init 在相同材料下没有这一步。多处调用同一个登记器有必要，复制模块、塞入兄弟目录或跳过受限稿都会破坏保护。
- 独立新进程、无 PYTHONPATH、安装树 231 文件、安装外工作目录。取第五轮乙总两板更正前后与无受限稿的甲总对照。对相同配置、工作线 main、两集分别用 audit_contract.py --init 和 production.py audit --init。12 次预览前后生产目录逐件摘要相同。乙独立四次退出 1，标准输出空，ModuleNotFoundError；总控原两次 DELIVERY_BASELINE_CHANGED，更正后两次 PREVIEW。甲四次 PREVIEW。故模块加载故障早于决定差异。另从隔离安装只移走分镜模块，总控 RuntimeError / RUNTIME_MODULE_NOT_FOUND，独立仍为 ModuleNotFoundError。两者均无正常结果封套。
- 两集都需要验证同一在途状态。不得以第二集未交场稿为由删去检查。输出消费者为立项包、分集登记、索引、开工核销及原恢复号。

### 2.2 静态特效独立编译

[资产入口](../../../.agents/skills/visual-asset-prompt-design/SKILL.md)第 65–79 行、task-definitions.json:226 的 N2D-P10-T04，条件 static_vfx 命中 [N2D-P10-M05](../../../.agents/skills/visual-asset-prompt-design/references/scene-prop-vfx-assets.md)第 47–60 行；逐图复读走 [N2D-P10-M07](../../../.agents/skills/visual-asset-prompt-design/references/image-prompt-delivery.md)。resource-registry.json:152、173 保留两套职责。图号、图外引用和风格仍要核，单图只表达一个可见瞬间。

production_compile.py:11–15、136–150 拒绝派生与固定模板，核正文和引用，返回待专业审查、未签收等信息。普通图在 220–226 由 slots 和 values 构造覆盖。production.py:521 已设置 result，549–552 在文本输出前强取 coverage。登记路径 202–210 则从 production_compile.py:421–465 经图号、定位与来源读正文，走 visual-asset-prompt-design/scripts/production_templates.py:290、437 的无模板静态分支。两个入口的证据强度不同。

乙直 in18、in19 分别用 compile image --input FILE --format json 和 text，四次退出 1，EXECUTION_ERROR 指向 coverage。出错结果内 prompt 分别与同源 registered18、19 的四参数成功结果逐字相同。普通道具 in16 正常。单变量对照中空正文、套模板和派生均 INVALID_STATIC_VFX_PROMPT，空角色说明 IMAGE_REFERENCE_INVALID，过期风格 STALE_STYLE_VERSION，合法空引用仍触发封套错误。不能用要求填写假模板或要求一定存在引用修复。

独立复读能辨认附着亮线与水体单态，无法仅凭静态图判断松手到落地的先后；盘点与风格对熄线时点存在歧义。P11 须回原文辨清接触、触发及消退，P12 核引用对象、时窗与素材状态。该意见与编译异常分别保留。

### 2.3 专业材料装配与单场容量

[总控入口](../../../.agents/skills/storyboard-director/SKILL.md)第 12 行 → production-cli.md 的 N2D-TASK-DELIVERY-AUDIT 与 TASK-INPUT-BUDGET → task-definitions.json 中 N2D-P11-EDIT-T01、N2D-P11-REAL-T01、N2D-P11-MARTIAL-T01（4146、5323、6686）及资产验收 N2D-P10-T05。条件据真实场景和复验需要确定。乙两路的武打选择不同，须复核各自判型，不能为降额机械对齐。

production_resources.py:51–149 负责锚点边界和正文，dependency_order 按资源 ID 处理依赖。slice_context.py:61–84 保留方法顺序、条件与修订，118–148 将每个方法作为独立完整块发送。production_contract.py:701–852 选择原对象和依赖，865–870 回验账单，655–659 在复核时重算。资源 ID 不同且职责都成立，实际范围却嵌套。去掉方法登记会使单独需要模板时失去依赖。只减预算会低报真实读物。

从两个入口对 r6/evidence 下 ad、ac2、bc 的 retest.request 和 bd 七份同后缀请求再次 --estimate。使用原工作线、集、任务及配置，20 次均 PART_OVER_LIMIT，实际 readings 与各自冻结件逐字相同。逐块按 size 和登记次序读取，以 production_state._snapshot 核 revision，再查路径内完整块及其父块均唯一。下列行号为真实模板起点。每项都是被另一块原样包含的原文。

|安装资源|父锚点|子锚点、源行、重复字符|
|---|---|---|
|storyboard-development/references/director-decision-and-beats.md|N2D-P11-M01|N2D-P11-TPL-BEAT，52，204|
|storyboard-development/references/storyboard-and-state-templates.md|N2D-P11-M07|N2D-P11-TPL-SHOT，69，2780；N2D-P11-TPL-STATE，116，602；N2D-P11-TPL-SPACE，130，416|
|shot-prompt-design/references/generation-segment-planning.md|N2D-P12-M02|N2D-P12-TPL-SEGMENT，17，1457|
|shot-prompt-design/references/segment-continuity-and-editing.md|N2D-P12-M06|N2D-P12-TPL-BOUNDARY，12，265|
|shot-prompt-design/references/audio-and-dialogue-sync.md|N2D-P12-M07|N2D-P12-TPL-SOUND，14，181|

**候选格式的容量试算。** 对相同材料仅将内含块替换成[设计第 4 节](../../implementation/production-entry-and-reading-design.md#reading)的单行定位。每块逐字回取验证，保留父正文、原始次序及全部其他内容。乙直首场写实第 6 项指向第 10 项（零基），甲总剪辑第 4 项指向第 5 项。只查前面已发送的父块会漏算。下表增量是定位行相对原块标头和分隔的净开销。未计今后方法正文、版本或输入变化，试算没有产生运行回执。

|原对象|现行实发|内含正文|定位净开销|试算实发|余量|
|---|---:|---:|---:|---:|---:|
|甲直首集剪辑 v2|217615|5905|94|211804|−27004|
|甲总首集剪辑 v2|198373|5724|81|192730|−7930|
|乙总首集写实|222305|5724|84|216665|−31865|
|乙直首集写实|185511|4002|56|181565|3235|
|乙直首集武打|185510|4002|56|181564|3236|
|乙直首集剪辑|189937|5724|81|184294|506|
|乙直次集写实|189226|4002|56|185280|−480|
|乙直次集剪辑|193656|5724|81|188013|−3213|
|乙直次集五视图|132271|0|0|132271|−271|
|乙直次集空场|132021|0|0|132021|−21|

专业可用 184800，最后两条静态可用 132000，均为原请求条件。乙总写实单方法集合 156590、上游 59416，单这两项扣确证重复仍达 210282。甲直剪辑在落稿前 178974，落稿后 v2 的必要上游已达 73402。以开工前估算替代修订后的复算会误放。乙直静态两条分别含 19、20 项方法，未检出上述重复；不得用专业模板变化解释它们。专业场内的动作接续和人读稿、机器记录对照均须保留。

## 3. 测试有效性与专业反查

在同版干净树分别运行 unittest discover 的 test_delivery_init.py、test_n2d_templates.py、test_task_input_budget.py，15、33、7 项均通过。脚本正例与上述真实失败并存。

|原测试及有效范围|漏检与实施时反例|
|---|---|
|test_direct_and_orchestrated_cli_from_installed_skills 核隔离命令和令牌|加入有受限稿且修订在途的集合，逐进程预览、交叉应用和缺模块，不能以同进程预载代替|
|test_static_vfx_independent_style_translation、test_reject_orphan_style_evidence_and_conflicting_vfx_modes 核内层与否定分支|同一合法输入穿过完整命令的 JSON、文本、写出及登记消费者。保留无模板、错风格与空引用|
|TaskReadings 的原串长度、边界、回执篡改、跨档和修订|添加嵌套父后子先、同文异位、跨批复原、旧账拒绝，保留字符和真实重复支出断言。不能把算法名改成通配|

独立判断沿用第六轮三份场稿的 15 项意见、两份乙静态盲读以及错位与缺视角对照。即使文字可重建，手位相位、头身转动、袖色、画外对白、轴线和特效消退仍要逐版退回责任处。没有新签收、已挂载媒体或正式下游证据。审查结论只支持进入设计评审。
