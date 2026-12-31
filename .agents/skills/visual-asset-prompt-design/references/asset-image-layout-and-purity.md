# 视觉资产图像版式与纯净度规范

<!-- N2D-SKILL-REF: P10 | topic: asset-image-layout-and-purity -->


## N2D-P10-M03｜模板选型与纯净纪律


本文件是唯一完整模板库。先继承用户确认的视觉风格，再按资产对象与制作需要确定适用模板，锁定版式、格位、背景和纯净纪律，填入资产事实与适用风格。人物身份母版默认采用四格；八格仅作为按需追加的造型/人物特征细节板，不能替代四格。两者不是互斥选型。模板不默认真人写实。**人物四格身份母版、八格细节板及人物资产变体统一固定纯白无缝背景（#FFFFFF）和均匀中性棚拍照明**，不随剧情、风格卡或参考图背景漂移；背景颜色不是项目选型或运行时变量。八格右侧五个细节位采用本文件固定内容，不再要求选择内部排版。模板不包含音色波形或音色标签；声音档案按需外置。道具固有铭文可保留，管理标签默认图外；五格格位图外说明。

以下骨架仅供内部组织设计，不得原样复制或作为模板文字投喂。〔〕为内部变量，出稿须替换或删除。每条正文一个图像目标，无模板名称/ID、模板骨架、内部ID、锚点、流程、剧情解释或未决选择。首次创建的基准图提取必要视觉事实；基于已有母版的变体图只引用母版并写变化项，不重复母版已有事实，在正文外登记依赖。计划引用不冒充实际挂载。无图不阻断文字设计。若拼板不能维持一致性，按相同事实拆独立视图，不接受错脸、错格或空间漂移。

基础与换版按目标模板输出固定视觉条件。同版且来源有效，只写实际差异，固定画面条件由已核母图承载。未变视图不重复输出。模板固定项只用于内部编译。正文写模型须执行的构图与画面要求。人物身份、造型、状态为变量，背景、格数、画幅、观察方向与均匀照明不随剧情改变。换装不改身份基准；不同年龄、肉身或持续状态分别出稿。

### 人物板固定项与编译规则

先按风格保留媒介、形体、发丝或线条、材质与成像质感。柔和均匀中性光呈现面部及服装固有色，避免硬阴影；非真人媒介用等效均匀明暗，不强制摄影棚或真人皮肤。不引入剧情光、烟雾、运动、特效过程或肖像式裁切。四格、八格及人物变体统一纯白无缝背景（#FFFFFF）和均匀中性棚拍照明。背景、照明及八格排布无需询问。声音档案默认图外，不用声纹图替代音频。用户另选带底栏版本时单独明确版式及文字规则，不混入无字版。

### 静态特效

一个明确静态目标，写可见形态、颜色、亮度、透明度、边缘、空间范围、作用对象和环境反馈。按实际状态确定构图与风格，不强制宫格，不加入施法过程、镜头运动或新增能力。人物动作与动态变化归 `storyboard-development`/`shot-prompt-design`。

### 出稿核对

删除图号接线、卡号、版本、继承政策、审核过程与待办，保留画面实际需要的否定限制、合法实物编号和文字。以能否直接指导画面判断，不能整批删除否定句或数字。只给实际写入正文的风格译文提供证据，既有视觉条件回查来源。

核对选型、画幅、格数、背景、主体数量、身份、空间、光源、状态、纯净度及独立复制；设计补充在资产记录中标识。无实际图像仅做文本验证。

## N2D-P10-TPL-CHAR-8｜人物八格细节板

八格须接同一人物四格。八格右侧五格固定，造型只写变化，背景与照明不随参考。

