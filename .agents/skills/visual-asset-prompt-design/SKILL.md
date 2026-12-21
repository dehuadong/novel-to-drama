---
name: visual-asset-prompt-design
description: 为当前获准使用的剧本设计人物、场景、道具、静态特效及视觉风格资产，编写可直接投喂图像模型的完整提示词和参考素材规格（P10）。适用于资产新建、母版设计、人物造型/服饰变体、场景状态/视角变化、道具状态修订、群像、空间白模、静态特效、资产风格转译及既有生图提示词局部修订或重做；不负责动态分镜、视频生成段或实际媒体生成。
---

# N2D-ENTRY-P10｜视觉资产与图像生成提示词设计


本技能使用 `storyboard-director` 的独立制作 CLI 执行项目查询、任务资源装配及状态核验；不得伪造机械装配、项目查询或核验结果。

直接消费剧本正文的本阶段产物，必须在读取正文时通过 `project context --config FILE --workline WORKLINE` 取得实际剧本 revision 和 SHA-256，并在对应独立 records JSON 记录的 `uses` 中登记 Ref：scope 为 {project: 实际项目ID}，artifact_id 为 script-input，record_id 为 SCRIPT，revision 和 sha256 为本产物实际消费值。仅间接消费剧本的产物沿既有 build_dependency 追踪。不得因查询或其他批次更新而刷新旧消费基线；只有实际复核或修订该产物后才更新其消费引用。剧本变更时以 script-input、当前 revision 和 sha256 构造 CHANGE.json，调用 project affected 核对受影响范围；来源或依赖未验证时不得宣称无影响。

`visual-asset-prompt-design`只交付提示词文本及必要资产记录、参考职责，不实际生成图像、视频或音频。继承用户已确认风格和模板选型，不默认真人写实。发现剧本问题提交用户裁定，不自行修订剧本。

**自然语言修改入口。** 用户说“女主八格图换发饰”“角色换装”“剑的纹样不对”“场景加俯视视角”“整体风格更偏古装”等结果描述时，先读取当前状态和已登记资产，确认对象、母版或变体、图号、版本及修改层。四格身份母版、八格细节板、人物及群像造型变体按 `visual-asset-prompt-design/SKILL.md#N2D-P10-T03`；场景、道具、静态特效、状态或视角衍生及白模按 `visual-asset-prompt-design/SKILL.md#N2D-P10-T04`；全局风格选型或继承按 `visual-asset-prompt-design/SKILL.md#N2D-P10-T02`。不能凭关键词重做整套资产、改脸或全局风格、重新选型；只诊断不写回，局部修订或只改表达须按任务授权并保留未要求改动，跨到动态分镜、镜头、声音等转责任技能。对象版本不能由记录确定且会影响处理时才问可识别信息，不向用户索要内部编号。

## 执行入口与专业资源读取

以下路径相对本技能目录。执行对应任务时读取指定文件并定位标记锚点；锚点用于技能导航，不进入提示词正文。不要仅凭模块名称推测模板内容。


### N2D-P10-T01 资产提取与匹配


读取当前获准剧本、本批范围及已有资产。调用 `references/image-prompt-delivery.md` N2D-P10-M01 完成六类资产提取、匹配及变体判断；当本批需要核对场景实体、数量、状态或跨场连续性时，必须完整读取 `references/scene-prop-vfx-assets.md` N2D-P10-M06；本批不包含上述核对对象时，不调用N2D-P10-M06。

输入：storyboard-director 的 P0-B 确认的独立制作配置、当前工作线及获准剧本；继承本任务实际依赖的已完成成果。
执行 `visual-asset-prompt-design/references/image-prompt-delivery.md#N2D-P10-M01` 的项目查询与逐场专业判断流程；查询候选不能代替实体判断，未索引源稿须人工读取。同时从真实剧本提取供后续风格适配使用的视觉需求画像，至少记录叙事类型/气质、时代地域、人物身份与造型差异、主要场景及空间、实际光源/时段/天气、动作与特效规模、特殊视觉需求、不可改变的剧本事实；每项标明剧本事实或专业观察。此处只提取事实与需求，不检索风格卡、不选择或推荐风格。输出：本批增量资产清单、匹配及变体记录、必要关系、视觉需求画像和待核事项，保留实际剧本版本及范围。

### N2D-P10-T02 风格与模板选型


