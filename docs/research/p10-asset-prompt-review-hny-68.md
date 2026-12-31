# 《狐女永儿》前三集 P10 专项复审

2026-12-31　｜　只读分析　｜　全剧 60 集中的 EP0001—EP0003　｜　16:9 横屏 · AI 真人写实 · 52 号风格卡 v1

**先修人物基础定妆与提示词输出，再按来源顺序修已有正文。** 现有图号、分类、依赖关系和查阅机制可以继续用。图18的湿泥来自剧本，但放错了层级。背景继承说明是模板主动写入并强制核对的文本。两者应分别从专业判断和模板编译解决。

复核基线为[本库 89785e64](https://github.com/dehuadong/novel-to-drama/tree/89785e64851b9ac8daadf4d4ca2d796cea67671b/)、[老李参考库 9dcdc528](https://github.com/dehuadong/manju-laoli-skill/tree/9dcdc52816e68e28134e738a6d3b4ea5d801e731/)。本地核对的 638 个索引条目与对应文件清单哈希一致。范围包括[剧本汇编](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/剧本材料-制作只读汇编.md)、[资产正本目录](https://github.com/dehuadong/novel-to-drama/tree/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main)、[登记记录](https://github.com/dehuadong/novel-to-drama/tree/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/records/main/P10)、[查阅索引](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/查阅/main/index.json)和相关分镜入口。下表图名可直达本次所核版本的正文。未生成图片，不能据此判定成图效果。未修改仓库、建立工单或推进阶段。

## 一、判断和数量

68 个活跃目标全部为 planned。登记为基础 25、衍生 43。按内容，场景 15、人物 11、道具 11、独立静态特效 1、空场白模 5、站位白模 25。下列主处理互斥，便于核算。查阅限制单独统计。

|主处理|数量|图号|范围|
|---|---:|---|---|
|净稿|10|16—20、22—25、68|四格八格统一清理流程语。图18另有确定的临时状态错放。|
|短改|8|3、10、11、14、21、30、31、35|同版式、有来源的时段、换装、道具状态。图21同时属于11张人物板。|
|转白|5|38—42|保留转换任务与必要空间信息，统一将继承说明改为正面可视要求。|
|站位|25|43—67|核对来源空场后省去相同几何整段，保留人物、物件和遮挡。9张另有入口冲突。|
|换视|5|2、5、7、9、13|新增视图有独立信息，保留构图及视角。|
|核证|2|26、32|干土依据和灯具跨集用途各需裁定，不预设新增图。|
|保留|13|1、4、6、8、12、15、27、28、29、33、34、36、37|本轮未发现需整块改写的依据，仍按时点使用。|

**最小优先集为 18 个正文**，即人物 11 加场景 4 加道具 3。白模 30 个另做受控精简，不在入口未核清时批量覆盖。其余 20 个先保留或核证。若统一对白模改写，共触及 48 个正文，不能据此推断 48 张资产设计都错。原查阅状态 58 可复制、10 暂停复制，均未证明实图可用或专业验收通过。

## 二、参考更新与采纳缺口

|依据|可采用的判断|本项目处理|
|---|---|---|
|[73f35ece](https://github.com/dehuadong/manju-laoli-skill/commit/73f35ece80995a750255b4d8e3b96fce79a3c3ce)、[现行定妆范围](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-asset-engine/references/character-portrait-templates.md#L5)、[原库验收](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-asset-engine/SKILL.md#L108)|四格、八格和换装都须区分长期特征与剧情附着。记录附着部位、时间、延续和消退。|旧疤、旧补丁、常年磨损可保留。初登场即沾泥，仍须查明泥污由何事件造成。|
|[b5830ade](https://github.com/dehuadong/manju-laoli-skill/commit/b5830ade15ae276aed939323a071be5cc81245e9)、[人物差异](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-asset-engine/references/character-portrait-templates.md#L148)、[场景](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-asset-engine/references/scene-grid-template.md#L5)、[道具](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-asset-engine/references/prop-template.md#L3)|新建写完整视觉事实，复用只登记，变体只列来源和具体变化。持有人移动通常无须新道具。|来源沿用现有图号和版本引用，输入正文只给有效变化。无须再加一套编号、标签或目录。|
|[参考库检查](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/check_asset_blocks.py#L148)、[交付模式](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/asset-delivery-modes.md#L176)|参考库对对应变体块核两行、匹配来源与变化，拒绝空泛差异和部分整版结构。|借用检查目标。其两行是给制作人员的交付形式，图号与栏目名在本项目留在正文外。五视图、八格、白模转换需写新增任务。|
|[既有专项研究](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/docs/research/production-artifact-persistence-and-stage-interfaces.md#L55)、[落盘设计](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/docs/implementation/production-artifact-persistence-and-stage-interfaces-design.md#L25)|已有索引可以追图、追来源、定位正本和查分集使用。|查阅页忠实复现原文也会带出原文缺陷。不得在 HTML 或复制按钮内另做一版“干净稿”。|

**参考绑定条件。** 计划图号可以支持撰稿。实际执行短稿时，必须让制图端拿到同一实体、对应版本和可见部位的来源图片。没有图片时可保存待绑定差异，优先取得来源图。若执行环境确实只支持纯文本，单独标明完整独立出图任务，不能把母版全文自动塞回差异稿。人物身份母版服务于资产制作，后续引用资格保持原约束。

## 三、方法、模板、编译和验收

|环节与证据|目前有效的部分|缺口和最小改法|
|---|---|---|
|[入口](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/.agents/skills/visual-asset-prompt-design/SKILL.md#L53)、[人物方法](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/.agents/skills/visual-asset-prompt-design/references/visual-style-and-character-assets.md#L92)、[风格分配](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/.agents/skills/visual-asset-prompt-design/references/style-library-translation.md#L17)|已有四格身份、按需八格、变体、固定白底棚光和使用痕迹。|先判可跨场复用的形貌，再列可替换衣装和剧情附着。长期痕迹要有设定或明确设计依据。保留白底与中性光，风格取舍放图外。|
|[场景与物件](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/.agents/skills/visual-asset-prompt-design/references/scene-prop-vfx-assets.md#L32)、[空间](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/.agents/skills/visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#L33)|换景别、昼夜、增补视点、空场、站位已有分工。|场景允许有基准光，器物允许有首个可用状态。另判拓扑、器形、时段、开合与手位，避免把所有初态都洗掉。|
|[衍生示例](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/.agents/skills/visual-asset-prompt-design/references/master-reference-derivative-prompt-examples.md#L23)、[交付检查](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/.agents/skills/visual-asset-prompt-design/references/image-prompt-delivery.md#L101)|已有差异原则、同一实体来源、必要保持项及正文复核。|示例和交付判据需一致。保持项仅用于会误判的局部、确认遮挡或新增视图。补一组有母图的短稿正反例。|
|[八格固定句](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/.agents/skills/visual-asset-prompt-design/references/asset-image-layout-and-purity.md#L34)、[四格固定句](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/.agents/skills/visual-asset-prompt-design/references/asset-image-layout-and-purity.md#L51)、[白模](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/.agents/skills/visual-asset-prompt-design/references/asset-image-layout-and-purity.md#L184)|模板控制版式、数量、背景与方向。|四格、八格各自强写继承政策。衍生模式又拼固定段。保留基础板视觉条件，同版式差异免复述，跨版式明确目标变化。白模用“浅灰白哑光、平行投影”等可见结果。|
|[候选编译入口](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/.agents/skills/storyboard-director/scripts/production_compile.py#L152)、[字段表](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/.agents/skills/visual-asset-prompt-design/scripts/production_templates.py#L200)、[衍生拼接](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/.agents/skills/visual-asset-prompt-design/scripts/production_templates.py#L388)|现行编译要求 changes、composition 和分类字段，再把固定片段及字段逐项拼入正文。|相同版式未变的构图、机位、铭文无需凑字。真实变化才输出，必要机位与标记仍核。版式转换保留新增格位、观察位、人数和切面。|
|[正文结构](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/.agents/skills/visual-asset-prompt-design/scripts/production_templates.py#L235)、[登记核对](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/.agents/skills/visual-asset-prompt-design/scripts/production_templates.py#L404)、[来源递归](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/.agents/skills/storyboard-director/scripts/production_compile.py#L455)|按固定字面与顺序找槽，核实体、来源、版本、循环和部分几何。已登记稿直接读正本。|正向验证差异和来源，拒绝整段抄回、流程元话语与无实际变化。保留旧稿可读性，建议旧固定句仅作历史识别。不能指望重编模板自行刷新存量。|
|[入口比对](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/.agents/skills/storyboard-director/scripts/production_records.py#L1375)、[实际取用](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/.agents/skills/storyboard-director/scripts/production_project.py#L1110)、[现有测试](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/tests/test_n2d_assets.py#L47)|入口状态、几何、人物和道具可以结构核对。测试还锁定部分固定顺序。|不放松引用与状态验证。测试从强制复述改验基础、同版差异、转版新增内容。语义含义与必要性由逐图复核承担。|

未在这 68 张实际出现的 GROUP-3、PROP-4、SCENE-FUSED 只做规则审查。群像保留成员区分和规模变化，四视道具保留背面替换和特写，实景融合保留真实材质、光照、空间与人偶位置。不可按同版短稿一并去掉。静态特效走独立正文检查，重点核单一瞬间、依附位置和光影，不强套人物规则。

### 只读对照结果

阶段检查返回 OK，231 项 PASS。逐个抽取原正本 text 块，使用原登记行、图号、全量引用记录调用登记图检查。以下替换仅在内存中进行，未写回任何文件。

|试验|观察|含义|
|---|---|---|
|原始 68 份|68 份均返回 NEEDS_REVIEW|结构可解析，语义仍待复核。|
|仅去掉四格9份、八格2份各自的继承说明，保留纯白和棚光|11 份均报 studio 缺项|单改存量会被现有验收挡回。两种原句并不完全相同。|
|图18去掉湿泥，另一次额外写眼泪和大汗|两种均进入 NEEDS_REVIEW|现有检查没有区分临时附着与长期特征。|
|给8份同版衍生分别追加对应来源全文|8 份仍进入 NEEDS_REVIEW|证明该检查未拦住整篇追加。现存正文主要重复固定段，不能据此称8份都已全文照抄。|
|图3、21、30只保留末两行做结构探针|均报 view 缺项|当前仍要求固定前导。这一探针不代表末两行就是合格差异。|
|图43—67逐一移去与来源空场相同的几何行|25 份均能在来源中匹配该行，去掉后均进入 NEEDS_REVIEW|可在已绑定空场的前提下精简。此试验没有解决分镜入口不匹配。|

正文中“风格卡”11处目标，“不继承”41个目标，后者含30个白模材质与投影限制。不能按词全删，也不能把“无人物”“不裁鞋”“仅一盏灯”等确实约束画面的条件当成流程信息。

## 四、三个可直接比较的样例

以下是修订建议，未替换任何正式稿。来源说明和适用范围与模型正文分开。

### 图18 · 媚儿基础定妆

[剧本第10行](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/剧本材料-制作只读汇编.md#L10)明确裙角沾湿泥。第14行拂的是膝上的土，不能推断裙角已经干净。剧本没有规定泥点恰在右前且共两处。[现有清单](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/inventory.md#L15)保留山行情境即可。若为跨镜一致需要，可把右前两处记录为美术定位，写明起始、部位、程度、可见镜头和后续延续。没有消失证据时标待核，不自动洗掉，也不默认带遍60集。跛行、抱包、风沙扑脸、摔落分别跟随动作。以第1集第1场为起点检查关联镜头，特别回查图19和首次换场。单次可见优先在既有场镜状态中处理，跨多镜近景确需固定形状才另出剧情定妆。

**建议正文**

> 16:9 横版，纯白无缝背景（#FFFFFF），柔和均匀的中性棚光。真人写实，皮肤有自然纹理，发丝与布料质感清晰。横排四格，依次为面部特写、正面全身、严格90度侧面全身、背面全身。
>
> 同一名北宋十六岁少女，身形轻巧，窄肩微斜，近七头身。短鹅蛋脸，颊部略圆，下颌柔和。平直短眉，右眉尾稍高，杏眼，黑褐虹膜，鼻尖略翘，唇弓清楚。乌黑直发中分，耳后两束小髻用灰青窄布带扎牢，右鬓留一绺短发。浅杏交领短衫外穿灰青窄袖短褙子，米白窄缘，浅褐细褶长裙，白布袜、青灰软底布鞋。
>
> 首格清楚呈现眉眼与面部轮廓。后三格同一自然站姿，头顶和鞋底对齐，发型、颈肩与鞋底完整，五官随景别自然弱化。画面只呈现该人物及穿戴，无独立道具、文字、编号或水印。

如需另制泥污状态，图外绑定图18。变化正文可写“浅褐裙摆下缘沾上少量深褐湿泥，沿褶缝断续附着，边缘颜色略浅。”若采用右前两处的位置设计，再按裁定补入。图19是受其影响的补拍板，不能拿来充当泥污变体。

### 图21 · 去外袍

图外绑定图20。剧本[第135行](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/剧本材料-制作只读汇编.md#L135)给出解袍事件。新露出的裁剪、衣领与系结是有效差异。示例沿用现有造型设计。

> 脱去烟褐厚麻外袍，露出灰蓝道袍。右衽斜领压住白色内领，宽袖垂至腕下，灰布绦在左腰系扁结，下摆齐踝。画面中不留脱下的外袍。

### 图30和图31 · 同一文书的两个连续状态

依据[第214—220行](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/剧本材料-制作只读汇编.md#L214)。图30绑定图29，图31绑定图30，跳回图29会丢掉墨滴。

> 末行左下留白处新增一滴指甲盖大小的湿墨，中心近黑，边缘沿纸纤维洇开，与最近折痕留一线空隙。

> 沿三道折痕向内折成窄长纸叠，湿墨包在内层，纸背只透出极淡灰痕。纸叠横放，右端露出叠层厚度。

两段分别为图30和图31的模型正文。图35同理，内页合拢后只描述封面与书口。

## 五、全部目标逐图裁定

来源为查阅索引的来源图号，可能同时包含母图、空间及独立道具。基础指当前登记模式，图17、19仍需同人四格。站位行均适用“有匹配空场时不复写整段几何，按实际遮挡选择剖切”。空场与站位的投影、比例、地标、结构记录仍需一致。

### 场景

|原图及正文定位|模板及登记|来源图号|主处理|逐图判断与修复建议|
|---|---|---|---|---|
|[图1 · 永兴山道 · 黄昏母版](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/scenes.md#L20)|SCENE-MASTER · 基础|—|保留|黄昏是首个环境基准。保留东树西石、浅沟、平台及路宽。路面潮湿与裙角泥污分开。|
|[图2 · 永兴山道 · 黄昏五视图](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/scenes.md#L36)|SCENE-5 · 衍生|1|换视|只补五个可实现观察位。东沟看西壁、扁石看树根，反看时按视点校对左右，仍为西照。|
|[图3 · 永兴山道 · 黑风前夜色](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/scenes.md#L58)|SCENE-MASTER · 衍生|1|短改|删“场景母版”及通用重述。西侧余晖消失，东南月光照树根、影向西北，维持黑风出现前的空路。|
|[图4 · 幽宫门前 · 紫灯夜阶母版](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/scenes.md#L77)|SCENE-MASTER · 基础|—|保留|两坊、七级阶、六座灯是空间锚点。座灯与图27手灯分开，关门后暗下为事件。|
|[图5 · 幽宫门前 · 紫灯夜阶五视图](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/scenes.md#L93)|SCENE-5 · 衍生|4|换视|补反向台阶关系及两坊遮挡，核六灯位置，不加侍女和移动手灯。|
|[图6 · 淑景园外景 · 月夜母版](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/scenes.md#L117)|SCENE-MASTER · 基础|—|保留|月夜内庭，亭、假山、卧石、两房门及园门视线构成定位依据。落地人物留在图52。|
|[图7 · 淑景园外景 · 月夜五视图](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/scenes.md#L133)|SCENE-5 · 衍生|6|换视|补从园门与北廊反看等视角，保持西书房东后房及月向，不在空景写入探息动作。|
|[图8 · 园中书房 · 书房夜灯母版](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/scenes.md#L157)|SCENE-MASTER · 基础|—|保留|北案西灯、东榻、侧门和中央通道为夜景基准。文书墨迹不固定在桌面。|
|[图9 · 园中书房 · 书房夜灯五视图](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/scenes.md#L173)|SCENE-5 · 衍生|8|换视|保留五视角和案西光源的遮挡关系，避免反打后灯随画面左右移动。|
|[图10 · 园中书房 · 清晨窗外高墙](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/scenes.md#L195)|SCENE-MASTER · 衍生|8|短改|只交清晨散射光、西窗可见墙角、油灯熄灭及实际变化的观察位。和图11区分。|
|[图11 · 园中书房 · 日间会客](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/scenes.md#L212)|SCENE-MASTER · 衍生|8|短改|只交南门敞开、廊下反光、案下阴影与会客通路构图。人员另见图65—67。|
|[图12 · 后房 · 留灯夜间母版](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/scenes.md#L231)|SCENE-MASTER · 基础|—|保留|榻头几灯作为放妥后的夜间基准。图59放灯前须移走同一盏的原位占位。|
|[图13 · 后房 · 留灯夜间五视图](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/scenes.md#L247)|SCENE-5 · 衍生|12|换视|补灯几及侧门各向可见关系，五格同一时刻，不额外加第二盏灯。|
|[图14 · 后房 · 清晨门缝](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/scenes.md#L269)|SCENE-MASTER · 衍生|12|短改|东窗晨光、门开一线、园门视线，灯芯暗而盏仍在。关联图32的点亮状态需另核。|
|[图15 · 雷府厅堂 · 日间母版](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/scenes.md#L288)|SCENE-MASTER · 基础|—|保留|厅堂日光、主客席与茶案保留。与园中书房分场，厅堂茶盏用图36。|

### 人物（含图68）

|原图及正文定位|模板及登记|来源图号|主处理|逐图判断与修复建议|
|---|---|---|---|---|
|[图16 · 圣姑 · 山行四格身份母版](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/characters/protagonists.md#L20)|CHAR-4 · 基础|—|净稿|保留低髻木簪、茶褐衫与松绿裙。袖鞋轻磨毛仅在长期穿用设定下保留。山行放用途栏，“不披羽氅”可省。|
|[图17 · 圣姑 · 眉眼与手部八格](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/characters/protagonists.md#L35)|CHAR-8 · 基础|16|净稿|图16的八格补拍，保留木簪、眉峰、手背及指节。保留新增五处细节的分配，不重复三身造型说明。|
|[图18 · 媚儿 · 山行四格身份母版](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/characters/protagonists.md#L52)|CHAR-4 · 基础|—|净稿|确定移出“裙角右前留两处暗色湿泥”。保留短眉、右鬓短发、灰青褙子、浅褐裙。删时点式完好描述，常态耳形正写。|
|[图19 · 媚儿 · 眉眼与手部八格](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/characters/protagonists.md#L67)|CHAR-8 · 基础|18|净稿|图18的八格补拍。保留眉尾、发带结、指节和领缘。“手腕干净无伤”收为自然腕部细节，复核来源图无泥。|
|[图20 · 张鸾 · 园中外袍四格身份母版](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/characters/recurring-supporting.md#L20)|CHAR-4 · 基础|—|净稿|烟褐外袍与灰蓝道袍是可复用的层次。解袍、裹人和抱起不进定妆。|
|[图21 · 张鸾 · 去外袍道装四格](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/characters/recurring-supporting.md#L35)|CHAR-4 · 衍生|20|短改|仅去烟褐外袍，补新露出的内领、宽袖、腰结及下摆。删脸、髭、发髻、白底和四格整段复述。|
|[图22 · 雷允恭 · 府内常服四格身份母版](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/characters/recurring-supporting.md#L53)|CHAR-4 · 基础|—|净稿|保留常服、头脸体态。府内仅作适用范围，仪仗、名册与行礼动作留图外。|
|[图23 · 力士甲 · 唐甲四格身份母版](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/characters/episodic-characters.md#L20)|CHAR-4 · 基础|—|净稿|保留甲本人辨识点和唐甲穿法。与乙共享制式，甲的抓握和入风状态不固定。|
|[图24 · 力士乙 · 唐甲四格身份母版](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/characters/episodic-characters.md#L37)|CHAR-4 · 基础|—|净稿|独立核乙与甲的脸型、体态差异。同甲制不构成甲的换装版，不从甲复制面貌。|
|[图25 · 侍女 · 唐宫四格身份母版](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/characters/episodic-characters.md#L54)|CHAR-4 · 基础|—|净稿|保留唐宫服制和发型，手灯独立。拦阶方向与提灯高度见图48、49。|
|[图68 · 雷府随从 · 四格服制母版](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/characters/extras.md#L20)|CHAR-4 · 基础|—|净稿|单人服制样本，保留黑巾、灰褐袍与靴。两随从共衣制不共脸，单人板不自动扩为群像板。|

### 道具

|原图及正文定位|模板及登记|来源图号|主处理|逐图判断与修复建议|
|---|---|---|---|---|
|[图26 · 蓝布包袱 · 束紧单件](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/props.md#L20)|PROP-1 · 基础|—|核证|束紧、包结、手缝边可复用。首场未明示底部干土，查长期做旧依据，否则移出。干粮不可见，滚落另记。|
|[图27 · 侍女手灯 · 提灯点亮](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/props.md#L40)|PROP-1 · 基础|—|保留|手提灯点亮态可作为目标。保持与石阶座灯形制区分，换手或抬高不另出图。|
|[图28 · 汤碗 · 盛汤单件](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/props.md#L60)|PROP-1 · 基础|—|保留|碗身及盛汤初态留存。汤量与热气只随实际时点，端持、放几由镜头控制。|
|[图29 · 求封文书 · 展卷未落墨](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/props.md#L80)|PROP-1 · 基础|—|保留|已有竖行和折痕，未落墨指尚无新增墨滴。建议标题表意为“展卷未滴墨”，避免误画空白。|
|[图30 · 求封文书 · 展卷墨洇](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/props.md#L98)|PROP-1 · 衍生|29|短改|仅在末行留白处新增一滴带纤维洇边的湿墨。左下及大小为美术定位，沿用原字行，不重写机位背景。|
|[图31 · 求封文书 · 折起入袖前](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/props.md#L116)|PROP-1 · 衍生|30|短改|承图30沿折痕内折，墨迹包入，纸背淡透，侧见叠层。移除信息密度要求及展开页构图。|
|[图32 · 后房留灯 · 榻边点灯](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/props.md#L136)|PROP-1 · 基础|—|核证 · **暂停复制**|器形、烟痕保留，短焰限夜用。第三集清晨按图14查是否只需熄灯外形，核清用途再决定声明或引用。|
|[图33 · 园中茶盏 · 园中凉茶](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/props.md#L156)|PROP-1 · 基础|—|保留|浅口青瓷与凉茶适用清晨。几面至双手由图62、63及衔接动作表示。|
|[图34 · 选妃名册 · 翻开内页](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/props.md#L176)|PROP-1 · 基础|—|保留|翻开内页及淡朱竖栏作基准。合册后再次翻阅有剧本依据，跨场核重新打开的时点。|
|[图35 · 选妃名册 · 合册](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/props.md#L194)|PROP-1 · 衍生|34|短改|两页合拢，仅见深青素封面与纸边。删“保持原有纸面信息密度”，防止内页字栏跑到封面。|
|[图36 · 厅堂茶盏 · 雷府客茶](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/props.md#L214)|PROP-1 · 基础|—|保留|深腹黑褐釉与图33为不同器物。厅堂客茶只在相应场次使用。|

### 静态特效及空场白模

|原图及正文定位|模板及登记|来源图号|主处理|逐图判断与修复建议|
|---|---|---|---|---|
|[图37 · 黑风 · 夜风遮蔽瞬间](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/static-vfx.md#L20)|无固定模板 · 基础|—|保留|单一遮蔽瞬间，附着树根与地面，砂叶透光可见。时间发展不写入静帧，核图3月向。|
|[图38 · 永兴山道 · 几何空场](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/white-blocks.md#L24)|WHITE-EMPTY · 衍生|1、2|转白|由山道实景转正交白模。保留树根、扁石与通路，明确实际剖切，去材质继承说明。|
|[图39 · 幽宫门前 · 几何空场](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/white-blocks.md#L44)|WHITE-EMPTY · 衍生|4、5|转白|保留七阶、两坊、六处座灯体块。白模中“紫纱”改成灯罩轮廓，核悬枝有无依据。|
|[图40 · 淑景园外景 · 几何空场](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/white-blocks.md#L64)|WHITE-EMPTY · 衍生|6、7|转白|保留亭、卧石、双门与视线空隙，去实景颜色光效。作为图52—55空间依据。|
|[图41 · 园中书房 · 几何空场](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/white-blocks.md#L84)|WHITE-EMPTY · 衍生|8、9|转白|保留案、榻、侧门、中央通道及家具高差。不可随图60、61错误入口改成后房。|
|[图42 · 后房 · 几何空场](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/white-blocks.md#L104)|WHITE-EMPTY · 衍生|12、13|转白|保留矮榻、东几、南门和侧门。灯为可移动物，原位占用随图59、62、63分别核对。|

### 站位白模 · 山道、幽宫和园林

|原图及正文定位|模板及登记|来源图号|主处理|逐图判断与修复建议|
|---|---|---|---|---|
|[图43 · 永兴山道 · 回望](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/white-blocks.md#L122)|WHITE-BLOCK · 衍生|38、1、26|站位|两人。平台南缘回望与南弯跛行，包在双手胸前。跛行不写入图18。|
|[图44 · 永兴山道 · 等勾](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/white-blocks.md#L141)|WHITE-BLOCK · 衍生|38、1、26|站位|扁石与树根之间核两人小指距离、左右手和包在左臂的位置，保留尚未相勾的间隙。|
|[图45 · 永兴山道 · 护身](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/white-blocks.md#L160)|WHITE-BLOCK · 衍生|38、1、26|站位|四人。力士未显用北折口及前后遮挡定位，勿把“隐于风”画成实体风团或删掉人偶。|
|[图46 · 永兴山道 · 擦发前](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/white-blocks.md#L179)|WHITE-BLOCK · 衍生|38、1、26|站位|四人。扣臂前保留手到臂的距离与母女手位，定格在一个瞬间。|
|[图47 · 永兴山道 · 失衡](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/white-blocks.md#L198)|WHITE-BLOCK · 衍生|38、1、26|站位 · **暂停复制**|一人仰身抓空，包在左肘将松未落。核三人离开、包脱手和重抱的实际边界。|
|[图48 · 幽宫门前 · 落阶](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/white-blocks.md#L217)|WHITE-BLOCK · 衍生|39、4、27|站位|两人分处七级和五级，手灯在侍女右膝外，阶沿灯不随动。|
|[图49 · 幽宫门前 · 停指](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/white-blocks.md#L236)|WHITE-BLOCK · 衍生|39、4、27|站位|两人分处六级和五级，手灯抬到胸下，指尖朝灯罩，勿沿用图48手位。|
|[图50 · 永兴山道 · 追风](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/white-blocks.md#L255)|WHITE-BLOCK · 衍生|38、1、26|站位|单人树南前倾，包回到双手胸前。核滚落后已重抱。|
|[图51 · 永兴山道 · 扣树](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/white-blocks.md#L274)|WHITE-BLOCK · 衍生|38、1、26|站位|双手环树，包夹在躯干与树干之间。修“胸腹胸”重字，核手已无法持包。|
|[图52 · 淑景园外景 · 落草](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/white-blocks.md#L293)|WHITE-BLOCK · 衍生|40、6、26|站位 · **暂停复制**|卧石西侧落草前，包压胸口。需先解决从山道转入园林的入口切换。|
|[图53 · 淑景园外景 · 听风](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/white-blocks.md#L312)|WHITE-BLOCK · 衍生|40、6|站位|单人亭东北角，视线向月，明确无独立道具。核踱步当刻脚位。|
|[图54 · 淑景园外景 · 探息](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/white-blocks.md#L331)|WHITE-BLOCK · 衍生|40、6、26|站位 · **暂停复制**|卧石旁探息，明确鼻下指距。把“额下胸前”拆成额头、包面与双臂可同时成立的接触关系。|
|[图55 · 淑景园外景 · 托起前](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/white-blocks.md#L350)|WHITE-BLOCK · 衍生|40、6、26|站位 · **暂停复制**|核解袍前后及伏草者、包的位置。区分蹲姿解袍、裹住、抱起三个时点。|

### 站位白模 · 书房和后房

|原图及正文定位|模板及登记|来源图号|主处理|逐图判断与修复建议|
|---|---|---|---|---|
|[图56 · 园中书房 · 醒转](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/white-blocks.md#L369)|WHITE-BLOCK · 衍生|41、8、26、28、29|站位|两人，侧卧者与端碗者各自定位，包在榻内，文书在案。醒后摸包另属动作。|
|[图57 · 园中书房 · 手停](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/white-blocks.md#L388)|WHITE-BLOCK · 衍生|41、8、26、28、29|站位 · **暂停复制**|倚坐抱包、指悬停、汤碗已上几。先核从侧卧至坐起的事件。|
|[图58 · 园中书房 · 掀被](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/white-blocks.md#L407)|WHITE-BLOCK · 衍生|41、8、26、28、29|站位|包在左臂膝上尚未放下，汤碗在小几。固定接触面并核俯身与膝部距离。|
|[图59 · 后房 · 安顿](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/white-blocks.md#L426)|WHITE-BLOCK · 衍生|42、12、26、32|站位|右手持灯靠近几面，应明确几面原灯位空出，全图只一盏后房灯。核与图42的覆盖关系。|
|[图60 · 园中书房 · 回案](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/white-blocks.md#L445)|WHITE-BLOCK · 衍生|41、8、29、28|站位 · **暂停复制**|从侧门回案，文书仍卷起，图29为展开态。核转房及展开时点，沿用纸张身份。|
|[图61 · 园中书房 · 悬笔](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/white-blocks.md#L464)|WHITE-BLOCK · 衍生|41、8、29、28|站位 · **暂停复制**|案后右手悬笔，纸展平无新增墨滴。滴墨前用图29，勿提前带入图30。|
|[图62 · 后房 · 守候](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/white-blocks.md#L483)|WHITE-BLOCK · 衍生|42、12、26、32、33|站位|坐起抱包，茶仍在几上，灯具在几角。晨光下核灯芯已暗，勿照搬图32火焰。|
|[图63 · 后房 · 望门](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/white-blocks.md#L502)|WHITE-BLOCK · 衍生|42、12、26、32、33|站位 · **暂停复制**|双手端盏至腰高，包留榻头。核放包、取茶、迈步次序与门缝视线。|
|[图64 · 园中书房 · 藏纸](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/white-blocks.md#L521)|WHITE-BLOCK · 衍生|41、8、31、33|站位|文书折角露左袖口，茶在媚儿手中。只露纸角，不露内层墨面，核进入方向。|
|[图65 · 园中书房 · 进见](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/white-blocks.md#L540)|WHITE-BLOCK · 衍生|41、8、34|站位|五人。两随从分门东西，用深浅青分开。核名册在手及两人共用服制的对应。|
|[图66 · 园中书房 · 抢步](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/white-blocks.md#L559)|WHITE-BLOCK · 衍生|41、8、34|站位|五人。保留跨步前的位置及案旁倾身差异，若与图65同态则复用，先核手与足。|
|[图67 · 园中书房 · 留袖](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/制作/狐女永儿/P10-assets/main/white-blocks.md#L578)|WHITE-BLOCK · 衍生|41、8、34|站位 · **暂停复制**|两人留袖，右手捏袖、名册留案。先核雷允恭及两随从离场与放册时点。|

## 六、独立核查的10个暂停复制目标

图32为用途冲突。其余九张按镜头起点、原始阶段列表和 0 毫秒调用原入口推算，再同站位登记对照。以下为可复现差异的代表字段。不能据此直接裁决哪一侧正确，也不能靠改提示词解除限制。

|图号|位置|现有推算或声明|目标或实际使用|修复前要核的事实|
|---|---|---|---|---|
|32|SC003001|用途仅第二集，画面为点燃|第三集仍引用，图14灯暗|看是否只需器形。确认复用才补范围，错误引用则修来源，不自动点亮。|
|47|SC001002-SH0010|仍含圣姑、两力士和抓襟的媚儿|媚儿独自仰身抓空|被卷离场和包袱脱手的先后。|
|52|SC001004-SH0006|图1山道，双手环树|图6园林，侧背将触草|跨空间切换和落点生效的镜头。|
|54|SC002001-SH0003|张鸾一人在亭角|张鸾已蹲下，另有媚儿与包|发现、靠近、探息边界。|
|55|SC002001-SH0005|仍为亭角单人|两人及包，张鸾解袍|解袍与托起前的入口。|
|57|SC002002-SH0007|媚儿侧卧，望榻侧|倚坐，望张鸾|起身、放碗、手停的时点。|
|60|SC002004-SH0004|图12后房，仍在几前|图8书房，侧门跨入|转房重置和案上卷纸状态。|
|61|SC002004-SH0006|图12后房|图8书房，已坐案后|先解决转房，再核展卷、悬笔和滴墨次序。|
|63|SC003001-SH0003|坐起，茶在东几|迈步，双手端盏|放包、取茶、走向门边。|
|67|SC003004-SH0009|雷允恭和随从在，名册在手|仅媚儿张鸾，名册留案|离场、放册、捏袖及松手边界。|

其中几何不符为图52、60、61，入口状态不符为图47、54、55、57、63、67。图59的一灯两处属于另发现的文本歧义，未列入原10项。图34、35也须注意[第282行合册和第293行再次翻阅](https://github.com/dehuadong/novel-to-drama/blob/89785e64851b9ac8daadf4d4ca2d796cea67671b/剧本材料-制作只读汇编.md#L282)分属不同场次，不能根据上场合册就删除下场翻页。

## 七、最小实施与存量恢复建议

1. **先收敛现用规则。** 改人物方法、场景道具状态说明、固定模板、衍生范例、交付判据这五处。入口只需补定妆判断的调用位置，已有路由有效则不改。白模细则、风格库、总控登记结构先复用。以现有模板解析与编译脚本为主，候选入口仅在必须调整字段选择时动。复用现有测试，避免新增独立系统。
2. **同批验证新旧兼容。** 在内存或隔离副本先跑图18、19、21、3、30、31、35、43与图37对照。新稿不得再注入继承说明，老版本按旧模板只读回看并显示待修。不能放宽为任意非空短文。按来源实体、版本、版式和变化内容判定。机械可核整篇重复、空泛差异、残留字段、错误来源。长期磨损、临时污渍、必要遮挡和变化是否可见须人工判断。
3. **修正本后刷新查阅。** 先改人物合稿图16—20、22—25、68，再由图20派生图21。场景图3、10、11、14与图30→31、35按源修订。图26、32仅在证据明确后动。修正文时保留原图号与实体 ID，保留旧版历史，按现有版本机制生成新修订与摘要。若改标题，同步清单、定位器和记录。合稿摘要变化时复核同文件其他图及下游引用，不把未改图误判为新设计。不得在查阅卡手改正文。
4. **白模单独验证。** 先看图38—42空间转换，再选图43和图59试读。无来源图时不得把删除坐标后的短稿当作独立可执行稿。图43—67逐张核空场、人数、色标、朝向、持物、接触、剖切及新旧位置。保留记录内完整几何。9项入口冲突待原场镜依据裁定，保留停用状态。此项不恢复 #1193。
5. **复验与恢复。** 用正式来源重建受影响查阅产物并比对现有81份的文件清单与实际差异，核 MD 正文、JSON 路径及摘要、HTML 复制一致。重跑单图、前三集 P10、来源追溯、受影响分镜只读比对，再从干净会话按图18→19、20→21、29→30→31和42→59恢复。未经单独核销，10项暂停不得减少。保留 planned、待审与原阶段，不升级验收，不进入 P12。

### 验收时至少覆盖的反例

|输入或操作|预期|
|---|---|
|基础人物写新鲜湿泥、风沙、刚流泪，或改成同义说法|退回状态归属复核。长期旧疤、旧补丁、有依据的磨边允许保留。|
|图18只删继承说明，仍为白底棚光|新版通过视觉条件核查。改变白底或照明则需退回，避免一并取消有效要求。|
|母版未绑定、错人、错误修订、循环引用、只有“同上”|待绑定或拒绝，不能冒充可执行差异。|
|图21重贴图20全文，或把同一脸型发型换词重写|整段复制机械拦截。同义复述由对读复核。只写去袍与露出部位可过。|
|图19缺细节格、图2缺反向视角、站位漏人、实景融合误用白模表面|即使有母图仍须退回，不能用精简理由删除新增任务。|
|图31露出正面整页，图35封面带内页字栏，图59手与几面各一盏|按可见表面和物件唯一性退回。|
|图43去重后保持空间，图52错误场景仍在|图43可进入专业复核，图52仍须暂停。|
|从旧版本恢复并生成查阅页|能看历史，当前正文不混旧句，原始图号、来源、限制和验收事实可追。|

**本次边界**　只提交分析和修复建议。没有批准新图、覆盖正本、修改代码、创建工单、恢复 #1193 或启动 P12。

