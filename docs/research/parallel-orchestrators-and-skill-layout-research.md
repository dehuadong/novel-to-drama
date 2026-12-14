# 双平行总控与技能目录规范整改：现状研究

- 对应 Issue：[#532](https://github.com/dehuadong/novel-to-drama/issues/532)
- 基线：`main`（本次研究读取时的仓库默认分支）
- 状态：`research_complete_pending_user_design_review`
- 研究范围：总控职责、P0 初始化、CLI/资源装配、脚本归属、references 结构、跨技能引用、退役依赖
- 本文只记录证据与研究结论，不修改现有执行行为。

## 1. 用户确认的目标与不可违反的边界

1. 两个总控完全平行、独立；不是上下游工作流，不存在主从、互相调用、共享初始化或共享运行时状态。
2. 第一总控独立管理 P1—P9 剧本开发。
3. 第二总控独立管理 P10—P14 制作提示词开发。
4. P0 必须分别提供两套初始化能力和初始配置；不能继续以一个公共 P0 或同一配置的 parts 字段把两部分装在一起。
5. `ancient-text-to-drama` 是现有原总控，最终应在新体系独立验收后退役。
6. `ai-screenplay-development` 是 P7—P9 阶段技能；`ai-production-prompt-development` 是 P14 阶段验收技能，不是总控。
7. 技能专属脚本归属对应技能 `scripts/`；同一总控下多技能共用脚本归属该总控 `scripts/`；技能开发/审计/测试工具留在仓库根 `scripts/`。
8. 每个技能的 `references/` 下直接平级存放资源文件，不得存在 `references/shared/` 等分类目录。
9. 技能之间不得使用相对路径引用。项目作品目录中的产物相对路径与技能间引用是不同语义，不得混为一谈。

## 2. 当前仓库基线

### 2.1 技能目录与职责清单

当前 `.agents/skills/` 下有 17 个技能：

| 当前技能 | 当前职责/阶段 | 目标归属 |
|---|---|---|
| `ancient-text-to-drama` | 原总控，集中 P0—P14 路由及 P0 初始化 | 最终退役；迁出全部职责 |
| `original-work-research` | P1—P2 原著研究 | 剧本开发总控 A 管辖 |
| `story-mining` | P3—P4 故事挖掘 | A |
| `drama-adaptation-development` | P5 改编开发 | A |
| `ai-screenplay-development` | P7—P9 剧本开发 | A；保持阶段技能身份 |
| `visual-asset-prompt-design` | P10 视觉资产 | 制作提示词总控 B 管辖 |
| `storyboard-development` | P11 导演分镜 | B |
| `shot-prompt-design` | P12 镜头/视频生成提示词 | B |
| `audio-editing-design` | P13 声音与剪辑 | B |
| `ai-production-prompt-development` | P14 全量审查与交付验收 | B；保持阶段验收技能身份 |
| `acting-performance-design` | P11 表演专业能力 | B |
| `cinematography-design` | P11 摄影专业能力 | B |
| `editing-and-transition-design` | P11 剪辑/转场专业能力 | B |
| `fantasy-combat-design` | P11 玄幻动作专业能力 | B |
| `martial-combat-design` | P11 武侠动作专业能力 | B |
| `realistic-combat-design` | P11 写实动作专业能力 | B |
| `scene-blocking-design` | P11 空间/群像调度专业能力 | B |

说明：P6 当前由原总控本身承担，迁移时须从原总控正文和锚点中完整提取其长期职责、任务和资源，不得遗漏。不能因为阶段清单中没有独立 P6 技能，就将 P6 遗漏或擅自塞入 P7—P9。

### 2.2 当前职责误读的纠正

- `ai-screenplay-development` 的 description 和入口锚点明确标识 P7—P9。
- `ai-production-prompt-development` 的 description 明确标识 P10—P13产物的覆盖审查、连续性、冲突及最终交付验收（P14）；正文入口为 `N2D-ENTRY-P14`。
- 两者都是阶段技能，不承担 P1—P9 或 P10—P14 的总控初始化和总路由。
- `ancient-text-to-drama` 的正文含 P0—P14 阶段路由、横向任务路由、P0 T01—T05 及对阶段技能的派发说明，确为当前原总控。

## 3. P0 独立性研究

### 3.1 当前机械实现

当前 P0 不是两套独立初始化：

- `scripts/n2d.py` 是统一 CLI，包含 `init`、`config`、`task`、`resource`、`project`、`check`、多类 compile、storyboard 等命令。
- `scripts/n2d_core.py` 的 `PARTS` 同时定义 `screenplay` 与 `production`；`validate_config()` 接受同一个配置对象中的一个或两个 part。
- 配置 schema 具有共同的 `project_id/title/root/parts/inputs` 顶层结构；各 part 仅通过 `parts.screenplay` 或 `parts.production` 分支区分。
- 同一个 `initialize()` 支持初次创建和 `--extend` 增量启用另一个 part；这保留了“先开一部分、后在同一配置中扩展另一部分”的公共配置模型。
- P0 的 `N2D-P0-T01`—`T05` 只有一套任务ID，资源位于 `ancient-text-to-drama/references/task-definitions.json` 与 `resource-registry.json`。
- P10-T01 在当前任务注册表中依赖 `N2D-P0-T05`；这意味着 P10 的结构化任务依赖仍指向原总控公共 P0。
- 当前项目实例 `projects/san-sui-ping-yao/00-project/production-config.json` 仅启用 production part，且只登记一个外部剧本 `script_ref`；这证明 production-only 实例可以只启用制作部分，但不证明初始化机制和配置模型已彻底分离。
- `n2d_project.py` 的项目记录查询调用 `load_config()`、`select_part(data, "production")`，并读取 production state；当前业务脚本明显偏向制作阶段。

### 3.2 对历史 R06-A 的核验

历史文档 `docs/research/R06-A-project-initialization-design.md` 的题名是“P0公共初始化与双部分独立执行”。其核心设计为一个公共配置 JSON，包含 `parts.screenplay?`、`parts.production?`，并允许增量启用第二部分。第二部分可直接登记外部剧本，且不要求 P9 accepted；这一点解决了“制作不依赖剧本开发工作流”的部分问题。

但它没有满足当前用户进一步明确的“两个总控完全平行、P0 两套初始配置独立”要求：

- R06-A 明确将 P0 定义为公共基础；
- 统一 CLI/配置解析/初始化器仍是两部分共用的机械控制面；
- 两部分在同一个 `parts` 容器中管理；
- P10 任务依赖仍以公共 `N2D-P0-T05` 为前置任务；
- 两个部分仍通过共同的 project_id/root/inputs 配置对象组织。

结论：此前完成的是“生产部分可以不启用剧本部分”的功能隔离，不是“两个总控、两套 P0、两套配置和两套运行时完全分离”。production-only 配置实例属于部分独立证据，不可据此宣布彻底分离。

### 3.3 生产输入与工作流依赖的边界

P10 的专业工作可以接收显式剧本输入（项目内文件或外部只读文件），但它只应把剧本作为内容输入，不得要求：
- 剧本开发总控已运行；
- P1—P9 状态、manifest、task log 或验收状态存在；
- 通过 P9 的内部路由/状态接口获取剧本；
- 共享一个 P0 配置或共享项目状态。

剧本引用可以是用户明确提供的输入路径、版本/修订号及范围；它不应成为两个总控之间的自动交接流程。生产侧可自行登记输入快照/摘要与版本，独立维护其产物与状态。

## 4. 现有脚本归属初步映射

当前根目录有 15 个 Python 脚本。依据文件头、导入关系和实际代码职责，初步归属如下。最终迁移前仍需逐一反查调用方、测试和 workflow 引用。

| 当前脚本 | 当前职责证据 | 目标归属建议 |
|---|---|---|
| `n2d.py` | 统一 CLI；同时包含 init/config/task/resource/project/check 与 P10—P14 compile/storyboard 命令 | 拆成 A/B 两个 CLI；禁止继续作为共享总入口 |
| `n2d_core.py` | 同时定义 screenplay/production PARTS、共同配置校验/初始化、script_ref | 拆成 A/B 各自配置与初始化实现；不得保留共同运行时核心 |
| `n2d_resources.py` | 从原总控 references 读取 task-definitions/resource-registry | 拆成 A/B 各自的任务/资源装配器及独立注册表；P1—P9 仍以 Markdown 技能正文为主，不能强制迁入机械注册表 |
| `n2d_project.py` | 只选择 production part，读取 production-state，索引制作资产/分镜/生成段/声音记录 | B 的项目/产物记录工具 |
| `n2d_audio.py` | P13 声音/配音/剪辑提示词校验编译 | `audio-editing-design/scripts/` |
| `n2d_compile.py` | 制作阶段文本编译分派，调用 n2d_video | B 总控 scripts（若多个 B 技能共用）或对应生产技能 scripts，按调用者确定 |
| `n2d_package.py` | P14 交付覆盖与文本包编译 | `ai-production-prompt-development/scripts/` |
| `n2d_preview.py` | P11 故事板面板预览编译，依赖 storyboard/validation | `storyboard-development/scripts/` 或 B 总控 scripts，按调用者确定 |
| `n2d_recovery.py` | P12→P11 回退/任务恢复，调用项目状态、资源任务装配 | B 总控 scripts（跨 B 技能共用） |
| `n2d_storyboard.py` | P11 故事板结构和状态事件校验 | `storyboard-development/scripts/` |
| `n2d_templates.py` | P10 图像资产模板编译，使用 P10 资源注册 | `visual-asset-prompt-design/scripts/` |
| `n2d_video.py` | P12 视频提示词与生成段编译 | `shot-prompt-design/scripts/` |
| `n2d_validation.py` | 项目/提示词核验，具体新旧布局和调用边界待逐函数核对 | 主要由 B 使用的部分归 B；旧布局验证若已退役则不迁移，需以测试和调用方证据决定 |
| `scan_suspect_glyphs.py` | 通用文本字形扫描/研究工具 | 根 `scripts/`（技能开发/审计工具） |
| `validate_skills.py` | 技能包结构验证 | 根 `scripts/`（技能开发工具） |

重要：`n2d_compile.py`、`n2d_preview.py` 等的归属最终按实际调用者决定；“同一总控下多个技能共用”才归总控 scripts，单一技能使用必须归技能自身 scripts。不得仅按文件名猜归属。根目录 `scripts/` 不再容纳作品运行时/生产阶段业务脚本。

## 5. References 结构研究

当前发现 8 个嵌套目录位置、93 个实际文件（包含视觉风格库卡片集合），均违反“references 下不得再分类”的目标结构：

| 技能 | 当前嵌套位置 | 扁平化原则 |
|---|---|---|
| fantasy-combat-design | `references/arsenal-and-presets/` | 资源文件移至 `references/`，冲突名称加语义前缀 |
| fantasy-combat-design | `references/domains-and-formations/` | 同上 |
| martial-combat-design | `references/moves-and-presets/` | `index.md` 改为 `martial-combat-index.md` 等明确名称 |
| realistic-combat-design | `references/style-library/` | `index.md` 改为 `realistic-combat-style-index.md` |
| scene-blocking-design | `references/crowd/` | 直接移入 `references/` |
| storyboard-development | `references/shared/` | 文件名明确表达 shared contract 内容，但不再设目录 |
| visual-asset-prompt-design | `references/style-library/` | catalog、schema、fit、translation 文件移至平级 |
| visual-asset-prompt-design | `references/style-library/cards/` | 卡片改为 `style-card-01.json` 等平级文件 |

注意：当前资源注册表已使用仓库根相对路径登记部分 references；扁平化必须同步更新 registry、Markdown 导航、模板加载代码、测试 fixture 和任何路径索引。存在多个 `index.md`，必须先规划无冲突的新文件名。视觉卡片编号有缺号，不得为了连续而擅自重编号或改变卡片ID。

## 6. 跨技能相对路径引用：已确认实例与扫描边界

已在 `.agents/skills/ai-production-prompt-development/SKILL.md` 发现明确的跨技能相对路径：
- `../visual-asset-prompt-design/references/style-library/translation.md`（在 P14-T02、T04、T05 多次出现）。

它依赖技能目录当前兄弟关系，并且引用路径本身又会在 references 扁平化时改变。

建议将技能间引用统一为仓库根绝对定位（repo-root path），例如：
`/.agents/skills/visual-asset-prompt-design/references/style-translation.md`
实际文本可省略开头斜杠，但必须从仓库根定位，不得相对于当前技能目录解析；调用方仍需通过技能名称显式调用目标技能。此规则只针对仓库内技能/资源引用，不禁止项目产物按项目根或显式配置根解析。

本轮通过仓库树和已读取的入口/注册文件确认了代表性违规，但尚未对所有 Markdown/JSON/Python/test/workflow 文件完成内容级全文检索。全仓精确命中清单应在实施前由专门扫描器生成并人工分类；本研究不把单个已确认实例夸大为完整违规数量。

## 7. 原总控退役依赖与风险

原总控至少是以下资源和机械功能的事实源/路径锚点：
- P0 T01—T05 正文和入口锚点；
- `workflow-anchors.md`、`phase-validation-spec.md`；
- `task-definitions.json`、`resource-registry.json`；
- `n2d_resources.py` 默认读取的 registry 根；
- P0/P10—P14 的任务资源装配及测试；
- P14 明确将全局路由与横向对象路由指向 `ancient-text-to-drama`；
- 多个技能正文/资源注册表中对原总控资源路径的引用。

因此不能只删除 `.agents/skills/ancient-text-to-drama/` 目录。必须先迁移并验证阶段路由、P0 初始化、注册表、资源解析器、技能引用、测试和开发文档；再进行零引用检查。旧总控退役应是最后一批，不与新总控创建放在同一提交。

## 8. 已确认风险与未决研究项

### 已确认的高风险

1. **P0 公共模型仍在**：单一 schema、单一 CLI、单一 initializer、单一 P0 task/registry。
2. **P10 仍依赖公共 P0 task**：需把其依赖改为 B 自己的初始化完成契约，而非 A 的状态。
3. **统一资源注册表位于旧总控**：如果不拆分，删除旧总控会使 P10—P14 机械装配失去注册表。
4. **P14 仍引用旧总控路由**：必须删除此路由依赖，但保留 P14 验收能力。
5. **生产业务脚本仍集中根目录**：违反脚本归属规则。
6. **references 嵌套至少 8 个目录位置**：93 个文件需扁平化并修正引用。
7. **同一项目示例已存在 production-only 配置**：证明可独立启用生产部分，但它仍采用共享配置 schema，不是最终目标。

### 待在实施前补齐的精准映射

- 全部技能正文与 references 中跨技能相对路径的全文命中表；
- 根目录每个脚本的所有直接/间接调用者、测试引用和 workflow 引用；
- 资源注册表中所有引用原总控路径的资源ID清单；
- 所有 CI workflow 是否直接调用根目录业务脚本；
- 两个总控的 P0 字段最小集合、配置文件名、CLI 命令和状态 schema；
- P6 原总控内的真实任务和资源清单；
- 旧项目 production-config 是否应保持现状（当前研究范围不迁移作品项目）。

## 9. 研究结论

- 之前的 P0 方案完成了“生产-only可运行”的部分隔离，但仍保留公共 P0、共同配置模型、统一 CLI 和共同资源注册，不能视为两个独立总控。
- 目标应新增两个并列总控，分别拥有自己的初始化、配置、路由、资源索引、脚本和状态边界。
- 两个总控之间不设自动交接/状态同步；制作总控可接受用户明确提供的剧本文件作为普通输入。
- 现有阶段技能和专业技能保留专业职责，不把 P7—P9、P14 阶段技能改造成总控。
- 根目录 scripts 只保留技能开发、审计、测试工具；运行时脚本迁入技能或对应总控。
- references 扁平化须按技能独立执行，保持资源ID/锚点/内容不变，路径变更全量同步。
- 跨技能资源引用采用仓库根绝对路径；不将项目产物路径混入该规则。
- 原总控必须最后退役，且以所有运行时/测试/资源注册/技能引用零依赖作为门槛。

## 10. 证据文件

- `AGENTS.md`
- `docs/standards/skill-system-comprehensive-audit-framework.md`
- `docs/research/R06-A-project-initialization-design.md`
- `docs/implementation/cross-stage-skill-routing-remediation-plan.md`
- `docs/audits/skill-system/P0-P14-integration-review.md`
- `docs/audits/skill-system/D9-p0-initialization-and-routing-test-review.md`
- `.agents/skills/ancient-text-to-drama/SKILL.md`
- `.agents/skills/ancient-text-to-drama/references/task-definitions.json`
- `.agents/skills/ancient-text-to-drama/references/resource-registry.json`
- `.agents/skills/ai-screenplay-development/SKILL.md`
- `.agents/skills/ai-production-prompt-development/SKILL.md`
- `scripts/n2d.py`、`scripts/n2d_core.py`、`scripts/n2d_resources.py`、`scripts/n2d_project.py` 及其生产阶段调用模块
- `tests/test_n2d_initialization.py`、`tests/test_skill_routing_consistency.py`
- `projects/san-sui-ping-yao/00-project/production-config.json`（只作为现有 production-only 示例证据；本次不修改）