P0-B 只提供已确认媒介、画幅、平台、时长等制作规格，不执行风格选型，也不把风格列为建项必答项。P10-T01 必须先完成剧本/资产盘点和视觉需求提取；本任务随后读取获准剧本、T01产物、P0-B规格、项目已有风格记录及用户明确表达的偏好。不得只凭书名或题材标签推荐。

完整读取 `references/style-library-fit-and-selection.md`（N2D-STYLE-FIT）、`references/style-library-translation.md`（N2D-STYLE-TRANSLATE）和 `references/visual-style-and-character-assets.md` N2D-P10-M09。按 N2D-STYLE-FIT 的专业分析顺序建立剧本视觉需求画像，读取 catalog，按确认媒介过滤；从剧本实际视觉目标提炼风格库已登记的 technique_tags / narrative_tasks，调用 `production.py style recommend` 做确定性元数据匹配。recommend 仅提供候选排序证据，不是质量评分或用户决策状态。对少量相关候选逐一读取完整卡片，结合条件、风险、替代方案、来源验证状态及真实资产需求进行专业适配判断。

当工具返回 UNRANKED 时，不得按ID顺序伪装推荐，也不得让用户盲选；按视觉需求画像定向检索并比较少量完整卡片，给出首选推荐及必要备选、适用范围和风险。**推荐完成后必须请用户明确采纳、另选或授权代选**；用户只确认画幅、只授权执行全流程、未回复或没有反对，不等于确认视觉风格。取得确认前仅记 `recommended` / 待确认，不得写 `confirmed`、不得把风格作为已确认基准供下游锁定。`style recommend` 的 `decision_required` 只报告已确认规格冲突，不是用户确认回执。已有有效 confirmed 风格必须校验后直接继承，不重复询问、不被候选覆盖。无兼容候选时说明原因，按既定媒介提出有依据的自定义风格路径，不随机生成候选或擅改媒介。

调用 N2D-P10-M09 建立或继承三部分 style.md：**确认风格来源与适用媒介 / 视觉执行基准（八项：成像与形体、影调、色彩、空气介质、光学与构图、材质、特效语言、视觉例外）/ 表演与动作执行基准（四项：表演幅度与细节、动作动势与物理反馈、节奏与运动表现、摄影与表演配合）**，并记录已选卡每一候选槽的采用结果及正文定位（不适用须有具体理由与替代技法）。调用 N2D-P10-M03 确定适用模板及固定版式、背景和纯净纪律。在用户确认后，按 N2D-STYLE-TRANSLATE 记录 style_ref、版本、媒介分支、实际采用槽、转译证据及确认来源写入 style.md 并登记 production-state artifacts；未确认的候选/推荐不得伪装成项目基准，不得只写卡名、风格 ID 或“沿用风格”。输出首选推荐及必要备选、剧本依据、匹配/排除原因、适用风险、验证状态、状态分类和可继承基准。

输入：storyboard-director 的 P0-B 确认的独立制作配置、当前工作线、获准剧本、P10-T01资产/视觉需求提取及既有风格记录。
输出：剧本视觉需求画像、可解释的风格专业推荐、完整卡片适配证据、必要用户裁定及已确认/待确认的风格基准。
### N2D-P10-T03 人物资产提示词

人物出图前按 `references/image-prompt-delivery.md` N2D-P10-FIGURE-REGISTER 核对全批登记，缺号先补登。

资源装配选择 character_board=char-8 时须提供 identity_master_state=existing 或 planned；不要求真实图像已生成。planned 表示本次需设计四格身份母版，必须同时装配 `visual-asset-prompt-design/references/asset-image-layout-and-purity.md#N2D-P10-TPL-CHAR-4`；existing 表示已有身份母版定义，不等于真实参考图已提供，实际引用状态按 `visual-asset-prompt-design/references/image-prompt-delivery.md#N2D-P10-M07` 独立判断。


