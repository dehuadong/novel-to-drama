---
name: audio-editing-design
description: 为影视制作设计角色声音基准、逐句配音、环境声、动作音效、音乐、声音剪辑、声桥及声画时间预算（P13）。适用于声音方案新建、角色声线/配音/音效/配乐/声音剪辑设计的修订与复核；消费P11已批准的画面剪辑事实，不决定画面镜序、切点或转场；区分P12生成段内声音与P13独立后期声音、逐句配音及跨段声桥，遵守段内声音事实及正式对白的来源边界，不改写剧本或视频生成段。
---

# N2D-ENTRY-P13｜声音、配音与剪辑设计

已建档的制作任务开工及交接前必读 `storyboard-director/references/production-cli.md#N2D-TASK-DELIVERY-AUDIT`。先按实际条件估算与列应交对象，登记后逐项核实；缺项回补后回原任务复验。


`audio-editing-design` 分两类独立交付：**前置角色声音基准**（voice-profiles.md，T01）和**同 UNIT 的完整后期声音**（<UNIT>-audio.md，T02—T04）。T01 在 `storyboard-development` 分镜和 `shot-prompt-design` 视频提示词之前完成，不依赖实际人物图、声音样本或 `shot-prompt-design`；T02—T04 在 P12-T05 完成且生成段/声音事件归属齐备后执行。两者均使用固定路径与唯一登记，不建平行目录、索引或迁移旧路径。

**自然语言修改入口。** 用户说“这句配音太平”“这里音乐不合适”“声桥听不出来”时，先从已登记 `shot-prompt-design` 声音归属、voice-profile 和当前后期声音方案定位对象、句或段及版本，分清 `shot-prompt-design` 生成声、`audio-editing-design` 后期配音、环境拟音、音乐和声桥；只诊断不写回，修改配音表达不擅改对白原文或画面切点。若改画面镜序、切点回 `editing-and-transition-design`，段内声画事实回 `shot-prompt-design`，剧情原文回正式剧本；对象不足且会影响责任或授权时，只问可识别的对象、句段或保留项。

## N2D-P13-T01｜角色声音基准与声音对象整理（前置）

开工和签收前必读 storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT 与本包 N2D-P13-M01。用 project context 列原稿义务，漏项回补后重跑本阶段 check 及受影响下游。

输入是正式剧本与该工作线 P10-T01 已知人物身份/范围、P10-T02 确认风格、P10-T03 人物目标（无人时 inventory 明确零人物）。**不得等待 `storyboard-development` 或 `shot-prompt-design`，不得要求实际人物图或声音样本**。完整读取 `audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M01` 与已确认风格，读取本工作线有效 inventory/style/人物目标，按真实声音对象建立 voice-profiles.md/.json。若 `storyboard-development`/`shot-prompt-design` 已登记本工作线有效基准则继承其版本，不重复问；缺漏先补 T01；`storyboard-development` 新增已确认叙述身份或发现遗漏说话者时回 T01 补该身份，不跳过原台词，不把独立旁白冒充画内人物。

- 基准覆盖工作线内每名实际说话角色（含单句龙套、具名群体中的独立发言人）、已知将说话但当前段暂时静默的角色及独立旁白身份。群体齐声/群众声按统一声音对象与构成登记，不把所有群众捏造为独立说话者。完全无台词的人物无需虚构音色，明确无人声任务；后续剧情首次说话时先补基准。独立旁白不虚构图像资产。声线与外观造型分离，换装不换声；年龄/生理状态导致实质变化时建有依据的声线变体并保持继承。情绪、怒吼、耳语、气喘是逐句状态，不是换声纹。
- **voice-profiles.md 固定两部分**：工作线声景基准，逐说话身份声音基准。声景基准写确认风格来源和媒介、叙事声音视点、空间与环境底声、拟音/动作反馈质感、人声距离及清晰度、音乐层次与静默原则；纯日常不凭空加音效；`visual-asset-prompt-design` style_ref 与场景事实决定采用哪些声景技法，`storyboard-development` 只做具体场镜化决定。
- 每个说话身份使用唯一 ID 标题，外层字段（人读，不随同发送给模型）：身份与使用范围；声音年龄感与音域；音色与共鸣；咬字与语速；语言与口音；情绪变化边界；参考音频（无实际参考写“纯文本声线，无参考音频”）。其下有两条独立纯文本代码块，标题分别为 `VOICE-角色身份ID｜完整音色描述`（2—4 句英语 Voice Description，写实际可听特征，不写台词或外观）与 `VOICE-角色身份ID｜固定声线锁`（一条中文紧凑 Voice Lock）。记录用 description_locator / lock_locator 两个唯一标题定位；**完整描述与声线锁只在 MD，JSON 不复制文本**。
- 仅有已提供或明确计划的授权声音参考才登记 audio_refs；计划存在但未产生或未挂载如实标记。没有样本不阻断文字声线设计，不伪造文件、声纹、参考音频编号或挂载。声音克隆/真人声音参考只用用户有权使用的声音。
- 必读 `audio-editing-design/references/audiovisual-aesthetic-presets.md#N2D-P13-AUDIOVISUAL-PRESETS`。角色已确认现代地域口音、方言或用户明确要求时，读取 `audio-editing-design/references/dialect-voice-control-dictionary.md#N2D-P13-DIALECT-VOICE`，将控制要求写入既有声线。否则中文使用自然标准普通话，不凭籍贯推定口音。

