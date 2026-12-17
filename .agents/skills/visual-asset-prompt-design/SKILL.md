---
name: visual-asset-prompt-design
description: 为当前获准使用的剧本设计人物、场景、道具、静态特效及视觉风格资产，编写可直接投喂图像模型的完整提示词和参考素材规格（P10）。适用于资产新建、母版设计、人物造型/服饰变体、场景状态/视角变化、道具状态修订、群像、空间白模、静态特效、资产风格转译及既有生图提示词局部修订或重做；不负责动态分镜、视频生成段或实际媒体生成。
---

# 视觉资产与图像生成提示词设计

<!-- N2D-ENTRY-P10 | skill: visual-asset-prompt-design | phase: N2D-P10 -->

本技能使用 `storyboard-director` 的独立制作 CLI 执行项目查询、任务资源装配及状态核验；不得伪造机械装配、项目查询或核验结果。

直接消费剧本正文的本阶段产物，必须在读取正文时通过 `project context --config FILE --workline WORKLINE` 取得实际剧本 revision 和 SHA-256，并在对应独立 records JSON 记录的 `uses` 中登记 Ref：scope 为 {project: 实际项目ID}，artifact_id 为 script-input，record_id 为 SCRIPT，revision 和 sha256 为本产物实际消费值。仅间接消费剧本的产物沿既有 build_dependency 追踪。不得因查询或其他批次更新而刷新旧消费基线；只有实际复核或修订该产物后才更新其消费引用。剧本变更时以 script-input、当前 revision 和 sha256 构造 CHANGE.json，调用 project affected 核对受影响范围；来源或依赖未验证时不得宣称无影响。

P10只交付提示词文本及必要资产记录、参考职责，不实际生成图像、视频或音频。继承用户已确认风格和模板选型，不默认真人写实。发现剧本问题提交用户裁定，不自行修订剧本。

## 执行入口与专业资源读取

以下路径相对本技能目录。执行对应任务时读取指定文件并定位标记锚点；锚点用于技能导航，不进入提示词正文。不要仅凭模块名称推测模板内容。

<!-- N2D-P10-T01 -->

### N2D-P10-T01 资产提取与匹配


读取当前获准剧本、本批范围及已有资产。调用 `references/image-prompt-delivery.md` N2D-P10-M01 完成六类资产提取、匹配及变体判断；当本批需要核对场景实体、数量、状态或跨场连续性时，必须完整读取 `references/scene-prop-vfx-assets.md` N2D-P10-M06；本批不包含上述核对对象时，不调用N2D-P10-M06。

输入：storyboard-director 的 P0-B 确认的独立制作配置、当前工作线及获准剧本；继承本任务实际依赖的已完成成果。
执行 N2D-P10-M01 的项目查询与逐场专业判断流程；查询候选不能代替实体判断，未索引源稿须人工读取。同时从真实剧本提取供后续风格适配使用的视觉需求画像，至少记录叙事类型/气质、时代地域、人物身份与造型差异、主要场景及空间、实际光源/时段/天气、动作与特效规模、特殊视觉需求、不可改变的剧本事实；每项标明剧本事实或专业观察。此处只提取事实与需求，不检索风格卡、不选择或推荐风格。输出：本批增量资产清单、匹配及变体记录、必要关系、视觉需求画像和待核事项，保留实际剧本版本及范围。
<!-- N2D-P10-T02 -->

### N2D-P10-T02 风格与模板选型


P0-B 只提供已确认媒介、画幅、平台、时长等制作规格，不执行风格选型，也不把风格列为建项必答项。P10-T01 必须先完成剧本/资产盘点和视觉需求提取；本任务随后读取获准剧本、T01产物、P0-B规格、项目已有风格记录及用户明确表达的偏好。不得只凭书名或题材标签推荐。