读取 `references/style-library-translation.md`（N2D-STYLE-TRANSLATE），按人物对象转译。调用 `references/visual-style-and-character-assets.md` N2D-P10-M02、N2D-P10-M09 完成人物分类、辨识、身份母版与造型变体；调用 `references/asset-image-layout-and-purity.md` N2D-P10-M03 确定版式。人物四格身份母版固定为16:9横版四格，八格仅按需追加且固定为3:2横版八格；四格、八格及人物变体一律使用纯白无缝背景（#FFFFFF）和均匀中性棚拍照明。背景、照明及八格右侧五个细节内容位是模板固定项，不是风格或项目选型，不询问用户，不从参考图或风格卡改色/改光。人物换装、年龄/状态变体必须读取 `references/master-reference-derivative-prompt-examples.md` N2D-P10-M10，按对应案例编译成可直接复制投喂的完整差异正文；图像输入侧接线、引用状态及三层交付按 `references/image-prompt-delivery.md` N2D-P10-M07 执行。人物身份母版默认使用 N2D-P10-TPL-CHAR-4 四格；只有需要表现发丝、五官局部、手部、衣料/配饰等细节时，才额外使用 N2D-P10-TPL-CHAR-8 八格细节板。八格不是身份母版的备选方案，也不得因方便而将所有人物默认制作八格。当本批为三人及以上、需跨镜辨识且统一外观制式的固定群体制作群像板时，必须调用 N2D-P10-TPL-GROUP-3 与 `references/scene-prop-vfx-assets.md` N2D-P10-M06；本批只有独立人物母版或普通人物组合且不制作群像板时，不调用群像模板；最后调用 `references/image-prompt-delivery.md` N2D-P10-M07 交付独立完整提示词。

输入：storyboard-director 的 P0-B 确认的独立制作配置、当前工作线及获准剧本；继承本任务实际依赖的已完成成果。
输出：人物及适用群像独立提示词。
### N2D-P10-T04 场景道具及静态特效提示词

场景、道具、静态特效和白模目标确定后，出图前按 `references/image-prompt-delivery.md` N2D-P10-FIGURE-REGISTER 核对全批登记，缺号先补登。

先用 `resource n2d-p10-white-check` 读取 `references/asset-sheets-and-isometric-blocking.md` N2D-P10-WHITE-CHECK，按 WB01—WB07 逐场筛查，再填模板与空间条件。资源装配先判断实际设计对象，再独立选择输出模板：场景设计传入 scene_design=true，独立道具设计传入 prop_design=true；混合任务可同时启用。即使不使用固定模板，也须分别装配 `visual-asset-prompt-design/references/scene-prop-vfx-assets.md#N2D-P10-M04`、`visual-asset-prompt-design/references/scene-prop-vfx-assets.md#N2D-P10-M05`。**白模目标由 `visual-asset-prompt-design` 负责：`empty_white=true` 装配 `visual-asset-prompt-design/references/asset-image-layout-and-purity.md#N2D-P10-TPL-WHITE-EMPTY`；`standing_white=true` 装配 `visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#N2D-P10-M08` 与 `visual-asset-prompt-design/references/asset-image-layout-and-purity.md#N2D-P10-TPL-WHITE-BLOCK`（`storyboard-development` 只给入口状态与站位事实，不另写出图稿）**；任一为 true 必须装配 `visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#N2D-P10-M08` 与 `visual-asset-prompt-design/references/asset-image-layout-and-purity.md#N2D-P10-M03`。复杂空间传入 complex_space=true，同时装配 `visual-asset-prompt-design/references/scene-prop-vfx-assets.md#N2D-P10-M04`、`visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#N2D-P10-M08`。模板布尔值仅按实际交付需要选择；static_vfx、continuity_review 按实际任务范围启用；普通场景或道具状态变体传入 state_variant=true，装配 `visual-asset-prompt-design/references/scene-prop-vfx-assets.md#N2D-P10-M06`，不要求存在静态特效。


