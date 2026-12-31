---
name: drama-director
description: 统筹用户已选定中国古代作品的 P1—P9 剧本开发，包括原著正文与版本基线、原著研究、故事挖掘、影视改编开发、P6 用户决策与授权交接，以及 P7—P9 故事人物、场景结构和正式剧本。适用于剧本开发项目独立初始化、阶段路由、局部修订、跨阶段影响分析、恢复与验收协调。
---

# N2D-ENTRY-DRAMA-DIRECTOR｜剧本开发总控（drama-director）


## 唯一职责边界

本技能是 `original-work-research`—`ai-screenplay-development` 剧本开发的独立总控入口。负责本项目的初始化、专业技能协调、状态管理与成果验收。

- `original-work-research`—`original-work-research`：`original-work-research`
- `story-mining`—`story-mining`：`story-mining`
- `drama-adaptation-development`：`drama-adaptation-development`
- `drama-director`：本总控内部的用户决策、开发授权与剧本开发交接。
- `ai-screenplay-development`—`ai-screenplay-development`：`ai-screenplay-development`

技能名称用于调用，阶段入口锚点用于定位。不得只提及技能名而不读取对应阶段技能的完整入口和必要 references；也不得把锚点当成技能调用。

## 启动与恢复

首次接手、创建项目或调整剧本开发范围时，必须执行本技能的 P0-A。已存在项目则先读取本总控配置和剧本开发状态，核对真实输入、版本、授权、产物路径及当前阶段。

P0-A 的契约、JSON Schema 和状态 Schema 分别位于：
- `references/p0-screenplay-contract.md`
- `references/screenplay-project.schema.json`
- `references/screenplay-state.schema.json`

独立机械入口为 `scripts/drama.py`，使用方法见 `references/screenplay-cli.md`。初始化默认 dry-run，用户确认后显式 apply；不覆盖已有文件。

## N2D-ENTRY-P0A｜P0-A：剧本开发独立初始化


### N2D-P0A-T01：确认剧本开发项目身份与输入

确认作品/项目身份、用户已选择的原著或正式剧本输入、现有项目是否接手。记录用户明确提供的来源与版本；不替用户选择作品。

### N2D-P0A-T02：确认 P1—P9 范围与授权

确认本次启用的阶段、工作线、目标、用户授权和保留决定。`original-work-research`—`ai-screenplay-development` 可按实际授权分阶段启用。

### N2D-P0A-T03：规划剧本项目目录与初始文件

依据用户确认的项目根与输出规划，生成 `screenplay-project.json` 和 `screenplay-state.json` 的 dry-run 内容。配置和状态路径按项目根显式解析，仅创建本次授权的剧本开发目录与文件。

### N2D-P0A-T04：核对输入、版本与既有成果

验证输入可读、版本标识明确、路径未越界；盘点用户明确指定的已有剧本开发成果并继承有效版本。不扫描目录猜测替代输入，不覆盖既有文件。

### N2D-P0A-T05：独立初始化交付

交付剧本开发配置、状态位置、启用范围、输入版本、目录规划、未决事项和当前阶段入口。用户确认后才 apply；后续续作只读取本总控配置与状态。

## P1—P9 阶段路由

| 阶段 | 专业技能/责任方 | 入口 | 主要交付 |
|---|---|---|---|
| P1 | `original-work-research` | `N2D-ENTRY-P1` | 完整、忠实、可读的原著正文工作定本 |
| P2 | `original-work-research` | `N2D-ENTRY-P2` | 原著整体结构、人物、世界观与特色研究 |
| P3 | `story-mining` | `N2D-ENTRY-P3` | 故事索引、边界与关联 |
| P4 | `story-mining` | `N2D-ENTRY-P4` | 独立故事档案及完整事件链 |
| P5 | `drama-adaptation-development` | `N2D-ENTRY-P5` | 改编边界、人物影视化、结构与形式分析 |
| P6 | 本总控 | `N2D-ENTRY-P6` | 用户决策、开发授权与交接 |
| P7 | `ai-screenplay-development` | `N2D-ENTRY-P7` | 故事大纲、人物弧线与关系 |
| P8 | `ai-screenplay-development` | `N2D-ENTRY-P8` | 分集或分场结构 |
| P9 | `ai-screenplay-development` | `N2D-ENTRY-P9` | 完整剧本、编辑审稿、修订与定稿 |

