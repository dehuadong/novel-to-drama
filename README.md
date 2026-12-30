# Novel to Drama Skills

面向用户已经选定的中国古代作品，从原著研究、故事挖掘、改编开发、正式剧本到 AI 影视制作提示词开发。不负责选库、选书或推荐作品。

## 两个平行总控入口

本项目最终采用两个完全平行、互相独立的总控技能，不是 P1—P14 的前后工作流：

| 总控技能 ID | 职责范围 | 独立初始化 |
|---|---|---|
| `drama-director` | P1—P9 剧本开发 | 独立剧本开发 P0、配置与状态 |
| `storyboard-director` | P10—P14 导演分镜提示词开发 | 独立制作 P0、配置与状态 |

两个总控可以分别启动，不互相调用，不共享 P0、配置、状态、任务/资源注册表或运行时脚本。制作总控可以接收用户直接提供的剧本文件作为只读输入，但不依赖剧本开发总控、P9 状态或验收结果；不建立 P9→P10 自动交接。

**架构状态：** I-A—I-E 已完成。两个平行总控分别拥有独立 P0、配置、状态、CLI 和资源注册；跨技能引用已规范化，旧总控已退役，不保留兼容入口。

## 技能调用与资源引用

跨技能调用使用规范技能 ID；跨技能资源使用 `skill-id/references/filename.md#anchor` 逻辑定位，不绑定安装目录。具体规则见 [AGENTS.md](AGENTS.md) 与[目标架构设计](docs/implementation/parallel-orchestrators-and-skill-layout-design.md)。

## 阶段、技能与交付

当前仓库检出默认将技能安装在 `.agents/skills/`；这是本仓库的物理布局，不是技能运行时的固定要求。运行时通过技能自身位置发现 `SKILL_ROOT` 与 `SKILLS_DIR`。总控负责独立初始化契约和阶段路由；阶段技能负责具体专业任务。总控与阶段技能身份不得混淆。独立 CLI 分别见 [剧本开发](.agents/skills/drama-director/references/screenplay-cli.md) 与 [制作提示词](.agents/skills/storyboard-director/references/production-cli.md)。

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
| P11 | `storyboard-director` | `storyboard-development` 及七个横向专业技能（ACT/CAM/BLOCK/EDIT/FIGHT/VFX/DIR） | 导演分镜与专业镜头设计 |
| P12 | `storyboard-director` | `shot-prompt-design` | 逐镜图像及视频提示词 |
| P13 | `storyboard-director` | `audio-editing-design` | 声音提示词及剪辑方案 |
| P14 | `storyboard-director` | `ai-production-prompt-development` | 完整制作提示词包的覆盖审查与交付验收 |

`ai-screenplay-development` 始终是 P7—P9 阶段技能；`ai-production-prompt-development` 始终是 P14 阶段验收技能。二者都不是总控。

## 执行与验收

双总控的职责、独立 P0、配置/状态隔离、脚本归属、references 扁平化、跨技能引用及旧总控退役验收记录，见 [双平行总控与技能目录规范整改设计](docs/implementation/parallel-orchestrators-and-skill-layout-design.md)。

P1—P9 阶段执行细节仍由各阶段技能维护；P10—P14 任务定义及资源注册表已复制归属 storyboard-director。制作资源解析器归 B，总控之间不共享运行时。

各阶段核心产物使用稳定标记，例如：

`<!-- N2D-PHASE: N2D-P10 | artifact: 06-production-prompts/视觉资产库.md | status: ready_for_review -->`

项目状态、任务和核心产物按既有清单原位维护，不追加过程日志；历史由 Git 保存。上游变化时只复核受影响下游。

CI 仅用于技能包、开发脚本、测试和工作流的开发维护；P0—P14 创作阶段不接入 CI。GitHub Actions 只在技能/工具相关文件变更时运行单元测试与技能结构检查。制作侧通过独立 `production.py check` 手动核验；剧本开发侧通过独立状态命令读取状态。检查结果不替代内容审查或用户验收。命令现状见 [scripts/README.md](scripts/README.md)。

## 工作边界

- 原著事实、研究推断、改编创意分开；正文以实际正确、完整、可读为目标，不要求独立来源登记。
- 故事不按章节机械拆分；不预设影视规格，不擅自改变已验收剧本。
- P10—P14 采用公共资产引用及逐镜提示词，最终展开为可复制文本；当前项目视频生成目标为 Seedance 2.5，指定采用全能参考（R2V）模式，以文字提示词结合图片、视频、音频等参考素材；首帧/首尾帧、文生视频、视频编辑或延长是独立模式，仅在用户明确要求时切换。参考素材可包括人物/场景/道具图片、动作/运镜/白模视频、音色/对白/音乐音频及故事板等，不要求在本技能阶段实际生成媒体。故事板既用于导演审查，也可在用户提供实际图像素材时规划为全能参考。技能包不实际生成图像、视频或音频，不以成片或实测时长作为验收条件。

### 动作和视觉特效的独立使用

单独安装 `fight-scene-director` 或 `visual-effects-design` 时，从当前技能集合复制相应的完整目录，保留随附许可。完整交锋含动作特效由动作导演设计，仅修改效果或设计独立异象时使用视觉特效技能。两者均可直接接收场面描述。

写实动作 `realistic-combat-design`、武侠动作 `martial-combat-design`、玄幻与超自然表现 `fantasy-combat-design` 均在 `.agents/skills/`。可从完整技能集合按名称直接调用，也可单独复制所需技能的完整目录使用。三个独立包仅在用户明确点名时使用。P11 的动作与视觉特效仍由 `fight-scene-director` 和 `visual-effects-design` 分工，七个横向专业的调度不变。

查阅旧稿保留原任务、版本与定位。复算使用与原记录匹配的历史提交和完整安装集，在隔离副本操作。缺少版本时标记未核。在制稿经授权后按同版事实重新判型、执行并核对邻镜，不能替换旧编号或沿用签收。
