# Novel to Drama Skills

面向用户已经选定的中国古代作品，从原著研究、故事挖掘、改编开发、正式剧本到 AI 影视制作提示词开发。不负责选库、选书或推荐作品。

## 两个平行总控入口

本项目最终采用两个完全平行、互相独立的总控技能，不是 P1—P14 的前后工作流：

| 总控技能 ID | 职责范围 | 独立初始化 |
|---|---|---|
| `drama-director` | P1—P9 剧本开发 | 独立剧本开发 P0、配置与状态 |
| `storyboard-director` | P10—P14 导演分镜提示词开发 | 独立制作 P0、配置与状态 |

两个总控可以分别启动，不互相调用，不共享 P0、配置、状态、任务/资源注册表或运行时脚本。制作总控可以接收用户直接提供的剧本文件作为只读输入，但不依赖剧本开发总控、P9 状态或验收结果；不建立 P9→P10 自动交接。

**迁移状态：** 两个技能入口、独立 P0 契约、配置 Schema 和状态 Schema 已在 I-A 创建。当前 P0 采用对话式 dry-run/用户确认初始化，尚未提供独立 CLI/运行脚本；制作任务/资源注册表已迁入 `storyboard-director/references/`，机械解析器尚未迁移。旧总控暂时保留为迁移源，不能作为新总控的运行时公共服务；必须等后续脚本迁移、引用修复和独立验收完成后才退役。

## 阶段、技能与交付

技能位于 `.agents/skills/`。总控负责独立初始化契约和阶段路由；阶段技能负责具体专业任务。总控与阶段技能身份不得混淆。当前机械 CLI 尚未拆分，不得用旧统一 CLI 冒充新总控独立初始化。

| 阶段 | 平行总控 | 阶段技能 | 核心交付 |
|---|---|---|---|
| P0-A | `drama-director` | 总控自身初始化 | 剧本开发项目范围、输入与独立状态 |
| P1 | `drama-director` | `original-work-research` | 完整、忠实、可读的正文定本 |
| P2 | `drama-director` | `original-work-research` | 原著整体研究 |
| P3 | `drama-director` | `story-mining` | 故事识别与边界 |
| P4 | `drama-director` | `story-mining` | 独立故事档案 |
| P5 | `drama-director` | `drama-adaptation-development` | 影视改编研究 |
| P6 | `drama-director` | 总控自身承接 | 用户选择及开发授权 |
| P7 | `drama-director` | `ai-screenplay-development` | 故事大纲与人物开发 |
| P8 | `drama-director` | `ai-screenplay-development` | 分集或分场结构 |
| P9 | `drama-director` | `ai-screenplay-development` | 正式剧本 |
| P0-B | `storyboard-director` | 总控自身初始化 | 制作范围、规格、剧本输入与独立状态 |
| P10 | `storyboard-director` | `visual-asset-prompt-design` | 视觉风格及资产提示词库 |
| P11 | `storyboard-director` | `storyboard-development` 及七个专业技能 | 导演分镜与专业镜头设计 |
| P12 | `storyboard-director` | `shot-prompt-design` | 逐镜图像及视频提示词 |
| P13 | `storyboard-director` | `audio-editing-design` | 声音提示词及剪辑方案 |
| P14 | `storyboard-director` | `ai-production-prompt-development` | 完整制作提示词包的覆盖审查与交付验收 |

`ai-screenplay-development` 始终是 P7—P9 阶段技能；`ai-production-prompt-development` 始终是 P14 阶段验收技能。二者都不是总控。

## 执行与验收

双总控的职责、独立 P0、配置/状态隔离、脚本归属、references 扁平化、跨技能引用及旧总控退役条件，见 [双平行总控与技能目录规范整改设计](docs/implementation/parallel-orchestrators-and-skill-layout-design.md)。

P1—P9 阶段执行细节仍由各阶段技能维护；P10—P14 任务定义及资源注册表已复制归属 storyboard-director。统一 CLI/机械资源解析器尚未迁移，当前不能使用旧 CLI 作为两个新总控的运行时服务；相关脚本迁移在 I-B 独立完成。

各阶段核心产物使用稳定标记，例如：

`<!-- N2D-PHASE: N2D-P10 | artifact: 06-production-prompts/视觉资产库.md | status: ready_for_review -->`

项目状态、任务和核心产物按既有清单原位维护，不追加过程日志；历史由 Git 保存。上游变化时只复核受影响下游。

CI 仅用于技能包、开发脚本、测试和工作流的开发维护；P0—P14 创作阶段不接入 CI。GitHub Actions 只在技能/工具相关文件变更时运行单元测试与技能结构检查。当前旧版项目配置、任务资源及阶段输入仍可通过历史统一入口 `python scripts/n2d.py check --config FILE --part PART --phase PHASE` 手动检查；该入口将在脚本迁移批次中拆分，不能视为两个新总控的共享运行时接口。检查结果不替代内容审查或用户验收。命令现状见 [scripts/README.md](scripts/README.md)。

## 工作边界

- 原著事实、研究推断、改编创意分开；正文以实际正确、完整、可读为目标，不要求独立来源登记。
- 故事不按章节机械拆分；不预设影视规格，不擅自改变已验收剧本。
- P10—P14 采用公共资产引用及逐镜提示词，最终展开为可复制文本；当前项目视频生成目标为 Seedance 2.5，指定采用全能参考（R2V）模式，以文字提示词结合图片、视频、音频等参考素材；首帧/首尾帧、文生视频、视频编辑或延长是独立模式，仅在用户明确要求时切换。参考素材可包括人物/场景/道具图片、动作/运镜/白模视频、音色/对白/音乐音频及故事板等，不要求在本技能阶段实际生成媒体。故事板既用于导演审查，也可在用户提供实际图像素材时规划为全能参考。技能包不实际生成图像、视频或音频，不以成片或实测时长作为验收条件。