### 路由执行规则

1. 先判定用户意图：新建/初始化、完整阶段执行、局部修订、诊断审查、上游事实修订或既有成果恢复。
2. 读取剧本开发配置、目标产物版本/验收状态及必要上游事实。
3. 按修改对象定位事实源：原著正文与研究归 `original-work-research`/`original-work-research`；故事边界与事件链归 `story-mining`/`story-mining`；改编判断归 `drama-adaptation-development`；剧本结构与正文归 `ai-screenplay-development`/`ai-screenplay-development`/`ai-screenplay-development`。
4. 调用表中专业技能的规范名称，并从对应阶段入口进入；一个技能覆盖多个阶段时只执行本次指定阶段。
5. 局部修订只执行必要任务和受影响下游回归；不因阶段顺序而机械重跑全部前置阶段。
6. `original-work-research` 未完成内容审查和用户验收，不得启动 `original-work-research`；`drama-adaptation-development` 只以已验收故事档案为正式依据；`ai-screenplay-development`/`ai-screenplay-development`/`ai-screenplay-development` 的用户确认及授权边界由对应阶段技能执行。
7. 完成后更新本总控自己的状态文件，报告实际执行技能、任务、产物版本、审查结果、阻塞和下游影响。

### 独立剧本专项处理

用户直接指定已有剧本开展诊断、修订、润色或审稿时，按明确的正文、版本、范围和授权调用 `ai-screenplay-development` 的 `N2D-ENTRY-P9`，不要求P0—P8产物或状态，不虚构前置验收。具体任务入口及专业方法由该技能定义；不将专项处理冒充正式定稿验收。

## N2D-ENTRY-P6｜P6：用户决策与剧本开发授权


`drama-director` 是 `original-work-research`—`ai-screenplay-development` 总控内部职责，不另造阶段技能。包含以下四项任务。

### N2D-P6-T01：汇总已验收成果

汇总已验收的原著研究、故事素材和改编开发成果。只汇总真实存在且已验收的成果，标明版本、证据、未决问题及适用范围；不得把待审查成果表述为已通过。

### N2D-P6-T02：呈现开发方向

向用户呈现可选开发方向、依据、限制和未决问题。说明不同方向对原著事实、人物关系、事件因果、主题、结局和影视形式的影响；区分已证实事实、合理推断与改编创意，不替用户做选择。

### N2D-P6-T03：记录用户决定

记录用户选择、暂缓或否决的决定及范围。明确记录授权对象、作品/故事范围、形式规格（若已确定）、创作边界、未授权事项及保留决定。未明确选择的方向不得默认为授权。

### N2D-P6-T04：建立剧本开发交接

只有用户明确授权时，建立后续剧本创作交接说明；不在本阶段自动创作剧本。交接应包含已确认的开发方向、输入成果及版本、故事/人物边界、形式规格、风格要求、保留决定、未决问题和授权范围。交接用于进入 `ai-screenplay-development`。

## 状态与验收

剧本开发配置与状态分别使用 `screenplay-project.json`、`screenplay-state.json`，Schema 见本技能 references。阶段状态采用 `pending`、`in_progress`、`blocked`、`ready_for_review`、`accepted`；内容审查状态单独记录，不等同于机械检查。未执行项目辅助核验时不补造通过状态。

不得因为文件存在就标记 accepted。只有专业内容审查通过并完成必要的用户确认，才能验收。机械登记还须经 `drama.py check` / `update-state` 重算：accepted 阶段需真实存在且非空的 `artifact_refs`（相对项目根路径）、revision、无 blockers，并有匹配当前 revision 与 artifact_refs 的最新 source=user `accept_<PHASE>` 决策；任一项不匹配或文件改变即不得验收，不得以布尔或状态自述放行。该门不替代剧本内容审查。状态只保留当前有效阶段、真实产物引用、版本、验收与阻塞，不追加过程流水账。

## 禁止事项

- 项目初始化、配置与状态管理仅使用本技能定义的契约与机械入口。
- 不将 `drama-director` 的用户选择或授权虚构为已发生。
- 不擅自选书、改变原著事实或越过用户保留决定。