```text
@layout 1
@fixed view 生成一张3:2横版八格人物造型与细节参考板。全图仅八格，左侧约58%宽度为三个并排完整全身视图，右侧约42%宽度为五个局部特写。
@fixed studio 全图固定纯白无缝背景（#FFFFFF），采用统一、均匀的中性棚拍照明。
@base target 〔只写本次新增或变化的造型/细节目标及已选视觉风格中未被母版承载的部分〕。
@derive inherit 局部特写与全身视图呈现同一人的穿戴。
@fixed full 保持所附人物的身份特征与体态。左侧①正面全身、②严格90度侧面全身、③背面全身；头顶至鞋底完整入画，三个视图之间变化一致。
@fixed details 右侧固定排布五个局部特写：④前襟以上正面清晰面部特写，⑤发型轮廓与发质细节，⑥眼眸与眉眼微距，⑦双手与指节细节，⑧领口、配饰及衣料肌理细节。五格分别呈现对应部位，均来自同一人物及本次造型。三个全身视图尺度一致、头顶及鞋底基准对齐，局部特写不替换任何全身格。
@fixed exclusions 仅呈现人物及身上穿戴配饰，不手持或陈列独立道具，不出现其他人物、剧情背景、额外格子、重复全身视图、裁头裁鞋、文字、编号、水印或UI。
@order base view studio target full details exclusions
@order derivative view studio inherit full details exclusions
```

## N2D-P10-TPL-CHAR-4｜人物四格身份母版

四格核同一人的四个方向与尺度。①从眉眼、鼻唇和可辨细节认人。②看肩宽、头身比例和衣长。③看头颈轮廓、发束和衣层厚度。④看后发、衣背与鞋跟。核发束高度、领口和衣摆在转向后仍能对应。四格单脸规则仅用于四格。换装保持身份、背景和照明。

```text
@layout 1
@fixed view 生成一张16:9横版四格人物身份参考板，全图仅四格横向并排：①面部特写、②正面全身、③严格90度侧面全身、④背面全身。
@fixed studio 背景固定为纯白无缝背景（#FFFFFF），采用柔和、均匀的中性棚拍照明。
@base style 〔已选视觉风格〕，服装固有色清楚，〔适用媒介的静态材质表现〕。
@base identity 同一名〔年龄、性别、身份可见特征、体态及头身比例〕，〔完整面部结构及识别点〕，〔发型发质〕，〔服装层次、材质、颜色、鞋袜及穿戴配饰〕。
@derive inherit 四格为同一人的同一造型。
@fixed face ①头部近景，清楚表现五官与皮肤质感；②③④为同一自然站姿的三个观察方向，头顶至鞋底完整入画，头型发型颈肩完整，正侧面不刻画清晰五官，背面自然不见脸。三个全身格尺度一致、头顶及鞋底基准对齐，充分利用纵向空间，不裁头裁鞋；弱化五官细节通过自然景别与简化表现实现，不遮挡、抹除头部或制造无脸怪异效果。
@fixed exclusions 不增加独立主图、第五格、其他人物、独立道具或剧情背景，不出现像素块、遮挡条、文字、编号、水印或UI。
@order base view studio style identity face exclusions
@order derivative view studio inherit face exclusions
```

## N2D-P10-TPL-SCENE-MASTER｜场景母版

超宽版仅按 N2D-P10-M04 判定。编译 values 和图记录同填 scene_frame 对象，含成片 aspect_ratio、environment=indoor、size=medium 或 large、lateral_route=true、supports_wide=true 和非空 capability_evidence。通过后仅把首句固定比例改为 21:9。常规版省略该对象。

**场景模板编译规则**：按 `scene-prop-vfx-assets.md` N2D-P10-M04 定单幅空间和可实现机位，按 `image-prompt-delivery.md` N2D-P10-M07 核参考、计划和差异稿。普通单空间仅做母版且未触发白模时，不调用 N2D-P10-M08。制作五宫格、涉及复杂空间或触发白模时，必须按 `asset-sheets-and-isometric-blocking.md` N2D-P10-M08 核对轴线与机位。

```text
@layout 1
@fixed view 生成一张16:9横版单幅无人场景母版，不分格。
@derive target-view 生成一张16:9横版单幅无人场景图，不分格。
@base style 〔选定视觉风格的完整成像描述〕。
@base space 〔时代、地域、空间用途及建筑/自然环境特征〕。〔空间尺度、固定方向、边界、入口、垂直层级〕。〔固定陈设或地标的具体数量、方位及相互关系，通行空间〕。〔建筑、地面、墙体、屋顶或自然地貌的材质、色彩、工艺和使用痕迹〕。
@base camera 从〔具体可实现的观察位置〕朝〔固定方向或地标〕拍摄宽阔全景，展现〔主要空间及纵深〕。〔按空间类型展开实际可见结构：室内保留完整墙顶，室外保留建筑与地形关系，自然街巷保留道路与地标轴；只保留适用描述〕。
@base light 〔时段、主光源位置及入射方向、环境反射、阴影、空气介质与当前状态〕。统一〔项目光影和色彩基调〕。
@derive inherit 固定地标之间的方位和距离一致。
@fixed geometry 机位须在实际空间内可实现，空间比例自然、材质清晰，保留真实遮挡，不为展示盲区而改变空间结构。
@fixed exclusions 纯场景空镜，不出现人物、人影、动物、机位标记、站位标记、分格、剖面沙盘、文字、水印或UI。
@order base view style space camera light geometry exclusions
@order derivative target-view inherit geometry exclusions
```

