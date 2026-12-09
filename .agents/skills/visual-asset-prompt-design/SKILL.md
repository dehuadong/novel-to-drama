---
name: visual-asset-prompt-design
description: 为当前获准使用的剧本设计人物、场景、道具、静态特效及视觉风格资产，编写可直接投喂图像模型的完整提示词和参考素材规格（P10）。适用于资产新建、母版设计、人物造型/服饰变体、场景状态/视角变化、道具状态修订、群像、空间白模、静态特效、资产风格转译及既有生图提示词局部修订或重做；不负责动态分镜、视频生成段或实际媒体生成。
---

# 视觉资产与图像生成提示词设计

<!-- N2D-ENTRY-P10 | skill: visual-asset-prompt-design | phase: N2D-P10 -->

P10只交付提示词文本及必要资产记录、参考职责，不实际生成图像、视频或音频。继承用户已确认风格和模板选型，不默认真人写实。发现剧本问题提交用户裁定，不自行修订剧本。

## 执行入口与按需调用

以下路径相对本技能目录。执行对应任务时读取指定文件并定位标记锚点；锚点用于技能导航，不进入提示词正文。不要仅凭模块名称推测模板内容。

<!-- N2D-P10-T01 -->

### N2D-P10-T01 资产提取与匹配


读取当前获准剧本、本批范围及已有资产。调用 `references/image-prompt-delivery.md` N2D-P10-M01 完成六类资产提取、匹配及变体判断；按需调用 `references/scene-prop-vfx-assets.md` N2D-P10-M06 核对实体、数量及状态连续性。

输入：P0确认的第二部分配置、当前工作线及获准剧本；继承本任务实际依赖的已完成成果，不读取未启用第一部分状态。
执行 N2D-P10-M01 的项目查询与逐场专业判断流程；查询候选不能代替实体判断，未索引源稿须人工读取。输出：本批增量资产清单、匹配及变体记录、必要关系和待核事项，保留实际剧本版本及范围；同时确认并复用P10资产归档实际路径，登记本批工作线/批次范围。只使用共享登记、既有阶段报告或用户明确给出的路径，不递归扫描目录猜测旧资产库。目录由P10决定，不由P0配置；归档协议见 `references/image-prompt-delivery.md` N2D-P10-M01 §1.5。
<!-- N2D-P10-T02 -->

### N2D-P10-T02 风格与模板选型


读取 `references/style-library/translation.md`（N2D-STYLE-TRANSLATE）。调用 `references/visual-style-and-character-assets.md` N2D-P10-M09 建立或继承八维风格基准；调用 `references/asset-image-layout-and-purity.md` N2D-P10-M03 确定适用模板及固定版式、背景和纯净纪律。已确认选型不重复询问；未决参数不冒充冻结规则。

输入：P0确认的第二部分配置、当前工作线及获准剧本；继承本任务实际依赖的已完成成果，不读取未启用第一部分状态。
输出：已确认或待决定的风格与模板选型。
<!-- N2D-P10-T03 -->
### N2D-P10-T03 人物资产提示词

资源装配选择 character_board=char-8 时须提供 identity_master_state=existing 或 planned；不要求真实图像已生成。planned 表示本次需设计四格身份母版，必须同时装配 N2D-P10-TPL-CHAR-4；existing 表示已有身份母版定义，不等于真实参考图已提供，实际引用状态按 N2D-P10-M07 独立判断。


读取 `references/style-library/translation.md`（N2D-STYLE-TRANSLATE），按人物对象转译。调用 `references/visual-style-and-character-assets.md` N2D-P10-M02、N2D-P10-M09 完成人物分类、辨识、身份母版与造型变体；调用 `references/asset-image-layout-and-purity.md` N2D-P10-M03 确定版式。人物换装、年龄/状态变体必须读取 `references/master-reference-derivative-prompt-examples.md` N2D-P10-M10，按对应案例编译成可直接复制投喂的完整差异正文；图像输入侧接线、引用状态及三层交付按 `references/image-prompt-delivery.md` N2D-P10-M07 执行。人物身份母版默认使用 N2D-P10-TPL-CHAR-4 四格；只有需要表现发丝、五官局部、手部、衣料/配饰等细节时，才额外使用 N2D-P10-TPL-CHAR-8 八格细节板。八格不是身份母版的备选方案，也不得因方便而将所有人物默认制作八格。群像按需调用 N2D-P10-TPL-GROUP-3 与 `references/scene-prop-vfx-assets.md` N2D-P10-M06；最后调用 `references/image-prompt-delivery.md` N2D-P10-M07 交付独立完整提示词。

输入：P0确认的第二部分配置、当前工作线及获准剧本；继承本任务实际依赖的已完成成果，不读取未启用第一部分状态。
输出：人物及适用群像独立提示词，以及已写入P10资产源的asset/variant/image_target记录。不得只在聊天中交付未落盘资产；补充资产按N2D-P10-M01 §1.5归档并登记实际路径、任务、版本及范围。
<!-- N2D-P10-T04 -->
### N2D-P10-T04 场景道具及静态特效提示词

