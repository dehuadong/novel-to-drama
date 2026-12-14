# I-D 跨技能引用盘点与整改映射

> 范围：Issue #540。盘点对象为当前有效技能入口、References、任务/资源注册、脚本、测试/fixtures、CI 与现行开发文档。旧总控目录仅作为 I-E 前的迁移来源，不作为有效运行时目标。

## 引用分类与统一判据

| 类型 | 合法形式 | 判定 |
|---|---|---|
| 跨技能调用 | 规范技能 ID，例如 `cinematography-design` | 调用目标是技能入口，不用文件路径模拟调用 |
| 跨技能资源 | 仓库根路径 + 资源锚点 | 必须定位到真实文件及完整锚点 |
| 同技能内部资源 | 文件名、内部路径及锚点 | 允许相对路径，不机械判错 |
| 作品产物 | 项目配置指定的产物路径 | 按作品项目根和实际配置解析 |
| Python 模块导入 | 实际包结构及稳定加载方式 | 不做字符串式文件路径替换 |

## 已确认的跨技能引用映射

| 来源技能/文件 | 目标技能/资源 | 责任与用途 | 统一引用 |
|---|---|---|---|
| `acting-performance-design/SKILL.md` | `storyboard-development` 世界状态契约 | 动态位置、姿态、持物、伤损与跨镜事实 | `.agents/skills/storyboard-development/references/world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT` |
| `acting-performance-design/SKILL.md` | `storyboard-development` 专业审查契约 | 跨专业返修、影响分析与原任务恢复 | `.agents/skills/storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT` |
| `acting-performance-design/SKILL.md` | `storyboard-development` 节拍/动作方法 | 节拍与共享动作记录 | `.agents/skills/storyboard-development/references/director-decision-and-beats.md#N2D-P11-M01`；`.agents/skills/storyboard-development/references/combat-construction-and-load.md#N2D-P11-TPL-ACTION` |
| `cinematography-design/SKILL.md` | `storyboard-development` 世界状态、专业审查 | 摄影以既有动态事实为输入；回退按专业契约执行 | 对应 `N2D-P11-WORLD-STATE-CONTRACT`、`N2D-P11-PROFESSIONAL-REVIEW-CONTRACT` 锚点 |
| `editing-and-transition-design/SKILL.md` | `shot-prompt-design` 生成段/连续性资源 | 区分剪辑事实与P12生成段、时间域及跨段连续性 | `.agents/skills/shot-prompt-design/references/generation-segment-planning.md#N2D-P12-M02`；`.agents/skills/shot-prompt-design/references/segment-continuity-and-editing.md#N2D-P12-M06` |
| `editing-and-transition-design/SKILL.md` | `storyboard-development` 与 `storyboard-director` | 状态事实、跨专业审查及P11横向回退 | 对应世界状态、专业审查、`N2D-P11-HORIZONTAL-CALL-CONTRACT` 锚点 |
| `scene-blocking-design/SKILL.md` | `visual-asset-prompt-design` 白模/空间资产 | 固定空间、白模和多层空间输入 | `.agents/skills/visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#N2D-P10-M08` |
| `scene-blocking-design/SKILL.md` | `storyboard-development` 世界状态、专业审查 | 空间动态事实和跨专业返修 | 对应世界状态与专业审查资源锚点 |
| `martial-combat-design/SKILL.md`、`realistic-combat-design/SKILL.md`、`fantasy-combat-design/SKILL.md` | `storyboard-development` 共享动作、状态、专业审查 | 动作因果、状态事件、责任回退；专业包只消费共享正本 | 对应 `N2D-P11-COMBAT-CONSTRUCTION-AND-LOAD`、`N2D-P11-WORLD-STATE-CONTRACT`、`N2D-P11-PROFESSIONAL-REVIEW-CONTRACT` 锚点 |
| `fantasy-combat-design/SKILL.md` | `cinematography-design` 摄影核心 | 玄幻动作摄影需要通用摄影几何、光学和运镜 | `.agents/skills/cinematography-design/references/camera-core.md#N2D-P11-CAM-M01` |
| `storyboard-development/SKILL.md` | `storyboard-director` P11横向路由与工作流契约 | P11专业分流、授权、回退、影响分析与原任务恢复 | `.agents/skills/storyboard-director/references/p11-horizontal-routing.md#N2D-P11-HORIZONTAL-ROUTING`；`.agents/skills/storyboard-director/references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT` |
| `storyboard-development/SKILL.md`、`shot-prompt-design/SKILL.md`、`ai-production-prompt-development/SKILL.md` | `visual-asset-prompt-design` 风格转译资源 | P11/P12/P14继承已确认风格基准并记录转译证据 | `.agents/skills/visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE` |
| `storyboard-development/SKILL.md` | `fantasy-combat-design` VFX模板 | P11引用FANTASY专业模板，不复制模板正本 | `.agents/skills/fantasy-combat-design/references/templates-and-review.md#N2D-P11-TPL-VFX` |
| `story-mining/SKILL.md` | `drama-director` P3/P4阶段映射 | P3/P4任务定义仍由 story-mining 持有；A只提供阶段映射与回退协议 | `.agents/skills/drama-director/references/screenplay-workflow-anchors.md#N2D-ENTRY-P3`、`#N2D-ENTRY-P4` |

