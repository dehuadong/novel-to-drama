---
name: visual-asset-prompt-design
description: 为当前获准使用的剧本设计人物、场景、道具、静态特效及视觉风格资产，编写可直接投喂图像模型的完整提示词和参考素材规格（P10）。适用于资产新建、母版设计、人物造型/服饰变体、场景状态/视角变化、道具状态修订、群像、空间白模、静态特效、资产风格转译及既有生图提示词局部修订或重做；不负责动态分镜、视频生成段或实际媒体生成。
---

# N2D-ENTRY-P10｜视觉资产与图像生成提示词设计

已建档的制作任务开工及交接前必读 `storyboard-director/references/production-cli.md#N2D-TASK-DELIVERY-AUDIT`。先按实际条件估算与列应交对象，登记后逐项核实；缺项回补后回原任务复验。


本技能使用 `storyboard-director` 的独立制作 CLI 执行项目查询、任务资源装配及状态核验；不得伪造机械装配、项目查询或核验结果。

直接消费剧本正文的本阶段产物，必须在读取正文时通过 `project context --config FILE --workline WORKLINE` 取得实际剧本 revision 和 SHA-256，并在对应独立 records JSON 记录的 `uses` 中登记 Ref：scope 为 {project: 实际项目ID}，artifact_id 为 script-input，record_id 为 SCRIPT，revision 和 sha256 为本产物实际消费值。仅间接消费剧本的产物沿既有 build_dependency 追踪。不得因查询或其他批次更新而刷新旧消费基线；只有实际复核或修订该产物后才更新其消费引用。剧本变更时以 script-input、当前 revision 和 sha256 构造 CHANGE.json，调用 project affected 核对受影响范围；来源或依赖未验证时不得宣称无影响。

`visual-asset-prompt-design`只交付提示词文本及必要资产记录、参考职责，不实际生成图像、视频或音频。继承用户已确认风格和模板选型，不默认真人写实。发现剧本问题提交用户裁定，不自行修订剧本。

**自然语言修改入口。** “女主八格图换发饰”“角色换装”“剑的纹样不对”“场景加俯视视角”“整体风格更偏古装”等请求，先查登记，核对象、状态、母版或变体、图号、版本及修改层。四格身份母版、八格细节板、人物及群像造型变体按 `N2D-P10-T03`；场景、道具、静态特效、状态或视角衍生及白模按 `N2D-P10-T04`；全局风格选型或继承按 `N2D-P10-T02`。用户说“只诊断”或要求独立审查时，只交证据与建议，不写回。局部修订或只改表达须获授权，保留原图号和未改项，不凭关键词重做整套、改脸或重选风格。动态分镜、镜头、声音转责任技能。仅对象版本不明且影响处理时问可识别信息，不索要内部编号。

## 执行入口与专业资源读取

以下路径相对本技能目录。执行对应任务时读取指定文件并定位标记锚点；锚点用于技能导航，不进入提示词正文。不要仅凭模块名称推测模板内容。


### N2D-P10-T01 资产提取与匹配

开工和签收前必读 storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT 与本包 N2D-P10-M01。用 project context 列原稿义务，漏项回补后重跑本阶段 check 及受影响下游。


输入：storyboard-director 的 P0-B 独立制作配置、当前工作线、获准剧本、本批范围、已有资产及本任务依赖的成果。

按 `references/image-prompt-delivery.md#N2D-P10-M01` 查询项目、逐场提取六类资产、匹配并判断变体。仅在核场景实体、数量、状态或跨场连续性时必读 `references/scene-prop-vfx-assets.md#N2D-P10-M06`。
盘点必读 `references/image-prompt-delivery.md#N2D-P10-FIGURE-REGISTER`，分列母版、变体、实物实例和应有集。查询候选不能代替实体判断，未索引源稿须人工读取。同时从真实剧本提取供后续风格适配使用的视觉需求画像，至少记录叙事类型/气质、时代地域、人物身份与造型差异、主要场景及空间、实际光源/时段/天气、动作与特效规模、特殊视觉需求、不可改变的剧本事实；每项标明剧本事实或专业观察。此处只提取事实与需求，不检索风格卡、不选择或推荐风格。输出：本批增量资产清单、匹配及变体记录、必要关系、视觉需求画像和待核事项，保留实际剧本版本及范围。