读取 `references/style-library-translation.md`（N2D-STYLE-TRANSLATE），按实际对象转译。按对象调用 `references/scene-prop-vfx-assets.md`：场景调用 N2D-P10-M04，道具或静态特效调用 N2D-P10-M05，普通状态变体、静态特效或连续性复核调用 N2D-P10-M06（独立连续性复核传入 continuity_review=true）；昼夜/光照、天气/损毁、道具状态及多视角等衍生目标必须读取 `references/master-reference-derivative-prompt-examples.md` N2D-P10-M10，按对应案例编译成可直接复制投喂的完整差异正文；图像输入侧接线、引用状态及三层交付按 `references/image-prompt-delivery.md` N2D-P10-M07 执行；当本批交付包含多层、多区、垂直关系或复杂空间拓扑的白模/轴测调度输入时，必须完整读取 `references/asset-sheets-and-isometric-blocking.md` N2D-P10-M08；普通单空间仅做母版且未触发白模时，不调用N2D-P10-M08。调用 `references/asset-image-layout-and-purity.md` N2D-P10-M03 及适用 N2D-P10-TPL-SCENE-MASTER、N2D-P10-TPL-SCENE-5、N2D-P10-TPL-PROP-1、N2D-P10-TPL-PROP-4、N2D-P10-TPL-WHITE-EMPTY、N2D-P10-TPL-WHITE-BLOCK；静态特效遵守 `references/asset-image-layout-and-purity.md` N2D-P10-M03 中的静态特效纪律。调用 `references/visual-style-and-character-assets.md` N2D-P10-M09 展开适用风格，再调用 `references/image-prompt-delivery.md` N2D-P10-M07 交付。

输入：storyboard-director 的 P0-B 确认的独立制作配置、当前工作线及获准剧本；继承本任务实际依赖的已完成成果。
输出：场景、道具及适用静态特效独立提示词。

### N2D-P10-T05 提示词验收

验收时按 `references/image-prompt-delivery.md` N2D-P10-FIGURE-REGISTER 核对全批登记与参考源。

先用 `resource n2d-p10-white-check` 读取 `references/asset-sheets-and-isometric-blocking.md` N2D-P10-WHITE-CHECK，按 WB01—WB07 逐场筛查，再核对目标与模板选择。按实际验收对象传入 scene_design、prop_design、complex_space、state_variant、group_board 等条件，加载相应专业方法，不以固定模板代替对象判断。验收八格细节板须提供 identity_master_state=existing 或 planned；planned 同时加载四格身份母版模板并核对设计是否完整，existing 核对已有母版定义；真实参考素材状态另按 N2D-P10-M07 判断。


读取 `references/style-library-translation.md`（N2D-STYLE-TRANSLATE），核对实际风格证据。调用 `references/image-prompt-delivery.md` N2D-P10-M07 对实际成品逐条复制测试，重点检查图像输入侧与投喂正文分离、计划引用状态；当本批成品包含人物换装/年龄/状态造型变化或昼夜、天气、损毁、多视角等母版衍生变化时，必须读取 `references/master-reference-derivative-prompt-examples.md` N2D-P10-M10，并核对差异正文是否已具体编译为可直接投喂的完整文本、是否遗漏变化细节或重复母版事实；读取 `references/asset-image-layout-and-purity.md` N2D-P10-M03 及本条选定模板，按问题回查 `references/visual-style-and-character-assets.md` N2D-P10-M02、N2D-P10-M09、`references/scene-prop-vfx-assets.md` N2D-P10-M04、N2D-P10-M05、N2D-P10-M06、`references/asset-sheets-and-isometric-blocking.md` N2D-P10-M08 或 `references/image-prompt-delivery.md` N2D-P10-M01。修正实际提示词并复测，用户验收后进入`storyboard-development`。

输入：storyboard-director 的 P0-B 确认的独立制作配置、当前工作线及获准剧本；继承本任务实际依赖的已完成成果。
输出：实际正文复核及用户验收记录。

## 任务前资源完整读取阻断

每次进入N2D-P10-T01—N2D-P10-T05，先按本批对象确定触发事实。N2D-P10-T04 与 N2D-P10-T05 在填写 CONTEXT.json 前按下文「白模触发条件的逐场筛查」判定。所有任务均执行以下步骤：

