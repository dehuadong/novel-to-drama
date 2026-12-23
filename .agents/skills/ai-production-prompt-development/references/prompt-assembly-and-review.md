# 提示词组装、展开与全量质量审查

<!-- N2D-SKILL-REF: P14 | topic: prompt-assembly-and-review -->

## 1. 两种交付稿

各阶段在原位置独立交付，以下是同版内容的两种用途。

- **可维护源稿**：保留资产ID、版本、剧本定位、镜头关系、参考素材状态和连续性说明。
- **独立执行稿**：把所有必要引用展开为完整提示词，用户可以逐条复制到相应模型，不必查阅其他项目文件。

生产正本含可直接取用的独立块。仅在用户要求时由制作总控派生离线稿，不默认合册，不手工复写。资产ID只用于项目管理，不得成为模型提示词中未解释的唯一描述。

## N2D-P14-M03｜2. 可复制性是硬性验收条件

先从授权目标和实际记录判型。局部核查用 context.review_target 指定 image、video 或 audio，缺省 all 联合装配，不能把局部结论写成全量。视频沿用项目模型，独立任务由 model_adapter 明确，未绑定能力时只读方法，不判模型符合。
- 图像必读`visual-asset-prompt-design/references/asset-image-layout-and-purity.md#N2D-P10-M03`、`visual-asset-prompt-design/references/image-prompt-delivery.md#N2D-P10-M07`、`visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#N2D-P10-M08`。固定图号回看真实块、身份和构图。静态站位图逐人核位置、朝向和遮挡，身份图单独核外观。
- 视频必读`shot-prompt-design/references/model-adapters.md#N2D-P12-M01`、`shot-prompt-design/references/reference-asset-mapping.md#N2D-P12-M03`、`shot-prompt-design/references/video-prompt-template.md#N2D-P12-M05`、`shot-prompt-design/references/segment-continuity-and-editing.md#N2D-P12-M06`、`shot-prompt-design/references/audio-and-dialogue-sync.md#N2D-P12-M07`、`storyboard-development/references/storyboard-and-previs.md#N2D-P11-M08`。核每镜时码、图号与别名、肯定绑定和职责排除。融合图只占实际一槽，核每人入口。生产板逐格对镜，只有实际上传才占槽，禁止用板覆盖身份。
- 声音必读`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M01`、`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M02`、`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M03`、`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M04`。独立取出声线锁与后期朗读块，逐次核原句、事件、归属及听者，核对拟音、音乐、声桥与替代依据。

按目标回到冻结的人读文件，先以机器记录中的版本、摘要、标题和正文块定位，再独立取出该对象。图像按固定图号、视频按生成段分别取实际投喂块，标题或整节不能替代。把同文件第二个及以后目标与第一项分开提取，核对每条对应的中文对象、场镜、时段和用途。遇空块、错位、占位符或两个独立目标误用同一块，回源修订并重取。一个目标的多个用途可共用同版引用。

