# 角色声音、配音、环境声、音乐与剪辑

<!-- N2D-SKILL-REF: P13 | topic: voice-sound-music-editing -->

## N2D-P13-M01｜1. 角色声音基准

为主要角色建立稳定的声音身份：音色、音域倾向、质地、咬字、语速、气息、表达习惯和有依据的口音特征。年龄、身份和身体状态可以影响说话方式，但不应让角色每场戏无故换声。

情绪变化通过语速、力度、停顿、呼吸、重音和声音稳定度表现，不只写“愤怒地说”“悲伤地说”。

## N2D-P13-M02｜2. 逐句配音提示词

每句保留正式剧本原对白，不擅自增删改写。说明：
- 说话者和对象；
- 话语目的、潜台词和当下策略；
- 语速、停顿、重音和句尾处理；
- 呼吸、气息和声音力度；
- 是否画内说话、画外音、旁白或群体声音。

不要为每句对白都使用同一套情绪模板。听者反应和沉默也可能是声音设计的一部分。

## N2D-P13-M03｜3. 环境声与动作音效

环境声建立空间：室内外、远近、空气感、持续底噪和场景特有声响。动作音效要与画面动作同步，并符合物体材质和重量。

例如木门开合、脚步踩在石地、布料摩擦、兵器碰撞、雨落瓦面和火焰燃烧，各自有不同的频率、距离和动态。不要给每一个小动作都添加夸张音效。

### 4. 音乐设计

音乐说明：
- 戏剧功能和情绪走向；
- 节奏密度和动态变化；
- 乐器、音色和空间质感；
- 入点、出点、转折点和静默点；
- 与对白和重要音效的避让。

不要默认全程铺音乐。静默、环境声和远处声响可以比配乐更有力量。只描述原创音乐方向，不未经授权指定或复制现有受版权保护音乐。

### BGM Cue Sheet（有非剧情配乐必交付）

有非剧情配乐（**含单段音乐**）必须交付 BGM Cue Sheet 并写明每项入出、叙事功能、配器和来源策略；旧 bgm_cue_sheet=false 跳过逻辑已删除。无配乐时须写明确静默/环境声策略，不造空 Cue。BGM Cue Sheet 是 `audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M03` 的固定交付格式，不分拆新模块。音乐检索词与原创音乐提示词按第7.4节来源策略分别提供，不要求同时走两条音乐。

| 字段 | 记录内容 |
|---|---|
| cue_id / cue_version | Cue唯一标识及方案版本 |
| scope_ref | 对应场、镜头、生成段或剪辑段的可追溯范围 |
| narrative_function | 音乐承担的叙事任务，以及不应遮盖的信息 |
| emotional_curve | 音乐随场景推进的情绪变化与转折 |
| music_state | enter / continue / change / exit / silence |
| source_layer | 标明这是`audio-editing-design`独立后期音乐层 |
| p12_audio_refs | 如有关联，引用`shot-prompt-design`的N2D-P12-M07声音事件或音乐事件 |
| relation_to_p12 | none / supplement / replace；补充或替代时写明原因、范围及获准依据 |
| planned_in_out | 计划入点/出点，可用动作、对白间隙、镜头或段落锚点表达 |
| time_basis | unset / estimated / actual，说明时间依据 |
| actual_in_out | 仅在实际粗剪/成片时间线可核对时填写 |
| sonic_palette | 配器、音色、节奏密度、动态和空间质感 |
| dialogue_sfx_avoidance | 对白、关键动作声及环境声的避让意图；不用固定dB门槛 |
| search_terms | 需要检索现有音乐素材时使用的中英文关键词 |
| selection_filters | 需要检索时使用的筛选条件，如纯音乐/人声、歌词、时长范围、情绪、配器、节奏、授权类型 |
| original_music_prompt | 需要原创音乐生成时填写的完整音乐提示词 |
| restrictions | 人声、歌词、乐器、节奏、情绪强度及其他禁止项 |
| rights_source / rights_status | 实际素材来源或授权证据出处，以及授权核验状态 |
| cue_design_status | planned / revised / approved；approved只表示设计方案获确认 |
| audio_asset_status | not_created / generated_or_sourced / selected / placed |
| review_status | not_reviewed / text_reviewed / audio_reviewed |
| notes | 待确认事项、版本差异、补充/替代原因 |

**字段与状态使用纪律：**