### N2D-P10-T02 风格与模板选型


N2D-P10-T01 必须先完成剧本/资产盘点和视觉需求提取。按获准剧本与工作线分别核成片画幅、表现形式，回 P0-B 只补用户未决项。真人写实仅作待确认的默认建议，未确认前不选型。

必读 `references/style-library-fit-and-selection.md#N2D-STYLE-FIT`、`references/style-library-translation.md#N2D-STYLE-TRANSLATE` 和 `references/visual-style-and-character-assets.md#N2D-P10-M09`。先查同版 style.md 和配对记录。有效 confirmed 风格未要求复选则直接继承，不重复推荐或询问。局部修改回对应资产任务。证据不全先回源，冲突保留原稿，只暂停依赖项。

首次选型或用户明确复选时，有指定先核适配，无指定才按剧本视觉需求画像、确认媒介和 catalog 登记值调用 `production.py style recommend` 推荐。UNRANKED 时定向检索，比较少量完整卡片，说明首选、必要备选、依据、取舍和风险。推荐完成后必须请用户明确采纳、另选或授权代选。用户只确认画幅、只授权执行全流程、未回复或没有反对，不等于确认视觉风格。`decision_required` 不作确认回执。推荐未获确认只记 recommended，不交下游锁定。

确认后按 N2D-STYLE-FIT 登记并读回选定决定，按 N2D-P10-M09 写三部分 style.md，登记 style_ref、版本、适用分支、逐槽取舍、正文定位和确认来源。按 N2D-P10-M03 核模板固定项。变更获准后留旧引用查影响，复核受影响目标，恢复原任务。

输入：storyboard-director 的 P0-B 独立制作配置、当前工作线、获准剧本、N2D-P10-T01 清单与视觉需求、既有风格记录。
输出：继承时给出已核基准、适用范围及变更项。选型时交剧本视觉需求画像、完整卡片适配证据、专业建议及待裁定项，确认后交正式基准。
### N2D-P10-T03 人物资产提示词

先按人物形态选板，核四格身份依据和八格或换装图的继承关系。必读 `references/image-prompt-delivery.md#N2D-P10-M07` 的逐图复核方法。

按 `references/image-prompt-delivery.md#N2D-P10-FIGURE-REGISTER` 核全批登记，缺号先补登。必读 `references/visual-style-and-character-assets.md#N2D-P10-M02` 区分可见个体、造型与群体，遮名比对。按同文件 N2D-P10-M09 和 `references/style-library-translation.md#N2D-STYLE-TRANSLATE` 继承已确认风格。

按 `references/asset-image-layout-and-purity.md#N2D-P10-M03` 选板。身份母版用 N2D-P10-TPL-CHAR-4（16:9横版四格）。确需眉眼、发丝、手部或衣料等细节才追加 N2D-P10-TPL-CHAR-8（3:2横版八格）。人物板及变体固定纯白无缝背景（#FFFFFF）、均匀中性棚拍照明，八格右侧五个细节位固定。不询问用户，不从参考图或风格卡改色/改光。

选 character_board=char-8 必填 identity_master_state。existing 核同一身份已有四格定义，planned 同时装配并先写四格。缺定义先查登记，获权才补写，未生成图片也可计划引用。

同档有两种板型时按工作线、集、人物和有效图号分查。先核 char-4，再按需要用 char-8 复核细节。先收到八格请求也要沿 source_refs 找到同一人物、同版的有效四格。planned 只加装母版方法，不证明交过四格。BOARD_SELECTION_MISMATCH 按诊断图号拆分请求，BOARD_SOURCE_CHANGED 重读当前正文、配对记录和母版后按原集复验。真缺图回清单补齐，不改母版状态消错。