逐条展开后检查：
- 人物提示词有完整可见外观，不写“沿用C-XXX”代替人物描述；
- 人物关系、隐藏身份、动机和秘密等不可见叙事信息不混入生图正文，除非转译为画面可执行的视觉要求；
- 角色每个需要单独生成的造型/年龄/特殊状态都有完整提示词；
- 按资产用途提供适合的单张图或宫格设定板方案；人物四视图、复杂道具多视图、核心场景多视图不得从技能选项中遗漏；
- 场景母版明确无人；场景宫格仍为无人环境，各视角中的建筑、门窗、陈设和光源相互一致；
- 复杂场景需要空间控制时，提供3D白模轴测站位图或可核对的2D平面站位图，人物人偶数量、颜色、位置和朝向明确；
- 场景母版明确无人，不包含书吏站位、差役站位或剧情人物动作；
- 道具、特效和场景各有清晰的图像目标；
- 每条图像提示词都包含必要的主体、构图、背景和光线；
- 每条视频提示词都与`storyboard-development`镜头对应，按批准镜序区分单镜、多镜与镜内相位，不新增切镜；
- 光线有明确来源、方向和明暗关系；
- 参考素材编号确实存在或明确标记为待提供；执行稿不残留待定素材；
- 不存在“同上”“见前文”“参考上条”“按资产ID生成”等未展开指令；
- 视频独立执行稿遮去源稿后可独立读懂：能复述首帧站位、动作变化、持物、声源和末态。正文不得用阶段代号、任务号、字段名、工作线、“按既定设计就位”“按P11声音计划”等流程转指代替视听事实，也不得把“身份与当前造型职责”“站位身份”等空标签当用途；正式对白等原文字样按来源保护。逐镜与已确认源稿双向核对遗漏、错误和无依据新增，不能只验九栏齐全、字符数或无内部编号。
- 不存在互斥的时间、天气、人物状态、服装、空间或摄影机要求。

## N2D-P14-M01｜3. 剧本覆盖与事实边界

先列应交对象。按获准集目、原稿范围和版本逐场排出人物、动作与发言义务，再从每个实物反查所服务的镜、段和来源。把直接执行件、必需依赖、只读上下文、有据排除分别列入六节导航。依赖要能打开，但不随所选执行件自动发布。其他单元、停用分支或退役图须有对应范围或登记依据。两边不相符时先查授权和原稿，再查实际引用与版本，回最早漏项处复验。

从授权全文逐场逐句反查启用阶段，再与实际展开的交付包逐项比对。特别查未被清单引用的整场、同文第二次发言、只闻其声的人物和物件换手。把原文位置、实物去向和判断写入范围审查项。退回最早缺口，复验同版下游后恢复范围审查。

先从获准剧本、启用阶段、工作线、单元与场次映射确定范围，读取实际登记的同版记录和正文。先列应交对象，再读交付清单。逐项双向核对，不能从清单自报的目标数推断覆盖完整。

- 按固定图号核每个有效图像目标和条件白模，按场镜核分镜与已选面板，按生成段分别核视频、接线、预演及段内声画。核实同一单元中每条声线、后期语句、配乐和剪辑落点。跨集复用沿用已有身份和版本，未启用阶段、其他单元和已退役对象列明排除理由。
- 逐对象反查目标及来源。身份底稿、状态和被实际引用的声音事件可通过明确的依赖链核实；不能把声线、图像提示词或预演仅作为其他记录的依赖就算已交付。共享对象需核授权、适用单元和实际使用处，不能由同名对象替代。独立声音事件无引用链时要定位本身。
- 逐目标反查原稿和独立执行稿，核对缺失、重复、错指与多对一依据。未提供的必需材料保留缺口，不适用须有范围依据。登记与清单同时缺失的目标由剧本和实际专业交付反查，回责任源补齐；没有充分依据时保留未核。

按正式剧本核对：
- 事件顺序和因果；
- 人物是否在场；
- 对白是否完整，逐拍核对原文、说话人、对象、时段与归属；
- 动作、道具和法术是否有依据；
- 场景切换是否正确；
- 声音与画面是否对应。

导演可以重新组织画面表达，但不能为了视觉效果新增人物、道具、能力、事件结果或改变剧情因果。发现剧本本身的问题，提交用户裁定，不在提示词阶段自行修补。

### 声音来源与事实归属核对

对声音相关内容采用引用式审查，不在`ai-production-prompt-development`重新登记或改写声音事实：

- `storyboard-development`镜头/场景需要观众听见什么、声源及空间关系，回查N2D-P11-M07。
- `shot-prompt-design`生成段内对白、环境声、动作声及生成内音乐事件，回查N2D-P12-M07；跨段状态与连续性按`shot-prompt-design`既有连续性记录核对。
- `audio-editing-design`独立后期角色声音基准/配音提示回查N2D-P13-M01、N2D-P13-M02；环境声、动作音效及音乐Cue回查N2D-P13-M03；剪辑、音乐进出、声桥与静默关系回查N2D-P13-M04。
- 每项声音事实应能识别其来源阶段和引用对象。跨阶段引用不等于新建一份同内容记录；来源缺失、引用失效或归属不明时，标记需补证/返工，不自行推定。

