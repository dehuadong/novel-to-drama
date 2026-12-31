# 资产提取、匹配与图像提示词交付

<!-- N2D-SKILL-REF: P10 | topic: image-prompt-delivery -->


## N2D-P10-M01｜1. 资产提取与匹配

逐项判定是否同一可见主体、现态是否有效、画面是否真的变化。相同直接复用，只登记使用。新实体或独立完整委托走基础。并存的新造型或独立时刻才增目标，纠错沿原图号修订。临时状态沿现有场镜追溯起止，未知不补造。没有项目登记的独立委托可按明确来源设计候选，不能宣称已登记。

逐段核实出场者、声音身份、地点和改变后续动作的物件。对发生变化的实体，逐一追查持有、位置、数量、形态或状态的变化，核前态、依据、生效时点及后续沿用范围，分清稳定实体、持续变体和镜头临时状态。把场次、单元、对应资产或复用图号写入盘点说明。仅发声者交声音基准，说明为何无需出图。漏场先补盘点，再核受影响的镜和声音。

### 1.1 输入与查询

以独立制作项目配置、实际工作线、用户明确指定的剧本路径及版本、本批范围为输入。初建库盘点完整作品；增量读取本批完整场景、相邻衔接、已有资产及补充资产。

先在 CONTEXT.json 中显式填写布尔值 continuity_review。需核对场景实体、数量、状态或跨场连续性时填 true，完整读取 N2D-P10-M06；确认均不涉及才填 false。执行 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" task N2D-P10-T01 --context CONTEXT.json`，核对并完整读取返回资源。

用 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" project context --config CONFIG --workline LINE` 读剧本与登记。查既有资产必用同入口、同配置和工作线的 project query：--kind required_assets --at 已确认场次，或 --kind asset、alias、variant、image_target 配 --id 实体或别名。逐场核候选与源稿，查场次只返回显式映射。未索引、歧义或空结果不证明缺失。工具不可用时手查并标未验证，恢复后重跑核对，不跳过必读或验收。

已有盘点时先查全剧资产，再决定复用、派生或新增。执行 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" project query --config CONFIG --workline LINE --kind asset_index`。按图号、目标 ID、身份 ID 或已登记查找码加 `--id`，按单集加 `--at`。按集只列声明或有引用的目标，展开后保留跨集用途。coverage.by_unit 按目标去重，候选数不等于实用数。查不到时核对登记范围、版本与缺件，不从未制作集推断无需求。

沿 source_locator 回到原文件、标题和正文块，按 usages 反查指定位置及支撑链。unit_ids 限制候选范围，省略时可在清单范围共享；usage_units 仅作声明。只有场级依据时不补造镜号。遇到声明冲突，保留实际引用并交场镜和资产负责人核对。入口待核时比对原动作前态、持物与地标，不能凭查到白模直接采用。母版用于辨识，追到获准变体再接线；执行选用与已核挂载分列。索引不授予投喂许可。

共享文件变更时，用 project affected 指明 artifact_id、record_id、新 revision 和 sha256。按 asset_impact.file_rebind 核文件版本与直接引用，按 content_review 查目标及传递影响范围。先比对实际改动，再确定需重做的内容。选择器不能证明同文件其余正文未变，缺证回原登记补齐并重查。

### 1.2 六类扫描与实体匹配

按项目 C/G/L/P/V/M 六族逐场查人物、群像、场景、道具、特效和特殊形态。由称谓和动作追年龄、肉身、换装、交接、子空间、环境变化、特效结果及变形。分记剧本事实、推导和授权设计，说明复用、变体、免建或补写的依据。category_counts 按类别数不同实体，两位主角计2，同人多图只计1。

先匹配实体，再判变化。按身份、地点、持有者、外观、物理连续性和时间核同名对象，确认别名才归并；跨集核 unit_ids，沿用适用的稳定 ID、版本与图号。分辨身份与各阶段可见个体，替身、扮演者、伪装者及被表现对象不自动合并。影响创作的歧义交用户确认。

