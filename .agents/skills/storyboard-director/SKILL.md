---
name: storyboard-director
description: 统筹用户已授权剧本的 P10—P14 AI影视制作提示词开发，包括视觉资产、导演分镜、七个P11专业包、镜头/生成段提示词、声音剪辑及最终覆盖审查验收。适用于制作项目独立初始化、直接接收外部只读剧本、阶段路由、局部修订、制作域跨专业回退与验收协调；不负责原著研究、故事挖掘、改编开发或剧本创作。
---

# 导演分镜提示词总控（storyboard-director）

<!-- N2D-ENTRY-STORYBOARD-DIRECTOR | scope: P10-P14 -->

## 唯一职责边界

本技能是 P10—P14 制作提示词开发的独立总控入口，与 `drama-director` 完全平行，不是其下游或附属工作流。可在没有剧本开发总控目录、配置、状态或运行记录时独立启动。

- P10：`visual-asset-prompt-design`
- P11：`storyboard-development`，并按任务事实调用七个专业技能：`acting-performance-design`、`cinematography-design`、`scene-blocking-design`、`editing-and-transition-design`、`realistic-combat-design`、`martial-combat-design`、`fantasy-combat-design`。
- P12：`shot-prompt-design`
- P13：`audio-editing-design`
- P14：`ai-production-prompt-development`（阶段验收技能，不是总控）。

本总控不执行 P1—P9，不读取剧本开发总控配置或状态。用户直接提供的剧本文件是普通的只读制作输入；可以是仓库内文件或外部文件，但必须由用户明确指定路径/版本/范围，不要求 P9 accepted、P9交接文件或剧本开发管理数据。

## 启动与恢复

首次接手、创建制作项目或调整制作范围时，必须执行独立 P0-B。已存在制作项目则只读取本技能的 `production-project.json` 和 `production-state.json`，以及用户授权的剧本输入与实际制作产物。不得探测、扫描或要求剧本开发侧配置和状态。

P0-B 的契约、JSON Schema 和状态 Schema 分别位于：
- `references/p0-production-contract.md`
- `references/production-project.schema.json`
- `references/production-state.schema.json`

本批定义独立的对话式初始化契约与数据结构，不提供机械 CLI/脚本。不得调用旧统一 CLI、旧公共 P0 或剧本开发侧初始化器来代替 P0-B；不得声称已通过机械初始化。制作任务/资源注册表与任务定义由本技能持有，见 `references/task-definitions.json` 和 `references/resource-registry.json`。它们是独立的制作侧副本/登记事实源，不依赖旧总控目录。当前批次尚未将统一 CLI 资源解析器迁入本技能；因此不得使用旧 CLI 装配这些资源，生产脚本迁移在后续批次处理。现有 P10—P14 阶段技能中如仍包含 `scripts/n2d.py` 或旧项目查询/任务/资源命令，这些命令在 I-B 前均视为 legacy blocker，不得调用；当前只能通过阶段技能正文和已登记的专业 references 手动执行，并如实标注机械装配未完成。P10—P14 通过规范阶段技能入口与各自 references 执行。

## P0-B：制作项目独立初始化

<!-- N2D-ENTRY-P0B | phase: N2D-P0B -->

<!-- N2D-P0B-T01 -->
### N2D-P0B-T01：确认制作项目身份与剧本输入

确认制作项目身份和用户明确授权的剧本输入。剧本输入必须有可读路径、非空修订/版本标识和适用范围；外部路径标记为只读。若用户直接指定已有剧本，不要求或虚构 P9 accepted/READY_FOR_HANDOFF，不读取剧本开发侧状态来补齐资料。正文 SHA-256 只有实际读取后才可计算；不得伪造摘要或推断版本。

<!-- N2D-P0B-T02 -->
### N2D-P0B-T02：确认制作范围、规格与授权

确认启用阶段、工作线、目标媒介/画幅/时长/模型及用户明确要求的制作规格。未知或未确认字段保持未决，不以旧项目值填充。不得设置 P1—P9 阶段开关或开发授权。

<!-- N2D-P0B-T03 -->
### N2D-P0B-T03：规划制作目录与初始文件

依据用户确认的制作根目录和输出规划，生成 `production-project.json` 与 `production-state.json` 的 dry-run 内容。目录、配置和状态路径只按制作根解析；不创建剧本开发目录或状态。

<!-- N2D-P0B-T04 -->
### N2D-P0B-T04：核对剧本输入与制作成果