完整读取 `references/style-library-fit-and-selection.md`（N2D-STYLE-FIT）、`references/style-library-translation.md`（N2D-STYLE-TRANSLATE）和 `references/visual-style-and-character-assets.md` N2D-P10-M09。按 N2D-STYLE-FIT 的专业分析顺序建立剧本视觉需求画像，读取 catalog，按确认媒介过滤；从剧本实际视觉目标提炼风格库已登记的 technique_tags / narrative_tasks，调用 `production.py style recommend` 做确定性元数据匹配。recommend 仅提供候选排序证据，不是质量评分或用户决策状态。对少量相关候选逐一读取完整卡片，结合条件、风险、替代方案、来源验证状态及真实资产需求进行专业适配判断。

当工具返回 UNRANKED 时，不得按ID顺序伪装推荐，也不得要求用户挑选；按视觉需求画像进行定向检索，专业比较少量相关完整卡片。只有媒介、用户明确偏好或不可逆视觉方向存在无法内部消解的真实冲突时才请求裁定。推荐本身不得触发 NEEDS_DECISION。项目已有 confirmed 风格必须校验后直接继承，不重复询问、不被候选覆盖。无兼容候选时说明原因，按既定媒介提出有依据的自定义风格路径，不随机生成候选或擅改媒介。

调用 N2D-P10-M09 建立或继承八维风格基准；调用 N2D-P10-M03 确定适用模板及固定版式、背景和纯净纪律。确认后按 N2D-STYLE-TRANSLATE 记录 style_ref、版本、媒介分支、八维基准、实际采用槽、转译证据及确认来源，写入项目 style.md 并登记 production-state artifacts；未确认的候选/推荐不得伪装成项目基准。输出首选推荐及必要备选、剧本依据、匹配/排除原因、适用风险、验证状态、状态分类和可继承基准。

输入：storyboard-director 的 P0-B 确认的独立制作配置、当前工作线、获准剧本、P10-T01资产/视觉需求提取及既有风格记录。
输出：剧本视觉需求画像、可解释的风格专业推荐、完整卡片适配证据、必要用户裁定及已确认/待确认的风格基准。
<!-- N2D-P10-T03 -->
### N2D-P10-T03 人物资产提示词

资源装配选择 character_board=char-8 时须提供 identity_master_state=existing 或 planned；不要求真实图像已生成。planned 表示本次需设计四格身份母版，必须同时装配 N2D-P10-TPL-CHAR-4；existing 表示已有身份母版定义，不等于真实参考图已提供，实际引用状态按 N2D-P10-M07 独立判断。


读取 `references/style-library-translation.md`（N2D-STYLE-TRANSLATE），按人物对象转译。调用 `references/visual-style-and-character-assets.md` N2D-P10-M02、N2D-P10-M09 完成人物分类、辨识、身份母版与造型变体；调用 `references/asset-image-layout-and-purity.md` N2D-P10-M03 确定版式。人物四格身份母版固定为16:9横版四格，八格仅按需追加且固定为3:2横版八格；四格、八格及人物变体一律使用纯白无缝背景（#FFFFFF）和均匀中性棚拍照明。背景、照明及八格右侧五个细节内容位是模板固定项，不是风格或项目选型，不询问用户，不从参考图或风格卡改色/改光。人物换装、年龄/状态变体必须读取 `references/master-reference-derivative-prompt-examples.md` N2D-P10-M10，按对应案例编译成可直接复制投喂的完整差异正文；图像输入侧接线、引用状态及三层交付按 `references/image-prompt-delivery.md` N2D-P10-M07 执行。人物身份母版默认使用 N2D-P10-TPL-CHAR-4 四格；只有需要表现发丝、五官局部、手部、衣料/配饰等细节时，才额外使用 N2D-P10-TPL-CHAR-8 八格细节板。八格不是身份母版的备选方案，也不得因方便而将所有人物默认制作八格。当本批人物设计包含三人及以上需要统一站位/身份关系表达的群像板时，必须调用 N2D-P10-TPL-GROUP-3 与 `references/scene-prop-vfx-assets.md` N2D-P10-M06；本批只有独立人物母版或普通人物组合且不制作群像板时，不调用群像模板；最后调用 `references/image-prompt-delivery.md` N2D-P10-M07 交付独立完整提示词。

输入：storyboard-director 的 P0-B 确认的独立制作配置、当前工作线及获准剧本；继承本任务实际依赖的已完成成果。
输出：人物及适用群像独立提示词。
<!-- N2D-P10-T04 -->
### N2D-P10-T04 场景道具及静态特效提示词

