# 制作提示词专业质检与交付复验

<!-- N2D-SKILL-REF: P14 | topic: prompt-assembly-and-review -->

## N2D-P14-M01｜全范围内容与目标覆盖

按工作线、授权版本、启用阶段、单元与场次映射先列应交对象，再查清单。沿获准原稿逐场标出人物在场、因果与场景变化、动作、物件换手、法术依据及每次发言，特别查整场遗漏、同文第二次发言和只闻其声的人物。逐拍核原句、说话人、对象、时段和唯一执行归属。导演可重组画面表达，不得新增人物、道具、能力或改变结果。剧本事实冲突交用户裁定。

- 按固定图号核每个有效图像目标和获准空间目标，按场镜核分镜与应交源格和生产板，按生成段分别核视频、接线、适用预演及段内声画。核实同一单元中每条声线、后期语句、配乐和剪辑落点。跨集复用沿用已有身份和版本，未启用阶段、其他单元和已退役对象列明排除理由。
- 逐对象反查目标及来源。身份底稿、状态和被实际引用的声音事件可通过明确的依赖链核实；不能把声线、图像提示词或预演仅作为其他记录的依赖就算已交付。共享对象需核授权、适用单元和实际使用处，不能由同名对象替代。独立声音事件无引用链时要定位本身。

反向从实际引用及独立正文逐个追到批准原稿、场镜、段和版本，检查缺失、重复、错指与多对一依据。清单和登记同时缺项也要追查。按 N2D-P14-TPL-DELIVERY 分清四类覆盖，在原导航列缺口及影响。导演声音意图、生成段内声和独立后期声分别回查场稿、视频事件和后期记录，不把意图当作已生成音轨。

必需材料尚未提供（not_provided）保留缺口，PARTIAL 不得报完整。合法不适用（not_applicable）须有范围依据。先核授权、版本和实物，漏映射在本任务获准后修正，真实缺件回最早责任任务补齐。范围、授权或保留事项无法判定才交用户，阻塞时记录位置与恢复条件。复验原范围及受影响下游，不缩小范围消错。

## N2D-P14-M02｜跨阶段连续性

必读`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`、`shot-prompt-design/references/segment-continuity-and-editing.md#N2D-P12-M06`、`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M04`。从场稿逐镜列出入口、变化触发点、出口，以批准的导演源镜和状态为起点，按视频稿同版执行计划核段序、源镜映射与连续区间。旧稿按其已登记段计划核验，不要求新版场稿另写生成段。将末镜和下段首镜并排，对照视线落点、手位、持物、门窗与轴线、光时、动作进度、声源及听者。反打允许画面左右变化，先用固定地标还原人物关系。跳时或省略须有分镜和授权依据。单段也核首尾，静默不造声桥。跨集边归后一集，仅读获准的前集末段及必要声音引用，缺权限标边界未核。

交杯例：上一镜伸手时杯仍在右手。沿接触、双方承重、松开三拍核持有人和接杯声。若约定在次段中途交接，次段首帧已换手回视频稿；漏掉交接且无省略依据回场稿；白模人物入口错回资产；后期杯响提前回声音稿。合法硬切可无声桥，连续底声则核两端事件、起止窗、空间与响度衔接理由。复查邻段及相应预演。

检查人物面貌、年龄、发型、服装、伤损和身体状态；场景门窗、陈设、通道和光线方向；道具持有者、左右手、开合和破损状态；人物位置、朝向、视线和动作起止。

连续性信息优先写在已有分镜和提示词中，不为每个字段另建重复台账。声音连续性同样引用既有源记录：核对持续环境声是否跨镜/跨段合理延续、声源移动是否与空间及听者反应一致、对白/关键动作声是否被音乐遮蔽；不得仅因镜头或生成段切换就假定声音自动重置，也不得无依据延长或新增声源。

### 成对边界复核

集内按批准的镜序与生成段顺序列出 `continuity_review.ordered_nodes`（canonical segment refs），再为每相邻两项提交一条 `pairs` 记录；不能按文件名或段号排序。一个位置同时跨镜、跨段或跨集时，把重合证据写在同一 `kinds` 数组中，不重复计边界。