验证用户指定剧本可读、版本标识有效、只读边界清楚；盘点用户指定的既有制作成果并继承有效版本。不扫描项目目录猜测替代剧本，不要求 P1—P9 状态。

<!-- N2D-P0B-T05 -->
### N2D-P0B-T05：独立初始化交付

交付制作配置、状态位置、剧本输入引用、制作规格、启用范围、目录规划、未决事项和当前阶段入口。用户确认后才 apply；后续续作只读取本总控配置、状态及授权的只读剧本输入。

## P10—P14 阶段路由

| 阶段 | 专业技能/责任方 | 入口 | 主要交付 |
|---|---|---|---|
| P10 | `visual-asset-prompt-design` | `N2D-ENTRY-P10` | 视觉风格、人物/场景/道具/特效资产提示词 |
| P11 | `storyboard-development` | `N2D-ENTRY-P11` | 导演节拍、逐镜分镜、空间/世界状态及按需故事板 |
| P12 | `shot-prompt-design` | `N2D-ENTRY-P12` | 生成段、时间轴、参考素材接线和视频提示词 |
| P13 | `audio-editing-design` | `N2D-ENTRY-P13` | 配音、环境/动作声、音乐、声桥及剪辑设计 |
| P14 | `ai-production-prompt-development` | `N2D-ENTRY-P14` | 覆盖、连续性、引用展开、冲突审查与交付验收 |

### P11 七个专业技能路由

七个专业技能均属于 P11 横向专业能力，不构成额外阶段。依据实际修改对象调用，不因当前阶段或任务熟悉程度省略必需的专业模块。

| 专业对象 | 技能 | 责任范围 |
|---|---|---|
| 人物表演 | `acting-performance-design` | 可见表演、动作反应、情绪行为和人物声音表现 |
| 摄影 | `cinematography-design` | 机位、构图、镜头光学、运动及视觉连续性 |
| 空间/群像调度 | `scene-blocking-design` | 空间拓扑、人物站位、路径、轴线和群体运动 |
| 剪辑/转场 | `editing-and-transition-design` | 镜间关系、切点、转场及节奏组织 |
| 写实动作 | `realistic-combat-design` | 写实动作因果、接触、反馈与战术可读性 |
| 武侠动作 | `martial-combat-design` | 武侠动作设计、武器/招式与动作节奏 |
| 玄幻动作 | `fantasy-combat-design` | 术法、特效动作机制、视觉反馈及规则连续性 |

### 路由执行规则

1. 先判定任务是新建、完整阶段执行、局部修订、诊断审查、专业事实回退或既有成果恢复。
2. 只读取本制作项目配置、制作状态、用户授权剧本输入和本轮必要的上游资产/分镜成果；不得读取剧本开发侧管理文件。
3. 按事实源路由：P10资产身份归P10；导演节拍、空间、表演、摄影、动作及分镜状态归P11相应技能；生成段与视频提示词归P12；独立后期声音归P13；P14只做覆盖、连续性、展开、冲突和交付审查。
4. 调用规范技能名并进入指定阶段入口；P11专业任务调用对应专业技能入口。锚点只定位，不替代技能调用。
5. 局部修订先修专业事实源，再依据真实引用关系复核受影响下游；不机械重跑整个制作阶段。
6. P14发现上游事实错误时，返回产生该事实的专业技能修正；P14不覆盖或重写上游专业决策。
7. 更新本制作状态中的实际产物版本、验收状态和受影响依赖；不得创建剧本开发侧状态或自动同步。

## 状态与验收

制作配置和状态分别使用 `production-project.json`、`production-state.json`，Schema 见本技能 references。阶段状态采用 `pending`、`in_progress`、`blocked`、`ready_for_review`、`accepted`；内容审查状态独立记录。机械检查不等于专业内容审查或用户验收。

P10—P14 只交付文字提示词、参考素材规划和必要的提示词展开稿；不声称实际生成图像、视频或音频。模型参数只采用用户确认或已核实的能力资料，未确认字段留空，不得以旧 CLI 能力推断实际平台能力。

## 禁止事项

- 不执行、不读取、不路由 P1—P9。
- 不读取或依赖 `drama-director`、其配置、状态、资源注册或脚本。
- 不使用公共 `parts.screenplay/production` 配置容器。
- 不调用旧统一 P0/CLI 或旧总控资源注册表作为初始化或运行时服务。
- 不要求 P9 accepted 或内部 READY_FOR_HANDOFF；用户明确提供的剧本作为只读输入。
- 不自动回写剧本开发状态，不建立 P9→P10 自动交接。
- 不将 `ai-production-prompt-development` 误称为总控。