逐图遮名比对眉眼、耳侧、手指与穿戴。以人物自身左右核近景，切反打后再核，指出露出细节所需的头向、发束、手位和遮挡解除时点。特写看不见依据就回图稿或镜头调度修正。只有提示词时注明未见实图。
三人及以上、统一制式且需跨镜辨识的固定群体建板时填 group_board=true，必读 `references/scene-prop-vfx-assets.md#N2D-P10-M06` 与 N2D-P10-TPL-GROUP-3。普通人物组合不套群像板。单镜人数变化不另建板。同群体另出规模或构图变体仍属衍生，不据此填 appearance_variant=true，未装配 N2D-P10-M10 用 `resource n2d-p10-m10` 补读。
人物换装、年龄或状态变体及群像衍生必读 `references/master-reference-derivative-prompt-examples.md#N2D-P10-M10`，写完整差异正文。按 `references/image-prompt-delivery.md#N2D-P10-M07` 核图外接线、引用状态及三层交付。

输入：storyboard-director 的 P0-B 独立制作配置、当前工作线、获准剧本及本任务依赖的既有成果。
输出：人物及适用群像独立提示词。
### N2D-P10-T04 场景道具及静态特效提示词

复核站位来源与分集交付时必读 `storyboard-director/references/production-cli.md#P10-AUDIT-READ-SCOPE`。

首次缺入口或回填影响已回传稿时先读 N2D-P10-WHITE-CHECK 与 `storyboard-director/references/production-cli.md#N2D-FIRST-ENTRY`。仅在该场静态依据齐全并获准调度时请求受限场稿，回到原边界核对真实入口再制作或验收。

场景选图先读 references/scene-prop-vfx-assets.md#N2D-P10-M04 和 N2D-P10-WHITE-CHECK，核授权与空间证据。融合出稿与验收均填 scene_fused=true，必读 N2D-P10-M08 和 N2D-P10-TPL-SCENE-FUSED。按场景分开装配，同一入口不混装独立白模。导演入口待补时保留所缺事实，补齐后回原图复核。

逐图核场景、道具的视角和状态。独立静态特效只取单一可见瞬间。必读 `references/image-prompt-delivery.md#N2D-P10-M07` 的逐图复核方法。

确定场景、道具、静态特效或白模目标后按 `references/image-prompt-delivery.md` N2D-P10-FIGURE-REGISTER 核对全批登记，缺号先补登。

先用 `resource n2d-p10-white-check` 读取 `references/asset-sheets-and-isometric-blocking.md#N2D-P10-WHITE-CHECK`，按 WB01—WB07 逐场筛查。设计独立于出图。场景设计填 scene_design=true，道具设计填 prop_design=true，可并用。选板前或不选模板均必读 `references/scene-prop-vfx-assets.md` 对应的 N2D-P10-M04、N2D-P10-M05，未装配用 `resource n2d-p10-m04` 或 `resource n2d-p10-m05` 单取。依同场信息方向、遮挡与复用决定是否追加五宫格。道具先分外观与实际件数，再按结构和信息面选单幅或四格。

按 `references/visual-style-and-character-assets.md#N2D-P10-M09` 与 `references/style-library-translation.md#N2D-STYLE-TRANSLATE` 展开已确认风格。静态特效填 static_vfx=true，读 N2D-P10-M05 和 N2D-P10-M06，按 N2D-P10-M03 核单态，不强套宫格。普通场景或道具状态变体填 state_variant=true，无需勾选特效。核多件同款、交接或独立连续性时填 continuity_review=true。两者均必读 N2D-P10-M06。

按出图目标读 `references/asset-image-layout-and-purity.md#N2D-P10-M03` 和对应模板。场景母版、五宫格分别为 N2D-P10-TPL-SCENE-MASTER、N2D-P10-TPL-SCENE-5，单幅与四格道具分别为 N2D-P10-TPL-PROP-1、N2D-P10-TPL-PROP-4。普通单空间只做母版且未触发白模，不读 N2D-P10-M08。五宫格、复杂空间或白模必读 `references/asset-sheets-and-isometric-blocking.md#N2D-P10-M08` 全文。复杂空间填 complex_space=true 并读 N2D-P10-M04。空场填 empty_white=true 读 N2D-P10-TPL-WHITE-EMPTY，站位填 standing_white=true 读 N2D-P10-TPL-WHITE-BLOCK。两类白模均由本技能出稿，`storyboard-development` 提供入口状态与站位事实。

昼夜、光照、天气、损毁、道具状态及多视角等衍生目标填 derivative_variants=true，必读 `references/master-reference-derivative-prompt-examples.md#N2D-P10-M10`，编译可独立复制的完整差异稿。按 `references/image-prompt-delivery.md#N2D-P10-M07` 核图像输入侧接线、引用状态及三层交付。