资源装配先判断实际设计对象，再独立选择输出模板：场景设计传入 scene_design=true，独立道具设计传入 prop_design=true；混合任务可同时启用。即使不使用固定模板，也须分别装配 N2D-P10-M04、N2D-P10-M05。复杂空间传入 complex_space=true，同时装配 N2D-P10-M04、N2D-P10-M08。模板布尔值仅按实际交付需要选择；static_vfx、continuity_review 按实际任务范围启用；普通场景或道具状态变体传入 state_variant=true，装配 N2D-P10-M06，不要求存在静态特效。


读取 `references/style-library/translation.md`（N2D-STYLE-TRANSLATE），按实际对象转译。按对象调用 `references/scene-prop-vfx-assets.md`：场景调用 N2D-P10-M04，道具或静态特效调用 N2D-P10-M05，普通状态变体、静态特效或连续性复核调用 N2D-P10-M06（独立连续性复核传入 continuity_review=true）；昼夜/光照、天气/损毁、道具状态及多视角等衍生目标必须读取 `references/master-reference-derivative-prompt-examples.md` N2D-P10-M10，按对应案例编译成可直接复制投喂的完整差异正文；图像输入侧接线、引用状态及三层交付按 `references/image-prompt-delivery.md` N2D-P10-M07 执行；复杂空间按需调用 `references/asset-sheets-and-isometric-blocking.md` N2D-P10-M08。调用 `references/asset-image-layout-and-purity.md` N2D-P10-M03 及适用 N2D-P10-TPL-SCENE-MASTER、N2D-P10-TPL-SCENE-5、N2D-P10-TPL-PROP-1、N2D-P10-TPL-PROP-4、N2D-P10-TPL-WHITE-EMPTY；静态特效遵守 `references/asset-image-layout-and-purity.md` N2D-P10-M03 中的静态特效纪律。调用 `references/visual-style-and-character-assets.md` N2D-P10-M09 展开适用风格，再调用 `references/image-prompt-delivery.md` N2D-P10-M07 交付。

输入：P0确认的第二部分配置、当前工作线及获准剧本；继承本任务实际依赖的已完成成果，不读取未启用第一部分状态。
输出：场景、道具及适用静态特效独立提示词，以及已写入P10资产源的asset/variant/image_target记录。不得在P11/P12另建这些静态资产事实源；补充资产按N2D-P10-M01 §1.5归档并登记实际路径、任务、版本及范围。
<!-- N2D-P10-T05 -->

### N2D-P10-T05 提示词验收

按实际验收对象传入 scene_design、prop_design、complex_space、state_variant、group_board 等条件，加载相应专业方法，不以固定模板代替对象判断。验收八格细节板须提供 identity_master_state=existing 或 planned；planned 同时加载四格身份母版模板并核对设计是否完整，existing 核对已有母版定义；真实参考素材状态另按 N2D-P10-M07 判断。


读取 `references/style-library/translation.md`（N2D-STYLE-TRANSLATE），核对实际风格证据。调用 `references/image-prompt-delivery.md` N2D-P10-M07 与 `references/master-reference-derivative-prompt-examples.md` N2D-P10-M10 对实际成品逐条复制测试，重点检查图像输入侧与投喂正文分离、计划引用状态、差异正文是否已具体编译为可直接投喂的完整文本、是否遗漏变化细节或重复母版事实；读取 `references/asset-image-layout-and-purity.md` N2D-P10-M03 及本条选定模板，按问题回查 `references/visual-style-and-character-assets.md` N2D-P10-M02、N2D-P10-M09、`references/scene-prop-vfx-assets.md` N2D-P10-M04、N2D-P10-M05、N2D-P10-M06、`references/asset-sheets-and-isometric-blocking.md` N2D-P10-M08 或 `references/image-prompt-delivery.md` N2D-P10-M01。修正实际提示词并复测，用户验收后进入P11。

输入：P0确认的第二部分配置、当前工作线及获准剧本；继承本任务实际依赖的已完成成果，不读取未启用第一部分状态。
输出：实际正文复核、P10资产归档核验、阶段报告及用户验收记录。阶段报告列出实际源路径、artifact_id、记录ID、revision、工作线/批次覆盖、未决事项和下游可消费入口；用户确认绑定本次报告及产物版本。

## P10资产落盘与跨阶段补充

下游回退补充时，沿用原挂起记录中的目标artifact_id、工作线、范围和恢复位置。由 `N2D-P10-T03` 或 `N2D-P10-T04` 执行对应专业设计及归档，由 `N2D-P10-T05` 对本次实际变更作专业复核；登记真实新版本并核查受影响引用。需要用户局部确认时，由原任务的 `workflow recovery-confirm` 记录明确确认及当前版本，不把局部审查扩大为整个P10阶段重新验收。不得代替用户确认，也不得仅凭任务完成状态恢复下游。 普通局部变更完成对应专业复核后，使用 `workflow recovery-review --config <配置> --task <原任务完整ID> --workline <原工作线> --range <原批次> --note <实际专业复核结论>` 登记当前目标版本；此记录不是用户确认，也不改变阶段验收状态。必须取得用户确认的变更仍须另行记录明确授权。