资源装配先判断实际设计对象，再独立选择输出模板：场景设计传入 scene_design=true，独立道具设计传入 prop_design=true；混合任务可同时启用。即使不使用固定模板，也须分别装配 N2D-P10-M04、N2D-P10-M05。复杂空间传入 complex_space=true，同时装配 N2D-P10-M04、N2D-P10-M08。模板布尔值仅按实际交付需要选择；static_vfx、continuity_review 按实际任务范围启用；普通场景或道具状态变体传入 state_variant=true，装配 N2D-P10-M06，不要求存在静态特效。


读取 `references/style-library-translation.md`（N2D-STYLE-TRANSLATE），按实际对象转译。按对象调用 `references/scene-prop-vfx-assets.md`：场景调用 N2D-P10-M04，道具或静态特效调用 N2D-P10-M05，普通状态变体、静态特效或连续性复核调用 N2D-P10-M06（独立连续性复核传入 continuity_review=true）；昼夜/光照、天气/损毁、道具状态及多视角等衍生目标必须读取 `references/master-reference-derivative-prompt-examples.md` N2D-P10-M10，按对应案例编译成可直接复制投喂的完整差异正文；图像输入侧接线、引用状态及三层交付按 `references/image-prompt-delivery.md` N2D-P10-M07 执行；当本批交付包含多层、多区、垂直关系或复杂空间拓扑的白模/轴测调度输入时，必须完整读取 `references/asset-sheets-and-isometric-blocking.md` N2D-P10-M08；普通单空间母版且不交付白模调度输入时，不调用N2D-P10-M08。调用 `references/asset-image-layout-and-purity.md` N2D-P10-M03 及适用 N2D-P10-TPL-SCENE-MASTER、N2D-P10-TPL-SCENE-5、N2D-P10-TPL-PROP-1、N2D-P10-TPL-PROP-4、N2D-P10-TPL-WHITE-EMPTY；静态特效遵守 `references/asset-image-layout-and-purity.md` N2D-P10-M03 中的静态特效纪律。调用 `references/visual-style-and-character-assets.md` N2D-P10-M09 展开适用风格，再调用 `references/image-prompt-delivery.md` N2D-P10-M07 交付。

输入：storyboard-director 的 P0-B 确认的独立制作配置、当前工作线及获准剧本；继承本任务实际依赖的已完成成果。
输出：场景、道具及适用静态特效独立提示词。
<!-- N2D-P10-T05 -->

### N2D-P10-T05 提示词验收

按实际验收对象传入 scene_design、prop_design、complex_space、state_variant、group_board 等条件，加载相应专业方法，不以固定模板代替对象判断。验收八格细节板须提供 identity_master_state=existing 或 planned；planned 同时加载四格身份母版模板并核对设计是否完整，existing 核对已有母版定义；真实参考素材状态另按 N2D-P10-M07 判断。


读取 `references/style-library-translation.md`（N2D-STYLE-TRANSLATE），核对实际风格证据。调用 `references/image-prompt-delivery.md` N2D-P10-M07 对实际成品逐条复制测试，重点检查图像输入侧与投喂正文分离、计划引用状态；当本批成品包含人物换装/年龄/状态造型变化或昼夜、天气、损毁、多视角等母版衍生变化时，必须读取 `references/master-reference-derivative-prompt-examples.md` N2D-P10-M10，并核对差异正文是否已具体编译为可直接投喂的完整文本、是否遗漏变化细节或重复母版事实；读取 `references/asset-image-layout-and-purity.md` N2D-P10-M03 及本条选定模板，按问题回查 `references/visual-style-and-character-assets.md` N2D-P10-M02、N2D-P10-M09、`references/scene-prop-vfx-assets.md` N2D-P10-M04、N2D-P10-M05、N2D-P10-M06、`references/asset-sheets-and-isometric-blocking.md` N2D-P10-M08 或 `references/image-prompt-delivery.md` N2D-P10-M01。修正实际提示词并复测，用户验收后进入P11。