| 判断 | 处理 |
|---|---|
| 完全沿用 | 引用已有资产及提示词 |
| 同实体视觉变体 | 保留实体关系，稳定视觉参考确有需要才独立出稿 |
| 同父级独立子空间 | 保留父级，分别设计实际空间 |
| 独立新实体 | 新建稳定ID |
| 仅镜头临时状态 | 交 `storyboard-development`/`shot-prompt-design`，不另建身份板 |
| 无需独立资产 | 纳入所属场景或镜头描述 |

### 1.3 专业设计输入及关联

人物从身份、年龄及经历提取可见外观依据；场景按观察位置、近景、左右中景、纵深及实际光源组织空间事实；道具从叙事功能确定结构、尺度、材质、交互及状态的设计需求。不固定俯角，不强求盲区可见。普通陈设不因可移动而独立出图；信物交接或关键特写可独立记录并关联穿戴。组合道具保留实际数量，独立实体不混为一条图像目标。失火、修复先核实同址，迁居不得误作原址状态；群体按阵营、制式及稳定参考需求拆分，不强制临时群演建库。

核穿戴、交接、落点、数量、特效对象、变形前后及有效区间时必读 `scene-prop-vfx-assets.md#N2D-P10-M06`。人物由 N2D-P10-T03 调用 `visual-style-and-character-assets.md#N2D-P10-M02`；场景、道具与静态特效由 N2D-P10-T04 分别调用 N2D-P10-M04、N2D-P10-M05、N2D-P10-M06。本任务不提前生成提示词。

### 1.4 增量记录与版本

只交新增、变更、引用及必要关系。分清实体、变体、图像目标、实际实例与计划参考，动态实例归 `storyboard-development`。独立 records/<WL>/P10/ JSON 记 id、kind、locator、uses、data；状态记 path、record_path、revision、artifact_id、kind、workline、sha256、record_sha256。Markdown 不嵌机器 JSON，不重复完整提示词。

uses 数组按实际消费登记 Ref：scope、artifact_id、revision、sha256，可附 record_id、selector。省略 record_id 表示产物级。直接用剧本时取 project context 实读值，保留旧消费证据，仅实际复核或修订该项后更新。

查影响执行 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" project affected --config CONFIG --workline LINE --input CHANGE`。CHANGE 按源取值：

|来源|scope|artifact_id|revision、sha256|record_id|
|---|---|---|---|---|
|普通资产|project、源 workline|原登记 ID|变更前|局部才填|
|剧本|仅 project|script-input|当前获准|SCRIPT|

普通资产修改前留存原登记与文件摘要，新版正文、配对记录和状态同步登记后再查。缺旧值标未证并回查历史，不得用新值代替。仅有稳定定位才填 selector，未选范围及细粒度覆盖未证，保守核记录或整份产物。

合读 records 与诊断，核过期、不可访问及身份错误。身份不符不传播。摘要变化可牵连同文件多条记录；空集或 PARTIAL 仍须核 DEPENDENCY_COVERAGE_UNVERIFIED 与未登记关系。按原镜、原段查分镜、接线、视频及预演，交责任方复验，不自动撤销历史验收。


## N2D-P10-M07｜2. 独立提示词交付

交付任务与素材实际状态分开：资产生图、故事板、视频提示词是任务；待生成、外部已生成未核验、已取得可核验素材是状态。文字完成不等于图片完成或验收通过。

### 三层交付（复用现有文件）

人物查 `visual-style-and-character-assets.md#N2D-P10-M02`，场景、道具查 `scene-prop-vfx-assets.md#N2D-P10-M04`、`scene-prop-vfx-assets.md#N2D-P10-M05`，空间机位查 `asset-sheets-and-isometric-blocking.md#N2D-P10-M08`。写差异正文必读 `master-reference-derivative-prompt-examples.md#N2D-P10-M10`，按人物造型/年龄状态、场景光照/天气损毁、道具状态或场景多视角选法。交付完整可复制正文，不交摘要、空泛指令或空模板。

