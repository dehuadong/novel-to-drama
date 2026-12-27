---
name: audio-editing-design
description: 为影视制作设计角色声音基准、逐句配音、环境声、动作音效、音乐、声音剪辑、声桥及声画时间预算（P13）。适用于声音方案新建、角色声线/配音/音效/配乐/声音剪辑设计的修订与复核；消费P11已批准的画面剪辑事实，不决定画面镜序、切点或转场；区分P12生成段内声音与P13独立后期声音、逐句配音及跨段声桥，遵守段内声音事实及正式对白的来源边界，不改写剧本或视频生成段。
---

# N2D-ENTRY-P13｜声音、配音与剪辑设计

已建档的制作任务开工及交接前必读 `storyboard-director/references/production-cli.md#N2D-TASK-DELIVERY-AUDIT`。先按实际条件估算与列应交对象，登记后逐项核实；缺项回补后回原任务复验。

先交工作线声音基准，再按 UNIT 设计独立后期声音。沿用 `P13-audio-prompts/<WL>/voice-profiles.md`、`P13-audio-prompts/<WL>/<UNIT>-audio.md` 和 `records/<WL>/P13/` 同名 JSON。按 `storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT` 对应行写正式产物文档头、配对登记正文与定位。时间计划与实测分开，只交文字，不生成或录制音频。

**自然语言修改入口。** 收到“这句配音太平”“音乐不合适”“声桥听不出来”等反馈，先定位工作线、版本、人物或事件与时窗。只诊断时不写回，缺少会影响归属或授权的信息才问。获准后只修责任对象，先调后期演法或混音，模型分组与同步回 `shot-prompt-design/SKILL.md#N2D-P12-T04`，源镜表演回 `storyboard-development`，画面镜序与切点交 `editing-and-transition-design/SKILL.md#N2D-P11-EDIT-T02` 诊断，改原句交用户决定。保留原稿和未决项，未解决不交付相关段。修复后回原任务复验并检查受影响下游。

## N2D-P13-T01｜角色声音基准与声音对象整理（前置）

用 project context 核获准剧本版本、范围及 `visual-asset-prompt-design` 同工作线 inventory、style_ref 和人物目标（无人时核零人物）。必读 `audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M01` 与 `audio-editing-design/references/audiovisual-aesthetic-presets.md#N2D-P13-AUDIOVISUAL-PRESETS`，建立或复核 voice-profiles.md 与对应记录。无需等待分镜、视频或实际样本。
已确认地域口音、方言或用户明确要求时设置 confirmed_accent=true，读 `audio-editing-design/references/dialect-voice-control-dictionary.md#N2D-P13-DIALECT-VOICE`。供 `storyboard-development` 和 `shot-prompt-design` 继承同版声景与固定声线锁，发现遗漏或新增发声身份先回此补齐。

## N2D-P13-T02｜逐句后期配音提示词

N2D-P13-T01 和 `shot-prompt-design/SKILL.md#N2D-P12-T05` 完成且生成段和声音归属齐备后，必读 `audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M02`。按同版原稿、场镜表演、voice-profiles.md 与视频 sound_refs 定位逐次发言。已确认或明确要求口音、方言时设置 confirmed_accent=true，读 `audio-editing-design/references/dialect-voice-control-dictionary.md#N2D-P13-DIALECT-VOICE`。只为归后期的发言写本 UNIT 配音正文，错配回原事件复核。

## N2D-P13-T03｜环境、拟音、音效与音乐

承接 N2D-P13-T02，读取本 UNIT 已冻结声音事件、导演叙事与剪辑事实、确认风格和工作线声景。必读 `audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M03` 与 `audio-editing-design/references/audiovisual-aesthetic-presets.md#N2D-P13-AUDIOVISUAL-PRESETS`。必须明确填写 music_search、original_music_prompt。按实际配乐状态交付环境拟音、音效及音乐正文，条件开关不能免除完整交付要求。

## N2D-P13-T04｜声音剪辑、声桥与声画预算

承接 N2D-P13-T03。必读 `audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M02` 回查逐句块，按 `audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M04` 设计声音剪辑节奏并组织六节交付。必须明确填写 segment_audio 与 music_cue。

- 核生成段声音或同步时 segment_audio=true，读 `shot-prompt-design/references/audio-and-dialogue-sync.md#N2D-P12-M07`。
- 有配乐或涉及音乐事件、Cue 时 music_cue=true，读 `audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M03` 复核同版入出点。

无新增后期对象也完成 <UNIT>-audio.md 和对应 JSON。按项目根目录只读编译核对，登记通过后仍须复核正文，交 `ai-production-prompt-development` 独立终审。
