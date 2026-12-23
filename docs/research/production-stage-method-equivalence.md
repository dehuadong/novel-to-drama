# 制作侧全阶段专业方法与工作流对标研究

[工单 #971](https://github.com/dehuadong/novel-to-drama/issues/971) · [本仓基线](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/AGENTS.md) · [参照版本](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/SKILL.md) · [P11/P12 专项提案](https://github.com/dehuadong/novel-to-drama/pull/970) · 2026-12-23

<a id="method-origin"></a>

## 1. 结论与读法

本专项对标**老李漫剧**，仓库 [lixiaoxiao9888-create/manju-laoli-skill](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/tree/cbc8e437bf3404b8dad4c0694977e1b954f08127)，固定版本 `cbc8e437bf3404b8dad4c0694977e1b954f08127`。第二节按原契约定位任务，第三节链接原方法和脚本。采纳的是具体任务的专业方法。用户对素材用途、声音授权和切点的要求见[素材设计](../implementation/p10-p12-scene-blocking-reference-design.md#materials)，本仓图号、登记、签收和交付职责按本仓设计裁决。三类依据不得相互冒名。开发对照见[专项审查](../audits/skill-system/production-method-traceability.md)。

本仓已有独立的专业方法、逐任务装配、开工与任务级核销。现有证据不足以认定整条生产能力已经等效。最直接的反例是 P12 可以读出两种模型的数值，却仍要求操作者到安装包以外找视频延长方法。另一个反例是 P11 配对文件可以只声明首镜并通过本层检查。前者漏了如何做，后者漏了应交多少。两者都不能靠增加台账勾选修复。

以参考库[契约条目](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/audit_contract.py#L62-L112)为起点，正向追到专业方法与脚本，再从本仓实际消费对象反查。既有[阶段执行审查](manju-laoli-stage-execution-and-state-checks.md)、[交付核销研究](manju-laoli-delivery-contract-and-stage-audit.md)保留历史证据。参考阶段号只在研究中使用。本仓 P0-B 为制作开工，参考 P0B 为导演决策，不能因同名直接对应。P1—P9 创作职责不并入制作。

**判级**。有完整的同版实物、方法、调用、反例、消费及恢复证据，才可判完整吸收。组织不同而相同输入能取得同等可用成果并防住同类缺陷，判等效实现。已有部件但链条不全为部分吸收。核明无对应能力为尚未吸收。与已确认边界冲突且理由成立为明确不适用。未检查到或未能实测的项保留待核，不能推断不存在。每项均需核目标、阶段、触发、输入、方法、先后、模板、脚本、专业判断、用户决定、实物、消费、恢复和证据。下列结论只对所列能力及版本有效。

## 2. 阶段对应与交付责任

下表任务锚点相对于同格内的完整技能名。材料从明确授权的项目和工作线解析，不按文件名遍历。每项同时给出专业方法及应当能够被下游核查的结果。当前能力与建议验收分列，未合并方案不计现状。

|编号与参考责任|本仓任务、输入与方法|模板、产物和下游用途|现状与缺口|
|---|---|---|---|
|E01 开工与 CT1-P0A|storyboard-director / N2D-P0B-T01、N2D-P0B-T02。从用户指定剧本读版本、范围、形态和已有决定，核模型、画幅、板式、场景、故事板与风格的适用关系|全片七节立项和按集引用。下游读对应决定及版本，不把场景板式当故事板选择|部分吸收。开工已有有效授权默认路径。P11 局部附件决定与两板开关作用域不同，不能自动扩大。市场、固定厂商选项不直接移植|
|E02 预算、分段与契约|storyboard-director / N2D-P0B-T03 至 N2D-P0B-T05。取授权集目、输入和模型上限，先定衔接策略，已知时长算段数下界，字符预算独立估算|交付/00_立项包.md、总索引、逐单元分集登记。分镜核实际时窗，投喂核出口和入口|部分吸收。建档和任务预算已存在，实际段界仍由 P12 组装。缺一整集不能靠读取已有目录发现|
|E03 CT1-P0B 情绪锚|storyboard-development / N2D-P11-T01 调用 director-narrative-design / N2D-P11-DIR-T01。由动作目标和阻力找转折，解释视角、情境、镜头组合及例外|已有场头和节拍承担落点。下游应能反查哪次行动引起构图或视角变化|部分吸收。参考有六列锚点与情境选择。不能只查情绪词。固定编号与权重是否有等效判法待核，不因取消独立表而删掉判断|
|E04 CT1-P1A、P1B、P1C|visual-asset-prompt-design / N2D-P10-T01、storyboard-development / N2D-P11-T02、audio-editing-design / N2D-P13-T01。从原稿读世界约束、人物身份、关系、称呼、表演常态与声线|资产清单、调度及状态、人物声线交叉引用同一身份。对照同一人不同称谓和变体，区分持续事实和当拍变化|部分吸收。制作应核事实与表现，重写剧本及强制取得剧本开发管理档案明确不适用。称谓、因果、表演三者跨集贯通待核|
|E05 CT2-P2L|visual-asset-prompt-design / N2D-P10-T01、N2D-P10-T02。先列角色、道具、场景，逐个匹配已存在、需新增、衍生或缺失，再判素材形态|inventory、style、固定图号及变体适用域。逐图源稿与场镜消费均能定位|部分吸收。现有清单不能独自证明源稿全覆盖。群像差异矩阵需用相似角色实测，不能只核名字|
|E06 CT2-CHR、SCN、PRP|visual-asset-prompt-design / N2D-P10-T03 至 N2D-P10-T05。身份四格先于细节或换装，场景先母版后判断多视图及白模，道具按单实例及用途选板|各图独立提示词与记录。P11 依赖可见视角、尺度、空间和人物区分，P12 依赖素材职责|部分吸收。参考资产入口的五视图分支与总审九宫格指纹并存。本仓五宫格、白模及人物四格不能凭名称判等效。逐图核模板、视向、背景、身份范围和实际正文|
|E07 CT3-STY|visual-asset-prompt-design / N2D-P10-T02 与 shot-prompt-design / N2D-P12-T03。按原稿视觉需求选择风格，核来源版本和适配条件，转译为实际画面与表演|风格基准、各图描述和九标题中的 STYLE、PERFORMANCE 及逐镜效果|部分吸收。卡片存在不证明风格落在光源、材质和微动作。外部卡号不写入投喂正文|
|E08 CT4-BLK|storyboard-development / N2D-P11-T01 至 N2D-P11-T03。按地标建轴线，按冲突排优势与受压位置，逐拍更新占手、动作、视线和出入场|场稿、世界状态、回传与剪辑决定。给镜头、制作板和段缝共同使用|部分吸收。横向专业入口已存在，缺五项意图到最终镜行的完整反查证明|
|E09 CT4-SBD|storyboard-development / N2D-P11-T04、N2D-P11-T05。逐镜核画面、声音、状态、色调与重音，逐段制板、逐场查剧情格|正式场稿、状态和分类型面板。板逐格入稿，纯图可登记，出口供连续性判断|部分吸收。以实际段计划为分母的生产格全量反查在现有配对层尚未实现。明确委托的局部线稿仍有独立用途|
|E10 CT5-P4F|shot-prompt-design / N2D-P12-T01 至 N2D-P12-T03。能力、实际镜序、稳定图号、表演和声音进入时间轴。检查对白时窗、引用目的、相邻段|UNIT-video.md、UNIT-wiring.md 与配对记录，P13 消费发声事件，P14 查正文可执行性|部分吸收。模型延长操作方法与已登记容量脱节，图像是否存在必须影响写法。数字限制沿用本仓登记|
|E11 CT5-P45|shot-prompt-design / N2D-P12-T02、N2D-P12-T04、N2D-P12-T05。按实稿做目标、风险、绘图词和观察点，核六问|UNIT-previs.md 与 previs_prompt。人读核对，不充当视频模型素材|部分吸收。当前 T02 即承担预演，T03 编写视频。需证明终稿有变化时原附件不能蒙混通过|
|E12 声音与剪辑|audio-editing-design / N2D-P13-T01 至 N2D-P13-T04。先核角色基准，逐次核画内、画外、后期归属，设计对白、环境、拟音、音乐、静默和声桥|voice-profiles.md、UNIT-audio.md、声音事件、cue 和剪辑关系。声线在视频编写前可用，后期只处理归其负责的事件|部分吸收。P13 有自己的专业扩展。声音计划、画面同步、跨段原句零丢重需要逐次验收。生成音频不属本任务|
|E13 CT6-P5Q、WIR、LED|ai-production-prompt-development / N2D-P14-T01 至 N2D-P14-T05。从原稿正查与实际执行件反查，逐对核邻镜、邻段和跨集状态、素材控制边界及已处置告警|delivery.md、review.md、分集登记与导出索引，按角色区分执行件和内部证据|部分吸收。包结构与成对连续性已有判据。独立全片总审和离线导出仍按 #961、#966 验证，不能把初始化成功当已验|

## 3. 专业来源及机械核实边界

|方法来源|实际脚本及本仓检查位置|专业判断、决定与复验|
|---|---|---|
|[开工锁](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/check_locks.py)、[预算切片](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/slice_context.py)|[开工契约](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/storyboard-director/references/p0-production-contract.md)、[初始化](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/storyboard-director/scripts/audit_contract.py#L396-L410)与 [任务展开](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/storyboard-director/scripts/production_contract.py)。现行 --phase 和 --estimate 委派任务层，其余入口要求 --init|已有选择先复用，选择缺失或冲突只请用户判保留事项。按授权集目核漏集，恢复到原单元，不能写第二套锁|
|[节拍六列](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-decision-engine/references/emotion-anchor-table.md)、[表演和对白](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-storyboard-engine/references/shot-economy-and-acting.md)|[场稿十栏与状态](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/storyboard-development/references/storyboard-and-state-templates.md)、production_storyboard.py 和 production_records.py 可承接结构与引用|逐拍问“谁想得到什么、动作改变了什么、观众从哪个镜头知道”。动机缺失回导演、反应缺失回表演，不能靠脚本猜语义|
|[三清单](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-asset-engine/references/three-list-extraction.md)、[按形态选板](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-asset-engine/SKILL.md#L42-L102)、[结构判据](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/check_asset_blocks.py)|[模板编译](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/visual-asset-prompt-design/scripts/production_templates.py)、[独立出图交付](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/visual-asset-prompt-design/references/image-prompt-delivery.md)和 style_library.py|脚本核槽位、图号、模板及实际块，专业核区分度、空间可用性与继承。缺视向先回资产源，修后返回原镜|
|[分镜板](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-storyboard-engine/references/storyboard-sheet-template.md)、[剪辑门](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-qc-engine/references/editing-transition-gate.md)|[面板方法](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/storyboard-development/references/storyboard-and-previs.md)、production_preview.py、[视频检查](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/shot-prompt-design/scripts/production_video.py)|真一镜不准切，模拟连续只准获批隐藏缝，切镜核切点，混合须标禁切区。补查本仓哪条规则能拦截违例。参考旧时长不覆盖项目登记|
|[增强条件](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-feed-engine/references/feed-mode-and-gates.md)、[工程转译](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-feed-engine/references/engineering-language-cleanup.md)、[原句差异](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-feed-engine/scripts/script_feed_diff.py)、[预演检查](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-storyboard-engine/scripts/check_p45.py)|[接线表](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/shot-prompt-design/references/reference-asset-mapping.md)、[预演方法](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/shot-prompt-design/references/storyboard-previsualization.md)及视频编译。参考差异脚本有文本近似覆盖，不能代替逐次原句核对|无图写明空间与身份，计划引用不得写已挂，实图查版本和槽位。错译回镜行，错设计回分镜。用户决定改变前不改原句|
|[声音模板](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-qc-engine/references/sound-design-template.md)、[连续性和质检](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-qc-engine/SKILL.md#L62-L87)|[声音方法](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/audio-editing-design/references/voice-sound-music-editing.md)、production_audio.py 的 validate_audio_sources、validate_audio_bridges 及 [终审](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/ai-production-prompt-development/references/prompt-assembly-and-review.md)|核每次发言和换气、反应窗，配乐不遮对白，静默有理由。声源归属错回 P12，实际朗读块错回 P13。原事件复查后再审相邻声桥|
|[合同核销](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/audit_contract.py)、[导出](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/project_bundle.py)|[打包](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/ai-production-prompt-development/scripts/production_package.py)的连续性复核、结构验证与编译，和总控的授权集目分别核|从执行件打开每一份引用。文件存在不能证明内容可用。缺项回最早责任任务，保留断点，签收仍由用户决定|

## 4. 从安装包反查实际装配

以 tests/test_task_contract.py 的临时项目读取 [任务定义](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/storyboard-director/references/task-definitions.json) 及 [注册表](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/storyboard-director/references/resource-registry.json)。取各 context_choices 首个可用分支调用 production_contract.assemble，P11 的生产板开与关分支另见 [#970 的实测记录](https://github.com/dehuadong/novel-to-drama/pull/970)。下表为实际资源节选，模块号按本行技能解析，未涵盖所有条件分支。成功装配只能证明找到了资源。

|技能与任务|实际装配要点|反向检查|
|---|---|---|
|storyboard-director / N2D-P0B-T02|video-model-reference|已有授权默认路径，不能再按模块概括性提示重问模型|
|visual-asset-prompt-design / N2D-P10-T01 至 N2D-P10-T05|提取装配 N2D-P10-M01、N2D-P10-M06，选型取 N2D-P10-M09、N2D-P10-M03 及风格方法，人物取四格和群像模板，场景取母版、五宫格、道具和白模，验收取图号及实际模板|按触发上下文重测八格、变体、多人差异与未给图情形|
|storyboard-development / N2D-P11-T04|主稿 N2D-P11-M07，开启面板时增加 N2D-P11-M08|开启与关闭必须都能取得判型和豁免依据，局部线稿正例不能替代全量板反例|
|shot-prompt-design / N2D-P12-T01 至 N2D-P12-T05|全五任务均装配 N2D-P12-M01 和模型引用、命令。N2D-P12-T02 包含 N2D-P12-M03、N2D-P12-M04，N2D-P12-T03 包含 N2D-P12-M05、N2D-P12-M06、N2D-P12-M07，N2D-P12-T04 取 N2D-P12-M01 至 N2D-P12-M08|N2D-P12-M01 在每次装配中可读却指向开发目录。必须验证离开仓库后能独立完成专业判断|
|audio-editing-design / N2D-P13-T01 至 N2D-P13-T04|依次取 N2D-P13-M01 至 N2D-P13-M04，声桥还取 shot-prompt-design / N2D-P12-M07|同一句反复出现时按事件与版本逐次核，避免句子集合去重|
|ai-production-prompt-development / N2D-P14-T04|取本阶段 N2D-P14-M04 和 shot-prompt-design / N2D-P12-M08、N2D-P12-M05、N2D-P12-M01 及模型资源|P12 模型方法缺口影响终审。复用方法的入口也要装配和复测|

### 模型适配实例

对上述六个技能的 Markdown 搜查开发目录引用和外部指南章节。[model-adapters.md 第 56、60 行](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/shot-prompt-design/references/model-adapters.md#L56-L60)分别要求回查开发摘要、用指南章节定位声音建议。第 52 行已有 Seedance 的字符限制，第 11 至 19 行已说明读取能力。问题是专业执行仍缺安装包内的逐模型边界和操作说明。这个搜索不能证明其他文件不存在间接依赖。

[解析与匹配](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/storyboard-director/scripts/production_resources.py#L268-L355)和[视频接续校验](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/shot-prompt-design/scripts/production_video.py#L843-L861)分别处理数值、引用。测得 Seedance 2.5 的 30 秒、30 图、10 视频、10 音频、15000 字符可通过本仓数值匹配，综合 50 为派生。HappyWan 的 45 秒、50 图、10 视频、10 音频、综合 70、25000 字符满足本仓登记值，证据为用户提供未独立核实。前者时长多 1 毫秒或文本多 1 字符各自失败。后者时长和字符同时越界报两项。以上不说明特定平台当前支持这些功能。

验收应将数值表与字段证据从注册表同步到包内，测试漂移。逐方向说明输入、接点、输出、素材职责和失败处理。普通向后承接用源尾，新片前插用源首，双向有两个边界，补齐有有序来源与间隙。单一的“来源必须为之前的段”不能覆盖全部操作。禁止仅删除开发链接、仅增加一张表或放宽来源检查。安装隔离测试应覆盖无开发目录、无媒体、错误方向、错误输出范围和模型切换冲突。该部分的设计与实际改动按 #969 的独立范围管理。

## 5. 七维差距与验收顺序

|维度、严重度|自然请求与风险|验收及处理|
|---|---|---|
|D1 职责 S1|“给整集做生产板”可能被当作挑几镜|从授权段集推导全镜，另测“只画第二镜线稿”。按 #970 核边界|
|D2 阶段顺序 S1|“从剧本开始做两集”先出板才知道段界|先核范围、预算和衔接，再核实际段，缺第二集不可通过。#961 与 #956|
|D3 专业调用 S1|“这场反打看不出谁在逼谁”仅补形容词|回调度、表演、摄影与剪辑，再从真实镜行反查视角、站位、反应和声桥。#964 与专项方案|
|D4 实际装配 S1|“只安装技能，向前延长这段”需找开发摘要|按 #962 核每个必读锚点，模型专项单独做无开发目录的端到端验证|
|D5 方法一致性 S1|“两位近似角色换装，同场交物”只验模板名|逐图看差异、角色同一性、视角、光源和道具实例，逐格反查到图号。#963|
|D6 事实源 S1|“第二次同句留给后期”按文本合并了两次事件|按原稿位置、说话者、事件和实际朗读块核归属，含画外与不入画。#965|
|D7 测试有效性 S1|“只查交付包”遗漏未登记整集却显示通过|#966 用两集独立导出、离线回读，故意删一段、换错误图号、改终稿不改预演，比较独立技能、总控和总审的同对象诊断|

### 可重复的基线与保留项

```bash
PYTHONPATH=tests python -m unittest test_n2d_resources test_n2d_video test_n2d_p12_integration test_task_contract test_delivery_init test_p12_deliverable_contract test_production_layout_v2 test_n2d_configured_validation test_cross_stage_skill_routing
```

357 项现有测试通过。未跑全仓测试。上述自然请求为静态路由走查，未执行独立模型会话。未获得逐格生产原件、真实媒体与平台回执，未验证实际生成效果。未穷举所有专业包内部方法、全部模型入口和注册条件，不能据此给出全套方法等效的结论。

优先核授权与缺项恢复，其次核方法装配和逐图、逐镜、逐句实物，最后以同一套两集样例复验消费及返修。每项复核保留同版输入、实际装配的正文、原始脚本输出、人工理由、必要决定、修前修后与恢复位置。跨阶段只读已有事实。需要变更门禁或技能时另行确认，不以本研究修改工单执行范围。
