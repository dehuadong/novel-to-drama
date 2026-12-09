---
name: audio-editing-design
description: 为影视制作设计角色声音基准、逐句配音、环境声、动作音效、音乐、剪辑、声桥及声画时间预算（P13）。适用于声音方案新建、角色声线/配音/音效/配乐/剪辑设计的修订与复核；区分P12生成段内声音与P13独立后期声音、逐句配音及跨段声桥，遵守段内声音事实及正式对白的来源边界，不改写剧本或视频生成段。
---

# 声音、配音与剪辑设计

<!-- N2D-ENTRY-P13 | skill: audio-editing-design | phase: N2D-P13 -->

<!-- N2D-P13-T01 -->
### N2D-P13-T01｜角色声音基准与声音对象整理

从正式剧本、P11分镜和P12镜头提示词中整理角色声音基准、对白、旁白、画外音和群体声音。调用 N2D-P13-M01。

<!-- N2D-P13-T02 -->
### N2D-P13-T02｜逐句配音提示词

编写逐句配音提示词，明确说话者、对象、语气策略、语速、停顿、重音、呼吸和声线变化；保留正式对白原文。调用 N2D-P13-M02。

<!-- N2D-P13-T03 -->
### N2D-P13-T03｜环境声、动作音效与音乐

设计环境声、动作音效、特殊声音和原创配乐，明确层次、空间、强弱、入点、出点和对白避让。调用 N2D-P13-M03。

<!-- N2D-P13-T04 -->
### N2D-P13-T04｜剪辑、声桥与声画预算

涉及段内声音时传入 segment_audio=true，涉及音乐 Cue 时传入 music_cue=true，分别复用 N2D-P12-M07、N2D-P13-M03。

设计剪辑节奏、声桥、静默、声画同步和时间预算。调用 N2D-P13-M04。

## 模块导航

- N2D-P13-M01：references/voice-sound-music-editing.md，角色声音基准与声音对象。
- N2D-P13-M02：references/voice-sound-music-editing.md，逐句配音与原对白。
- N2D-P13-M03：references/voice-sound-music-editing.md，环境声、动作音效及音乐。
- N2D-P13-M04：references/voice-sound-music-editing.md，剪辑、声桥、静默与声画时间关系。

P12段内声音/对白事实仍以P12专业源及剧本为准；P13只设计独立后期配音、声音、音乐及跨段剪辑，不复制或改写P12原对白与生成内声画事实。

## 产物归档与阶段交接

P13专业事实源由本阶段自主归档；共享登记只记录实际文件位置、稳定产物ID、版本、归属和范围，不规定P13目录名称，也不复制专业正文。

- P13结构化记录使用现有 `voice_profile`、`utterance`、`sound_event`、`edit_link`、`bgm_cue` 类型，沿用 `N2D-RECORD` 锚点及现有编译/查询接口。
- 对外登记的声音产物类型为 `audio_editing_plan`，必须填写稳定artifact_id、实际相对路径、revision、workline、range及完整owner_task（`N2D-P13-T01` 至 `N2D-P13-T04`之一）。同一文件可以承载多个相关声音记录，但不得把P12声音事件复制成P13事实源。
- P12 `sound_refs` 指向P13声音记录时，必须引用确切项目/工作线/批次、artifact_id、record_id和revision；有内容摘要时同时固定sha256。P13 Cue对P12声音的补充/替代仍按N2D-P13-M03的selector及获准依据执行。
- 使用项目索引编译时，执行 `python scripts/n2d.py compile audio --input REQUEST.json --config PROJECT.json --workline LINE`；该操作读取已登记P13事实源并验证P12显式声音引用，不从请求文件另造声音事实。
- P13-T01至T04完成并经专业审查后，登记实际声音产物，提交阶段报告及产物引用；机械交接复核来源身份、版本和范围。只有用户明确确认后，P13才标记accepted。若项目不启用独立P13，必须提交不适用说明并取得用户明确确认，不得用空产物冒充完成。

声音设计要服务场景和人物，不得每镜机械铺音乐或夸张音效。声音时长为文本估算，不是实测配音。只交付提示词和剪辑方案，不实际生成或录制音频。