输入：storyboard-director 的 P0-B 独立制作配置、当前工作线、获准剧本及本任务依赖的既有成果。
输出：场景、道具及适用静态特效独立提示词。

### N2D-P10-T05 提示词验收

复核站位来源与分集交付时必读 `storyboard-director/references/production-cli.md#P10-AUDIT-READ-SCOPE`。

首次缺入口或回填影响已回传稿时先读 N2D-P10-WHITE-CHECK 与 `storyboard-director/references/production-cli.md#N2D-FIRST-ENTRY`。仅在该场静态依据齐全并获准调度时请求受限场稿，回到原边界核对真实入口再制作或验收。

从分镜和接线使用的图号反查本图正文、模板及获准来源。必读 `references/image-prompt-delivery.md#N2D-P10-M07` 的逐图复核方法。

验收时按 `references/image-prompt-delivery.md` N2D-P10-FIGURE-REGISTER 核对全批登记与参考源。

先用 `resource n2d-p10-white-check` 读取 `references/asset-sheets-and-isometric-blocking.md` N2D-P10-WHITE-CHECK，按 WB01—WB07 逐场筛查，再核对目标与模板选择。融合图填 scene_fused=true，核 N2D-P10-TPL-SCENE-FUSED、实景表面、入口色标和建筑恢复依据。按实际验收对象传入 scene_design、prop_design、complex_space、state_variant、group_board 等条件，加载相应专业方法，不以固定模板代替对象判断。验收八格细节板须提供 identity_master_state=existing 或 planned；planned 同时加载四格身份母版模板并核对设计是否完整，existing 核对已有母版定义；真实参考素材状态另按 N2D-P10-M07 判断。

同档四格与八格按 N2D-P10-T03 分别提交本集适用图号及完整条件。核验全部清单及更正，不用本次子集作为应交总数。逐项回查有效图号、板型、角色母版、正文与版次，按原集复验后再查全片。缺另一板型的复验输入时只可核文头依据，保留未核。


读 `references/style-library-translation.md`（N2D-STYLE-TRANSLATE）核实际风格证据。按 `references/image-prompt-delivery.md` N2D-P10-M07 逐条复制测试，核图像输入与投喂正文分离、计划引用状态。换装、年龄、状态造型或昼夜、天气、损毁、多视角等衍生必读 `references/master-reference-derivative-prompt-examples.md` N2D-P10-M10，核差异细节是否编成可直接投喂的完整正文，排除母版事实重复。读取 `references/asset-image-layout-and-purity.md` N2D-P10-M03 及本条选定模板，盘点问题回查 N2D-P10-M01，人物与风格查 N2D-P10-M02、N2D-P10-M09，场景、道具、特效与连续性查 N2D-P10-M04、N2D-P10-M05、N2D-P10-M06，空间与白模查 N2D-P10-M08。群像仅规模或构图衍生也须核 N2D-P10-M10，未装配用 `resource n2d-p10-m10` 补读。独审只报告证据与建议，不写回。获授权才修正指定提示词并复测，用户验收后进入`storyboard-development`。

输入：storyboard-director 的 P0-B 独立制作配置、当前工作线、获准剧本及本任务依赖的既有成果。
输出：实际正文复核及用户验收记录。

## 任务前资源完整读取阻断

先按对象判定事实。N2D-P10-T04 与 N2D-P10-T05 填表前先做下文「白模触发条件的逐场筛查」。CONTEXT.json 按任务填全，布尔值必须明确填写 true 或 false，不得省略。

- N2D-P10-T01 填 `continuity_review`，核场景实体、数量、状态或跨场连续性时为 true。
- N2D-P10-T02 无条件字段，仍须核选型前提与用户决定。
- N2D-P10-T03 填 `character_board`、`group_board`、`appearance_variant`（换装、年龄或状态造型变化）。八格另填 `identity_master_state`。
- N2D-P10-T04 填 `scene_fused`（仅制作或核验融合图时为 true，旧输入缺省不装配）、`scene_master`、`scene_five`、`prop_single`、`prop_four`、`empty_white`、`standing_white`、`scene_design`、`prop_design`、`static_vfx`、`continuity_review`、`complex_space`、`state_variant`（普通状态或连续性变化）、`derivative_variants`（昼夜、光照、天气、损毁、多视角等母版衍生）。
- N2D-P10-T05 合填 N2D-P10-T03 与 N2D-P10-T04 的全部字段，八格同样须填身份母版状态。