登记交付时将同一份复核对象写入 delivery_manifest 的 continuity_review，直接编译时放在输入顶层。单段不补虚构边。多段缺复核时回原单元补核，空对象、错序、缺边、重边或过期引用按具体位置修正。按左右段核对同版出口、入口、正文和接线，声桥有误时反查声音源。保留原稿与历史决定，修正后重跑原单元交付检查和签收。结构通过只证明复核证据可读、可核。

每对必须有 `id`、`from_ref`、`to_ref`、`kinds`、`exit`（出口事实）、`entry`（入口事实及允许变化）、`allowed_changes`、`text_evidence`、`wiring_evidence`、`judgment` 与 `sound_bridge`。`kinds` 使用 same_shot_split、hidden_seam、reaction_cut、scene_change、episode_recap_then_scene、hard_cut；`judgment` 使用 passed、needs_review、not_verified。文字歧义必须待复核，不能由关键词自动通过；机械通过的 `passed` 仍只是提出的复核判断，不等于专业或媒体验收。

`sound_bridge` 是 `{"required": false}` 时明确不用声桥／合法硬切；`{"required": true, "edit_link_ref": <同版 edit_link 引用>}` 时，链接必须解析到两端正是本对的 `audio-editing-design` edit_link，且该记录的 `bridge` 通过 `audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M04` 的结构校验。缺端给出 BOUNDARY_ENDPOINT_MISSING；无匹配版给出 BOUNDARY_ENDPOINT_VERSION_MISMATCH；顺序不邻接、漏对或重复给 BOUNDARY_PAIR_NOT_ADJACENT／BOUNDARY_PAIR_MISSING／BOUNDARY_PAIR_DUPLICATE；指定声桥解析失败或两端不符给 BOUNDARY_SOUND_BRIDGE_BROKEN。跨 UNIT 两端均须锁定实际 revision；范围外前件未提供时标依赖，不把边界记为已核。

计划、实际绑定、成片观看和听审分开报告。无真实媒体只核对计划／绑定；单张尾帧或文字 bridge 不能证明运动、声音连续。动作、轴线、遮挡恢复、情绪、信息与听感由专业复核判断。 “重放动作”、把回顾重复计入现实线、动作进度或手位与出口口径冲突等，不得靠关键词自动通过；须对照批准镜序、状态出口／入口和动作相位，能确认的写证据，不能确认的保持 needs_review 或 not_verified。

集内证据按 N2D-P14-TPL-REVIEW 写相邻段判断。跨集由 `storyboard-director` 按 `storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT` 在后集集档核前集出口和本集入口，不插入集内节点或执行清单。两集各两段共三条边，缺权限只报获准范围结论。

正式执行段终审先从授权目录逐集回读同版源镜、父段、执行区间、接线及挂载凭证，按已复验的集内顺序从零重建相邻对。以执行接缝单的有向边 id 作为复核 id，同号段用工作线、集、实物引用及修订区分。左右两端对照末镜和首镜的相位、状态、承接与舍弃依据。后集分集登记单独一行写“跨集复核 · ”后接本对 JSON，前集按 backlinks 的后集和同一 id 反查，不再提交一对。缺集不跨越，单集抽查保留跨集待核。

正式执行边的 sound_bridge 逐项回对接缝单的声音决定，含 basis。无桥说明何声止于何处、为何能切；需桥反查 edit_link、两端声源、归属和实际声窗，查同一同步声有无重复。错位或缺挂载回 P12，错桥、重复声或理由缺证回 P13，复验原边与两侧。六节齐备仍须另核九项、相邻判断和用户决定。

成片范围在 DLV-09 的 media_refs 逐段列 segment_ref、media_id、sha256、viewing 和 listening，分别记录实看、实听的定位和结论。回读各正式段 output_media 的项目内视频，核标识、时长及摘要。实物或任一判断缺失，保持待核；文件匹配不能代替对运动、口型、同步和混音的专业判断。仅文本范围明确未评媒体。

## N2D-P14-M03｜只读提取与接线核验

