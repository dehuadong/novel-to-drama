# 资产提取、匹配与图像提示词交付

<!-- N2D-SKILL-REF: P10 | topic: image-prompt-delivery -->


## N2D-P10-M01｜1. 资产提取与匹配

### 1.1 输入与查询

以独立制作项目配置、实际工作线、用户明确指定的剧本路径及版本、本批范围为输入。初建库盘点完整作品；增量读取本批完整场景、相邻衔接、已有资产及补充资产。

使用 storyboard-director 独立入口 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" task `visual-asset-prompt-design/SKILL.md#N2D-P10-T01`` 获取完整资源；需要连续性复核时传入明确的 continuity_review 条件。使用 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" project context --config CONFIG --workline LINE` 读取实际剧本及已登记资产。当需要按稳定ID、别名或已确认场次查找既有资产时，必须使用同一入口的 project query，指定 --kind asset、alias、variant、image_target 或 required_assets；--id 指定实体或别名，--at 指定已确认场次。返回候选而非语义结论。未索引或歧义时读取实际相关源稿，不将空结果认作无资产。工具不可用时直接读取完整资源与实际源稿，注明机械查询未验证。

### 1.2 六类扫描与实体匹配

沿用C/G/L/P/V/M六族，按项目既有定义识别人物、群像、场景、道具、特效及特殊形态。逐场扫描显性及动作隐含需求，包括称谓、年龄与肉身、换装、交接、子空间、环境变化、特效结果及变形。事实、合理推导与授权设计分清，关键依据按需记录。

先匹配实体，再判断变化。依据已确认的身份关系、地点、持有者、外观特征、物理连续性与时间，优先复用已有ID，归并确认的别名；同名不必同物，异名不必异物。角色在不同阶段、状态或呈现方式下的身份关联与可见个体应分别判断；替身、扮演者、伪装者及被表现对象不得仅凭叙事关联自动合并。未决且影响下游时待核，不强行合并。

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

检查穿戴、交接、落点、数量、特效对象、变形前后及有效区间；必要时读取 `scene-prop-vfx-assets.md` N2D-P10-M06。后续人物专业设计由 `visual-asset-prompt-design/SKILL.md#N2D-P10-T03` 调用 `visual-asset-prompt-design/references/visual-style-and-character-assets.md#N2D-P10-M02`；场景、道具与静态特效设计由 `visual-asset-prompt-design/SKILL.md#N2D-P10-T04` 分别调用 N2D-P10-M04、N2D-P10-M05、N2D-P10-M06。本任务不提前生成提示词。

### 1.4 增量记录与版本

仅输出实际新增、变更、引用及必要关系，不重复旧库。实体、变体、图像目标、实际实例和计划参考分别表达；动态实例状态归 `storyboard-development`。新可查询记录使用独立 records/<WL>/P10/ JSON，记录 id、kind、locator、uses、data；状态登记真实 path、record_path、revision、artifact_id、kind、workline、sha256、record_sha256。禁止 Markdown 内嵌机器 JSON 或重复完整提示词。剧本版本变化仅复核实际受影响的资产及关系。直接消费剧本的记录使用项目级 Ref（scope 仅含 project，artifact_id=script-input，record_id=SCRIPT），revision、sha256 取自实际消费时的 project context；变更查询使用当前剧本 revision、sha256，不覆盖旧消费基线。未登记依赖不得视为无影响。资产源版本变化可使用 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" project affected --config CONFIG --workline LINE --input CHANGE`，输入包含旧 artifact_id、revision、sha256；记录使用 uses 数组声明实际依赖。新记录采用统一 Ref：scope（project 必填、workline 按实际归属填写）、artifact_id、revision、sha256，以及可选 record_id、selector。revision 与 sha256 对应实际源版本及内容摘要；record_id 缺省表示产物级依赖。selector 仅在有明确稳定定位依据时登记；当前资产查询尚未验证细粒度选择器覆盖，按记录或产物保守处理并报告未验证。查询诊断过期、不可访问及产物身份不匹配的引用；错误身份不参与依赖传播。CHANGE 可选 record_id 限定明确记录，未选范围的变化仍未验证。查询沿已登记依赖传播，源文件摘要变化时保守返回该文件记录；未登记关系的影响仍需人工核查，不自动撤销历史验收。


## N2D-P10-M07｜2. 独立提示词交付

交付任务与素材实际状态分开：资产生图、故事板、视频提示词是任务；待生成、外部已生成未核验、已取得可核验素材是状态。文字完成不等于图片完成或验收通过。

