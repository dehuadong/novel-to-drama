---
name: visual-asset-prompt-design
description: 为已验收剧本设计符合选定视觉风格、可直接投喂图像模型的完整视觉资产提示词及参考素材规格。
---

# 视觉资产与图像生成提示词设计

<!-- N2D-ENTRY-P10 | skill: visual-asset-prompt-design | phase: N2D-P10 -->

P10只交付提示词文本及必要资产记录、参考职责，不实际生成图像、视频或音频。继承用户已确认风格和模板选型，不默认真人写实。发现剧本问题提交用户裁定，不自行修订剧本。

## 执行入口与按需调用

以下路径相对本技能目录。执行对应任务时读取指定文件并定位标记锚点；锚点用于技能导航，不进入提示词正文。不要仅凭模块名称推测模板内容。

### N2D-P10-T01 资产提取与匹配

<!-- N2D-P10-T01 -->

读取当前获准剧本、本批范围及已有资产。调用 `references/image-prompt-delivery.md` N2D-P10-M01 完成六类资产提取、匹配及变体判断；按需调用 `references/scene-prop-vfx-assets.md` N2D-P10-M06 核对实体、数量及状态连续性。

输入：P0确认的第二部分配置、当前工作线及获准剧本；继承本任务实际依赖的已完成成果，不读取未启用第一部分状态。
执行 N2D-P10-M01 的项目查询与逐场专业判断流程；查询候选不能代替实体判断，未索引源稿须人工读取。输出：本批增量资产清单、匹配及变体记录、必要关系和待核事项，保留实际剧本版本及范围。
### N2D-P10-T02 风格与模板选型

<!-- N2D-P10-T02 -->

调用 `references/visual-style-and-character-assets.md` N2D-P10-M09 建立或继承八维风格基准；调用 `references/asset-image-layout-and-purity.md` N2D-P10-M03 确定适用模板及固定版式、背景和纯净纪律。已确认选型不重复询问；未决参数不冒充冻结规则。

输入：P0确认的第二部分配置、当前工作线及获准剧本；继承本任务实际依赖的已完成成果，不读取未启用第一部分状态。
输出：已确认或待决定的风格与模板选型。
### N2D-P10-T03 人物资产提示词

<!-- N2D-P10-T03 -->

调用 `references/visual-style-and-character-assets.md` N2D-P10-M02、N2D-P10-M09 完成人物分类、辨识、身份母版与造型变体；调用 `references/asset-image-layout-and-purity.md` N2D-P10-M03，并读取 `references/master-reference-derivative-prompt-examples.md` N2D-P10-M10 编译人物换装、年龄阶段及状态变体。人物身份母版默认使用 N2D-P10-TPL-CHAR-4 四格；只有需要表现发丝、五官局部、手部、衣料/配饰等细节时，才额外使用 N2D-P10-TPL-CHAR-8 八格细节板。八格不是身份母版的备选方案，也不得因方便而将所有人物默认制作八格。群像按需调用 N2D-P10-TPL-GROUP-3 与 `references/scene-prop-vfx-assets.md` N2D-P10-M06；最后调用 `references/image-prompt-delivery.md` N2D-P10-M07 交付独立完整提示词。

输入：P0确认的第二部分配置、当前工作线及获准剧本；继承本任务实际依赖的已完成成果，不读取未启用第一部分状态。
输出：人物及适用群像独立提示词。
### N2D-P10-T04 场景道具及静态特效提示词

<!-- N2D-P10-T04 -->

调用 `references/scene-prop-vfx-assets.md` N2D-P10-M04、N2D-P10-M05、N2D-P10-M06 完成场景、道具、静态特效及连续性设计；读取 `references/master-reference-derivative-prompt-examples.md` N2D-P10-M10 编译场景昼夜/光照、天气/损毁、道具状态及多视角衍生提示词；复杂空间按需调用 `references/asset-sheets-and-isometric-blocking.md` N2D-P10-M08。调用 `references/asset-image-layout-and-purity.md` N2D-P10-M03 及适用 N2D-P10-TPL-SCENE-MASTER、N2D-P10-TPL-SCENE-5、N2D-P10-TPL-PROP-1、N2D-P10-TPL-PROP-4、N2D-P10-TPL-WHITE-EMPTY；静态特效遵守 `references/asset-image-layout-and-purity.md` N2D-P10-M03 中的静态特效纪律。调用 `references/visual-style-and-character-assets.md` N2D-P10-M09 展开适用风格，再调用 `references/image-prompt-delivery.md` N2D-P10-M07 交付。

输入：P0确认的第二部分配置、当前工作线及获准剧本；继承本任务实际依赖的已完成成果，不读取未启用第一部分状态。
输出：场景、道具及适用静态特效独立提示词。
### N2D-P10-T05 提示词验收

<!-- N2D-P10-T05 -->

调用 `references/image-prompt-delivery.md` N2D-P10-M07 与 `references/master-reference-derivative-prompt-examples.md` N2D-P10-M10 对实际成品逐条复制测试，重点检查图像输入侧与投喂正文分离、计划引用状态、差异是否充分且没有重复母版事实；读取 `references/asset-image-layout-and-purity.md` N2D-P10-M03 及本条选定模板，按问题回查 `references/visual-style-and-character-assets.md` N2D-P10-M02、N2D-P10-M09、`references/scene-prop-vfx-assets.md` N2D-P10-M04、N2D-P10-M05、N2D-P10-M06、`references/asset-sheets-and-isometric-blocking.md` N2D-P10-M08 或 `references/image-prompt-delivery.md` N2D-P10-M01。修正实际提示词并复测，用户验收后进入P11。