先从授权目标和实际记录判型。局部核查用 context.review_target 指定 image、video 或 audio，缺省 all 联合装配，不能把局部结论写成全量。视频沿用项目模型，独立任务由 model_adapter 明确，未绑定能力时只读方法，不判模型符合。
- 图像必读`visual-asset-prompt-design/references/asset-image-layout-and-purity.md#N2D-P10-M03`、`visual-asset-prompt-design/references/image-prompt-delivery.md#N2D-P10-M07`、`visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#N2D-P10-M08`。固定图号回看真实块、身份和构图。静态站位图逐人核位置、朝向和遮挡，身份图单独核外观。
- 视频必读`shot-prompt-design/references/model-adapters.md#N2D-P12-M01`、`shot-prompt-design/references/reference-asset-mapping.md#N2D-P12-M03`、`shot-prompt-design/references/video-prompt-template.md#N2D-P12-M05`、`shot-prompt-design/references/segment-continuity-and-editing.md#N2D-P12-M06`、`shot-prompt-design/references/audio-and-dialogue-sync.md#N2D-P12-M07`、`storyboard-development/references/storyboard-and-previs.md#N2D-P11-M08`。核每镜时码、图号与别名、肯定绑定和职责排除。融合图只占实际一槽，核每人入口。生产板逐格对镜，只有实际上传才占槽，禁止用板覆盖身份。
- 声音必读`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M01`、`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M02`、`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M03`、`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M04`。独立取出声线锁与后期朗读块，逐次核原句、事件、归属及听者，核对拟音、音乐、声桥与替代依据。

按目标回到冻结的人读文件，先以机器记录中的版本、摘要、标题和正文块定位，再独立取出该对象。图像按固定图号、视频按生成段分别取实际投喂块，标题或整节不能替代。把同文件第二个及以后目标与第一项分开提取，核对每条对应的中文对象、场镜、时段和用途。遇空块、错位、占位符或两个独立目标误用同一块，回源修订并重取。一个目标的多个用途可共用同版引用。

遮住管理信息，只看提取的同版独立块和允许的参考。按 N2D-P14-TPL-DELIVERY 回查定位，缺内容修可维护源稿，禁止在终审补写。

- 图像按获准模板逐号核外观、造型变体、构图、背景、材质和光向。人物隐藏身份、动机等须转成可见事实。场景母版和场景宫格无人，各角度的门窗、陈设与光源一致。区分场景、道具和特效目标，按授权核视图数量和用途。
- 同一空间版本只核已批准方案。single 核同景及必要反向图，separate 核五视图、受托空场和适用站位，fused 核实景与入口坐标、逐人色标、朝向、遮挡和关键物落点，不额外强求独立白模。辅助平面图不能自动替代正式目标。入口不符回资产或分镜依据，错用图号回接线。
- 逐镜核批准的单镜、多镜或镜内相位、时码和实际光向，不虚增切镜。按同版接线逐项核图像、视频和音频的来源、用途、并用槽位、继承与排除、取声范围、节奏参考、另配声及挂载证据。计划素材可标待提供，执行件不能假装已挂载。生产板按获准用途核实，人工预演只供人读。
- 检查“同上”“见前文”“参考上条”、未解占位或仅靠资产 ID 的转指，核对时间、天气、服装、空间与摄影要求是否互斥。
- 视频独立执行稿遮去源稿后可独立读懂：能复述首帧站位、动作变化、持物、声源和末态。正文不得用阶段代号、任务号、字段名、工作线、“按既定设计就位”“按P11声音计划”等流程转指代替视听事实，也不得把“身份与当前造型职责”“站位身份”等空标签当用途；正式对白等原文字样按来源保护。逐镜与已确认源稿双向核对遗漏、错误和无依据新增，不能只验标题齐全、字符数或无内部编号。

## N2D-P14-M04｜导演、声画与视频提示词审查