输入：storyboard-director 的 P0-B 确认的独立制作配置、当前工作线及获准剧本；继承本任务实际依赖的已完成成果。
输出：实际正文复核及用户验收记录。

## 任务前资源完整读取阻断

每次进入N2D-P10-T01—N2D-P10-T05，先按本批对象确定触发事实，并执行：

1. 使用 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" task N2D-P10-Txx --context CONTEXT.json` 装配任务资源；CONTEXT.json必须填写该任务所列的对象/工作判定字段，不得省略条件字段以绕过资源装配。T01填写 `continuity_review`（当任务需要核对场景实体、数量、状态或跨场连续性时为true，否则为false）；T03填写 `character_board`、`group_board`、`appearance_variant`，八格时另填 `identity_master_state`；T04填写 `scene_master`、`scene_five`、`prop_single`、`prop_four`、`empty_white`、`scene_design`、`prop_design`、`static_vfx`、`continuity_review`、`state_variant`、`complex_space`、`derivative_variants`；T05填写 `character_board`、`group_board`、`scene_master`、`scene_five`、`prop_single`、`prop_four`、`empty_white`、`static_vfx`、`continuity_review`、`state_variant`、`scene_design`、`prop_design`、`complex_space`、`appearance_variant`、`derivative_variants`，八格时另填 `identity_master_state`。`appearance_variant=true`表示本批人物包含换装、年龄或状态造型变化；T04/T05的`state_variant=true`表示普通状态/连续性变化，`derivative_variants=true`表示昼夜、光照、天气、损毁、多视角等母版衍生设计。布尔值必须明确填写true或false。
2. 任务返回的每个资源正文、被引用的必要模板及案例均须完整读取后，才可开始专业设计。资源输出被截断时，按资源ID逐项执行 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" resource <资源ID>` 续读；仍不完整时读取其注册路径对应的完整正文，直至覆盖整个模块锚点。
3. 执行前记录本批任务ID、无条件必读资源、已触发条件资源及触发事实。触发事实存在而资源未完整读取时，停止该对象的专业设计，不得以已掌握模板、摘要、机械变量契约或时间不足代替。
4. 本批开始后增加人物变体、群像、状态连续性、复杂空间等新对象时，先装配并完整读取新增适用资源，再继续对应设计。

## 产物归档、查找与登记

### 固定归档位置

先读取项目实际配置：

```bash
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" config --config FILE --part production
```

P10 固定根为项目根下 P10-assets/<WL>/，inventory.md、style.md 及实际类别文件按 storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT 配对登记；禁止配置覆盖或默认回落。

新项目P10资产根按类别固定组织：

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
4. 返回 `UNINDEXED_SOURCE`、`NO_INDEXED_RECORDS`、`NO_INDEXED_MATCH`、路径错误或登记缺失时，先核对状态文件artifacts、真实文件路径、独立 record_path、摘要与 locator；查询失败不等于资产不存在。确认缺失后才新建，并同步登记。每次已登记P10资产文件发生修订并更新revision后，使用该artifact_id、最新revision及文件SHA-256构造CHANGE.json（包含 `artifact_id`、`revision`、`sha256`，并以 `scope: {project, workline}` 指明源工作线；局部记录变更可补充 `record_id`），运行 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" project affected --config FILE --workline WORKLINE --input CHANGE.json` 核对显式依赖；审阅 `DEPENDENCY_COVERAGE_UNVERIFIED` 等诊断，不把结果当作语义影响自动推断。
5. 不扫描无关目录，不以搜索文件名替代项目索引，不另建平行index目录。

### 文件内容与状态登记

人读提示词与接线说明存放固定 Markdown 文件，机器记录只存 records/<WL>/P10/ 同相对路径 JSON。使用 schema 2 的 locator、uses、data，按 P0-B 契约登记 artifact_id、kind、workline、revision、path、record_path 及两文件摘要；inventory 为 asset_inventory，style 为 style_baseline、类别为 asset_supplement。禁止 Markdown 内嵌 JSON、平行索引及机器记录复制完整提示词。

## 风格转译调用

