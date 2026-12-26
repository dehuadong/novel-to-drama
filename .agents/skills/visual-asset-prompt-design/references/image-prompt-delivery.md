# 资产提取、匹配与图像提示词交付

<!-- N2D-SKILL-REF: P10 | topic: image-prompt-delivery -->


## N2D-P10-M01｜1. 资产提取与匹配

逐段核实出场者、声音身份、地点和改变后续动作的物件。船夫递出铜钥匙时，查谁接、钥匙何时换手、后镜是否沿用。把场次、单元、对应资产或复用图号写入盘点说明。仅发声者交声音基准，说明为何无需出图。漏场先补盘点，再核受影响的镜和声音。

### 1.1 输入与查询

以独立制作项目配置、实际工作线、用户明确指定的剧本路径及版本、本批范围为输入。初建库盘点完整作品；增量读取本批完整场景、相邻衔接、已有资产及补充资产。

先在 CONTEXT.json 中显式填写布尔值 continuity_review。需核对场景实体、数量、状态或跨场连续性时填 true，完整读取 N2D-P10-M06；确认均不涉及才填 false。执行 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" task N2D-P10-T01 --context CONTEXT.json`，核对并完整读取返回资源。

用 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" project context --config CONFIG --workline LINE` 读剧本与登记。查既有资产必用同入口、同配置和工作线的 project query：--kind required_assets --at 已确认场次，或 --kind asset、alias、variant、image_target 配 --id 实体或别名。逐场核候选与源稿，查场次只返回显式映射。未索引、歧义或空结果不证明缺失。工具不可用时手查并标未验证，恢复后重跑核对，不跳过必读或验收。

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

分离站位和融合图逐次承接 storyboard-development/references/world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT 的人物资产或实际变体、持有人及独立道具。按人物对应核图号、颜色与载体，身份冲突回原镜核实后再登记。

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

同场融合的首次登记与增补执行 P10-FUSED-ENTRY-BINDING。先按实际段计划逐段展开源镜和相位。段首、同场再入、段内站位事实改变各核一次。每场仍只填一条检查，首个适用入口沿用上面的两项同图引用。无后续入口不增加字段。有后续者按出现顺序逐项填 entry_bindings 数组，旧稿多入口也须回查场稿补齐，不能按图号排序猜用途。

|每项字段|填写与复核|
|---|---|
|unit、segment_id、occurrence、entry_span_id|限本工作线本场所属单元。occurrence 从 1 数段内全部源镜区间，含同镜再现。切入标识沿用源区间 span_id，未指定时取 SP 加出现序号，段内唯一。|
|source_record、shot_ref、phase_refs、start_ms、state_version|首次从回传的 binding_basis 取值。source_record 为源场稿引用，含 scope、artifact_id、record_id、revision。核对源镜、相位顺序、镜内起点毫秒和入口状态摘要。只核该时刻状态，不把下游图号写回源事实。|
|geometry_revision、entry_layout_ref|核母版与场级几何一致，引用同版有效融合图，结构同首图。多个出现可复用同一目标，每次仍要登记。|

首入口不重复登记。复用前对照双锚、近端遮挡、群体边界、色标身份与落点。两人共持时只记一个物件，查两个接触点，松手后重核持者。反打而站位不变可复用，跨区、换手、起坐或遮挡变化先找匹配，无匹配才沿前版局部衍生。拓扑改变先更新几何。同目标勘误沿号升版，新目标另取大于历史最大值的图号，旧段留原版可追溯。缺源或事实矛盾回 storyboard-development 的场稿，缺图回资产，只有方案未决才询问用户。补后重查原段、邻接切点和跨集共用记录。

融合图 source_refs 列同场母版、适用五视图、关键道具和适用的前版融合图。scene_layout 记 scene_ref（母版）、geometry_revision、geometry_anchors、state_key、prop_refs、prop_positions、occupants。

母版同记 environment 和按同序列出的 geometry_anchors。每人填 identity_ref、marker_color、location_anchors、pose、facing、head_facing、gaze_target、held_prop_refs，另填 marker_carrier（身体或色座）、spacing、occlusion。记录 materials、lighting，environment 为 indoor 时填 ceiling、walls，outdoor 时填 sky、terrain。

道具逐件填 prop_ref、position、holder_ref 和 hand，未持有时改填 location_anchors。每个关键道具只出现一次。交接未完成仍记原持者，另一方的接触写进 position。用正文原词登记地标、材质光向、恢复依据、逐人站位及道具位置。逐图从实际正文核上述事实与色标，交入口匹配时按同版图号复核。误用纯白模表面退该图，来源失效退登记，补齐后重编再验。