导演可以调整声画组织，但不得把`storyboard-development`的镜头意图误报为已生成声音，也不得把`shot-prompt-design`生成内声音默认复制为`audio-editing-design`后期音轨。

## N2D-P14-M02｜4. 视觉连续性

必读`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`、`shot-prompt-design/references/segment-continuity-and-editing.md#N2D-P12-M06`、`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M04`。从场稿逐镜列出入口、变化触发点、出口，按同版段计划的顺序核实际段。将末镜和下段首镜并排，对照视线落点、手位、持物、门窗与轴线、光时、动作进度、声源及听者。反打允许画面左右变化，先用固定地标还原人物关系。跳时或省略须有分镜和授权依据。单段也核首尾，静默无声不造声桥。跨集边归后一集，仅读获准的前集末段及必要声音引用，缺权限标边界未核。

交杯例：上一镜伸手时杯仍在右手。沿接触、双方承重、松开三拍核持有人和接杯声。若约定在次段中途交接，次段首帧已换手回视频稿；漏掉交接且无省略依据回场稿；白模人物入口错回资产；后期杯响提前回声音稿。合法硬切可无声桥，连续底声则核两端事件、起止窗、空间与响度衔接理由。复查邻段及相应预演。

检查人物面貌、年龄、发型、服装、伤损和身体状态；场景门窗、陈设、通道和光线方向；道具持有者、左右手、开合和破损状态；人物位置、朝向、视线和动作起止。

连续性信息优先写在已有分镜和提示词中，不为每个字段另建重复台账。声音连续性同样引用既有源记录：核对持续环境声是否跨镜/跨段合理延续、声源移动是否与空间及听者反应一致、对白/关键动作声是否被音乐遮蔽；不得仅因镜头或生成段切换就假定声音自动重置，也不得无依据延长或新增声源。


### 4.1 成对边界复核（连续性的最小结构）

按批准的镜序与生成段顺序列出 `continuity_review.ordered_nodes`（canonical segment refs），再为每相邻两项提交一条 `pairs` 记录；不能按文件名或段号排序。一个位置同时跨镜、跨段或跨集时，把重合证据写在同一 `kinds` 数组中，不重复计边界。

登记交付时将同一份复核对象写入 delivery_manifest 的 continuity_review，直接编译时放在输入顶层。单段不补虚构边。多段缺复核时回原单元补核，空对象、错序、缺边、重边或过期引用按具体位置修正。按左右段核对同版出口、入口、正文和接线，声桥有误时反查声音源。保留原稿与历史决定，修正后重跑原单元交付检查和签收。结构通过只证明复核证据可读、可核。

每对必须有 `id`、`from_ref`、`to_ref`、`kinds`、`exit`（出口事实）、`entry`（入口事实及允许变化）、`allowed_changes`、`text_evidence`、`wiring_evidence`、`judgment` 与 `sound_bridge`。`kinds` 使用 same_shot_split、hidden_seam、reaction_cut、scene_change、episode_recap_then_scene、hard_cut；`judgment` 使用 passed、needs_review、not_verified。文字歧义必须待复核，不能由关键词自动通过；机械通过的 `passed` 仍只是提出的复核判断，不等于专业或媒体验收。