1. 使用 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" task N2D-P10-Txx --context CONTEXT.json` 装配任务资源；CONTEXT.json必须填写该任务所列的对象/工作判定字段，不得省略条件字段以绕过资源装配。T01填写 `continuity_review`（当任务需要核对场景实体、数量、状态或跨场连续性时为true，否则为false）；T03填写 `character_board`、`group_board`、`appearance_variant`，八格时另填 `identity_master_state`；T04填写 `scene_master`、`scene_five`、`prop_single`、`prop_four`、`empty_white`、`standing_white`、`scene_design`、`prop_design`、`static_vfx`、`continuity_review`、`state_variant`、`complex_space`、`derivative_variants`；T05填写 `character_board`、`group_board`、`scene_master`、`scene_five`、`prop_single`、`prop_four`、`empty_white`、`standing_white`、`static_vfx`、`continuity_review`、`state_variant`、`scene_design`、`prop_design`、`complex_space`、`appearance_variant`、`derivative_variants`，八格时另填 `identity_master_state`。`appearance_variant=true`表示本批人物包含换装、年龄或状态造型变化；T04/T05的`state_variant=true`表示普通状态/连续性变化，`derivative_variants=true`表示昼夜、光照、天气、损毁、多视角等母版衍生设计。布尔值必须明确填写true或false。
2. 任务返回的每个资源正文、被引用的必要模板及案例均须完整读取后，才可开始专业设计。资源输出被截断时，按资源ID逐项执行 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" resource <资源ID>` 续读；仍不完整时读取其注册路径对应的完整正文，直至覆盖整个模块锚点。
3. 执行前记录本批任务ID、无条件必读资源、已触发条件资源及触发事实。触发事实存在而资源未完整读取时，停止该对象的专业设计，不得以已掌握模板、摘要、机械变量契约或时间不足代替。
4. 本批开始后增加人物变体、群像、状态连续性、复杂空间等新对象时，先装配并完整读取新增适用资源，再继续对应设计。

### 机械检查失败后的返修与恢复

按诊断中的对象、版本、字段和实际差异读取指定方法。已有证据足够时仅修正错误槽或接线；资产目标、母版或调度事实不足时回责任技能补齐并复验。模板结构损坏交模板维护方，不用变量补固定文案。仅保留决定或重开已接受版本需要用户裁定。
同一对象、版本、输入与错误重复时，先核实根因、证据来源和已尝试路径，不盲重试；确实受阻时保留现场、解除条件和恢复位置，只暂停依赖项。不得关闭触发条件、删除引用、摘要或转译证据来消错。
按原对象、模式、范围重跑原 task 或 compile image，核对实际装配与输出。EVIDENCE_MISSING 未修复，DECLARED_ONLY 未绑定，EVIDENCE_MATCHED 只证明文字匹配。变更后复核受影响引用、连续性和阶段全套门禁，专业验收合格再回原任务继续。

## 产物归档、查找与登记

### 固定归档位置

先读取项目实际配置：

```bash
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" config --config FILE --part production
```

`visual-asset-prompt-design` 固定根为项目根下 P10-assets/<WL>/，inventory.md、style.md 及实际类别文件按 storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT 配对登记；禁止配置覆盖或默认回落。多集时 P10 仍是工作线共享层：`asset`／`variant`／`image_target` 可用 `unit_ids` 标注集内归属或本集新增，省略表示跨集共享；必须服从 `inventory.unit_ids`，后续集引用原稳定 asset_id、图号及版本，不按集复制母版或重排图号。

新项目`visual-asset-prompt-design`资产根按类别固定组织：

```text
<assets-root>/
  characters/
    protagonists.md
    recurring-supporting.md
    episodic-characters.md
    ensembles.md
    extras.md
  scenes.md
  props.md
  static-vfx.md
  style.md
```

同一资产类别持续写回对应文件；人物分别写入 `characters/protagonists.md`、`characters/recurring-supporting.md`、`characters/episodic-characters.md`、`characters/ensembles.md`、`characters/extras.md` 五类文件。补充和变体写回所属人物类别文件，不另建随机批次文件。场景、道具、静态特效及风格分别写入独立文件。只有实际存在对应资产类别时才创建文件。已有作品中的既有文件继续按production状态 `artifacts` 登记的真实路径读取和复用，不批量迁移旧文件；本结构约束新建产物及新增分类文件。

### 已有资产查找顺序

1. 从production状态文件路径读取 `artifacts`，按当前workline过滤；不凭目录名或历史会话猜路径。
2. 先用 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" project query --config FILE --workline WORKLINE --kind asset --id ID` 查询资产；别名使用 `--kind alias --id ALIAS`，变体使用 `--kind variant --id ID`。需要正式剧本全文及工作线完整记录时使用 `project context`。
3. 按返回记录的 `source_locator.path` 读取真实文件正文，核对资产ID、名称、别名、版本、状态及本批适用性。命中且适用则复用，不重复制作。
4. 返回 `UNINDEXED_SOURCE`、`NO_INDEXED_RECORDS`、`NO_INDEXED_MATCH`、路径错误或登记缺失时，先核对状态文件artifacts、真实文件路径、独立 record_path、摘要与 locator；查询失败不等于资产不存在。确认缺失后才新建，并同步登记。每次已登记`visual-asset-prompt-design`资产文件发生修订并更新revision后，使用该artifact_id、最新revision及文件SHA-256构造CHANGE.json（包含 `artifact_id`、`revision`、`sha256`，并以 `scope: {project, workline}` 指明源工作线；局部记录变更可补充 `record_id`），运行 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" project affected --config FILE --workline WORKLINE --input CHANGE.json` 核对显式依赖；审阅 `DEPENDENCY_COVERAGE_UNVERIFIED` 等诊断，不把结果当作语义影响自动推断。
5. 不扫描无关目录，不以搜索文件名替代项目索引，不另建平行index目录。