1. 由图号追到本版 image_target 和 asset_ref，核类别与 template_id，按 N2D-P10-M03 读取所选模板。creation_mode 缺省按 base 核完整事实。依据母版只写差异时明确填 derivative，source_refs 指到获准的同一实体母图，变体核 parent_asset_ref，白模另核场景和空场来源。不能凭正文长短切换模式。无固定模板的独立静态特效登记在 static-vfx，template_id 置空值 null。
2. 候选先核 values，再逐图对照实际 text 块。按所选版式核固定句、视图顺序、棚拍或空间条件、排除项与可分辨的非空内容。换行和排版空白可变。道具四格只允许用背面替换一个获准位置。四格按 N2D-P10-TPL-CHAR-4 逐视图核身份，八格追到唯一同人的四格。只有姓名、借其他图补格、拿图外说明补空槽都要退回。
3. 查看 image_body_reviews 中的 review_fields。对照原始事实逐项辨认自由描述，特别核差异、保持项与构图能否同时成立。白模查真实地标、人数与朝向，特效查附着位置和反光。无法区分的内容留待专业复核。检查信息只留在正文外。
4. IMAGE_BODY_INVALID 按图号、标题、块序号和缺失部分回本图。选型或依据错误先回 N2D-P10-T03 或 N2D-P10-T04。获权修复同版正文及记录后重跑单图与阶段检查，再查派生图、分镜认人、生成段接线和交付展开，回原任务。不得借其他图通过或自行改用户决定。

### 衍生目标的编译输入与母版依赖

独立输入用 `compile image` 的 `--input` 参数传文件，填 schema_version=1、creation_mode=derivative 和 template_id。values.changes 写可见增删替换，composition 定构图，按表补齐非空视觉描述。不得混用基础槽。正式登记按上节四参数读取 prompt 与 sources，不带独立输入，不重算变量。

| 模板 | 额外必要字段 | 适用母版模板 |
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

template_id 去掉 N2D-P10-TPL- 前缀。PROP-4 换背面只填顶层 back_view_slot（右上或左下），保留关键面。无剖切、无新增道具写实际画面要求。

references 逐项填 asset、template_id、role、status 和实体键。人物核 identity_id，其他核 asset_id，白模核空间。融合图基础稿与衍生稿均须引用同一 asset_id 的实际或计划场景母版。除 CHAR-8 外，衍生稿查 master_dependency_status。独立输入的 DECLARED_ONLY 仅核声明。只有解析实际 image_target、模板和实体相符才可据 RECORD_MATCHED 追查 master_sources 的范围、定位与版本。登记回读核 sources 中的目标、来源和版本，不返回此依赖状态。按 N2D-P10-M10 复核差异。

### 无固定模板的静态特效

按 N2D-P10-M05、N2D-P10-M06 定单一可见瞬间，按 N2D-P10-M03 核纯净。独立输入填 schema_version=1、asset_type=static_vfx、完整 prompt 和 references 数组，省略 template_id。用卡按 N2D-STYLE-TRANSLATE 提交 style_ref 与 style_translation。

仅用基础稿（creation_mode 缺省或 base）。独立编译的 JSON 顶层 coverage 与 result.coverage 同值。kind 为 static_vfx，prompt_blocks 为 1，references 统计声明的引用条数（可为零），reference_checks 统计实际检查行数，含正文检查。两项都不说明文件已挂载或获准。无 slots、provided_slots。text 只取同一正文，失败读结构化诊断。遇 P10-STATIC-VFX-COVERAGE 由总控核返回与原输入，修复后重跑原图，禁止补假槽或交出异常正文。

登记编译按原图号、来源版本和唯一正文块核 record_id、sources 与 image_body_reviews，不补独立统计。按 N2D-STYLE-FIT 核本工作线同版 style_ref 或 style_source_ref，兼写须都相符；已写转译或继承依据须与当前卡和本块正文相符。对读两端正文及图外引用用途。逐图核附着对象、比例、受光、可见边界和应排除物；错误回原图或上游事实修复。沿原镜核出现、残留、消退相位，再核视频引用时窗。编译成功仍待专业复核，不证明媒体就绪或用户签收。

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

独立读母版，结合指定参考读衍生稿。核目标、数量、状态、风格、模板、机位、光源和静态要求，拒绝未填槽、内部说明和矛盾指令。逐镜逐段对读分镜、接线、视频与预演，核用途、继承、排除及挂载。逐个反查图外映射，拒绝悬空或停用图号。生图块出现“按@图99绘制”即退回，视频 @图片N 必须对应本段计划，不以图号代替视觉描述。失败回责任源复测，未通过不得标文字完成。计划引用可标文字完成、实际投喂待绑定。无图只报文本审查，风格变化及重开已验收版本由用户决定。