`sound_bridge` 是 `{"required": false}` 时明确不用声桥／合法硬切；`{"required": true, "edit_link_ref": <`audio-editing-design` edit_link Ref>}` 时，链接必须解析到两端正是本对的 `audio-editing-design` edit_link，且该记录的 `bridge` 通过 `audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M04` 的结构校验。缺端给出 BOUNDARY_ENDPOINT_MISSING；无匹配版给出 BOUNDARY_ENDPOINT_VERSION_MISMATCH；顺序不邻接、漏对或重复给 BOUNDARY_PAIR_NOT_ADJACENT／BOUNDARY_PAIR_MISSING／BOUNDARY_PAIR_DUPLICATE；指定声桥解析失败或两端不符给 BOUNDARY_SOUND_BRIDGE_BROKEN。跨 UNIT 两端均须 pin 实际 revision；范围外前件未提供时标依赖，不把边界记为已核。

计划、实际绑定、成片观看和听审分开报告。无真实媒体只核对计划／绑定；单张尾帧或文字 bridge 不能证明运动、声音连续。动作、轴线、遮挡恢复、情绪、信息与听感由专业复核判断。 “重放动作”、把回顾重复计入现实线、动作进度或手位与出口口径冲突等，不得靠关键词自动通过；须对照批准镜序、状态出口／入口和动作相位，能确认的写证据，不能确认的保持 needs_review 或 not_verified。
## N2D-P14-M04｜5. 视频提示词审查

必读`storyboard-development/references/director-decision-and-beats.md#N2D-P11-M01`、`storyboard-development/references/storyboard-and-previs.md#N2D-P11-M08`、`shot-prompt-design/references/storyboard-previsualization.md#N2D-P12-M04`、`shot-prompt-design/references/audio-and-dialogue-sync.md#N2D-P12-M07`、`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M02`、`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M03`、`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M04`。逐条从视角、轴线、核心动机、声画节奏、段缝回查节拍、场镜、板格、实投块与同版终稿预演。复看首态、动作峰值和末态，不重制预演。核谁先看见、谁作反应、切点为何在此、光向是否延续。按每次发言对读停顿、换气、听者反应和接续时间，核同期声与后期事件是否重复，音乐是否压住重音。无板或预演例外回读对应决定，不能跨对象推用。

按已确认模型/模式及生成段实际需求检查；复用 N2D-P12-M05、N2D-P12-M08，不得因模型支持其他模式而自动切换：
- 调用 `shot-prompt-design/references/model-adapters.md#N2D-P12-M01` 读取已确认模型的统一能力配置，核对生成时长、参考类型及数量、完整正文字符容量；未知限制记录待确认项。
- 采用全能参考时，按需组合文字、图片、视频和音频参考，不等于纯文字输入；故事板预演图不天然是首帧或尾帧。
- 图片/视频/音频参考分别承担什么职责；
- 参考素材的继承范围和排除项是否明确；
- 人物身份与参考素材是否一一对应；
- 单镜动作是否过量、是否有清楚起止状态；
- 摄影机运动是否有叙事理由，是否重复套用同一种运动；
- 光源、阴影和环境反馈是否物理合理；
- 故事板参考职责是否与实际镜头设计一致。


### 5.1 跨阶段声音与剪辑终审

按来源引用检查，不复制`storyboard-development`/`shot-prompt-design`/`audio-editing-design`的源数据：