## N2D-P10-TPL-SCENE-5｜场景五宫格

**场景模板编译规则**：按 `scene-prop-vfx-assets.md` N2D-P10-M04 定事实，按 `image-prompt-delivery.md` N2D-P10-M07 核参考、计划和差异稿。按 `asset-sheets-and-isometric-blocking.md` N2D-P10-M08 核轴线。逐格写机位、方向、可见范围及遮挡，反打重算投影，不虚构盲区。未确认图面标注用图外对照。

```text
@layout 1
@fixed view 生成一张16:9横版五宫格场景拼接图，全图仅5格。左侧约2/3宽度为一幅高角全景，右侧约1/3宽度纵向排列四个等高小格，依次为正面、背面、左侧、右侧。无黑边、无额外留白，画面填满各区域。
@base style 〔完整视觉风格〕。
@base space 〔时代、地域、空间类型、完整空间事实：尺度、固定方向、边界、入口、层级、地标与固定陈设数量位置、材质及当前状态〕。
@base high 左侧第1格：〔按空间类型填写真实高角全景的机位、朝向、可见范围与地标关系〕。
@base front 右侧第2格：〔正向机位位置、观察方向、前中后景地标及遮挡关系〕。
@base rear 右侧第3格：〔反向实际机位、回望方向、前中后景地标及遮挡关系〕。
@base left 右侧第4格：〔依据固定主轴的左侧观察机位、方向、可见地标及遮挡关系〕。
@base right 右侧第5格：〔依据固定主轴的右侧观察机位、方向、可见地标及遮挡关系〕。
@base light 统一〔时段、世界坐标主光源、色彩、阴影及空气介质〕。
@base marking 〔选定图面标注规则〕。
@derive inherit 沿用所附场景的空间拓扑、地标和未指定改变的材质与状态，按本次五个机位和光源重绘。
@fixed geometry 五格为同一空间的不同观察方向，建筑结构、地标数量、固定物位置、材质和状态一致，四向视图可与高角全景及共同空间事实交叉定位。各格透视与遮挡符合实际观察位置，不为展示盲区移动地标。
@fixed lighting 同一物理光源的位置、照亮区域及阴影方向在空间中一致，随观察方向改变画面投影，不随摄影机移动。各格不强制相同画面左右亮暗关系。
@fixed exclusions 纯无人场景，不出现人物、人影、动物、额外格子、重复视角、镜像翻转、任意增删移位、剖面沙盘、水印或UI。
@order base view style space high front rear left right light geometry lighting exclusions marking
@order derivative view inherit geometry lighting exclusions
```

## N2D-P10-TPL-SCENE-FUSED｜实景轴测站位图

**场景模板编译规则**。按 N2D-P10-M04 和 N2D-P10-M08 核真实表面与可替换色标。来源在图外按固定图号列职责。室内写顶墙恢复，室外写天空与地形。每人写载体、颜色、双地标、姿态、身向、头向、视线、间距、遮挡和持物。

```text
@layout 1
@fixed view 生成一张16:9横版单幅实景等轴测站位图，约45度斜俯视，正交平行投影。
@fixed geometry 保留同一空间真实建筑、家具和道具的材质、比例与光向，仅用无五官、无服饰细节且正背可辨的彩色人偶标记初始站位。
@base space 空间依据与边界：〔固定地标与可见范围〕。真实材质与光照：〔材质、时段与光向〕。空间恢复：〔顶材与墙高或天空与地形〕。
@base people 总人数：〔人数〕。区域分布：〔各区人数〕。人物对应与站位：〔逐人可替换色标及完整初态〕。实物位置：〔道具归属或落点〕。
@derive inherit 同一时刻，陈设、人物与建筑共享实景光照。
@fixed exclusions 不绘文字、箭头、轨迹、残影、重复人偶或多余道具。
@order base view geometry space people exclusions
@order derivative view geometry inherit exclusions
```