1. 执行 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" task <完整任务ID> --context CONTEXT.json` 装配资源。
2. 任务返回的每个资源正文、被引用的必要模板及案例均须完整读取后，才可开始专业设计。资源输出被截断时，按资源ID逐项执行 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" resource <资源ID>` 续读；仍不完整时读取其注册路径对应的完整正文，直至覆盖整个模块锚点。
3. 执行前记录本批任务ID、无条件必读资源、已触发条件资源及触发事实。触发事实存在而资源未完整读取时，停止该对象的专业设计，不得以已掌握模板、摘要、机械变量契约或时间不足代替。
4. 本批开始后增加人物变体、群像、状态连续性、复杂空间等新对象时，先装配并完整读取新增适用资源，再继续对应设计。

### 机械检查失败后的返修与恢复

按诊断核对象、版本、字段及实际差异，读指定方法。先查授权与验收状态，重开已验收版本或改变风格须用户确认。无权或授权已撤回只交候选。有权先留存旧基线，仅修错误槽或接线；缺目标、母版或调度事实回责任源补验。模板损坏交维护方，不用变量补固定文案。
同一对象、版本、输入与错误重复时，先核实根因、证据来源和已尝试路径，不盲重试；确实受阻时保留现场、解除条件和恢复位置，只暂停依赖项。不得关闭触发条件、删除引用、摘要或转译证据来消错。
按原对象、模式、范围重跑原 task 或 compile image。EVIDENCE_MISSING 未修复，DECLARED_ONLY 未绑定，EVIDENCE_MATCHED 只证文字匹配。按场镜相位复核受影响引用、连续性和阶段全套门禁，不提前套用未生效事件。分镜、接线、视频及预演由各责任方按授权复验，专业验收合格后回原任务的原镜、原段。

## 产物归档、查找与登记

### 固定归档位置

先核项目、授权范围、工作线和剧本版本，盘点及补写前必读 `references/image-prompt-delivery.md#N2D-P10-M01`。读取实际配置：

```bash
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" config --config FILE --part production
```

`visual-asset-prompt-design` 固定根为项目根下 P10-assets/<WL>/，inventory.md、style.md 及实际类别文件按 storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT 配对登记；禁止配置覆盖或默认回落。多集时 P10 仍是工作线共享层：`asset`／`variant`／`image_target` 可用 `unit_ids` 标注集内归属或本集新增，省略表示跨集共享；必须服从 `inventory.unit_ids`，后续集引用原稳定 asset_id、图号及版本，不按集复制母版或重排图号。

新建分类文件按下列结构归档：

```text
<assets-root>/
  inventory.md
  characters/protagonists.md
  characters/recurring-supporting.md
  characters/episodic-characters.md
  characters/ensembles.md
  characters/extras.md
  scenes.md
  props.md
  static-vfx.md
  style.md
```

只建实际类别。人物补充和变体写回所属人物类别文件，场景、道具、静态特效及风格各归原文件，不另建随机批次文件。已有作品按 production 状态 `artifacts` 登记的真实路径读取和复用，不批量迁移旧文件。

### 已有资产查找顺序

1. 从制作状态的 `artifacts` 按工作线查登记，不猜路径。
2. 需要分析影响时必读 `references/image-prompt-delivery.md#N2D-P10-M01`。用 `project query --config FILE --workline WORKLINE --kind asset --id ID` 查资产，查别名或变体将 kind 换为 alias 或 variant。需完整剧本与工作线记录用 project context。
3. 按 `source_locator.path` 和定位块实读正文，核资产 ID、名称、别名、版本、状态及适用范围。命中且适用就复用。
4. 遇 `UNINDEXED_SOURCE`、`NO_INDEXED_RECORDS`、`NO_INDEXED_MATCH` 或路径、登记异常，回查源稿、record_path、摘要及 locator。确认缺失且获授权才新建并登记。按上述方法第 1.4 节查影响：普通资产升版后传变更前版本与摘要，剧本传当前获准版本与摘要。缺旧值回查，空集不能证明无影响。
5. 不扫描无关目录，不用文件名代替索引。无权只列缺口。登记、正文或下游取用出错，获权后只修责任源，按影响逐项复查，回同图、原镜、原段。