### 三层交付（复用现有文件）

凡基于已有或已规划主资产制作衍生目标，图像输入侧负责引用参考并登记职责/状态，投喂正文只写本次变化、必要保持项及新构图；不得重复参考已承载的稳定事实。人物、场景、道具的具体变化分别由`visual-asset-prompt-design/references/visual-style-and-character-assets.md#N2D-P10-M02`、`visual-asset-prompt-design/references/scene-prop-vfx-assets.md#N2D-P10-M04`、`visual-asset-prompt-design/references/scene-prop-vfx-assets.md#N2D-P10-M05`确定，空间机位由`visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#N2D-P10-M08`确定。将这些专业事实编译为完整、可直接复制投喂的差异正文时，必须读取 `master-reference-derivative-prompt-examples.md` N2D-P10-M10，按人物造型/年龄状态、场景光照/天气损毁、道具状态或场景多视角选择对应方法；不得把变化摘要、空泛指令或待用户补写的模板当作提示词交付。`visual-asset-prompt-design/references/image-prompt-delivery.md#N2D-P10-M07`负责引用接线、状态和交付验收，N2D-P10-M10负责具体编译方法与案例。

1. 资产记录：稳定ID、变体、模板、图像目标、剧本版本与范围、关联、状态；设计补充与内部剧情信息留在此层。
2. 生图正文：一个图像目标一个独立块。模板仅作内部设计依据，不把模板文件、骨架、名称或ID复制进投喂正文；只保留图像模型必须执行的视觉要求。独立基准图写完整视觉事实。基于已有母版/主资产的变体图，正文引用对应参考，只写本次变化（替换、增加、删除或状态变化）及必要的新构图，不重复参考中已稳定呈现的身份、空间、结构、材质和风格；在接线记录中分别列明继承不变项与本次差异。无内部ID、锚点、流程注释、同上、未填模板变量或未决选择；明确登记的计划参考引用位按下文处理。
3. 参考接线：资产ID/变体｜实际素材名称及模板｜对应提示词位置｜继承职责/排除｜前置参考｜实际状态。无图仍交付完整生图文字；真实依赖须注明，不能保证无图同脸或同空间。不强制新建接线文件。

### 计划引用与实际素材

接线记录区分计划引用标识与实际素材标识：计划引用可使用稳定资产ID/变体及明确用途，实际文件名、平台槽位及就绪状态仅在已取得或实际挂载时填写。计划引用允许贯穿`visual-asset-prompt-design`—`ai-production-prompt-development`提示词设计，不要求先生成媒体，也不要求额外授权才能用完整文字事实。实际素材尚未取得时，不将计划标识伪装成已挂载图号；需要参考的最终投喂版本可保留明确待绑定引用位，图外登记替换条件，正文其余视觉事实完整。独立复制检查区分模板未填变量（错误）与有明确职责及映射的计划引用位（允许）；只有实际生成阶段才检查素材就绪及绑定，不把该检查作为文字阶段验收门槛。

### 文字阶段机械引用契约

按需使用 storyboard-director 独立入口 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" prompt-check --input <实际记录路径>` 检查独立正文及其引用映射。输入对象包含 prompt（正文字符串）和 references（引用数组）；每条引用包含 asset（稳定资产/变体标识）、role（继承职责）、status（planned、available 或 bound）。planned 不填写实际 file 或 slot；bound 须有实际 file 与 slot。母版引用只登记在 references 数组及图外接线表，不在 prompt 正文插入 `[REF:...]`、模板ID或资产ID。衍生正文直接以自然语言描述对所附参考图的变化要求；参考图尚未生成时，图外标记 planned，正文仍只保留差异描述。实际生成前将对应图像绑定到平台参考输入，再原样投喂差异正文。无需引用时 references 可为空。机械通过只表示已检查的结构条件成立，不证明素材存在、专业质量或自然语言事实正确；文字阶段媒体就绪检查不适用。不要求为每条提示词另建文件，可从现有记录提取检查输入。

### 衍生目标的编译输入与母版依赖

使用 storyboard-director 独立入口 compile image，creation_mode=derivative。values 中 changes 写实际替换、增加、删除或状态差异，composition 写本次输出构图；按下表补充专业设计结果，所有字段均为可直接进入正文的非空视觉描述，而非内部任务指令。