输入：P0确认的第二部分配置、当前工作线及获准剧本；继承本任务实际依赖的已完成成果，不读取未启用第一部分状态。
输出：实际正文复核及用户验收记录。

## 机械装配入口

母版引用式衍生提示词的标准模板及六类案例统一见 `references/master-reference-derivative-prompt-examples.md` N2D-P10-M10；T03、T04不得自行改回完整复述母版的旧式写法。

## 机械装配入口

N2D-P10-T03、N2D-P10-T04 对已选固定模板先执行仓库根目录的 `python scripts/n2d.py template <模板短ID>` 查询变量契约，再依据实际调用的专业模块填写变量 JSON，执行 `python scripts/n2d.py template <模板短ID> --input <变量文件>`。短ID为模板锚点去掉 N2D-P10-TPL- 前缀后的部分。统一文字编译入口为 `python scripts/n2d.py compile image --input FILE`，请求包含 schema_version=1、template_id、values及按需提供的references（沿用prompt-check引用契约）；原template入口保持兼容。使用返回的 prompt 作为独立正文候选，模板摘要与变量记录留在正文外。可选参考句无参考时省略，有计划参考时不得声称实际素材已挂载。PROP-4 背面替换变量填写实际选定的右上或左下格位，不追加第五格；其他布局需求先按专业规范复核，不擅自扩大编译器支持范围。静态特效不强制使用固定模板。

T05 对实际交付正文核对模板版本、固定项及专业事实，执行 N2D-P10-M07 的引用与独立复制检查；机械成功不代表专业验收。WHITE-BLOCK 仍属于 P11，不在 P10 提前执行。

## 固定纪律

唯一完整模板库为 `references/asset-image-layout-and-purity.md`。人物身份母版默认四格；八格仅作为按需增加的人物特征/造型细节板，不能替代或与四格身份母版二选一。先继承确认的风格与模板选型，再锁定版式、背景及纯净纪律，填入资产事实和适用风格。模板是内部设计规范，不作为投喂文本；提示词不写模板名称、模板ID、模板骨架或制作流程，只保留图像模型必须执行的视觉要求。基于已有母版/主资产制作变体时，提示词只引用母版并写本次替换、新增或删除的差异，不重述母版已有的人物、空间、结构、材质和风格；明确继承不变项与本次差异。内部ID、剧情解释、流程注释及管理文字外置。每条仅一个图像目标；不混合互斥状态。场景母版及五格无人，不写人物站位。复杂资产按需选型，不强制齐套。无真实素材仍完成文字设计，明确依赖，不假称图像生成或验收。

## 人物时空、现实/画中世界与服饰时代判定

人物身份连续性、故事时空、所处世界层、当前可见服饰必须分别判断，不得用其中一项直接推导另一项。

- **现实世界**：服饰按当前故事时代、地域、人物社会身份及剧情明确的换装事实设计。人物来自较早时代、具有前世身份或保持同一肉身，不代表进入后世现实环境仍穿旧时代服饰。
- **画中世界/画像内容**：先判断画面表现的是哪个时点、哪种身份/造型，以及画中人物是否为现实人物的肖像、历史形象或独立画中实体。画像服饰按画像所描绘的时点和可见设定确定；若画像描绘的是当前现实人物，且剧本未指定异时造型，默认承接画像制作时该人物在现实世界的造型，不擅自恢复前世服饰。
- **梦境、回忆、幻境及其他异境**：按其实际表现的时间、人物状态和视觉叙事规则确定服饰；不能仅凭“梦境/异境”标签自动使用古代服饰。
- **跨时代转移**：先确认是否发生转世/换肉身，再判断当前落入现实还是非现实世界。肉身未变只说明面貌/身体身份连续，不锁定服饰。进入后世现实世界时，按该世界时代与剧情合理性建立服饰变体；不得无依据让人物在后世现实社会中继续穿早期时代服饰。
- **母版管理**：四格身份母版锁定面貌、体态等稳定身份特征，并明确它所展示的首套基准造型所属时点/世界层。跨时代换装另建造型变体；图像输入侧引用身份母版，投喂正文只写新服饰及必要保持项。画像/画中实体若有独立视觉呈现，也单独登记其世界层与服饰依据。
- **资产记录至少分列**：人物肉身/身份阶段、场景故事时代、现实/画中/梦境等世界层、该目标服饰时代、服饰依据及母版引用。不得只设置一个“人物时代”字段代替这些判断。

## 下游接线

P11按需读取 `references/asset-sheets-and-isometric-blocking.md` N2D-P10-M08 及 `references/asset-image-layout-and-purity.md` N2D-P10-TPL-WHITE-BLOCK，处理具体时刻站位及动态调度，不能把初始位置强加后续镜头。P12读取 `references/image-prompt-delivery.md` N2D-P10-M07，按实际生成段映射真实素材、参考职责及就绪状态；不在P10预占平台槽位或强制首尾帧。
