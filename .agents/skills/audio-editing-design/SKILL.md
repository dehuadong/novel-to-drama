---
name: audio-editing-design
description: 为影视制作设计角色声音基准、逐句配音、环境声、动作音效、音乐、声音剪辑、声桥及声画时间预算（P13）。适用于声音方案新建、角色声线/配音/音效/配乐/声音剪辑设计的修订与复核；消费P11已批准的画面剪辑事实，不决定画面镜序、切点或转场；区分P12生成段内声音与P13独立后期声音、逐句配音及跨段声桥，遵守段内声音事实及正式对白的来源边界，不改写剧本或视频生成段。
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

设计环境声、动作音效、特殊声音和原创配乐，明确层次、空间、强弱、入点、出点和对白避让。调用 N2D-P13-M03。进入本任务前必须明确填写 `bgm_cue_sheet`、`music_search`、`original_music_prompt` 三项：需要统筹多段配乐/管理音乐进出交接时 `bgm_cue_sheet=true` 并读取 `N2D-P13-M03` 中的BGM Cue Sheet字段；用户明确需要寻找现有音乐素材时 `music_search=true` 并读取 `N2D-P13-M03` 中的音乐检索与筛选方法；本任务设计AI原创音乐生成提示词时 `original_music_prompt=true` 并读取 `N2D-P13-M03` 中的原创音乐提示词方法。对应工作不存在时明确填写 `false`，不执行该子任务。简单单段音乐意图可直接文字描述，不为填表而建Cue。

<!-- N2D-P13-T04 -->
### N2D-P13-T04｜声音剪辑、声桥与声画预算

必须明确填写 `segment_audio` 与 `music_cue` 两项。当前剪辑需要读取/调整P12生成段内声音事实或声画同步时 `segment_audio=true` 并完整读取 N2D-P12-M07；当前剪辑需要引用、补充或替代P12音乐事件及音乐Cue时 `music_cue=true` 并完整读取 N2D-P13-M03；对应对象不存在时填写 `false`，不装配该模块。分别复用 N2D-P12-M07、N2D-P13-M03。

设计声音剪辑节奏、声桥、静默、声画同步和时间预算；画面镜序、切点与转场以P11 EDIT已批准设计为准。调用 N2D-P13-M04。

## 模块导航

- N2D-P13-M01：references/voice-sound-music-editing.md，角色声音基准与声音对象。
- N2D-P13-M02：references/voice-sound-music-editing.md，逐句配音与原对白。
- N2D-P13-M03：references/voice-sound-music-editing.md，环境声、动作音效及音乐。
- N2D-P13-M04：references/voice-sound-music-editing.md，剪辑、声桥、静默与声画时间关系。

P12段内声音/对白事实仍以P12专业源及剧本为准；P13只设计独立后期配音、声音、音乐及跨段剪辑，不复制或改写P12原对白与生成内声画事实。

声音设计要服务场景和人物，不得每镜机械铺音乐或夸张音效。声音时长为文本估算，不是实测配音。只交付提示词和剪辑方案，不实际生成或录制音频。

## 正式产物归档

Schema 2 固定路径：P13-audio-prompts/<WL>/voice-profiles.md 与 <UNIT>-audio.md；对应 records/<WL>/P13/ 同名 JSON。 按 storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT 一一配对登记，不内嵌机器 JSON 或建立第二套产物目录。