| 模板 | 额外必要字段 | 适用母版模板 |
|---|---|---|
| N2D-P10-TPL-CHAR-4 | 无 | N2D-P10-TPL-CHAR-4 |
| N2D-P10-TPL-CHAR-8 | detail_layout、detail_targets | N2D-P10-TPL-CHAR-4 |
| N2D-P10-TPL-SCENE-MASTER | camera_position、view_direction | N2D-P10-TPL-SCENE-MASTER、N2D-P10-TPL-SCENE-5 |
| N2D-P10-TPL-SCENE-5 | high_view、front_view、rear_view、left_view、right_view、physical_light | N2D-P10-TPL-SCENE-MASTER、N2D-P10-TPL-SCENE-5 |
| N2D-P10-TPL-PROP-1 | camera_position、marking | N2D-P10-TPL-PROP-1、N2D-P10-TPL-PROP-4 |
| N2D-P10-TPL-PROP-4 | detail_target、marking | N2D-P10-TPL-PROP-1、N2D-P10-TPL-PROP-4 |
| N2D-P10-TPL-GROUP-3 | group_size | N2D-P10-TPL-GROUP-3 |
| N2D-P10-TPL-WHITE-EMPTY | cutaway | N2D-P10-TPL-SCENE-MASTER、N2D-P10-TPL-SCENE-5、N2D-P10-TPL-WHITE-EMPTY |
| N2D-P10-TPL-WHITE-BLOCK | people_count、blocking、prop_positions、cutaway | N2D-P10-TPL-SCENE-MASTER、N2D-P10-TPL-SCENE-5、N2D-P10-TPL-WHITE-EMPTY、N2D-P10-TPL-WHITE-BLOCK |

编译接口 template_id 使用上表完整标识去掉固定前缀 N2D-P10-TPL- 后的接口枚举值。复杂道具需要背面视图时，在 values 外提供 back_view_slot（右上或左下），由编译器直接替换对应格位。无剖切或无关键道具时填写实际画面要求，例如保留完整边界、无新增道具，不填内部占位语。

人物使用 identity_id 核对可见个体；其他目标使用 asset_id 核对同一实体，白模使用所属空间实体。references 中登记母版图像目标、template_id、对应实体字段及参考职责。项目上下文解析后核对实际 image_target 记录及来源版本，返回 master_dependency_status=RECORD_MATCHED；未解析仅为 DECLARED_ONLY。八格沿用下节独立身份依赖契约。计划参考不要求真实图片。专业判断仍需按 N2D-P10-M10 及各资产设计模块完成，机械通过不等于视觉验收。

### 无固定模板的静态特效

按 N2D-P10-M05、N2D-P10-M06 设计单一可见瞬间，按 N2D-P10-M03 检查纯净纪律。公共 compile image 输入 schema_version=1、asset_type=static_vfx、prompt（完整独立正文）、references（图外引用数组），不填 template_id。采用风格卡时提供 style_ref（id、version、适用 branch 或 hybrid_roles）及 style_translation 数组，每项记录 candidate_slot、candidate（原候选）、translated_text（实际正文片段）、reason（采用理由）。机械证据匹配不代替专业验收。

### 八格细节板的身份依赖

编写八格目标候选并使用无项目配置的纯数据开发夹具时，八格目标使用 template_id=CHAR-8，输入 identity_id 为当前可见个体的稳定身份标识。references 中必须有且仅有一条同 identity_id、template_id=CHAR-4 的身份母版引用；asset 指向该母版的实际或明确规划的图像目标ID，role 写明身份继承及排除职责。planned 允许尚无图像，不允许虚构 file 或 slot。身份标识不得以叙事人物名称替代不同肉身的可见个体标识。

先使用项目实际资产查询或读取源稿核对母版记录的身份、模板和目标ID；计划母版须先登记目标记录。实际项目编译必须使用公共入口 `compile image --config FILE --workline WL --artifact ARTIFACT_ID --record TARGET_ID`，从唯一登记的图像目标记录和对应 Markdown 正文定位读取；图外引用使用正式 Ref 与版本字段。编译器核对 CHAR-8 真实同资产 CHAR-4 母版来源、登记身份和版本；未传项目上下文的纯数据夹具不能用于实际项目母版依赖验收。记录匹配不证明身份语义或图像质量正确。引用及身份字段留在图外，不进入正文。未完成项目记录核对时不得宣称母版依赖已验收。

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

一图一明确主要职责，必要时可复合；同实体多图说明关系。真实参考或明确登记的计划参考用于承载已存在的稳定视觉事实；正文只写引用及变化指令，不复述母版。首次创建且无可用母版时才写完整事实。计划引用不得冒充实际挂载。音色文字与真实音频分开，声纹图不证明声音一致。