- 有非剧情配乐（含单段音乐）必须填写 Cue Sheet；只有无音乐时才明确写静默/环境声策略且不建空 Cue。搜索词和原创音乐提示词是两种不同工作路径，不要求同时提供。
- `planned_in_out`可以在没有视频或粗剪时按叙事节点规划；若只能估算，标记`time_basis=estimated`。只有实际粗剪/成片时间线可核对时才标记`actual`并填写`actual_in_out`。
- Cue设计、时间依据、音频素材、听审和版权核验是不同状态维度，不得压成一个“完成状态”。`text_reviewed`只代表文字审查，不能替代实际听审；`audio_reviewed`必须有真实听审记录。
- `rights_status`使用`not_applicable / unknown / pending_check / verified / restricted`。只有存在可追溯的素材来源、服务条款或授权文件证据时才可标记`verified`；AI生成本身不自动证明拥有商用授权。
- 若`shot-prompt-design`已经包含可用的生成内音乐，`audio-editing-design`不得默认再叠加相同功能的BGM。需要补充或替代时，必须引用`shot-prompt-design`事件，说明补充/替代目的、处理范围和获准依据；不把`shot-prompt-design`原始声音事件复制进Cue Sheet。
- Cue ID用于源稿追踪。交付给生成或制作环节的音乐提示词必须展开为完整描述，不得只留下内部ID或“同上”。

### Cue结构化记录接口

采用Cue Sheet时，使用 `kind=bgm_cue`，记录id与cue_id一致，cue_version为非空字符串，source_layer=`audio-editing-design`。scope_ref为可定位范围对象。通过 project query --kind bgm_cue --id 查询；引用使用项目记录的scope、artifact_id、record_id、revision及sha256。

补充或替代`shot-prompt-design`音乐时，p12_audio_refs使用上述版本引用并附JSON Pointer selector定位原事件；relation_basis记录reason、range、approval。实际时间使用actual_in_out的domain、start_ms、end_ms，并提供actual_time_evidence；实际听审提供audio_review_evidence，版权verified提供rights_source。机械检查仅核对声明与引用，不代替证据真实性、专业听审及授权判断。未创建Cue时不要求空记录。

### 音乐检索与筛选（`music_search=true` 时读取）

当用户需要从现有素材中寻找音乐时，输出与场景功能相符的关键词和筛选条件，而不是虚构某首曲目已经找到或已获授权。可分别给出：
- 中文检索词：叙事功能、情绪、配器/音色、节奏密度、是否有人声/歌词。
- 英文检索词：与中文意图等价，避免堆砌互相冲突的风格词。
- 筛选条件：时长范围、纯音乐/人声、歌词、情绪强度、配器、动态变化、可用授权类型及来源要求。

检索词是寻找素材的查询表达，不是对具体曲目、作者或授权状态的事实声明。实际选曲后再登记素材来源及授权核验状态。

### AI原创音乐提示词（`original_music_prompt=true` 时读取）

当任务是设计原创音乐生成提示词时，至少明确：
1. 使用场景与叙事功能；
2. 目标时长；仅为估算时明确标记为估算；
3. 是否允许人声、歌词或吟唱；
4. 核心配器、音色、节奏密度和动态；
5. 情绪曲线及结构变化；
6. 入点、收束、尾音或静默的要求；
7. 与对白、关键动作声和环境声的避让关系；
8. 不希望出现的元素及其他限制。

只描述原创音乐特征，不要求模仿具体歌曲、歌手、作曲家、影视配乐或受版权保护的现有作品。提示词完成不代表音频已生成、已选取、已剪入或已听审。

原创提示词结构示例（非项目音乐事实）：

> 为一段夜间室内对话设计约25秒的原创悬念氛围配乐（时长为创作目标估算，不是成片实测）。无人声、无歌词，以低密度持续音、稀疏的木质打击质感和克制的弦乐泛音构建张力；前段保持克制，中段缓慢增加不稳定感，在人物听见门外动静时收束并留出短暂静默。音乐不得遮盖对白、脚步等关键声音，不加入无画面依据的撞击或突然强拍，不模仿任何现有歌曲或影视配乐。

## N2D-P13-M04｜5. 声音剪辑与声画关系

以`editing-and-transition-design`已批准的画面镜序、切点/禁切范围、动作匹配切、视线匹配切及画面转场为只读依据，逐段规划声音与画面边界的关系：声音桥、环境声延续、音乐进入/退出、声音先入（J-cut）、声音后延（L-cut）及必要静默。`audio-editing-design`可以决定声音何时先于画面进入、何时延续到下一画面或场景，但这些声音时序安排不得改变、增删或重新批准画面镜序、切点、动作匹配切点、视线匹配切点或画面转场。动作匹配、视线匹配等画面剪辑事实只引用`storyboard-development`已批准的设计；`audio-editing-design`只设计其对应的声音衔接，不决定画面是否匹配或在哪里切换。