1. **来源与唯一归属**：`storyboard-development`声音意图引用`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`；`shot-prompt-design`生成段内声音事件引用`shot-prompt-design/references/audio-and-dialogue-sync.md#N2D-P12-M07`及其连续性依据；`audio-editing-design`独立后期角色声音/配音引用`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M01`、`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M02`，环境声/动作音效/音乐Cue引用`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M03`，剪辑/声桥关系引用`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M04`。声音事件的来源阶段和引用对象必须明确。
2. **去重与替代**：同一雨声、脚步、对白或音乐不得在不同阶段无说明地重复登记或叠加。`audio-editing-design`若补充/替代`shot-prompt-design`声音，必须有`shot-prompt-design`事件引用，并说明处理目的、覆盖范围、原因及相应确认/授权依据；仅有“优化声音”之类笼统表述不合格。
3. **声画与连续性**：核对对白原文和说话人、角色声线继承、环境声空间关系、动作声同步、音乐进出/静默、声桥及跨镜/跨段延续；关键对白和动作信息不得被配乐遮蔽。不得默认每镜铺音乐或为每个动作添加夸张音效。
4. **时间依据**：区分计划锚点、文本估算与实际时间线。没有实际粗剪/成片可核对时，不得填写或宣称actual时间码；分镜预算、提示词目标时长和生成模型计划时长均不能冒充实测。
5. **音频素材状态**：区分尚未创建、已生成/取得、已选取和已剪入。只有实际存在的素材及对应证据才能进入相应状态；Cue或提示词写完不代表音频已经生成、取得或剪入。
6. **审查状态**：区分未审查、文字审查和实际听审。text_reviewed只表示文本结构与提示词经过检查；audio_reviewed必须有真实音频听审记录，不能从文字审查推断音质合格。
7. **版权证据**：rights_status为verified时必须能引用实际素材来源、适用服务条款或授权文件。未知或待核验应如实保留；不得因为素材来自AI生成就默认其可商用或已取得完整授权。

以上状态分别审查，不得以Cue设计已确认替代音频素材存在、以素材已剪入替代实际听审，或以听审通过替代版权核验。`ai-production-prompt-development`只给出引用完整性和证据充分性结论，不代替专业音频制作、实际听审或法律判断。


### 5.2 逐拍对白与声画同步复核

`ai-production-prompt-development` 对每张实际交付的 `shot-prompt-design` 投喂正文逐拍对照 `storyboard-development` 镜头/台词依据、实际编译正文与 `audio-editing-design` 的声音事件归属，不以声音事件存在、关键词命中或摘要代替全文。逐拍记录：实际文件与段镜；该拍段内时段；原文与说话人、对象；对应 `storyboard-development` 的表演、动作相位与听者反应；停顿、主次与声源；归属（generation/post）及判断依据。

- 确认每句原文只被消费一次，发声拍时段、说话身份和归属逐次对应声音事件；持续动作与环境声可以和发声窗并行，不误判成对白冲突；整镜足时但发声窗不足仍须拒绝。
- 确认说话对象、听者反应、气口/停顿和后续动作在正文中可读；画外生成人声标明声源且画内人物不对口型；后期 VO/OS 只留时窗、反应与不生成人声说明，不在投喂正文出现原文。
- 审查结论写实际文件、段镜、时段和判断依据；文本通过只代表文字审查通过，不代表已经实测口型、声画同步或成片声音。
## 6. 验收结果分级

- **可直接执行**：内容完整，无未展开引用或冲突，能够独立复制使用。
- **需补充素材**：提示词本身完整，但明确依赖尚未提供的参考图/视频/音频；规划稿可保留该状态，不能称为已执行。
- **需返工**：提示词有剧情错误、不可见内部术语、缺少必要画面信息、场景母版有人物、动作不连续、光线无来源或多项要求互相冲突。
- **待用户裁定**：涉及正式剧本事实、人物关系、剧情因果或用户保留决定。

不得把“资产编号齐全”“模板已填”“文件已生成”当作提示词可执行的证明。

## N2D-P14-M05｜7. 交付源稿、执行稿与验收提交

先对单项定位、实物和复验结论，再决定能否交候选。每个问题在原项留下首次失败、责任源、影响、局部修复、联动邻段和全量复验结果，回到原任务与原对象。警告须修复复验或写明保留理由，不能覆盖失败。六节导航和九项审查各配原有记录，不另建台账。总控按明确要求导出；未请求时不检查导出目录。

按实际工作线和范围核对生产正本。以下发布步骤仅由制作总控在用户明确要求导出时执行。