N2D-P10-T02、N2D-P10-T03、N2D-P10-T04、N2D-P10-T05 涉及风格选型、转译、局部修订或验收时，必须读取 `references/style-library-translation.md`（N2D-STYLE-TRANSLATE），结合 N2D-P10-M09 及实际对象专业模块执行；已确认基准不重新选型。按该文档记录实际采用候选、转译证据及继承来源，不能只调用风格卡查询而跳过专业转译。局部修订仅处理实际变化及受影响依赖。

## 机械装配入口

N2D-P10-T03、N2D-P10-T04 对已选固定模板先解析实际技能安装目录，再执行 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" template <模板短ID>` 查询变量契约，再依据实际调用的专业模块填写变量 JSON，执行 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" template <模板短ID> --input <变量文件>`。短ID为模板锚点去掉 N2D-P10-TPL- 前缀后的部分。纯数据开发夹具入口为 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" compile image --input FILE`；作品项目统一使用已登记的 MD/JSON 对，调用 `compile image --config FILE --workline WL --artifact ARTIFACT_ID --record TARGET_ID`。纯数据请求包含 schema_version=1、template_id、values及在已规划参考时提供的references（沿用prompt-check引用契约）；原template入口保持兼容。使用返回的 prompt 作为独立正文候选，模板摘要与变量记录留在正文外。可选参考句无参考时省略，有计划参考时不得声称实际素材已挂载。PROP-4 背面替换变量填写实际选定的右上或左下格位，不追加第五格；其他布局需求先按专业规范复核，不擅自扩大编译器支持范围。静态特效不强制使用固定模板；独立静态特效编译请求使用 schema_version=1、asset_type=static_vfx、prompt；仅在已规划参考时提供 references。风格选型、证据及来源字段按 N2D-STYLE-TRANSLATE 执行，均留在正文外。

N2D-P10-T05 对实际交付正文核对模板版本、固定项及专业事实，执行 N2D-P10-M07 的引用与独立复制检查；机械成功不代表专业验收。WHITE-BLOCK 仍属于 P11，不在 P10 提前执行。

## 固定纪律

唯一完整模板库为 `references/asset-image-layout-and-purity.md`。母版引用式衍生提示词的具体编译方法与六类案例统一见 `references/master-reference-derivative-prompt-examples.md` N2D-P10-M10；N2D-P10-M07定义交付与引用契约，N2D-P10-M10定义如何把专业变化编译成可投喂正文，两者职责互补，不得因N2D-P10-M07已有原则性描述而跳过N2D-P10-M10。人物身份母版默认四格；八格仅在本批需要表现发丝、五官局部、手部、衣料或配饰等身份细节时，作为四格身份母版之外的补充细节板，不能替代或与四格身份母版二选一。先继承确认的风格与模板选型，再锁定版式、背景及纯净纪律，填入资产事实和适用风格。模板是内部设计规范，不作为投喂文本；提示词不写模板名称、模板ID、模板骨架或制作流程，只保留图像模型必须执行的视觉要求。基于已有母版/主资产制作变体时，提示词只引用母版并写本次替换、新增或删除的差异，不重述母版已有的人物、空间、结构、材质和风格；明确继承不变项与本次差异。内部ID、剧情解释、流程注释及管理文字外置。每条仅一个图像目标；不混合互斥状态。场景母版及五格无人，不写人物站位。当资产结构超出固定模板可表达范围时，必须先读取N2D-P10-M03判断模板适配性，并依据专业方法确定表达方式；不存在超出情形时，不扩展模板或新增布局。无真实素材仍完成文字设计，明确依赖，不假称图像生成或验收。

## 下游接线

当P11任务涉及多层、多区、垂直空间关系或明确要求白模/轴测调度输入时，P11必须读取 `references/asset-sheets-and-isometric-blocking.md` N2D-P10-M08 及 `references/asset-image-layout-and-purity.md` N2D-P10-TPL-WHITE-BLOCK，处理具体时刻站位及动态调度；普通单空间站位不触发白模输入。P12读取 `references/image-prompt-delivery.md` N2D-P10-M07，按实际生成段映射真实素材、参考职责及就绪状态；不在P10预占平台槽位或强制首尾帧。