1. 资产记录：稳定ID、变体、模板、图像目标、剧本版本与范围、关联、状态；设计补充与内部剧情信息留在此层。
2. 生图正文：一个图像目标一个独立块。独立基准图写完整视觉事实。已有或已规划母版的衍生图只写替换、增加、删除或状态变化、必要保持项及新构图，不重复参考中已稳定呈现的身份、空间、结构、材质和风格。接线分列继承项和差异。正文无内部ID、锚点、流程注释、同上、未填模板变量或未决选择。
3. 参考接线：资产ID/变体｜实际素材名称及模板｜对应提示词位置｜继承职责/排除｜前置参考｜实际状态。无图仍交付完整生图文字；真实依赖须注明，不能保证无图同脸或同空间。不强制新建接线文件。

### 计划引用与实际素材

计划引用用稳定资产ID/变体标用途，贯穿 `visual-asset-prompt-design` 至 `ai-production-prompt-development`，无需先生成媒体。已设计未取得素材时，图外注明替换条件，视频可留映射明确的待绑定引用位，其余视觉事实写全。实际文件名、平台槽位和就绪状态据实填，严禁假挂载。实际生成时才核素材就绪与绑定。

### 文字阶段机械引用契约

交付前从现有记录提取 prompt 字符串和 references 数组，执行 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" prompt-check --input <实际记录路径>`。每项填 asset（稳定资产/变体）、role（继承职责）、status（planned、available 或 bound）。planned 不填 file 或 slot；bound 须有实际 file 与 slot。无需引用时 references 可为空。母版引用只登记在 references 数组及图外接线表，不在 prompt 正文插入 `[REF:...]`、模板ID或资产ID。衍生正文用自然语言写差异，实际生成前绑定对应参考。结构通过不证明素材存在、专业质量或事实正确。

### 正式项目编译

逐行对读六列与同工作线 inventory 的 image_figures。出图只取 active 的 image_target_ref，按 artifact_id 和 record_id 查 image_target，核项目、范围、revision、两文件摘要及来源 Ref。按 source_locator.path 打开类别稿，核名称、状态与完整标题。实体章节可用 block=0；出图目标 locator.heading 须等于目标标题，block=1 指向其下唯一 text 块。

执行 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" compile image --config FILE --workline WL --artifact ARTIFACT_ID --record TARGET_ID`，逐字比对该块。缺件、错版、错块先停交，获权修复后重跑原命令和阶段门禁，复查连续性，专业验收后恢复原任务。

### 逐图复核与返回

场景验收先读 N2D-P10-M04。inventory 的 white_block_checks 按场记 scene_scheme、decision_id、geometry_revision、selection_basis 和实际选用的 scene_ref。

母版和五视图的 image_target 同填 geometry_revision。普通指母版，分离指带母版来源的五视图，命中触发时另用 entry_white_ref 指匹配独立图，融合指 scenes.md 中有效图号的 SCENE-FUSED，另填 entry_layout_ref 指同图。未定入口只记 pending_entry 及所缺导演事实，保留触发码，不填选图字段。其他静态稿可先编，补齐后回到该场重查再签收。保留依赖和历史图，独立白模仍归 white-blocks.md。

融合图 source_refs 列同场母版、适用五视图、关键道具和适用的前版融合图。scene_layout 记 scene_ref（母版）、geometry_revision、geometry_anchors、state_key、prop_refs、prop_positions、occupants。

母版同记 environment 和按同序列出的 geometry_anchors。每人填 identity_ref、marker_color、location_anchors、pose、facing、head_facing、gaze_target、held_prop_refs，另填 marker_carrier（身体或色座）、spacing、occlusion。记录 materials、lighting，environment 为 indoor 时填 ceiling、walls，outdoor 时填 sky、terrain。

道具逐件填 prop_ref、position、holder_ref 和 hand，未持有时改填 location_anchors。每个关键道具只出现一次。交接未完成仍记原持者，另一方的接触写进 position。用正文原词登记地标、材质光向、恢复依据、逐人站位及道具位置。逐图从实际正文核上述事实与色标，交入口匹配时按同版图号复核。误用纯白模表面退该图，来源失效退登记，补齐后重编再验。