## 旧总控依赖迁移

| 旧总控有效内容 | 新责任方 | 迁移结果 |
|---|---|---|
| P1—P9阶段路由、独立P0-A、P6用户决策 | `drama-director` | A拥有独立入口、阶段映射和自己的工作流锚点 |
| P10—P14阶段路由、独立P0-B、制作CLI/Schema/状态 | `storyboard-director` | B拥有独立入口、任务/资源注册表、生产CLI和状态 |
| P11七个专业包的入口/任务分流表 | `storyboard-director` | 迁入 `references/p11-horizontal-routing.md`，登记为B资源 |
| P11跨专业授权、诊改、状态核对与原任务恢复契约 | `storyboard-director` | 迁入B的 `production-workflow-anchors.md` |
| P11纵向整场协调、镜头/状态事实源 | `storyboard-development` | 保持为P11阶段技能；通过B规范路由引用，不再读取旧总控 |
| P1—P9任务和专业方法 | 各自阶段技能；A负责总控协调 | 不建立新的P1—P9机械任务注册表 |

## 测试与机械核验映射

| 测试/工具 | 迁移与核验目标 |
|---|---|
| `tests/test_cross_stage_skill_routing.py` 与 `tests/fixtures/cross_stage_skill_routing_cases.json` | RT-15初始化路线改为A的P0-A；P1—P9/P10—P14分别由A/B映射 |
| `tests/test_skill_routing_consistency.py` | 分别读取A/B工作流锚点；验证P1—P9与P10—P14分离，P11路由读取B持有的横向路由资源 |
| `tests/test_module_reference_policy.py` | P10—P14任务与资源注册仅从B读取；工作流范围分别核对A/B |
| `tests/test_n2d_resources.py` | P10—P14与P11专业资源装配核验使用B注册表和B工作流 |
| `scripts/skill_validation.py` | 技能入口核验按A/B独立入口；仓库根定位的Markdown链接从仓库根解析 |
| `tests/test_cross_skill_reference_contract.py` | 全量扫描有效技能、测试、fixtures、脚本、CI与现行入口文档；检测跨技能相对路径、资源路径缺失/锚点缺失、旧总控有效依赖，并包含负向样例 |

## 不纳入整改的合法情况

- 同一技能目录内部的资源文件名/内部路径引用。
- 作品配置中按项目根解析的剧本、分镜、资产和视频提示词产物路径。
- Python 模块导入、包内相对导入或显式模块加载；必须依据真实包结构审查，不进行文件路径替换。
- 旧总控目录内部的历史资源互引；I-D只禁止其他现行组件依赖旧总控，目录删除留给I-E。
- 研究报告、迁移来源、历史审查记录中对旧架构的事实性描述。

## 验收状态

本清单记录本批已定位并迁移的责任关系。完整覆盖由 `test_cross_skill_reference_contract.py` 对当前有效文件树执行：所有跨技能相对路径必须归零；所有仓库根资源引用必须存在且锚点可解析；旧总控在其自身目录之外不得保留现行运行时路径。CI结果与最终文件树核验作为本批验收证据。