## N2D-P13-T02｜逐句后期配音提示词

必读 N2D-P13-M02。逐段追 sound_refs，按每次发言核对声源与时窗。utterance 的登记块与 performance_locator 指向同一独立块，演法在前，行首唯一的“朗读原文：”至块末只写原句。登记编译须读同版正文，错配回原事件修复并复核声桥。

T01 已完成且 P12-T05 既定生成段/声音事件归属齐备后执行；逐句读取原文、说话者、段镜时间、voice_profile 版本及 ownership。调用 `audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M02`。读取已确认 voice-profiles 对应完整描声与锁，并在角色已确认口音、方言或用户明确要求时读取 `audio-editing-design/references/dialect-voice-control-dictionary.md#N2D-P13-DIALECT-VOICE`，逐句继承固定声线锁。

- 只为 `shot-prompt-design` 中 owner=post 的 VO/OS 及已获准独立后期配音建立逐句后期块；**`shot-prompt-design` 已生成的对白不重复生成一遍**。每句独立标题含事件 ID、人物、段镜及局部时间窗，写固定声线来源/版本、语言、说话对象、情绪/意图、语速、重音、换气、停顿及估算字数/秒；独立纯文本块含实际固定声线、演法、须朗读的原文；非朗读文字须明确分隔。后期 OS/VO 标明声学距离、不配画内口型。原文逐字保留，不擅改、不加词、不改说话者。
- 复用真实参考时列来源职责/状态，不把接线表当朗读内容；无实际参考可标纯文本声线，不宣称音色一致已验证。逐句原文与表演要求来自 MD/结构化事实，不仅凭 JSON 文本拼接。

## N2D-P13-T03｜环境、拟音、音效与音乐

必须明确填写 music_search、original_music_prompt 两项（旧 bgm_cue_sheet 跳过开关已删除；有非剧情配乐必出 Cue，不能以 false 逃避）。调用 `audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M03` 并必读 `audio-editing-design/references/audiovisual-aesthetic-presets.md#N2D-P13-AUDIOVISUAL-PRESETS`。读取该 UNIT 全部已冻结 `shot-prompt-design` 原生声音事件、已确认风格与 `storyboard-development` 叙事/剪辑事实。

- 同 UNIT 声音策略、后期声音及音乐 Cue、独立提示词。已由 `shot-prompt-design` 原生生成的同一同步环境/动作/剧情音效不重复生成；需补充时写清是不同声音作用，替换需证据及原声处理。
- 环境、拟音、特殊音效按事件 ID 写声源材质/动作机制、方位距离、室内外、响度层次、起音/持续/尾音、入出点及与画面接触点关系；纯文本生成词不含管理 ID。
- **有非剧情配乐即必交付 Cue（单段音乐亦如此）**，明确无乐区及叙事原因。每 Cue 行固定为“Cue ID｜段镜/UNIT 时间域｜入点—出点（估算或实测）｜情绪/叙事功能｜乐器与声部｜节奏与力度曲线｜入出及静默/转场｜对白避让与混音关系｜来源策略”。未指定实际曲目时同时提供中文/英文检索关键词及筛选条件与独立原创音乐纯文本提示词（情绪目标、速度/律动、器乐音色、和声/空间、结构变化、入出和对白避让）；两者是分别可用的文字输入，不执行实际搜索或生成。已有批准曲目记录来源/许可待确认及剪辑方式。无配乐才写明确静默/环境声策略，不造空 Cue。
- 不得用固定电平/秒数当实测；计划/估算与真实时间线分开，版权状态、素材获取状态与听审状态分别记录。

## N2D-P13-T04｜声音剪辑、声桥与声画预算

必须明确填写 segment_audio 与 music_cue 两项；需要读取/调整 `shot-prompt-design` 生成段内声音事实或声画同步时 segment_audio=true 并读 `shot-prompt-design/references/audio-and-dialogue-sync.md#N2D-P12-M07`；需要引用、补充或替代 `shot-prompt-design` 音乐事件及音乐 Cue 时 music_cue=true 并读 `audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M03`。分别复用 `shot-prompt-design/references/audio-and-dialogue-sync.md#N2D-P12-M07`、`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M03`。

