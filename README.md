# Novel to Drama Skills

面向用户已经选定的中国古代作品，从原著研究、故事挖掘、改编开发、正式剧本到AI影视制作提示词开发。不负责选库、选书或推荐作品。

## 阶段、技能与交付

技能位于 `.agents/skills/`。调用时指定技能名和对应入口 `N2D-ENTRY-Px`，只执行当前阶段。

| 阶段 | 技能 | 核心交付 |
|---|---|---|
| P0 | ancient-text-to-drama | 项目范围与状态 |
| P1 | original-work-research | 完整、忠实、可读的正文定本 |
| P2 | original-work-research | 原著整体研究 |
| P3 | story-mining | 故事识别与边界 |
| P4 | story-mining | 独立故事档案 |
| P5 | drama-adaptation-development | 影视改编研究 |
| P6 | ancient-text-to-drama | 用户选择及开发授权 |
| P7 | ai-screenplay-development | 故事大纲与人物开发 |
| P8 | ai-screenplay-development | 分集或分场结构 |
| P9 | ai-screenplay-development | 正式剧本 |
| P10 | visual-asset-prompt-design | 视觉风格及资产提示词库 |
| P11 | storyboard-development | 完整文字分镜 |
| P12 | shot-prompt-design | 逐镜图像及视频提示词 |
| P13 | audio-editing-design | 声音提示词及剪辑方案 |
| P14 | ai-production-prompt-development | 完整制作提示词包 |

总控技能 ancient-text-to-drama 负责阶段调度；ai-production-prompt-development 负责 P10—P14 专项统筹与终审。P0—P9 为研究和剧本开发，P10—P14 为制作提示词开发。P6、P9 后须获用户授权进入下一开发环节。

## 执行与验收

阶段与入口定义见 [.agents/skills/ancient-text-to-drama/references/workflow-anchors.md](.agents/skills/ancient-text-to-drama/references/workflow-anchors.md)，验收规则见 [.agents/skills/ancient-text-to-drama/references/phase-validation-spec.md](.agents/skills/ancient-text-to-drama/references/phase-validation-spec.md)。

各阶段核心产物使用稳定标记，例如：
`<!-- N2D-PHASE: N2D-P10 | artifact: 06-production-prompts/视觉资产库.md | status: ready_for_review -->`。

项目状态、任务和核心产物按既有清单原位维护，不追加过程日志；历史由 Git 保存。上游变化时只复核受影响下游。

CI仅用于技能包、开发脚本、测试和工作流的开发维护；P0—P14创作阶段不接入CI。GitHub Actions只在技能/工具相关文件变更时运行单元测试与技能结构检查。项目配置、任务资源及阶段输入可通过统一入口 `python scripts/n2d.py check --config FILE --part PART --phase PHASE` 按需手动检查；检查结果不替代内容审查或用户验收，创作阶段也不以CI状态作为门禁。命令范围见 [scripts/README.md](scripts/README.md)。

## 工作边界

- 原著事实、研究推断、改编创意分开；正文以实际正确、完整、可读为目标，不要求独立来源登记。
- 故事不按章节机械拆分；不预设影视规格，不擅自改变已验收剧本。
- P10—P14 采用公共资产引用及逐镜提示词，最终展开为可复制文本；当前项目视频生成目标为 Seedance 2.5，指定采用全能参考（R2V）模式，以文字提示词结合图片、视频、音频等参考素材；首帧/首尾帧、文生视频、视频编辑或延长是独立模式，仅在用户明确要求时切换。参考素材可包括人物/场景/道具图片、动作/运镜/白模视频、音色/对白/音乐音频及故事板等，不要求在本技能阶段实际生成媒体。故事板既用于导演审查，也可在用户提供实际图像素材时规划为全能参考。技能包不实际生成图像、视频或音频，不以成片或实测时长作为验收条件。