1. 由图号追到本版 image_target 和 asset_ref，核类别与 template_id，按 N2D-P10-M03 读取所选模板。creation_mode 缺省按 base 核完整事实。依据母版只写差异时明确填 derivative，source_refs 指到获准的同一实体母图，变体核 parent_asset_ref，白模另核场景和空场来源。不能凭正文长短切换模式。无固定模板的独立静态特效登记在 static-vfx，template_id 置空值 null。
2. 候选先核 values，再逐图对照实际 text 块。基础与换版按所选版式核固定句、视图顺序、棚拍或空间条件、排除项与可分辨的非空内容。换行和排版空白可变。道具四格只允许用背面替换一个获准位置。四格按 N2D-P10-TPL-CHAR-4 逐视图核身份，八格追到唯一同人的四格。只有姓名、借其他图补格、拿图外说明补空槽都要退回。
3. 查看 image_body_reviews 中的 review_fields。对照原始事实逐项辨认自由描述，特别核差异、保持项与构图能否同时成立。白模查真实地标、人数与朝向，特效查附着位置和反光。无法区分的内容留待专业复核。检查信息只留在正文外。
4. IMAGE_BODY_INVALID 按图号、标题、块序号和缺失部分回本图。选型或依据错误先回 N2D-P10-T03 或 N2D-P10-T04。获权修复同版正文及记录后重跑单图与阶段检查，再查派生图、分镜认人、生成段接线和交付展开，回原任务。不得借其他图通过或自行改用户决定。

### 衍生目标的编译输入与母版依赖

独立输入用 `compile image` 的 `--input` 参数传文件，填 schema_version=1、creation_mode=derivative 和 template_id。values.changes 写可见增删替换，换版用 composition 定构图，按表补齐非空视觉描述。同版按下文减去未变条件。不得混用基础槽。正式登记按上节四参数读取 prompt 与 sources，不带独立输入，不重算变量。

| 模板 | 换版额外必要字段 | 适用母版模板 |
|---|---|---|
| N2D-P10-TPL-CHAR-4 | 无 | N2D-P10-TPL-CHAR-4 |
| N2D-P10-TPL-CHAR-8 | 无 | N2D-P10-TPL-CHAR-4 |
| N2D-P10-TPL-SCENE-MASTER | camera_position、view_direction | N2D-P10-TPL-SCENE-MASTER、N2D-P10-TPL-SCENE-5 |
| N2D-P10-TPL-SCENE-FUSED | boundary、materials、restoration、people_count、regions、blocking、prop_positions | N2D-P10-TPL-SCENE-MASTER |
| N2D-P10-TPL-SCENE-5 | high_view、front_view、rear_view、left_view、right_view、physical_light | N2D-P10-TPL-SCENE-MASTER、N2D-P10-TPL-SCENE-5 |
| N2D-P10-TPL-PROP-1 | camera_position、marking | N2D-P10-TPL-PROP-1、N2D-P10-TPL-PROP-4 |
| N2D-P10-TPL-PROP-4 | detail_target、marking | N2D-P10-TPL-PROP-1、N2D-P10-TPL-PROP-4 |
| N2D-P10-TPL-GROUP-3 | group_size | N2D-P10-TPL-GROUP-3 |
| N2D-P10-TPL-WHITE-EMPTY | cutaway | N2D-P10-TPL-SCENE-MASTER、N2D-P10-TPL-SCENE-5、N2D-P10-TPL-WHITE-EMPTY |
| N2D-P10-TPL-WHITE-BLOCK | people_count、blocking、prop_positions、cutaway | N2D-P10-TPL-SCENE-MASTER、N2D-P10-TPL-SCENE-5、N2D-P10-TPL-WHITE-EMPTY、N2D-P10-TPL-WHITE-BLOCK |

同版只交有内容的变化。changes 必填，composition 只写构图变化或必要的局部保护。单幅场景显式指定 scene_frame 改画幅按换版核。改场景机位成对填 camera_position 与 view_direction。五格仅换光可填 physical_light，重组机位补全五向。单件改观察角才填 camera_position，换特写才填 detail_target，信息面变化才填 marking。规模变化填 group_size，剖切变化填 cutaway。站位始终填 people_count、blocking、prop_positions。选填项不用就省略，不能交空串或“同上”。按变化实际语义复核应有而缺的内容。