必读`storyboard-development/references/director-decision-and-beats.md#N2D-P11-M01`、`storyboard-development/references/storyboard-and-previs.md#N2D-P11-M08`、`shot-prompt-design/references/storyboard-previsualization.md#N2D-P12-M04`、`shot-prompt-design/references/audio-and-dialogue-sync.md#N2D-P12-M07`、`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M02`、`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M03`、`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M04`。逐条从视角、轴线、核心动机、声画节奏、段缝回查节拍、场镜、板格、实投块与同版终稿预演。复看首态、动作峰值和末态，不重制预演。核谁先看见、谁作反应、切点为何在此、光向是否延续。按每次发言对读停顿、换气、听者反应和接续时间，核同期声与后期事件是否重复，音乐是否压住重音。无板或预演例外回读对应决定，不能跨对象推用。

按 `shot-prompt-design/references/model-adapters.md#N2D-P12-M01` 核同版能力、时长、容量和实际引用，沿用 `shot-prompt-design/references/video-prompt-template.md#N2D-P12-M05` 与 `shot-prompt-design/references/prompt-quality-review.md#N2D-P12-M08` 的正文及质量判据。未知能力标待核，不改模式。对照批准风格及可见结果，检查新增机位、无动机运镜、无来源光影、动作负荷和参考职责冲突。生产板只按批准条件参考，终稿人工预演不得挂入模型槽或充当生产板、首帧、尾帧。按对象、范围及版本核两板决定与逐段例外，不因一板获免而免另一板。

### 跨阶段声音与剪辑终审

1. **来源与唯一归属**：`storyboard-development`声音意图引用`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`；`shot-prompt-design`生成段内声音事件引用`shot-prompt-design/references/audio-and-dialogue-sync.md#N2D-P12-M07`及其连续性依据；`audio-editing-design`独立后期角色声音/配音引用`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M01`、`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M02`，环境声/动作音效/音乐Cue引用`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M03`，剪辑/声桥关系引用`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M04`。声音事件的来源阶段和引用对象必须明确。
2. **去重与替代**：同一雨声、脚步、对白或音乐不得在不同阶段无说明地重复登记或叠加。`audio-editing-design`若补充/替代`shot-prompt-design`声音，必须有`shot-prompt-design`事件引用，并说明处理目的、覆盖范围、原因及相应确认/授权依据；仅有“优化声音”之类笼统表述不合格。
3. **声画与连续性**：核对对白原文和说话人、角色声线继承、环境声空间关系、动作声同步、音乐进出/静默、声桥及跨镜/跨段延续；关键对白和动作信息不得被配乐遮蔽。不得默认每镜铺音乐或为每个动作添加夸张音效。

4. 对照后期音乐正本及实际事件、配乐表、提示词、剪辑入出点。无乐不造 Cue，曲目未定核中英文检索与筛选条件及独立原创文字，已批准曲目核来源、授权与剪辑。保留剧情音乐，冲突回声音责任源。
5. 分开核时间依据、素材、听审与版权。计划锚点和估读不能冒充实测。逐项看素材是否已取得、选用、剪入，区分文字审查和真实听审。实际时间线、听审、授权各须独立证据，不能由设计获准或 AI 生成推定。缺证列未核。

### 逐拍对白与声画同步

`ai-production-prompt-development` 对每张实际交付的 `shot-prompt-design` 投喂正文逐拍对照 `storyboard-development` 镜头/台词依据、实际编译正文与 `audio-editing-design` 的声音事件归属，不以声音事件存在、关键词命中或摘要代替全文。逐拍记录：实际文件与段镜；该拍段内时段；原文与说话人、对象；对应 `storyboard-development` 的表演、动作相位与听者反应；停顿、主次与声源；归属（generation/post）及判断依据。

- 确认每句原文只被消费一次，发声拍时段、说话身份和归属逐次对应声音事件；持续动作与环境声可以和发声窗并行，不误判成对白冲突；整镜足时但发声窗不足仍须拒绝。
- 确认说话对象、听者反应、气口/停顿和后续动作在正文中可读；画外生成人声标明声源且画内人物不对口型；后期 VO/OS 只留时窗、反应与不生成人声说明，不在投喂正文出现原文。
- 审查结论写实际文件、段镜、时段和判断依据；文本通过只代表文字审查通过，不代表已经实测口型、声画同步或成片声音。