`visual-asset-prompt-design`登记稳定资产与依赖；`storyboard-development`确定场次使用、空间和动作；`shot-prompt-design`按生成段实际映射素材槽位：段号｜实际槽位及资产/变体｜职责｜就绪状态。正文引用与挂载表双向对应，仅挂本段所需素材，不预占全剧图号。无图不写虚假平台引用；实际投喂依赖未就绪时明确条件，不阻塞文字创作。平台能力及限制按`shot-prompt-design`实际选型处理，不引入通用首尾帧要求。

### 正文写法

使用自然、可见、可执行的语言，不依赖未经确认的模型参数、权重语法或平台标签。模板仅作为编写约束；提取必要的画幅、构图、背景及图面文字要求自然表述。模板名称、ID、原始骨架、变量标记及模板说明不进入投喂正文。负向约束针对目标，不复制长黑名单；先写主体、构图、光线和材质，再写必要成像质量。

### 复制测试（文本审查）

逐条独立阅读实际成品提示词：母版提示词须包含完整视觉事实；衍生提示词须有明确对应的图像参考，并仅描述必要变化及保持项，结合参考后信息完整。确认没有把图外引用ID写进正文，也没有因母版尚未生成而重复母版事实。目标唯一、数量与状态明确、选定风格与模板要求一致、机位可实现、光源合理、无未展开模板变量、无内部说明、无互斥要求、无静态/动态混淆。核对真实参考依赖及职责。发现问题直接修正文案并复测；文本未通过不得标为文字交付完成；计划引用尚待绑定时可标文字完成、实际投喂待绑定。无实际图像只能报告文本审查结果。

## I03 固定图号、中文标题与 inventory 登记（覆盖旧“不预占全剧图号”表述）

- 每个实际需要生成、提供或挂载的独立视觉参考目标恰一个稳定图号。P10-T01/T02 确认资产身份、风格及实际图像目标后、出图提示词前，在唯一 inventory 中一次性按固定顺序登记：场景母版/五宫格→主角→常驻配角→单集角色→群像→龙套（同一人物四格→八格→已知造型变体）→道具→静态特效→白模；同类按剧本首现及已确认顺序从图1连续。已有确认号沿用；后续增补只用大于最大已分配号的新号；停用/删除不复用原号；不因分集、生成段、插入目标或同名重排。既有有效目标修订沿用原号；新的独立造型/视图另给新号；不同图不共号，四格/八格内每格不单独编号。
- inventory.md 行固定：`图号｜资产类别｜中文资产名称｜模板/造型/状态名称｜目标状态｜出图提示词位置`，按图号顺序。JSON 的 image_figures 将图号指向唯一 image_target Ref（作为模型参考的 `storyboard-development` 生产 panel 指向其唯一 panel Ref）；机器英文 ID 不替代人读图号。此映射是唯一图号登记，不另建编号册。
- 类别 MD 中资产标题 `## 中文资产名称`；每个图像目标独立标题 `### 图N｜中文资产名称｜模板/造型名称`，下列生成状态、建议图像保存基本名 `图N-中文名称-目标名称`、参考源图号、中文名称、继承职责/不承担职责、计划/已绑定状态。目标自身图号与其所需参考图号严格分开；无参考写“独立母版，无参考图”。紧随恰一个可复制纯文本代码块。首图写完整视觉事实；已有母版变体以参考编号锁身份，只写造型/年龄/状态变化与未被承载的新风格/模板要求，不重写母版。不得只交英文资产 ID/后台名、漏图号、重复号或补目标重排旧号。
- 默认制作模式为“出图提示词+稳定图号+`shot-prompt-design`逐段接线”；没有图片、未生成、未上传、平台未绑定均不是省略图号/接线的理由。只有用户明确声明本工作线本次只做不引用任何图像的纯文生视频时，`shot-prompt-design` 才使用完整可见外观/空间文字、不出现图号或假挂载；已有 `visual-asset-prompt-design` 正式目标与图号不删除。
- `shot-prompt-design` 投喂正文的图像别名 `@图片N` 沿用同号固定图号，它不是平台上传顺序，也不代表已上传；平台 actual_slot 只在有真实媒体并核实后按 P12-M03 的接线单登记，未挂载写“未挂载”。不得按上传顺序重编号，不得把别名当作已挂载证明。