所有P10任务均遵守 `references/image-prompt-delivery.md` N2D-P10-M01 §1.5。P10自行选择或继承资产根路径，P0不提供资产目录配置。T01负责盘点和确认归档位置；T03/T04负责写入对应资产源；T05负责核对实际路径、索引记录、版本、范围及下游发现能力。P11/P12提出的资产补充需求必须回到P10对应任务完成设计和归档，完成后再返回原下游任务；不得在下游提示词文件中建立第二份人物/场景/道具资产库。

P10资产源文件使用共享 workflow 登记作为实际位置入口，专业记录本身仍以资产Markdown中的N2D-RECORD为唯一事实源。P10资产源登记必须提供owner_task及range；主资产源使用range=all，批次补充使用准确范围。跨工作线或跨批次共享必须显式登记，不能默认全局可见。

## 风格转译调用

N2D-P10-T02、N2D-P10-T03、N2D-P10-T04、N2D-P10-T05 涉及风格选型、转译、局部修订或验收时，必须读取 `references/style-library/translation.md`（N2D-STYLE-TRANSLATE），结合 N2D-P10-M09 及实际对象专业模块执行；已确认基准不重新选型。按该文档记录实际采用候选、转译证据及继承来源，不能只调用风格卡查询而跳过专业转译。局部修订仅处理实际变化及受影响依赖。

## 机械装配入口

N2D-P10-T03、N2D-P10-T04 对已选固定模板先执行仓库根目录的 `python scripts/n2d.py template <模板短ID>` 查询变量契约，再依据实际调用的专业模块填写变量 JSON，执行 `python scripts/n2d.py template <模板短ID> --input <变量文件>`。短ID为模板锚点去掉 N2D-P10-TPL- 前缀后的部分。统一文字编译入口为 `python scripts/n2d.py compile image --input FILE`，请求包含 schema_version=1、template_id、values及按需提供的references（沿用prompt-check引用契约）；原template入口保持兼容。使用返回的 prompt 作为独立正文候选，模板摘要与变量记录留在正文外。可选参考句无参考时省略，有计划参考时不得声称实际素材已挂载。PROP-4 背面替换变量填写实际选定的右上或左下格位，不追加第五格；其他布局需求先按专业规范复核，不擅自扩大编译器支持范围。静态特效不强制使用固定模板；独立静态特效编译请求使用 schema_version=1、asset_type=static_vfx、prompt 及按需 references。风格选型、证据及来源字段按 N2D-STYLE-TRANSLATE 执行，均留在正文外。

N2D-P10-T05 对实际交付正文核对模板版本、固定项及专业事实，执行 N2D-P10-M07 的引用与独立复制检查；机械成功不代表专业验收。WHITE-BLOCK 仍属于 P11，不在 P10 提前执行。

## 固定纪律

唯一完整模板库为 `references/asset-image-layout-and-purity.md`。母版引用式衍生提示词的具体编译方法与六类案例统一见 `references/master-reference-derivative-prompt-examples.md` N2D-P10-M10；N2D-P10-M07定义交付与引用契约，N2D-P10-M10定义如何把专业变化编译成可投喂正文，两者职责互补，不得因N2D-P10-M07已有原则性描述而跳过N2D-P10-M10。人物身份母版默认四格；八格仅作为按需增加的人物特征/造型细节板，不能替代或与四格身份母版二选一。先继承确认的风格与模板选型，再锁定版式、背景及纯净纪律，填入资产事实和适用风格。模板是内部设计规范，不作为投喂文本；提示词不写模板名称、模板ID、模板骨架或制作流程，只保留图像模型必须执行的视觉要求。基于已有母版/主资产制作变体时，提示词只引用母版并写本次替换、新增或删除的差异，不重述母版已有的人物、空间、结构、材质和风格；明确继承不变项与本次差异。内部ID、剧情解释、流程注释及管理文字外置。每条仅一个图像目标；不混合互斥状态。场景母版及五格无人，不写人物站位。复杂资产按需选型，不强制齐套。无真实素材仍完成文字设计，明确依赖，不假称图像生成或验收。

## 下游接线

P11按需读取 `references/asset-sheets-and-isometric-blocking.md` N2D-P10-M08 及 `references/asset-image-layout-and-purity.md` N2D-P10-TPL-WHITE-BLOCK，处理具体时刻站位及动态调度，不能把初始位置强加后续镜头。P12读取 `references/image-prompt-delivery.md` N2D-P10-M07，按实际生成段映射真实素材、参考职责及就绪状态；不在P10预占平台槽位或强制首尾帧。