## N2D-P10-TPL-PROP-1｜单体道具

**道具模板编译规则**：按 `scene-prop-vfx-assets.md` N2D-P10-M05 核实体，按结构和信息面选单幅。同款共用外观不合并实例。按 `image-prompt-delivery.md` N2D-P10-M07 接线、编译差异。互斥状态分稿，固定背景与均匀中性光，仅留必要固有铭文，管理标签在图外。

```text
@layout 1
@fixed view 生成一张16:9横版单幅单体道具设定图，不分格。
@base style 〔完整视觉风格〕。
@base object 唯一一件〔道具名、时代地域及用途对应的可见形态〕，〔尺寸比例〕，〔轮廓、部件结构及连接〕，〔材质、工艺、纹样、颜色、使用痕迹〕，当前为〔明确状态及残损范围〕。
@base background 背景选用〔选定固定中性背景〕。
@base camera 采用〔水平平拍或轻微俯视的一个确定机位〕。
@derive inherit 完整呈现物体轮廓和可见结构。
@fixed studio 纯净无接缝中性背景，柔和均匀中性照明，固有色、结构与材质清晰可辨。
@fixed framing 完整居中展示该物体，边缘不裁切，保留自然接触阴影或合理独立展示方式。
@fixed exclusions 仅此一件物体，不出现其他道具、人物、人手、肢体、剪影、倒影中的人、手持展示、额外视角、拼格、水印或UI。
@base marking 〔选定标注规则〕。
@order base view style object background studio camera framing exclusions marking
@order derivative view inherit studio framing exclusions
```

## N2D-P10-TPL-PROP-4｜复杂道具

**道具模板编译规则**：按 `scene-prop-vfx-assets.md` N2D-P10-M05 核多视角必要性。四格同体同态，组合按实数保留成员。关键背面替换一个格位，保留正面、特写。固定背景与均匀中性光，仅留必要固有铭文，管理标签在图外。按 `image-prompt-delivery.md` N2D-P10-M07 接线、编译差异。

```text
@layout 1
@fixed view 生成一张16:9横版道具四格设定图，固定2×2四个等大格，全图恰好4格。
@base style 〔完整视觉风格〕，统一〔选定固定中性背景〕。
@base object 同一件〔道具名、时代用途、尺寸比例、轮廓、结构、材质工艺、色彩纹样、磨损、当前状态〕。
@derive inherit 四个视图的结构、比例和材质一致。
@fixed studio 纯净无接缝中性背景，柔和均匀中性照明。
@fixed front 左上：正面完整视图。
@choice side 右上 45度侧向完整视图。
@choice top 左下 顶部俯视。
@back 背面完整视图。
@base detail 右下：〔关键结构或纹样特写〕。〔若关键叙事信息在背面，将一个非必要格明确替换为背面完整视图；最终只保留确定四格，不增加格数〕
@derive focus 右下：指定关键结构特写。
@fixed consistency 四格是同一物体同一状态的观察参考，结构、材质、颜色和比例一致。
@fixed exclusions 不出现独立大主图、第五格、重复视角、其他物体、人手、人物、肢体、手持展示、水印或UI。
@base marking 〔选定标注规则〕。
@order base view style object studio front side top detail consistency exclusions marking
@order derivative view inherit studio front side top focus consistency exclusions
```

## N2D-P10-TPL-GROUP-3｜群像三格

按 N2D-P10-M06 核制式、成员差异和规模。基础稿明示背景与光影，衍生不能沿用时在构图中写已确认替代方案。按 N2D-P10-M07 接线、N2D-P10-M10 写差异。

```text
@layout 1
@fixed view 生成一张16:9横版群像参考板，全图仅3格横向并排。
@base style 〔完整视觉风格〕，统一〔选定纯净背景及光影〕。
@base members 〔群体身份、时代地域、统一服装制式、材质、发式、配饰〕，〔年龄性别构成、体态范围及自然个体差异〕，当前〔群体状态〕。
@derive inherit 三格服制、背景与光向统一，成员体态各异。
@fixed left 左格：制式服装与穿戴细节，使用同群体代表成员展示。
@fixed middle 中格：3至5名代表成员自然并列，不超过群体总人数，展示完整体态及构成差异。
@fixed right 右格：按本次实际群体规模呈现远景，展示整体制式、密度和自然遮挡。
@base size 右格实际规模为〔实际需要的群体规模〕。
@fixed exclusions 各格同一群体视觉体系，成员自然不同，不复制同一张脸，不刻画需要独立身份的主角，不增加剧情场景、额外格子、文字、水印或UI。
@order base view style members left middle right size exclusions
@order derivative view inherit left middle right exclusions
```