### 文件内容与状态登记

人读提示词与接线说明存放固定 Markdown 文件，机器记录只存 records/<WL>/P10/ 同相对路径 JSON。使用 schema 2 的 locator、uses、data，按 P0-B 契约登记 artifact_id、kind、workline、revision、path、record_path 及两文件摘要；inventory 为 asset_inventory，style 为 style_baseline、类别为 asset_supplement。禁止 Markdown 内嵌 JSON、平行索引及机器记录复制完整提示词。

## 风格转译调用

`visual-asset-prompt-design/SKILL.md#N2D-P10-T02`、`visual-asset-prompt-design/SKILL.md#N2D-P10-T03`、`visual-asset-prompt-design/SKILL.md#N2D-P10-T04`、`visual-asset-prompt-design/SKILL.md#N2D-P10-T05` 涉及风格选型、转译、局部修订或验收时，必须读取 `references/style-library-translation.md`（N2D-STYLE-TRANSLATE），结合 `visual-asset-prompt-design/references/visual-style-and-character-assets.md#N2D-P10-M09` 及实际对象专业模块执行；已确认基准不重新选型。按该文档记录实际采用候选、转译证据及继承来源，不能只调用风格卡查询而跳过专业转译。局部修订仅处理实际变化及受影响依赖。

## 机械装配入口

人物板、群像板、场景图与道具图按所选模板读取，白模模板与共用依赖必须一并读取。以 `@layout` 开头的围栏是装配源码，基础稿与衍生稿均只复制编译结果的 prompt。核对实际正文是否呈现共用要求、所选模式及本次对象事实。缺片段、登记不一致或残留指令时回模板维护方，禁止用变量补写固定项或退回旧稿。变更后按原模式和目标复验摘要与正文，保留版本证据。

群像板按 N2D-P10-M06 区分代表人数与实际规模，核实制式、背景与光影的来源，不套用独立人物板的固定背景。衍生稿按 N2D-P10-M10 在 `changes` 写变化，在 `composition` 明确本次构图和不能继承的背景、光影，在 `group_size` 写右格实际规模。具体镜头中的站位和调度另由分镜处理。

道具按已确认的中性背景与照明核对参考，不继承冲突的布景或剧情光。道具四格仅在背面有关键叙事信息时替换一个非必要视图。基础稿用模板返回的中文可选槽，衍生稿用输入顶层 `back_view_slot`，只填“右上”或“左下”，默认省略。不得混用；保留左上正面与右下特写，核对四格同一实体、同一状态以及实际铭文，管理标签留在图外。

N2D-P10-T03、N2D-P10-T04 对已选固定模板先解析实际技能安装目录，再执行 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" template <模板短ID>` 查询变量契约，再依据实际调用的专业模块填写变量 JSON，执行 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" template <模板短ID> --input <变量文件>`。短ID为模板锚点去掉 N2D-P10-TPL- 前缀后的部分。纯数据开发夹具入口为 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" compile image --input FILE`；作品项目统一使用已登记的 MD/JSON 对，调用 `compile image --config FILE --workline WL --artifact ARTIFACT_ID --record TARGET_ID`。纯数据请求包含 schema_version=1、template_id、values及在已规划参考时提供的references（沿用prompt-check引用契约）；原template入口保持兼容。使用返回的 prompt 作为独立正文候选，模板摘要与变量记录留在正文外。可选参考句无参考时省略，有计划参考时不得声称实际素材已挂载。PROP-4 背面替换变量填写实际选定的右上或左下格位，不追加第五格；其他布局需求先按专业规范复核，不擅自扩大编译器支持范围。静态特效不强制使用固定模板；独立静态特效编译请求使用 schema_version=1、asset_type=static_vfx、prompt；仅在已规划参考时提供 references。风格选型、证据及来源字段按 N2D-STYLE-TRANSLATE 执行，均留在正文外。