声音剪辑节奏服从人物行为、对白信息和剧情信息，不套固定秒数公式。不得为每个镜头机械添加转场特效、音效或音乐Cue。`shot-prompt-design`生成段内对白、声音事件及声画同步事实仍以N2D-P12-M07为源；`audio-editing-design`不复制、改写或重新维护这些事实，只规划独立后期配音、声音、音乐及跨段声音处理。需要统筹音乐时，引用N2D-P13-M03中已有的Cue ID及其范围，不在本模块重复维护Cue内容，也不无说明地重复叠加或替代`shot-prompt-design`已有音乐。剪辑时码仍区分计划/估算与实际时间线。


### 5.1 跨段声桥的结构化记录

跨段声桥存在时，在既有 `edit_link` 记录的可选 `bridge` 对象中显式引用实际两端：

```json
{"mode":"j_cut","owner":"post","lead_ms":500,
 "from":{"segment_ref":{},"shot_ref":"SC000001-SH0001","sound_event_ref":{},"window":{"domain":"segment:SEG000001","start_ms":5000,"end_ms":6000}},
 "to":{"segment_ref":{},"shot_ref":"SC000001-SH0002","sound_event_ref":{},"window":{"domain":"segment:SEG000002","start_ms":0,"end_ms":800}}}
```

- 引用对象用同一项目工作线的真实段、镜、声音事件及 revision；`window` 是段内毫秒区间，须在来源段的真实计划时长内。仅校验计划，不代表已经有音频或已听审。
- `j_cut` 用正 `lead_ms` 表示声音提前进入，`l_cut` 用正 `tail_ms` 表示画面切后延续；`continuous_bed` 必须写 `continuity.soundfield`、`continuity.loudness`、`continuity.join`（声场、响度关系、接合点）。
- `owner` 只能是负责跨段后期的 `post`；同一声音事件不得有两个执行归属。沿用 `sound_bridge` 文本或未给 `bridge` 的旧记录不因此自动升级成结构化声桥；明确 `mode="hard_cut"` 或无桥时不要求编造两端声桥。
- `audio-editing-design` 机械校验拒绝缺端、越界、错版段／事件、错镜、重复绑定和归属冲突；能解析只证明计划引用关系，不证明声音自然、连续或听感通过，后者仍由专业审查判断。

## 6. Seedance 2.5全能参考衔接

未来如果用户提供或外部制作了合适的音频，可以在`shot-prompt-design`按镜头绑定为全能参考中的音频素材。必须说明该素材只控制哪一个人物的声线、哪段对白、何种语气或音乐节奏，以及不继承什么内容。

`audio-editing-design`只规划声音和音频提示词，不要求实际生成或录制音频。

## 7. 验收

- 正式对白是否完整且未改写？
- 角色声音是否稳定？
- 配音提示是否具体到可执行的语速、停顿和重音？
- 环境声是否能建立空间？
- 动作音效是否与动作同步？
- 配乐是否有明确功能和入出点？
- 是否存在无必要的全程铺乐或重复音效？
- 时间是否明确标记为预算而非实测？

## 8. I03 完整前置声线与后期交付契约（覆盖旧概括表述）

### 8.1 voice-profiles.md（T01 前置）
固定两部分：工作线声景基准；逐说话身份声音基准。每个声音身份以一个唯一 ID 标题组织，外层人读字段为：身份与使用范围、声音年龄感与音域、音色与共鸣、咬字与语速、语言与口音、情绪变化边界、参考音频。其下两条独立纯文本代码块分别用唯一标题：
- `### VOICE-角色身份ID｜完整音色描述`：2—4 句英语 Voice Description，写实际可听特征，不写台词或外观；
- `### VOICE-角色身份ID｜固定声线锁`：一条中文紧凑 Voice Lock，足以区分同场角色并保持核心声音参数稳定。

实际记录使用 description_locator、lock_locator 指向这两个唯一标题；JSON 只保存 speaker/voice_state/引用/locator，不重复文本。工作线声景基准要写确认风格来源和媒介、叙事声音视点、空间与环境底声、拟音/动作反馈质感、人声距离及清晰度、音乐层次与静默原则。无台词人物不虚构音色；群体声按对象与构成登记，不拆假个体；独立旁白不设图像资产。声线与外观造型分离，换装不换声；年龄/生理状态实质变化另建变体并继承。只有已获授权且实际提供或明确计划的音频参考才登记 audio_refs；纯文本声线不占音频号，不虚构文件/声纹/挂载。`storyboard-development`/`shot-prompt-design` 读取并具体落实该基准，T01 不等待 `storyboard-development`/`shot-prompt-design` 或有声音样本。