## N2D-P10-WHITE-FIXED｜白模共用表面与光照

两类白模的基础稿和衍生稿共用此段。只约束建筑、家具、道具与拍摄环境，不覆盖站位人偶的身份分色。

```text
建筑、家具及道具统一为无纹理哑光浅灰白模型，纯白无缝背景，均匀中性光，结构和遮挡清楚。
```

## N2D-P10-TPL-WHITE-EMPTY｜空场白模

**白模编译规则**：N2D-P10-WHITE-CHECK定目标。N2D-P10-T04出稿、N2D-P10-T05验收必读`asset-sheets-and-isometric-blocking.md#N2D-P10-M08`及末节「白模参考与状态增补」。按 N2D-P10-M07 登记参考职责及计划或实际状态。N2D-P10-WHITE-FIXED 不受风格卡覆盖。只复制编译正文。空场无人。继承场景母版与关键道具比例，仅为解除遮挡有限剖切，保留真实边界。首次独立建模无实际或计划参考才完整填写几何与必要道具。

```text
@layout 1
@fixed view 生成一张16:9横版单幅建筑空间白模参考图。采用约45度斜俯视正交轴测、平行投影，不使用广角透视畸变。
@use surface n2d-p10-white-fixed
@base geometry 〔空间边界形状、层级、入口、门窗、柱梁、家具数量与方位、通道及关键尺度〕。〔室内按实际需要确定移除屋顶及哪一侧近端墙局部剖切，保留门洞和其余高墙；室外按地形确定观察方向〕。
@derive inherit 保持所附空间几何拓扑，按指定范围剖切，保留真实边界及必要门洞，结构比例按平行投影呈现。
@fixed exclusions 仅一个空间，无人偶、人物、动物、额外物件、文字、箭头、水印或分格。
@order base view geometry surface exclusions
@order derivative view inherit surface exclusions
```

## N2D-P10-TPL-WHITE-BLOCK｜站位白模（WHITE-BLOCK）

**白模编译规则**：N2D-P10-WHITE-CHECK定目标。N2D-P10-T04出稿、N2D-P10-T05验收必读`asset-sheets-and-isometric-blocking.md#N2D-P10-M08`及末节「白模参考与状态增补」。按 N2D-P10-M07 登记参考职责及计划或实际状态。N2D-P10-WHITE-FIXED 不受风格卡覆盖。只复制编译正文。沿用匹配空场的几何、角度、比例及剖切。按段入口核总人数、分区、逐人唯一颜色、双地标、姿态朝向及道具持有或落点。颜色身份映射与动态路径图外记录。相同入口沿号复用，入口实质变化先查匹配，缺时新增目标与图号。

```text
@layout 1
@fixed view 生成一张16:9横版单幅正交轴测空间站位示意图，约45度斜俯视、平行投影。
@use surface n2d-p10-white-fixed
@base geometry 〔空间边界、层级、入口、固定陈设、通道及关键尺度〕。〔观察方向及实际剖切范围〕。
@base positions 本段初始状态仅有〔总人数〕名简化无五官人偶：〔逐人唯一颜色、姿态、两个固定地标之间的位置、身体朝向、头部朝向、视线对象、必要相对距离及遮挡〕。〔关键道具的实际数量、状态、持有者或固定落点〕。〔必要群体分区人数〕。
@derive inherit 保持所附空间几何拓扑，结构比例按平行投影呈现。按指定总人数、逐人唯一颜色、位置、姿态、身体与头部朝向及关键道具落点表现简化无五官人偶。
@fixed exclusions 每名角色仅一个人偶，不在旧位置保留复制体。不呈现真实演员面貌或服装纹理，不增加其他人偶、文字、箭头、分格、水印。
@order base view geometry surface positions exclusions
@order derivative view inherit surface exclusions
```
