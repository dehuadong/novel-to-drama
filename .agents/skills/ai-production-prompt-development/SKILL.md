---
name: ai-production-prompt-development
description: 对P10—P13制作提示词进行全范围覆盖、跨阶段连续性、引用展开、冲突审查及最终交付验收（P14）。适用于制作提示词全量审查、跨阶段问题定位、局部或全量回归检查、引用展开、源稿与独立执行稿整理；发现专业源设计错误时退回对应P10/P11/P12/P13技能修正，不替代上游创作决策。
---

# AI影视制作提示词总控与验收

<!-- N2D-ENTRY-P14 | skill: ai-production-prompt-development | phase: N2D-P14 -->

P10—P13分别调用视觉资产、故事板导演、镜头生成提示词和声音剪辑技能。P10以P0确认的可用剧本、实际范围、制作规格及授权为输入，不要求P9阶段已启用、accepted或其管理文件；后续阶段消费各自实际需要且已验收的上游成果。只生产文字、参考素材规划和必要的提示词展开稿，不实际生成媒体，不擅自修改正式剧本。

## 制作域跨阶段任务分流

P14负责P10—P13产物的覆盖、连续性、冲突与交付总审，不是上游专业设计的替代执行方。用户在P14或其他制作阶段要求修改人物/场景/道具资产时，回到 `visual-asset-prompt-design`；修改导演节拍、站位、表演、动作或镜头时，回到 `storyboard-development`；修改生成段、时间轴或素材接线时，调用 `shot-prompt-design`；修改独立配音、音效、音乐或声桥时，调用 `audio-editing-design`。读取对应任务锚点和完整模块后，先修专业来源，再复核受影响的P11/P12/P13引用及本技能相关审查项。全局阶段路由与跨阶段任务对象路由以 `ancient-text-to-drama` 为准；本技能不另建第二套路由表。


<!-- N2D-P14-T01 -->
### N2D-P14-T01｜全范围内容与目标覆盖

对照正式剧本核对人物、事件、对白、动作、场景、道具、特效和声音覆盖。调用 N2D-P14-M01。

<!-- N2D-P14-T02 -->
### N2D-P14-T02｜跨阶段连续性审查

读取 `../visual-asset-prompt-design/references/style-library/translation.md`（N2D-STYLE-TRANSLATE），核对已确认风格基准与实际变更范围。检查人物视觉身份、造型、场景空间、站位、动作、道具、光线和声音的连续性。调用 N2D-P14-M02。

<!-- N2D-P14-T03 -->
### N2D-P14-T03｜提示词展开与可复制性

将资产ID和引用展开为完整、可独立复制的图像/视频/音频提示词；不得残留“同上”“见前文”、未解析占位符或仅供内部识别的缩写。调用 N2D-P14-M03。

<!-- N2D-P14-T04 -->
### N2D-P14-T04｜冲突与全量质量审查

复用 N2D-P12-M05；按已确认模型及版本传入 model_adapter（模型注册标识），读取统一能力配置；未注册时按 N2D-P12-M01 建立能力记录。

按 N2D-STYLE-TRANSLATE（`../visual-asset-prompt-design/references/style-library/translation.md`）检查视觉记录的基准缺失、冲突及独立范围依据。检查不同提示词之间是否互相冲突，特别是场景母版是否无人、人物提示词是否混入剧情身份、视频提示词是否引入未经P11设计及P12生成段规划确认的切镜或机位变化（合法单镜、多镜及镜内相位拆分均可通过）、光线是否有来源、参考素材职责是否清楚。复用 N2D-P12-M08 的唯一质量审查规则，调用 N2D-P14-M04；不得复制第二套质量控制器。

<!-- N2D-P14-T05 -->
### N2D-P14-T05｜汇编交付与用户验收

按 N2D-STYLE-TRANSLATE（`../visual-asset-prompt-design/references/style-library/translation.md`）核对交付风格证据，机械匹配不等于专业验收。输出可维护源稿和独立执行稿，完成文本审查后提交用户验收。调用 N2D-P14-M05。

## 模块导航

- N2D-P14-M01：references/prompt-assembly-and-review.md，正式剧本与全范围覆盖。
- N2D-P14-M02：references/prompt-assembly-and-review.md，人物/空间/状态及跨阶段连续性。
- N2D-P14-M03：references/prompt-assembly-and-review.md，资产引用展开与独立复制。
- N2D-P14-M04：references/prompt-assembly-and-review.md，提示词冲突、声画与全量终审；复用 N2D-P12-M08。
- N2D-P14-M05：references/prompt-assembly-and-review.md，可维护源稿、独立执行稿及交付验收。

终审遵守 `references/prompt-assembly-and-review.md`。

视频提示词按 N2D-P12-M05 审查；同时依据实际模型能力配置核对参考容量及生成时长。

## 最终交付产物与阶段交接

P14是跨阶段审查和派生交付层，不是P10—P13专业事实源。不得复制并维护第二份人物、分镜、生成段或声音事实；所有审查证据和执行稿必须能够回溯到实际源产物及版本。

- 使用项目索引执行 `python scripts/n2d.py compile package --input PACKAGE.json --config PROJECT.json --workline LINE --range RANGE`。输入中的 `expected_targets` 必须是已批准的实际交付范围；`ordered_batches` 保留交付顺序；每个来源引用显式映射 `covers_target_ids`。不得把未索引、未提供、未适用或计划素材混为一类。
- `source_catalog` 是共享项目索引的只读解析目录，不是P14复制的资产库。项目模式下必须使用编译器实时解析的P10—P13来源及精确版本；不以文件名猜测来源，不用未消费的目录记录冒充实际交付输入。
- P14输出的可维护源稿、独立执行稿和交付索引均为派生结果。将既有 PACKAGE.json 编译请求（含实际执行文本及目标映射）作为可维护源稿登记为 `production_prompt_package`，owner_task为 `N2D-P14-T05`，并记录稳定artifact_id、实际路径、revision、workline和range。修订内容必须回到对应P10/P11/P12/P13源任务，再重新展开及复核。
- P14阶段提交前，P10、P11、P12必须在同一项目/工作线/批次范围内完成用户验收；P13必须accepted，或已由用户明确确认not_applicable。重新核验上游报告、产物版本及P12/P13跨阶段引用；任何过期或失效来源均阻止最终交接。提交与确认时均重新解析登记的 PACKAGE.json，校验实际来源属于有效上游验收范围，且覆盖状态为 OK；not_provided 不得通过正式验收。独立执行稿使用同一请求编译输出，专业终审核对两者一致性。

正式 P14 交接还须覆盖当前工作线和验收范围内已验收的全部 P12 生成段记录；多个交付包可合并计算覆盖，不能通过缩减自声明目标规避遗漏。`P14_PACKAGE_SEGMENT_COVERAGE_INCOMPLETE` 表示仍有已验收生成段未进入交付包。机械覆盖不替代专业执行稿审查。
- N2D-P14-T01、N2D-P14-T02、N2D-P14-T03、N2D-P14-T04、N2D-P14-T05完成、专业审查结论及未决项写入交付报告、最终包和交付索引登记后，提交P14阶段交接。机械校验通过不等于内容审查通过，也不等于用户验收；只有用户明确确认最终交付包及其版本后，P14才标记accepted。

验收只覆盖文本准确性、完整性、一致性和可执行性；不声称实际生图、生视频、配音、混音或成片验证通过。创作阶段不运行CI；技能开发测试与作品创作验收分开。发现剧本事实问题须提交用户裁定。