## N2D-P14-M05｜证据复验与候选结论

先对单项定位、实物和复验结论，再决定能否交候选。每个问题在原项留下首次失败、责任源、影响、局部修复、联动邻段和全量复验结果，回到原任务与原对象。警告须修复复验或写明保留理由，不能覆盖失败。六节导航和九项审查各配原有记录，不另建台账。

按 N2D-P14-TPL-DELIVERY 打开 delivery.md 的实际目标，按 N2D-P14-TPL-REVIEW 对读 review.md 与对应记录，逐个 criterion_id 核判断、警告及处置。可维护源稿是唯一可编辑正本，保留身份、版本、原稿定位、段镜关系和参考状态。独立执行稿只读提取，不能用事件号或 Cue ID 替代指令，不手工维护副本。未运行的 Agent、未生成的媒体、未试听的声音如实列未评。

### 登记编译与总审

多段汇编前必读本文件 N2D-P14-M02 的成对边界复核。按单元和左右段定位失败项，包级错误查清单与分段证据，声音源错误回声音设计。

需要跨批次、跨阶段汇编时，调用制作总控的登记编译入口：

```bash
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" compile package --config production-project.json --workline WL --artifact DELIVERY_ARTIFACT --record DELIVERY_RECORD
```

独立输入的 `declared_targets` 只验证声明范围。项目汇编还须读 `coverage.registered`，分别核对 direct 的目标、路径、定位和冻结版本，dependencies 的实际引用链，context 的辅助材料及共享范围，excluded 的排除理由。比较对象身份集合，不能把四类相加当作应交目标数。漏项时依据 P14_UNMAPPED_DELIVERY_TARGET 回到具体文件和记录，核实来源后补齐映射，禁止缩小授权范围消错。

查看 status、diagnostics、coverage 和 input_versions.resolved。ERROR、PARTIAL 不得报完整，OK 只证明机械通过，NEEDS_REVIEW、NOT_ACCEPTED 仍待专业判断或用户决定。单项核查不强制整包。复看 N2D-P14-M01 的原稿义务与 N2D-P14-M03 的同版执行块，确认原失败项、关联边和全范围已复查。

逐项并排读摘录、完整源块和两处判断，核同一主体、动作先后、时窗、控制职责、例外和结果。比如记录写“接稳后松手”，复核写“受方承重后递方才撤手”，应回看接触拍和下一镜入口。若下一镜在接触前已空手，先查省略依据与前后状态。没有依据就退场稿和相应段稿，即使两处用词完全一致也不放行。泛称见记录、把待审写成通过或相邻项套用同一句空话均退回。明确未核时写 `审查状态：未审` 并保持对应项 needs_review。无法消解的叙述冲突同样保留未决。

先编译本集候选，再核九项和集内每条边，全片另核每处跨集出口与入口。只要源块、清单或复核变动，回原任务补证并重查相邻对象、受影响集及全范围。请制作总控重核有效用户决定，旧摘要不沿用。

用户只签收文本时，DLV-09 记录文本审查依据和媒体未验范围；要求真实媒体时核实实测证据，缺失则保持未决。用户签收及版本变更按制作总控的现有决定记录办理，未经用户明确确认不得改为已签收。

由 `storyboard-director` 分别执行单集、全片独立总审及用户要求的离线导出。按已签收范围和有效导出决定断开项目路径，逐件核依赖、图号、顺序和相对链接，逐块比对独立编译的原文，排除内部锁、预算、诊断和返修历史。检查临时输出和冻结源版本，断链、越权或漂移时不部分覆盖原有效稿，注明欠交对象。只重核实际受影响的版本和决定，未请求不合册、不要求导出目录。

## N2D-P14-TPL-DELIVERY｜六节交付导航

delivery.md 只链接冻结人读源稿，与对应记录目录中的 JSON 按工作线、单元与版本配对。delivery_manifest 用 artifact_refs 与 coverage.target_map 冻结实际目标、来源和版本。按工作线和 UNIT 核实物，不复制正文或新建包文件。