### 文件内容与状态登记

人读提示词与接线说明存放固定 Markdown 文件，机器记录只存 records/<WL>/P10/ 同相对路径 JSON。使用 schema 2 的 locator、uses、data，按 P0-B 契约登记 artifact_id、kind、workline、revision、path、record_path 及两文件摘要；inventory 为 asset_inventory，style 为 style_baseline、类别为 asset_supplement。禁止 Markdown 内嵌 JSON、平行索引及机器记录复制完整提示词。

## 风格转译调用

N2D-P10-T02 至 N2D-P10-T05 涉及风格选型、转译、局部修订或验收时必读 `references/style-library-translation.md#N2D-STYLE-TRANSLATE`。按对象方法核实际采用槽、可见正文和继承来源。涉及基准格式或来源冲突时必读 `references/visual-style-and-character-assets.md#N2D-P10-M09`。已确认基准不重新选型。仅查询风格卡不能代替专业转译。

## 机械装配入口

先核已确认的风格、选型和同版资产。N2D-P10-T03、N2D-P10-T04 按 `references/asset-image-layout-and-purity.md#N2D-P10-M03` 选唯一模板及依赖。白模必读共用表面。表达超出版式先查适配性，不能随意加格。每稿一个目标，互斥状态分稿，场景母版及五格无人、不写站位。

- 人物身份母版默认四格。八格仅在本批需要表现发丝、五官、手部、衣料或配饰细节时，作为四格身份母版之外的补充细节板。制作或验收群像填 `group_board=true`，按 N2D-P10-M06 核规模。持续造型变化填 `appearance_variant=true`，只改规模或构图填 false。
- 基础稿用 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" template <模板短ID>` 查槽，短 ID 去掉 N2D-P10-TPL- 前缀。同入口用 `template <模板短ID> --input <变量文件>` 填基础变量。无参考时省略可选参考句。道具用中性背景与照明，关键背面替换非必要格时用模板中文槽。
- 有母版的衍生稿必读 `references/master-reference-derivative-prompt-examples.md#N2D-P10-M10` 和 `references/image-prompt-delivery.md#N2D-P10-M07`。未装配先单取 `resource n2d-p10-m10` 和 `resource n2d-p10-m07` 中缺少的项。按前者写完整差异正文，不重述母版已有事实。按后者核独立输入与引用。道具四格衍生只用顶层 `back_view_slot`，两种模式均限右上或左下，不换则省略。
- 无固定模板的静态特效和正式项目编译必读 N2D-P10-M07。正式交付按登记定位回读，不拿变量稿代替。N2D-P10-T05 对照同版实稿、摘要、固定项及专业事实，核引用并独立复制。缺固定片段退模板维护方，不用变量补写或退回旧稿。修复后按原目标和模式复验，留版本证据。

## 固定纪律

只复制 `prompt`。`@layout` 源码、模板名、ID、流程、剧情解释和 N2D-STYLE-TRANSLATE 证据留在图外。无图仍完成文字设计并注明依赖，不代签收。两类白模由本技能制作验收，`storyboard-development`、`scene-blocking-design` 和 `cinematography-design` 仅提供调度和入口事实。

## 下游接线

WHITE-EMPTY 与 WHITE-BLOCK 均由本技能独立出稿，制作登记与验收见下文「白模触发条件的逐场筛查」。`scene-blocking-design` 和 `cinematography-design` 只提供空间调度与入口站位事实。`storyboard-development/SKILL.md#N2D-P11-T02` 在 WB01—WB07 任一命中时填 `complex_space=true`，普通同轴正反打不独立触发。`shot-prompt-design` 读取 `visual-asset-prompt-design/references/image-prompt-delivery.md#N2D-P10-M07`，按实际生成段映射真实素材、参考职责及就绪状态；不在 `visual-asset-prompt-design` 预占平台槽位或强制首尾帧。


## 资产图号与白模交付规则