先核同一实体和紧前有效版本。主来源模板与目标一致才可按同版输出，四格转八格、空场转站位、实景融合均核换版。多个兼容来源时以白模的 base_white_ref、其次 scene_ref 或融合图的 scene_ref 定依据。独立候选用 role，登记用对应 reference_roles，需消歧时唯一标为 primary 或主来源，其余只辅助，不能按先后猜。八格仍须唯一同人四格。来源不足、受污染或版本失效先回源，缺图不自动改成基础稿。

template_id 去掉 N2D-P10-TPL- 前缀。PROP-4 换背面只填顶层 back_view_slot（右上或左下），保留关键面。无剖切、无新增道具写实际画面要求。

references 逐项填 asset、template_id、role、status 和实体键。人物核 identity_id，其他核 asset_id，白模核空间。融合图基础稿与衍生稿均须引用同一 asset_id 的实际或计划场景母版。除 CHAR-8 外，衍生稿查 master_dependency_status。独立输入的 DECLARED_ONLY 仅核声明。只有解析实际 image_target、模板和实体相符才可据 RECORD_MATCHED 追查 master_sources 的范围、定位与版本。登记回读核 sources 中的目标、来源和版本，不返回此依赖状态。按 N2D-P10-M10 复核差异。

候选核实际槽位、模板摘要和覆盖。登记核原文、版本、父体与完整引用链，禁止把原文拆成猜测的变量。对照来源全文，整段回填退回。短语重合与等义复述按必要性复核。source_comparison 为 NOT_EVALUATED 时不能宣称查过原稿，PASS 仅说明未直接复制整块。历史按原版本回看，新验收不放宽、不在查阅层改字。结构通过不等于专业合格、图片已挂载或用户签收。模板或正文错误按权限自修，时点或来源错误回源，保留决定冲突交用户，缺证只暂停相关目标。复验本图、依赖、实际场镜与阶段门后回原位置。

### 无固定模板的静态特效

按 N2D-P10-M05、N2D-P10-M06 定单一可见瞬间，按 N2D-P10-M03 核纯净。独立输入填 schema_version=1、asset_type=static_vfx、完整 prompt 和 references 数组，省略 template_id。用卡按 N2D-STYLE-TRANSLATE 提交 style_ref 与 style_translation。

### 八格细节板的身份依赖

CHAR-8 衍生稿的 values 只填 changes 与 composition，遵守固定细节格位。基础与衍生均须唯一同 identity_id 的 CHAR-4，asset 指向已登记目标，role 写继承与排除。不同肉身不共用。planned 可无图，不填 file 或 slot。

查 identity_dependency_status，DECLARED_ONLY 不证明已核。RECORD_MATCHED 时查 identity_master_source。登记稿另核同资产四格来源及版本。身份连续性须逐稿复核。

### 参考职责

| 类型 | 主要继承 | 不继承 |
|---|---|---|
| 人物 | 面貌、发型、体态及指定造型 | 表情、动作、背景 |
| 服装 | 款式、面料、配饰 | 模特身份、体态 |
| 场景 | 建筑、固定陈设、空间关系 | 人物、剧情动作、镜头构图 |
| 环境 | 时段、天气、空气介质、光色 | 无关建筑及人物 |
| 道具 | 形态、材质、比例、指定状态 | 手持动作、无关光效 |
| 空场白模 | 几何拓扑 | 真实材质、摄影光影 |
| 站位/故事板 | 指定位置、朝向、构图或机位 | 人偶材质、身份、最终画风 |
| 动作视频（按需） | 指定动作节奏、运镜 | 无关身份、场景、风格 |
| 音频（按需） | 指定音色、节奏或声音内容 | 无关视觉属性 |

逐图明确继承与排除，同实体多图注明分工。实际或计划参考承载稳定事实，正文只写变化与必要保持项。首次无母版才写全。计划不冒充挂载，声纹图不证明声音一致。

`visual-asset-prompt-design` 登记资产及依赖，`storyboard-development` 定场次、空间和动作，`shot-prompt-design` 逐段核段号、实际槽位、资产或变体、职责和就绪状态。正文与挂载表双向对应，不预占全剧图号。无图不虚构槽位，注明投喂条件后继续文字设计。平台能力按实际选型，不强制首尾帧。

### 正文写法