### 图像目标标题与参考接线

- 按 `N2D-P10-FIGURE-REGISTER` 核对唯一登记。类别文件用 `## 中文资产名称`，同名不同实体加已确认的限定名。每个独立目标用 `### 图N｜中文名称｜模板/造型名称`，列生成状态、建议保存基本名 `图N-中文名称-目标名称`（非已有路径）。不得只交英文 ID 或后台名，图号无需画在图面。
- 目标图号与参考源图号分列。无参考写“独立母版，无参考图”，正文写完整视觉事实。有参考逐项列源图号、中文名、继承与排除职责及计划/绑定状态。母版未生成或未上传仍属计划参考，不能写成无参考。紧随恰一个可复制纯文本代码块。母版变体按源图号锁定身份，正文只写变化、必要保持项及参考未承载的新风格、模板或构图要求。
- 默认交出图提示词、稳定图号和 `shot-prompt-design` 逐段接线。图N在视频正文用同号 `@图片N`，未挂载也保留别名，接线单标“未挂载”。仅在取得真实媒体、核实平台语法和实际挂载槽后登记 actual_slot 与绑定证据。不得按上传顺序重编号或以别名证明已绑定。
- 仅当用户明确本工作线本次纯文生视频且不引用任何图像时，视频正文用完整可见外观和空间描述，省去图号与挂载，保留已有正式目标和图号。

## N2D-P10-FIGURE-REGISTER｜固定图号与 inventory 登记

先读获准剧本和集目，逐场列「集场与原稿位置｜实体和状态｜实物及持有人｜应有版本和集｜复用或收窄依据」。再与 inventory 的资产清单、活跃图逐项核对。一个 asset_id 可有多条独立记录，变体也可另编号。每个 image_target 的 asset_ref 指到实际 asset 或 variant，变体用 parent_asset_ref 逐版追到母版。按项目、工作线、artifact_id、record_id 定位，逐层核类别、revision、正文和配对摘要。错图、缺父、环、跨类或超域先回原记录修复，不能凭同名、图号或登记顺序代替。白模按空间几何追场景母版。

全片图号与分集用途分开登记。按获准集目、原稿场次、场景入口和人物持物变化判定实际用途。共用母版只登一次，局部变体或站位按实际目标在配对记录填写非空、不重复的 unit_ids。缺省表示本工作线全片适用，不得超出资产、变体和实际来源限制。镜头消费与范围冲突时回原场核实，不能直接扩大范围。稳定图号和模板相同也须核项目、工作线、产物、记录、修订及摘要。退役图只保留历史，生产板另按板契约核，不抵扣本集应交图。

按每版适用集取应交图。变体范围不得超父版，目标范围不得超所属版。图比资产窄时逐条读原场、实际引用及获准依据，只能解释该记录的用途。后集变体不能抵扣本集母版。同款两件可共用外观图，实物分别登记，逐相位追持有人、手或背带、承托点、重力方向及落点。交接时先辨接触、接稳、松开，逐件回查未变化的另一件。引用有效而位置不可能时回场面调度，不改图号消错。

按 storyboard-director/references/production-cli.md#N2D-TASK-DELIVERY-AUDIT 逐集核销，再查全片缺集、旧承诺和实际使用。局部补图先核本集、共享来源及受影响下游，再全量复验。发现历史误列须按原请求逐项留证更正，不能重排图号或抹掉旧失败。

身份、风格和目标确认后，出稿前查工作线唯一 inventory。先匹配已有目标，再统一登记全批，不按任务抢号。

- 初次从图1连续分配：场景母版及五宫格→人物（主角→常驻配角→单集角色→群像→龙套，同人四格→八格→已知造型变体）→道具→静态特效→白模。同类按剧本首现及已确认顺序。
- 每个独立目标独占一号，四格/八格不按小格编号。同名不同实体加已确认的限定名。修订沿用原号，新造型或视图只取大于历史最大已分配号的新号。停用或删除不回收，不因分集、分段、同名或插入重排。
- inventory.md 按图号顺序一行一目标：`图号｜资产类别｜中文资产名称｜模板/造型/状态名称｜目标状态｜出图提示词位置`。位置填类别相对路径和完整目标标题。JSON 的 image_figures 按号映射唯一 image_target Ref；获准作模型参考的 `storyboard-development` 生产 panel 对应唯一 panel Ref。机器 ID 不替代图号，不另建编号册。