- 可维护源稿保留资产ID、版本、剧本定位、镜头/生成段关系、素材计划、连续性和必要的管理映射；它是唯一可编辑源。
- 独立执行稿从冻结的源稿和已确认资源派生，逐条展开为可直接复制的完整提示词，不要求用户查阅其他项目文件；不得手工维护第二份互相漂移的正文。
- 批次保持可独立编辑和审查；完整稿、索引及交付清单按实际需求派生，不为形式制造超大单文件。
- 汇编前固定源版本与目标范围，检查缺失、重复、顺序、版本漂移、引用闭合及跨工作线污染。
- 先在临时输出生成并验证；确认源版本未变化后再发布。失败时保留原有效稿，不部分覆盖，也不报告发布成功。
- 局部修订只重编译实际受影响的依赖和汇编索引；不自动撤销未受影响的历史验收。新版本须关联对应审查证据。
- 审查问题定位到具体源、正文位置、影响范围及责任阶段；修复源，不只修改派生执行稿。正式剧本事实或用户保留决定交用户裁定。
- 声音终审结果引用`storyboard-development`/`shot-prompt-design`/`audio-editing-design`既有源记录及证据位置；分别报告来源/去重、计划或实际时间、音频素材、文字审查/实际听审、版权核验状态。缺少证据时标记未核验或需补充，不创建`ai-production-prompt-development`自己的声音状态台账。
- 独立执行稿应把实际需要模型执行的声音指令展开为完整描述；Cue ID、事件ID只作源稿追踪，不能成为未解释的唯一指令。尚未提供的音频参考可在规划源稿中保留占位，不能在执行稿中伪装成已存在素材。
- 计划素材占位可保留；未生成或未挂载的媒体不得虚构为实际可用。当前交付只验收文本，不声称真实媒体或平台执行已就绪。


### 完整交付包的机械汇编

多段汇编前必读本文件 N2D-P14-M02 的成对边界复核。按单元和左右段定位失败项，包级错误查清单与分段证据，声音源错误回声音设计。

需要跨批次、跨阶段汇编时，调用制作总控的登记编译入口：

```bash
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" compile package --config production-project.json --workline WL --artifact DELIVERY_ARTIFACT --record DELIVERY_RECORD
```

`ai-production-prompt-development` 的正式 delivery.md 与对应 records/WL/P14/delivery.json 登记为同一产物，机器记录 kind=delivery_manifest；artifact_refs 及 coverage.target_map 显式冻结上游已登记目标的 canonical Ref 和版本。人读交付索引链接原稿，不复制其提示词。编译从该记录及上游源对实时读取，不建立另一个 package.json 或执行正文副本。简单单条提示词交付不要求完成整包。

独立输入的 `declared_targets` 只验证声明范围。项目汇编还须读 `coverage.registered`，分别核对 direct 的目标、路径、定位和冻结版本，dependencies 的实际引用链，context 的辅助材料及共享范围，excluded 的排除理由。比较对象身份集合，不能把四类相加当作应交目标数。漏项时依据 P14_UNMAPPED_DELIVERY_TARGET 回到具体文件和记录，核实来源后补齐映射，禁止缩小授权范围消错。

先检查 JSON 输出的 status、diagnostics、coverage 和 input_versions.resolved，再进行本模块及 N2D-P14-M01、N2D-P14-M03 的专业内容审查。ERROR 或 PARTIAL 不得当作完整交付通过；OK 仅代表机械检查通过，NEEDS_REVIEW / NOT_ACCEPTED 仍须专业审查及实际验收。需要独立文本时可用 --format text 派生，保留 JSON 核验结果。输出路径不得覆盖源稿。

### 8. 最终交付：delivery.md 与 review.md 固定结构