### 固定图号、中文名称与目标标题
- N2D-P10-T01、N2D-P10-T02 确认身份、风格和目标后，分号、增补或修订前必读 `references/image-prompt-delivery.md#N2D-P10-FIGURE-REGISTER`。未装配时执行 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" resource n2d-p10-figure-register`。先登记全批，再写出图提示词。修订沿号、增补只用新号、停用不复用。
- 唯一 inventory.md 一行一个目标：`图号｜资产类别｜中文资产名称｜模板/造型/状态名称｜目标状态｜出图提示词位置`。JSON 的 image_figures 负责映射，英文资产、变体和目标 ID 只供引用、版本、更新与恢复。
- 交付前必读 `references/image-prompt-delivery.md#N2D-P10-M07`，逐行核 `### 图N｜中文名称｜模板/造型名称`、独立正文与图外接线。未上传保留图号和计划接线。仅用户明确本次纯文生视频且不引用图像时省去视频挂载，保留原目标与图号。

### 风格与光影（style.md）
- 按 `references/visual-style-and-character-assets.md#N2D-P10-M09` 核 style.md 三部分。先查确认风格来源与适用媒介。视觉八项按成像与形体、影调、色彩、空气介质、光学与构图、材质、特效语言、视觉例外核对；表演四项按表演幅度与细节、动作动势与物理反馈、节奏与运动表现、摄影与表演配合核对。核每个候选槽的采用结果和正文定位，舍弃须有具体理由和替代技法。下游简写不改变原选择。
- 场景母版出图正文需可见空间完整描述：可实现观察位置、近处地面、左右结构、出入口、近中远景、关键物件、纵深、尺度、材质与真实光源/暗部；不虚构不可见空间或额外物件。场景母版/五宫格无人；静态人物板固定纯白#FFFFFF无缝背景与均匀中性棚光，不被剧情光、构图或风格卡覆盖。8 项 STYLE/4 项 PERFORMANCE 由 `storyboard-development`/`shot-prompt-design` 实际逐段继承，`visual-asset-prompt-design` 不改选风格。

### 白模触发条件的逐场筛查

收到实际入口回补时，先读 N2D-P10-M08 及「白模参考与状态增补」，按入口核已登记的独立站位或融合目标，保留原图号及版本。查明几何改变、状态改变或仅换机位，再按原方案选模板并增补。
填条件前若未读，执行 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" resource n2d-p10-white-check`，完整读取 `references/asset-sheets-and-isometric-blocking.md#N2D-P10-WHITE-CHECK`。逐场对照剧本与场镜，记触发码与依据。新增事实须复查 WB01—WB07，跨段换手、换位或落点变化重点复查 WB06。

- 未命中不建白模。命中先查同版场景、关键道具与匹配空场。融合方案按 N2D-P10-WHITE-CHECK 核等效证据，独立白模按下述条件装配。按本次制作或验收目标填 empty_white、standing_white，已有有效空场只补站位时仅开后者。complex_space 按实际复杂度填，五宫格独立判断。
- 制作、补齐或核验任一白模，必读同文件 N2D-P10-M08 并直读末节「白模参考与状态增补」，再核 N2D-P10-M03、所选模板、共用表面和 N2D-P10-M07。仅筛查不读增补。切片未带出末节时按上述路径直读，缺正文只暂停受影响的目标。
- `storyboard-development` 场分镜是唯一导演空间事实。`shot-prompt-design` 按对应镜相位取段入口。N2D-P10-T04 制作登记，N2D-P10-T05 验收。缺事实退回场分镜，缺目标局部补齐，复验后重接原镜原段并返回原任务。
- canonical uses 只列实际依赖的视觉源（母版、道具、空场、前版站位），场镜相位只作证据，不建下游循环 Ref。计划引用不冒充已挂载。无媒体只验提示词与接线，空间正确性须专业复核。

## 正式产物文档头

`visual-asset-prompt-design` 正式交付 Markdown 按 `storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT`「制作产物文档头（人读）」及 `visual-asset-prompt-design` 对应行写：权威源只列实际采用的规范技能 ID、完整任务 ID、资源路径及 Markdown 标题标识；输入来源写剧本 revision/范围；按资产类别补模板/继承/计划参考或白模触发等专属信息。资产引用仅写实际适用项；正文提示词代码块保持纯净，管理头留在块外。
