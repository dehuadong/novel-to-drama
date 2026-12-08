---
name: ai-production-prompt-development
description: P14全量提示词覆盖审查、跨阶段连续性检查、提示词展开及最终交付验收。
---

# AI影视制作提示词总控与验收

<!-- N2D-ENTRY-P14 | skill: ai-production-prompt-development | phase: N2D-P14 -->

P10—P13分别调用视觉资产、故事板导演、镜头生成提示词和声音剪辑技能。P10以P0确认的可用剧本、实际范围、制作规格及授权为输入，不要求P9阶段已启用、accepted或其管理文件；后续阶段消费各自实际需要且已验收的上游成果。只生产文字、参考素材规划和必要的提示词展开稿，不实际生成媒体，不擅自修改正式剧本。

<!-- N2D-P14-T01 -->
### N2D-P14-T01｜全范围内容与目标覆盖

对照正式剧本核对人物、事件、对白、动作、场景、道具、特效和声音覆盖。调用 N2D-P14-M01。

<!-- N2D-P14-T02 -->
### N2D-P14-T02｜跨阶段连续性审查

检查人物视觉身份、造型、场景空间、站位、动作、道具、光线和声音的连续性。调用 N2D-P14-M02。

<!-- N2D-P14-T03 -->
### N2D-P14-T03｜提示词展开与可复制性

将资产ID和引用展开为完整、可独立复制的图像/视频/音频提示词；不得残留“同上”“见前文”、未解析占位符或仅供内部识别的缩写。调用 N2D-P14-M03。

<!-- N2D-P14-T04 -->
### N2D-P14-T04｜冲突与全量质量审查

检查不同提示词之间是否互相冲突，特别是场景母版是否无人、人物提示词是否混入剧情身份、视频提示词是否暗含多机位剪辑、光线是否有来源、参考素材职责是否清楚。复用 N2D-P12-M08 的唯一质量审查规则，调用 N2D-P14-M04；不得复制第二套质量控制器。

<!-- N2D-P14-T05 -->
### N2D-P14-T05｜汇编交付与用户验收

输出可维护源稿和独立执行稿，完成文本审查后提交用户验收。调用 N2D-P14-M05。

## 模块导航

- N2D-P14-M01：references/prompt-assembly-and-review.md，正式剧本与全范围覆盖。
- N2D-P14-M02：references/prompt-assembly-and-review.md，人物/空间/状态及跨阶段连续性。
- N2D-P14-M03：references/prompt-assembly-and-review.md，资产引用展开与独立复制。
- N2D-P14-M04：references/prompt-assembly-and-review.md，提示词冲突、声画与全量终审；复用 N2D-P12-M08。
- N2D-P14-M05：references/prompt-assembly-and-review.md，可维护源稿、独立执行稿及交付验收。

终审遵守 `references/prompt-assembly-and-review.md`。

视频提示词按 N2D-P12-M05 及 N2D-P12-ADAPTER-SEEDANCE25 审查。

验收只覆盖文本准确性、完整性、一致性和可执行性；不声称实际生图、生视频、配音、混音或成片验证通过。创作阶段不运行CI；技能开发测试与作品创作验收分开。发现剧本事实问题须提交用户裁定。