用可见事实自然表达画幅、主体、构图、背景、光线、材质、图面文字及成像要求。模板名称、ID、骨架、变量和说明不进正文。不用未确认的模型参数、权重或平台标签，负向约束只写本目标。

### 复制测试（文本审查）

独立读母版，结合指定参考读衍生稿。核目标、数量、状态、风格、模板、机位、光源和静态要求，拒绝未填槽、内部说明和矛盾指令。逐镜逐段对读分镜、接线、视频与预演，核用途、继承、排除及挂载。逐项从图外接线反查有效图号、同版实体、标题和实际正文，拒绝悬空或停用图号，发现错版或错指退回责任源。生图块混入图号引用指令、内部 ID 或未解析引用即退回。视频 @图片N 须与本段计划的对象和职责一致，不以别名代替视觉描述或证明已挂载。失败回责任源复测，未通过不得标文字完成。计划引用可标文字完成、实际投喂待绑定。无图只报文本审查，风格变化及重开已验收版本由用户决定。

### 图像目标标题与参考接线

- 按 `N2D-P10-FIGURE-REGISTER` 核对唯一登记。类别文件用 `## 中文资产名称`，同名不同实体加已确认的限定名。每个独立目标用 `### 图N｜中文名称｜模板/造型名称`，列生成状态、建议保存基本名 `图N-中文名称-目标名称`（非已有路径）。不得只交英文 ID 或后台名，图号无需画在图面。
- 目标图号与参考源图号分列。无参考写“独立母版，无参考图”，正文写完整视觉事实。有参考逐项列源图号、中文名、继承与排除职责及计划/绑定状态。母版未生成或未上传仍属计划参考，不能写成无参考。紧随恰一个可复制纯文本代码块。母版变体按源图号锁定身份，正文只写变化、必要保持项及参考未承载的新风格、模板或构图要求。
- 默认交出图提示词、稳定图号和 `shot-prompt-design` 逐段接线。图N在视频正文用同号 `@图片N`，未挂载也保留别名，接线单标“未挂载”。仅在取得真实媒体、核实平台语法和实际挂载槽后登记 actual_slot 与绑定证据。不得按上传顺序重编号或以别名证明已绑定。
- 仅当用户明确本工作线本次纯文生视频且不引用任何图像时，视频正文用完整可见外观和空间描述，省去图号与挂载，保留已有正式目标和图号。

## N2D-P10-FIGURE-REGISTER｜固定图号与 inventory 登记

身份、风格和目标确认后，出稿前查工作线唯一 inventory。先匹配已有目标，再统一登记全批，不按任务抢号。

- 初次从图1连续分配：场景母版及五宫格→人物（主角→常驻配角→单集角色→群像→龙套，同人四格→八格→已知造型变体）→道具→静态特效→白模。同类按剧本首现及已确认顺序。
- 每个独立目标独占一号，四格/八格不按小格编号。同名不同实体加已确认的限定名。修订沿用原号，新造型或视图只取大于历史最大已分配号的新号。停用或删除不回收，不因分集、分段、同名或插入重排。
- inventory.md 按图号顺序一行一目标：`图号｜资产类别｜中文资产名称｜模板/造型/状态名称｜目标状态｜出图提示词位置`。位置填类别相对路径和完整目标标题。JSON 的 image_figures 按号映射唯一 image_target Ref；获准作模型参考的 `storyboard-development` 生产 panel 对应唯一 panel Ref。已落盘的动作制图目标用 image_target_ref 指同线同版场稿中独立的 trajectory_prompt，位置填场稿路径和图标题。已登记的底图沿号使用；制图备选可有号而不出图，不重复计入静态资产任务。机器 ID 不替代图号，不另建编号册。

- 仅在用户批准启用后，才在 image_figures 对应行追加可选 lookup_code。角色、场景、道具、独立站位、正式生产板分别用 chr、scn、prp、pos、stb 加斜杠和至少三位序号。按工作线分类，首次依原图号顺序从 001 分配，后续按该类含停用项的历史最大值追加。空镜、静态特效保留图号和目标 ID。融合站位随场景，预演源格与接缝媒体不占码。不得重排旧码、推算平台槽位或把查找码写进提示词。冲突时保留原登记，核对身份后重新试发布。