N2D-P10-T05 对实际交付正文核对模板版本、固定项及专业事实，执行 N2D-P10-M07 的引用与独立复制检查；机械成功不代表专业验收。WHITE-EMPTY 与 WHITE-BLOCK 均属 P10-T04/T05，`storyboard-development`、`scene-blocking-design` 与 `cinematography-design` 只提供空间调度与入口站位事实，不另写图像提示词。

## 固定纪律

唯一完整模板库为 `references/asset-image-layout-and-purity.md`。母版引用式衍生提示词的具体编译方法与六类案例统一见 `references/master-reference-derivative-prompt-examples.md` N2D-P10-M10；`visual-asset-prompt-design/references/image-prompt-delivery.md#N2D-P10-M07`定义交付与引用契约，N2D-P10-M10定义如何把专业变化编译成可投喂正文，两者职责互补，不得因`visual-asset-prompt-design/references/image-prompt-delivery.md#N2D-P10-M07`已有原则性描述而跳过N2D-P10-M10。人物身份母版默认四格；八格仅在本批需要表现发丝、五官局部、手部、衣料或配饰等身份细节时，作为四格身份母版之外的补充细节板，不能替代或与四格身份母版二选一。先继承确认的风格与模板选型，再锁定版式、背景及纯净纪律，填入资产事实和适用风格。模板是内部设计规范，不作为投喂文本；提示词不写模板名称、模板ID、模板骨架或制作流程，只保留图像模型必须执行的视觉要求。基于已有母版/主资产制作变体时，提示词只引用母版并写本次替换、新增或删除的差异，不重述母版已有的人物、空间、结构、材质和风格；明确继承不变项与本次差异。内部ID、剧情解释、流程注释及管理文字外置。每条仅一个图像目标；不混合互斥状态。场景母版及五格无人，不写人物站位。当资产结构超出固定模板可表达范围时，必须先读取N2D-P10-M03判断模板适配性，并依据专业方法确定表达方式；不存在超出情形时，不扩展模板或新增布局。无真实素材仍完成文字设计，明确依赖，不假称图像生成或验收。

## 下游接线

空间白模的图像目标登记、独立出图稿与验收统一由 **P10-T04/T05** 负责（WHITE-EMPTY 与 WHITE-BLOCK 均归 `visual-asset-prompt-design`；`scene-blocking-design` / `cinematography-design` 只提供空间调度与入口站位事实，不另写出图稿）。P10-T04/T05 用 `empty_white`、`standing_white` 明确布尔值装配 `visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#N2D-P10-M08`、`visual-asset-prompt-design/references/asset-image-layout-and-purity.md#N2D-P10-M03` 及对应模板；P11-T02 的 `complex_space` 按下方「白模触发条件的逐场筛查」任一 WB01—WB07 命中为 true（普通同轴正反打不独立触发）。`shot-prompt-design` 读取 `visual-asset-prompt-design/references/image-prompt-delivery.md#N2D-P10-M07`，按实际生成段映射真实素材、参考职责及就绪状态；不在 `visual-asset-prompt-design` 预占平台槽位或强制首尾帧。


## 资产图号与白模交付规则

### 固定图号、中文名称与目标标题
- N2D-P10-T01、N2D-P10-T02 确认身份、风格和本批实际图像目标后，首次分号、增补或修订前必读 `references/image-prompt-delivery.md` N2D-P10-FIGURE-REGISTER。未装配时执行 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" resource n2d-p10-figure-register`。先登记全批，再写出图提示词。修订沿号、增补只用新号、停用不复用。
- 唯一 inventory.md 一行一个目标：`图号｜资产类别｜中文资产名称｜模板/造型/状态名称｜目标状态｜出图提示词位置`。JSON 的 image_figures 负责映射，英文资产、变体和目标 ID 只供引用、版本、更新与恢复。
- 按 `references/image-prompt-delivery.md` N2D-P10-M07 交付 `### 图N｜中文名称｜模板/造型名称` 及独立正文。未上传仍保留图号和计划接线。仅用户明确本次纯文生视频且不引用图像时省去视频挂载，不删除已有目标与图号。