交付索引用一级标题定位整份索引（块号 0）。六个二级标题依次为 `1. 覆盖范围`、`2. P10 资产与风格`、`3. P11 导演分镜`、`4. P12 视频/接线/预演`、`5. P13 声音`、`6. 实际缺失/未验证项`。首节独立写 `范围：工作线｜单元ID`，再交代本集场镜、段界与授权限制。末节写实缺、未评范围和影响，未生成媒体须保留。中间各节无适用对象时给出范围依据。

按清单目标逐一打开源文件，在所属节每个直接目标独立写一行 `交付：记录ID@修订｜项目相对路径#登记标题@块号`。清单和风格基准未直接交付时，按实际引用链把行首改成 `依赖：` 或 `上下文：`。位置取实际登记值，不用文件名代替标题。对照 coverage.registered 核四类结果。逐项顺查依赖到实际块，核上下文的适用域，按原授权、单元和退役依据检查 excluded，不把邻集源块写入本集。按场稿逐镜核段稿、接线和预演，凡图号或站位有变，回到同版上游核实，禁止靠重写导航掩盖缺件。

资产节逐图查图号、清单和风格，分镜节核场文件、场镜标题和适用生产板，视频节核每段视频、接线及应交预演，声音节核工作线 voice-profiles.md 与各单元声音稿。未授权阶段、零对象及有效豁免写清范围和依据，不造空件。必需目标缺件列入末节，回 N2D-P14-M01 处理。

## N2D-P14-TPL-REVIEW｜三节审查与九项证据

**review.md** 用一级标题定位整份复核（块号 0），以下三个二级标题按序填写。固定：逐项验收结果、问题与责任源、用户验收待确认状态；criterion_id 必须使用 DLV-01—DLV-09。每项分别给机械检查与专业内容证据（实际文件/标题/段镜/代码块定位及版本），不能以“已吸收/已读取/CI 通过”代替。任一专业失败不能被机械通过覆盖；缺少证据标未验证。未授权阶段明确标未授权，不列为完成。

在「逐项验收结果」内每项用三级标题（如 `### DLV-01`），以下各字段独立一行，或用首列为编号、其余列为同名字段的表格。正文证据放在代码围栏外。依次核范围、图号、风格、场镜、段稿、接线与预演、声线、声音剪辑及验收范围。超出授权的项引用清单内相应范围依据并标明未评。
- `状态：verified` 或 `状态：text_reviewed`，未核写 `状态：needs_review`，与同号记录 status 一致。
- `对象：记录ID@修订`、`位置：登记路径#标题@块号`、`摘录：该块原文短句`。每条相邻边另起一行写 `相邻段：边ID 末首事实和判断`。
- `机械：通过｜核对结果`、`专业：通过｜具体判断依据`。失败写「失败」，另起一行写 `退回：责任技能全名｜原任务及受影响对象`，上游依据冲突先回源。记录 evidence 写「记录ID@修订｜具体判断依据」，每项独立取证。专业栏与记录可以换一种说法。机器核对象、修订、状态、定位和原文摘录，不以两处判断文字相同证明事实成立。
- `处置：无问题`、`处置：已修复｜原问题及修法` 或 `处置：保留警告｜影响和保留依据`，未处置写「待处理」并暂停放行。`复验：本项、关联对象及全范围复查结果`。DLV-09 另写 `范围：仅文本｜未评事项` 或 `范围：媒体｜实际核验位置与结果`。

### 验收结果分级

以下用于专业判断和处置，不新增记录状态，不代表用户签收。

- **可直接执行**：内容完整，无未展开引用或冲突，能够独立复制使用。
- **需补充素材**：提示词本身完整，但明确依赖尚未提供的参考图/视频/音频；规划稿可保留该状态，不能称为已执行。
- **需返工**：提示词有剧情错误、不可见内部术语、缺少必要画面信息、场景母版有人物、动作不连续、光线无来源或多项要求互相冲突。
- **待用户裁定**：涉及正式剧本事实、人物关系、剧情因果或用户保留决定。

不得把“资产编号齐全”“模板已填”“文件已生成”当作提示词可执行的证明。