**delivery.md** 固定六节（只链接冻结的人读源稿，不复制正文）：
1. 覆盖范围（工作线、UNIT、场景、镜、生成段、范围边界）
2. `visual-asset-prompt-design` 资产与风格（链接实际 inventory、style.md 及各实际资产标题/图号）
3. `storyboard-development` 导演分镜（链接场文件与实际场/镜标题）
4. `shot-prompt-design` 视频/接线/预演（三个独立文件及每段标题）
5. `audio-editing-design` 声音（voice-profiles.md 与各 UNIT-audio.md）
6. 实际缺失/未验证项（未生成媒体、未运行真实 Agent、未听审等不为通过）

**review.md** 固定：逐项验收结果、问题与责任源、用户验收待确认状态；criterion_id 必须使用 DLV-01—DLV-09。每项分别给机械检查与专业内容证据（实际文件/标题/段镜/代码块定位及版本），不能以“已吸收/已读取/CI 通过”代替。任一专业失败不能被机械通过覆盖；缺少证据标未验证。未授权阶段明确标未授权，不列为完成。

在「逐项验收结果」内每项用三级标题（如 `### DLV-01`），以下各字段独立一行，或用首列为编号、其余列为同名字段的表格。正文证据放在代码围栏外。依次核范围、图号、风格、场镜、段稿、接线与预演、声线、声音剪辑及验收范围。超出授权的项引用清单内相应范围依据并标明未评。
- `状态：verified` 或 `状态：text_reviewed`，未核写 `状态：needs_review`，与同号记录 status 一致。
- `对象：记录ID@修订`、`位置：登记路径#标题@块号`、`摘录：该块原文短句`。每条相邻边另起一行写 `相邻段：边ID 末首事实和判断`。
- `机械：通过｜核对结果`、`专业：通过｜具体判断依据`。失败写「失败」，另起一行写 `退回：责任技能全名｜原任务及受影响对象`，上游依据冲突先回源。记录 evidence 写「记录ID@修订｜具体判断依据」，与专业栏依据逐字对应，每项独立取证。
- `处置：无问题`、`处置：已修复｜原问题及修法` 或 `处置：保留警告｜影响和保留依据`，未处置写「待处理」并暂停放行。`复验：本项、关联对象及全范围复查结果`。DLV-09 另写 `范围：仅文本｜未评事项` 或 `范围：媒体｜实际核验位置与结果`。

每项在 review.md 写明被审目标、冻结版本、文件和标题或正文块、实际提取结果、专业判断及其依据。机械检查能确认定位与映射，不能确认表演、连续性、可执行性或配乐语义；逐件比对配乐表、音乐提示词与剪辑正文，有冲突回声音责任源。未决项标明责任人、影响对象、下一步及复验位置。修订后重查原目标、受影响依赖和同单元交付，旧证据不得沿用到变更版本。

用户只签收文本时，DLV-09 记录文本审查依据和媒体未验范围；要求真实媒体时核实实测证据，缺失则保持未决。用户签收及版本变更按制作总控的现有决定记录办理，未经用户明确确认不得改为已签收。

- `ai-production-prompt-development` 终审只引用已冻结的人读文件与它们的版本/摘要，不造第二份手工正文、不用第10节范例或模拟预期输出替代实际交付。delivery_manifest 的 artifact_refs / coverage.target_map 与真实状态登记一致；delivery/review 各自独立 MD/JSON。
- 最终交付验收含两组真实自然语言 `visual-asset-prompt-design`→`ai-production-prompt-development` 端到端：文戏（多人对白、空间反打、明确风格与光影连续）与混合动作/术法/群像（真实碰撞受力、武侠攻防身法、术法触发/反馈混合相位、跨生成段状态、白模入口更新和固定图号、画外音/跨段声桥及实际音乐 Cue）。不是每组各一段结构测试即可代替。
- 真实 Agent 未运行时不得声称专业生成完成；最终交付必须用实际自然语言端到端交付补足，并逐镜对照 专业决定与 `shot-prompt-design` 正文是否真正落位。
- `ai-production-prompt-development` review 对 DLV-01—09 固定验收项逐条覆盖；用户验收待确认状态不能被自动标成 accepted。