### 风格与光影（style.md）
- style.md 固定三部分：①确认风格来源与适用媒介（已选卡/版本、来源、适用媒介分支）；②视觉执行基准：成像与形体、影调、色彩、空气介质、光学与构图、材质、特效语言、视觉例外 八项；③表演与动作执行基准：表演幅度与细节、动作动势与物理反馈、节奏与运动表现、摄影与表演配合 四项。每项写本作品可执行的画面或动作语言，不以卡名/参数名/“同上”/一句“沿用风格”交付；不适用槽须有具体理由和替代技法，不能全槽排除或图方便排除。记录每已选卡候选槽采用结果与正文定位，选卡不因下游简写失效。
- 场景母版出图正文需可见空间完整描述：可实现观察位置、近处地面、左右结构、出入口、近中远景、关键物件、纵深、尺度、材质与真实光源/暗部；不虚构不可见空间或额外物件。场景母版/五宫格无人；静态人物板固定纯白#FFFFFF无缝背景与均匀中性棚光，不被剧情光、构图或风格卡覆盖。8 项 STYLE/4 项 PERFORMANCE 由 `storyboard-development`/`shot-prompt-design` 实际逐段继承，`visual-asset-prompt-design` 不改选风格。

### 白模触发条件的逐场筛查
填写条件前若尚未读取，执行 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" resource n2d-p10-white-check`，完整读取 `visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#N2D-P10-WHITE-CHECK`。每场按剧本与场镜事实逐项判断，记录触发码与依据。新增场镜事实须复查，尤其是跨段入口变化（WB06）。
按判定选择 empty_white、standing_white，按实际空间复杂度填写 complex_space。五宫格等独立方法需求仍按原条件装配。命中时不因文字清楚或素材未生成取消登记。
- 无触发不建白模目标。命中时按固定几何匹配 WHITE-EMPTY；有角色、群像或关键道具初始位置需求时按入口状态匹配 WHITE-BLOCK。用户明确只交空场时仅交 WHITE-EMPTY，完整场段仍复核站位需求。
- 制作或核验白模时，完整读取 `references/asset-sheets-and-isometric-blocking.md` 的「白模参考与状态增补」及 N2D-P10-M08。WHITE-EMPTY 用16:9单幅无人空场，约45°斜俯正交轴测；WHITE-BLOCK 同角度同比例，用分色人偶和至少两个可见空间锚表示初态，不画动作过程。两图按模板锁定灰白哑光材质、均匀中性光与纯白无缝背景，禁止色透，风格卡不得覆盖。沿场景母版及五宫格保留墙门窗、出入口、通道、固定家具、转折/高低差及关键道具形制，真实母版不剖切。
- 场景母版及所需五宫格→已登记关键道具→WHITE-EMPTY→按需 WHITE-BLOCK，站位变体引用前一有效站位图，只改已确认的新状态。同一授权任务可交齐全部待制作稿，不假称已生成或挂载。
- `storyboard-development` 场分镜是唯一导演空间事实。按身份、位置锚、朝向、姿态及关键道具核对入口、镜相位变化与出口。`shot-prompt-design` 只从相应镜相位构成段入口。N2D-P10-T04、N2D-P10-T05 按确认入口制作与验收 WHITE-BLOCK，写明源场、镜相位与事实证据。复用、增补、跨场核验和缺项回补按该节执行，下游不得代写白模或分号。
- `visual-asset-prompt-design` 图像目标的 canonical uses 仅指真实视觉源（母版、道具、空场、前版站位），下游状态证据用场镜相位与事实定位，不建 `visual-asset-prompt-design`→`storyboard-development`/`shot-prompt-design`→`visual-asset-prompt-design` 循环 Ref。机械检查不评价图象空间正确性；无媒体时只验收提示词与接线。

## 正式产物文档头

`visual-asset-prompt-design` 正式交付 Markdown 按 `storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT`「制作产物文档头（人读）」及 `visual-asset-prompt-design` 对应行写：权威源只列实际采用的规范技能 ID、完整任务 ID、资源路径及 Markdown 标题标识；输入来源写剧本 revision/范围；按资产类别补模板/继承/计划参考或白模触发等专属信息。资产引用仅写实际适用项；正文提示词代码块保持纯净，管理头留在块外。
