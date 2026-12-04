# Novel to Drama Skills

面向**用户已经选定的中国古代作品**，提供原著研究、独立故事挖掘和影视改编开发技能。

> 本仓库不负责选库、选书或推荐作品。选定作品是工作前提。

## 技能结构

技能统一放在 `.agents/skills/`：

| 技能 | 职责 | 工作锚点 |
|---|---|---|
| `ancient-text-to-drama` | 总控、阶段编排、锚点状态、成果验收与回退 | N2D-P0、N2D-P6 |
| `original-work-research` | 原著版本、文本、整体结构、人物、世界观研究 | N2D-P1 ～ N2D-P2 |
| `story-mining` | 故事单元识别、故事边界、独立故事档案 | N2D-P3 ～ N2D-P4 |
| `drama-adaptation-development` | 改编边界、人物影视化、戏剧结构和形式开发 | N2D-P5 |

## 阶段调用关系

阶段锚点与技能调用不是同一件事：`N2D-Px` 表示项目阶段，调用时必须同时指定技能名和该技能内的入口锚点 `N2D-ENTRY-Px`。具体映射及调用协议以总控技能的阶段调用路由和 `.agents/skills/ancient-text-to-drama/references/workflow-anchors.md` 为准。

例如：
- 执行 P3：调用 `story-mining`，定位 `N2D-ENTRY-P3`，只做故事单元识别。
- 执行 P4：再次调用 `story-mining`，定位 `N2D-ENTRY-P4`，依据 P3 故事索引逐个建档。
- 执行 P5：调用 `drama-adaptation-development`，定位 `N2D-ENTRY-P5`，只对已具备依据的故事做影视改编开发。

## 三类独立成果

1. **原著研究档案**：回答作品是什么、原著写了什么、版本和文本依据是什么。
2. **独立故事素材档案**：回答原著有哪些具体故事、每个故事如何发生和结束。
3. **影视改编开发档案**：回答具体故事如何影视化、哪些必须保留、哪些可以扩展。

三类成果分别管理、分别验收、相互引用，不合并成一份报告。

## 锚点工作流

```text
用户已选定作品
    |
    v
N2D-P0 接手与范围确认
    |
    v
N2D-P1 原文与版本基线
    |
    v
N2D-P2 原著整体研究
    |
    v
N2D-P3 故事单元识别
    |
    v
N2D-P4 独立故事建档
    |
    v
N2D-P5 影视改编开发
    |
    v
N2D-P6 用户决策与后续剧本开发交接
```

阶段锚点（`N2D-P0` 至 `N2D-P6`）状态和迁移规则由总控技能的 `references/workflow-anchors.md` 定义。核心产物应使用稳定锚点注释，例如：

`<!-- N2D-PHASE: N2D-P4 | artifact: 02-story-dossiers/S001-故事名.md | status: ready_for_review -->`

每个项目在自己的工作目录中维护 `00-project/workflow-state.md`。不满足退出条件不得推进；上游资料变更时必须检查下游产物。

## 项目阶段核验

项目执行不只检查技能格式，还要检查每个阶段的输入、实际任务覆盖、产物登记、来源证据、跨文件引用、状态迁移和下游变更影响。

- 阶段核验契约：`.agents/skills/ancient-text-to-drama/references/phase-validation-spec.md`
- 核验分为自动结构/引用检查、专项内容审查和阶段验收；三者不能互相替代。
- Python 核验工具已提供：`scripts/validate_project.py`、`scripts/validate_artifacts.py`、`scripts/validate_skills.py`。
- 项目模板位于 `project-template/`；命令、检查范围和退出码见 `scripts/README.md`。
- 阶段开始前使用 `--checkpoint entry`，检查上游阶段和必需输入产物是否已验收；阶段交付使用默认的 `--checkpoint delivery`；产物深度检查单独运行 `validate_artifacts.py`。
- 自动核验只覆盖结构、登记、引用、路径和状态门禁，不替代原文与故事内容审查。

## 使用方式

- 研究指定作品整体：调用 `ancient-text-to-drama`，由总控调度 `original-work-research`。
- 挖掘该作品的具体故事：由总控进入 P3/P4，分别调用 `story-mining` 的 `N2D-ENTRY-P3` 或 `N2D-ENTRY-P4`。
- 对已核实故事研究影视改编：由总控进入 P5，调用 `drama-adaptation-development` 的 `N2D-ENTRY-P5`。
- 贯穿项目全程：优先由 `ancient-text-to-drama` 管理锚点、阶段交付和用户决策。

## 基本约束

- 以古籍原文、影印本、校注本和可靠整理本为依据。
- 原文事实、版本差异、推断、留白和改编创意必须分开。
- 故事单元不等于章节单元；不能按章节机械拆故事。
- 不以作品简介代替原著研究，不以简短题材概括代替完整故事梗概。
- 不预设集数；影视形式服从故事规模和质量。
- 未经用户确认，不把某个故事定为最终项目，也不自动开始剧本创作。

## AI影视制作提示词开发（P10—P14）

P7—P9由 ai-screenplay-development 执行，P9正式定稿并获授权后进入以下阶段。

| 阶段 | 技能 | 交付 |
|---|---|---|
| P10 | `visual-asset-prompt-design` | 视觉风格及资产提示词库 |
| P11 | `storyboard-development` | 完整文字分镜 |
| P12 | `shot-prompt-design` | 逐镜图像及视频提示词 |
| P13 | `audio-editing-design` | 配音、声音、配乐提示词及剪辑方案 |
| P14 | `ai-production-prompt-development` | 完整制作提示词包 |

采用公共资产引用与逐镜提示词组合，P14展开为可直接复制的文本。仅交付提示词和制作方案，不绑定生成平台，不生成实际媒体，不修改定稿剧本。时长仅为估算。