必读 N2D-P13-M02 回查实际朗读块，再按 N2D-P13-M04 设计声音剪辑节奏、声桥、静默、声画同步和时间预算。**画面镜序、切点与转场以 `editing-and-transition-design` 已批准设计为准**；声音先入/后出/跨切不构成改画面剪辑的授权。`shot-prompt-design` 生成段内对白、声音事件及声画同步事实仍以 `shot-prompt-design/references/audio-and-dialogue-sync.md#N2D-P12-M07` 为源，`audio-editing-design` 只设计独立后期配音、声音、音乐及跨段声音处理，不复制改写 `shot-prompt-design` 原对白与生成内声画事实。调用 `audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M04`。T02/T03 即使无实际后期对象也必须在其正文给出明确“本范围无此后期任务”章节，不跳过 T04，也不捏造 Cue/配音。 跨段声桥存在时，按 `audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M04` 在既有 edit_link 的可选 `bridge` 中填 `mode`、`owner="post"`、`from`／`to`（实际 `segment_ref`、`shot_ref`、`sound_event_ref`、`window`）；j_cut 附 `lead_ms`，l_cut 附 `tail_ms`，continuous_bed 附 `soundfield`／`loudness`／`join`。明确 hard_cut 或无需声桥时不要求声桥；结构化声桥缺端、错版、越界、重复绑定或归属冲突不得通过。

有配乐时必读 N2D-P13-M03 的入出点复核方法，逐 Cue 对读同版配乐表、音乐提示词、声音事件与剪辑正文。登记检查通过后仍须完成正文复核。漏句、重复配音或时码冲突未解决时保留原稿，暂停相关段交付。

## 固定产物：六节 UNIT-audio.md
每 UNIT 的 <UNIT>-audio.md 与对应 JSON 均须固定六节（某类为零也给出“本范围无此后期任务”及保留的生成事实，不虚构）：
1. **声音策略与生成/后期归属表**：UNIT 情绪曲线、声景层次、优先关系、静默与关键转折；逐事件列声音 ID、源段/镜、身份/类别、时间域入出点、归属与保留/补充/替换结论（人读表，结构化事实来自 JSON 引用，不另建账本）。
2. **逐句后期配音提示词**：按 T02。
3. **后期环境、动作与特殊音效提示词**：按 T03。
4. **音乐情绪曲线、BGM Cue Sheet 及提示词**：按 T03；有配乐必有 Cue，无乐明确静默。
5. **声音剪辑、声桥与混音**：按 T04；区分 `storyboard-development` 画面切点与 J/L-cut 声音时序。
6. **声音验收及未验证事项**：逐项核对原台词与身份、固定声线、重复事件、同步点、时长估算、Cue、版权、挂载与真实音频待验；未生成即标记不可验证的听觉或音轨效果，不说已试听。

## 模块导航与资源

- N2D-P13-M01：references/voice-sound-music-editing.md，角色声音基准、完整音色描述/锁、声音对象。
- N2D-P13-M02：references/voice-sound-music-editing.md，逐句后期配音与原对白。
- N2D-P13-M03：references/voice-sound-music-editing.md，环境声、动作音效与音乐 Cue / 检索 / 原创提示词。
- N2D-P13-M04：references/voice-sound-music-editing.md，剪辑、声桥、静默与声画预算。
- N2D-P13-AUDIOVISUAL-PRESETS：references/audiovisual-aesthetic-presets.md（T01/T03 必读）。
- N2D-P13-DIALECT-VOICE：references/dialect-voice-control-dictionary.md（方言与地域口音配音控制方法）。

## 正式产物归档

Schema 2 固定路径：P13-audio-prompts/<WL>/voice-profiles.md 与 <UNIT>-audio.md；对应 records/<WL>/P13/ 同名 JSON。按 storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT 一一配对登记，不内嵌机器 JSON 或建立第二套产物目录。所有时间为文本估算，不是实测；不实际生成或录制音频。声音设计服务场景与人物，不每镜机械铺音乐或夸张音效。

## 正式产物文档头

`audio-editing-design` 正式交付 Markdown 按 `storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT`「制作产物文档头（人读）」及 `audio-editing-design` 对应行写：voice-profiles 写 N2D-P13-T01／N2D-P13-M01、说话身份覆盖、剧本与风格继承、纯文本/参考音频状态；UNIT-audio 写对应 UNIT/生成段版本、生成声与后期声归属、`editing-and-transition-design` 画面切点依据及音乐/听审状态。权威源列实际采用的任务与方法；无参考音频或无后期任务照实写，不把计划写成已试听。