### 8.2 声音唯一执行归属
| 声音类型 | 默认 owner | 执行边界 |
|---|---|---|
| 画内人物开口原对白 | generation | `shot-prompt-design` 画面主体内联发声拍的原文、声线/演法、可见口型；`audio-editing-design` 保留不再配音 |
| 与画面同步的场内环境、动作拟音、剧情音效 | generation | `shot-prompt-design` 时间轴/音效栏写源与同步点；`audio-editing-design` 保留，只有独立补充/获准替换另设计 |
| 画外 VO、内心/画外 OS | post | `shot-prompt-design` 声音栏写身份/时机/“后期加入，本段不生成”，不造口型；`audio-editing-design` 逐句按原文配音 |
| 画内真实音乐/歌声/乐器/剧情广播 | generation | 保留声源、同步与叙事作用，不误当全段配乐 |
| 非剧情配乐、跨段声桥、后期补充音效、独立混音 | post | `shot-prompt-design` 不要求生成，`audio-editing-design` 统筹全 UNIT 与相邻段实际进出、避让与剪辑 |

用户已批准的明确方案优先；每事件始终只有一个 owner。不得把后期 VO/OS 原文复制进 `shot-prompt-design` 投喂正文（声音栏只留时窗、反应与不生成人声说明），不得把同一事件拆成两份提示词或重复生成。`shot-prompt-design` 已把发声拍内联在画面主体，`audio-editing-design` 引用其声音事件与时间域，不另设 `shot-prompt-design` 台词栏。

### 8.3 UNIT-audio.md 固定六节（某类为零也写“本范围无此后期任务”及保留的生成事实）
1. **声音策略与生成/后期归属表**：情绪曲线、声景层次、优先关系、静默转折；逐事件列声音 ID、源段/镜、身份/类别、时间域入出点、归属及保留/补充/替换结论。计划估算/实际测量分开；结构化事实来自 JSON 引用，不另建账本。
2. **逐句后期配音提示词**：每句独立标题含事件 ID、人物、段镜及局部时间窗；固定声线来源、语言、说话对象、情绪/意图、语速、重音、换气、停顿及估算字数/秒；独立纯文本块含实际固定声线、演法和须朗读原文，非朗读文字明确分隔；后期 OS/VO 指明声学距离、不配画内口型。
3. **后期环境、动作与特殊音效提示词**：按事件 ID 写声源材质/动作机制、方位距离、室内外、响度层次、起音/持续/尾音、入出点及与画面接触点关系；不重复 `shot-prompt-design` 已生成的同一同步音效，替换需证据及原声处理。
4. **音乐情绪曲线、BGM Cue Sheet 及提示词**：有非剧情配乐必交 Cue；每 Cue 固定“Cue ID｜段镜/UNIT 时间域｜入点—出点（估算/实测）｜情绪/叙事功能｜乐器与声部｜节奏与力度曲线｜入出及静默/转场｜对白避让与混音关系｜来源策略”。未指定曲目时给出中英文检索关键词及筛选条件，并另提供独立原创音乐提示词（情绪目标、速度/律动、器乐音色、和声/空间、结构变化、入出与对白避让）；有批准曲目则登记来源/许可待确认及剪辑方式。无乐时明确静默/环境声策略，不造空 Cue。
5. **声音剪辑、声桥与混音**：按 `storyboard-development` 剪辑边界与 `shot-prompt-design` 段间时间映射设计先入/后出、淡入淡出、环境底声延续、对白清晰优先、动作同步、音乐动态避让、静默；J/L-cut 不改画面切点。替换原声写处理方式与能力待验；只有可核实测量才写实际响度/电平。
6. **声音验收及未验证事项**：逐项核对台词与身份、固定声线、重复事件、同步点、时长估算、Cue 与画面节拍、版权/商用依据、参考挂载及真实音频待验；未生成即标不可验证，不称已试听。

### 8.4 两个补充专业资源
- **N2D-P13-AUDIOVISUAL-PRESETS**（references/audiovisual-aesthetic-presets.md）：六套媒介/美学的具体声景、拟音质感、音乐与静默/画面风格关系和适用条件；适配 `visual-asset-prompt-design` 已确认风格，不另选视觉风格，不把六套硬挂到 74 卡，不捏造天气/剧情。P13-T01/T03 必读。
- **N2D-P13-DIALECT-VOICE**（references/dialect-voice-control-dictionary.md）：仅在口音、方言已确认或用户明确要求时使用。将稳定特征写入声线，逐句只补演法，不改原台词。
