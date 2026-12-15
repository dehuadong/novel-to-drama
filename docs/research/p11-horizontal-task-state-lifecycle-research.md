# P11 横向专业任务状态承载与生命周期专项研究

- 工单：[Issue #563](https://github.com/dehuadong/novel-to-drama/issues/563)；审计项 AUD-D2-002。
- 固定基线：main `795cb011e5722c6e37176a1ce1f139640fe510db`（已核对远端分支）。
- 前序：[DIR 专项研究](p11-director-narrative-capability-research.md)、[D1—D7 审计](../audits/skill-system/P11-director-narrative-seven-dimension-audit.md)。不重新开展 #561。
- 本文是研究证据与待确认方案，不是运行时规则，也不是 DIR 实施授权。

## 1. 结论与定性

**旧 task-log 无横向预置项不是现行制作状态系统缺陷；现行系统已有单任务指针及特定跨阶段恢复，但缺少统一的横向执行实例持久化契约。** 建议将 AUD-D2-002 由 needs_research 转 confirmed/S2，确认的是承载契约缺口，不是已经发生生产状态丢失。对真实 Harness 跨会话行为仍未验证。

三项证据：
1. 新项目 P0-B 初始化仅创建独立 production-project.json / production-state.json，不创建 task-log；旧布局 README 明确其是兼容示例且不提供新接口，AGENTS.md 与新版唯一执行决定禁止把旧体系作为新入口。
2. 新 Schema 的 current_task 正则支持带专业标识的任务 ID；update-state/recover 确实保存、重读该字段。但只有一个指针，没有独立实例 ID、任务级范围、执行模式、资源条件、明确完成边界、多个未完成任务与原任务关系；不能把阶段状态当任务状态。
3. production_recovery.py 已为 P12-T03 → P11-T03/CAM-T02 → P12-T03 显式存储恢复上下文，不是全横向任务调度器。它证明复用单一现行状态文件可行，不证明全部 21 个任务均可恢复。

## 2. 证据来源与事实源分层

以下路径是固定基线仓库物理定位，不是技能安装路径约束。

| 对象 | 权威/证据 | 当前能力与限制 |
|---|---|---|
| 静态定义 | storyboard-director/references/task-definitions.json；production_resources.py:226–262 | 任务 ID、entry、版本、资源、触发条件、依赖；task() 不接收项目配置、不创建实例、不写状态 |
| 配置/授权 | storyboard-director/references/production-project.schema.json；production_state.py config/read_script | 项目 ID、只读剧本路径/revision、范围、工作线、输出目录；用户授权不能由任务 ID 推断 |
| 当前状态 | storyboard-director/references/production-state.schema.json；production_state.py initialize/checked_state/main | current_phase/current_task/status、range/workline、phases、artifacts、open_questions；无 task_instances 数组 |
| 产物与版本 | production_project.py records/reference_targets/affected；production_state.artifacts | 基于实际登记路径、工作线、N2D-RECORD、revision、SHA-256、依赖解析；不是执行实例表 |
| 世界状态 | storyboard-development/references/world-state-contract.md；storyboard-and-state-templates.md 的 N2D-P11-M07、N2D-P11-TPL-STATE | 分镜人物/空间/动作事件，不是任务生命周期 |
| 专业协作 | storyboard-director/references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT；storyboard-development/references/professional-review-contract.md | 明确发起任务、未完成位置、原判据、版本、修订授权/影响/复验；未指定一般横向任务持久化字段和查找方式 |
| 特定回退 | production_recovery.py handoff/resume | 在已有 open_questions 字符串内编码 p11_task_recovery；单个在途恢复；限定摄影返修 |
| 历史模板 | project-template/00-project/task-log.json；project-template/README.md；projects/san-sui-ping-yao/00-project/task-log.json | 历史任务锚点/状态/证据，不是当前 P0-B 状态接口 |

所有脚本前缀为 .agents/skills/storyboard-director/scripts/；所有技能前缀为 .agents/skills/。

### 2.1 task-log 的真实结构

根对象 tasks 数组；每项 task_anchor、status、evidence，真实旧项目还存在 updated_at、latest_progress、workline、range。默认模板状态 not_started，P11 仅五个纵向任务；旧项目有 completed/pending、按需加入的不同阶段任务和工作线字段。README 说进入新阶段补齐（其“只预置P0”与实际模板更多阶段预置不一致）。数组本身允许追加，但没有独立实例键、通用生命周期枚举或现行动态登记接口。树中只有这两个 task-log 文件，未找到 task-log 专属 Schema；核对现行制作脚本、开发校验脚本和相关测试未发现读写该文件的接口。不能由“JSON 可追加”推断“运行时动态登记”。

旧项目 production-state.json 使用 project_id/part/awaiting_user_acceptance/next_phase/validation 等旧字段，停在 P10；与新 Schema（production_project_id、script_input、phases 等）不一致。旧项目 task-log 无 P11 横向执行；树中也未发现项目 P11 storyboard 产物路径。因此不能从旧项目证明新机制发生了状态丢失，也不在本任务迁移旧项目。

### 2.2 新状态的真实读写

production_state.py initialize 创建 phases.pending/not_started、空 artifacts/open_questions、current_phase、status=pending；有配置 workline 才设置状态 workline。checked_state 验证项目、剧本路径/revision、启用阶段、range/workline；current_task 只验证阶段前缀及 Schema 正则，未核对任务注册。update-state 读取旧/新完整状态，锁定后写入，默认 dry-run，--apply 原子替换；保护已 accepted 阶段不被静默重置。recover 只返回配置和状态，不自动装配资源、选择下一任务、验证实例完成或恢复精确位置。project context/query/affected 查询产物与脚本身份，不解析一般任务实例。production.py:21–31 将状态命令委派给 state_main；task/resource 命令是资源解析查询。check 是阶段/产物检查，不保证横向专业完成。

当前实际状态枚举：
- 顶层 status、phases.lifecycle：pending、in_progress、blocked、ready_for_review、accepted。
- phases.review_status：not_started、in_review、changes_requested、accepted。
- paused、completed 不是新版顶层枚举；旧 task-log 的 completed 不可直接套入。顶层 accepted 不代表某个专业工作完成；专业 completion 尚无标准字段。
- open_questions 为非空字符串数组，可承载现有特定恢复 JSON 字符串，不能直接塞对象或未经设计扩充顶层字段。

## 3. 26 项任务的实例化区别

逐条核对 task-definitions.json：26 个 P11 定义，其中 5 个纵向任务依赖链如下，21 个横向定义的 dependencies 均为空；横向条件/资源由各自定义和技能方法确定。空依赖不等于无需正式输入或授权，也不意味着自动启动。

| 纵向任务 | 依赖 | 专业调用职责 |
|---|---|---|
| N2D-P11-T01 | N2D-P10-T05 | 场次与节拍 |
| N2D-P11-T02 | N2D-P11-T01 | BLOCK、ACT 设计 |
| N2D-P11-T03 | N2D-P11-T02 | CAM 与适用动作包设计 |
| N2D-P11-T04 | N2D-P11-T03 | EDIT、分镜与状态 |
| N2D-P11-T05 | N2D-P11-T04 | 按范围调用专业审查 |

| 专业 | 设计 | 诊断/获准修订 | 独立审查 |
|---|---|---|---|
| ACT | N2D-P11-ACT-T01 | N2D-P11-ACT-T02 | N2D-P11-ACT-T03 |
| CAM | N2D-P11-CAM-T01 | N2D-P11-CAM-T02 | N2D-P11-CAM-T03 |
| BLOCK | N2D-P11-BLOCK-T01 | N2D-P11-BLOCK-T02 | N2D-P11-BLOCK-T03 |
| EDIT | N2D-P11-EDIT-T01 | N2D-P11-EDIT-T02 | N2D-P11-EDIT-T03 |
| REAL | N2D-P11-REAL-T01 | N2D-P11-REAL-T02 | N2D-P11-REAL-T03 |
| MARTIAL | N2D-P11-MARTIAL-T01 | N2D-P11-MARTIAL-T02 | N2D-P11-MARTIAL-T03 |
| FANTASY | N2D-P11-FANTASY-T01 | N2D-P11-FANTASY-T02 | N2D-P11-FANTASY-T03 |

同一任务定义可用于不同场镜、工作线、版本、授权模式；每次业务执行才是实例。纵向协调与直接横向调用不应要求相同前置链。现有 task() 返回 dependency_order 和资源，不自动执行依赖或兄弟任务（test_p11_specialist_integration.py:test_specialist_task_outputs_do_not_dispatch_sibling_task_execution）。协调入口仅装配不等于专业实际执行。

## 4. 三类案例追踪（证据而非真实创作记录）

没有找到真实横向生产实例，以下使用现有测试夹具及独立状态接口复现；不将手工模拟当作专业执行验收。

| 生命周期 | ACT 设计 N2D-P11-ACT-T01 | CAM 诊改 N2D-P11-CAM-T02 | EDIT 审查 N2D-P11-EDIT-T03 |
|---|---|---|---|
| 创建/启动 | test_vertical_t02_coordinates_block_and_act_and_complex_space_is_conditional 装配 dialogue_or_listening、world_state 等；不创建实例；本次 isolated probe 可显式设置 current_task | 现有 handoff 以 P12-T03/SEG-001、SHOT-02 摄影投影问题进入 P11-T03 和明确 CAM-T02 | EDIT 入口的独立审查契约要求版本、镜间关系、切点证据；本次 probe 可设置 current_task，未执行专业审查 |
| 执行 | 按 ACT 入口判据设计可见表演，回交导演/主分镜源；状态记录未自动产生 | handoff 装配三组资源，持久化 specialist_task/context；测试直接改分镜 fixture，不是模型执行专业方法 | 按 EDIT 入口只读审查，结果应定位对象/revision/镜间位置；现有指针不区分审查证据与设计产物 |
| 暂停 | 可写 blocked 或保留 in_progress；没有约定暂停原因、未完成范围放何处 | open_questions 中 p11_task_recovery 保留原 P12 位置、上游版本、问题、返回条件；无独立 CAM 生命周期字段 | 可写 blocked，但需保留审查覆盖与待核点，现行无专用承载规范 |
| 返修/复验 | 未获授权只提出问题；获准转 ACT-T02，返还原设计范围、复核版本与影响；无通用实例关系 | fixture 修改 SHOT-02、board r1→r2，affected 包含 SB-001/SEG-001；resume 校验明确完成确认与影响审阅 | 审查不能写源；需授权调用 EDIT-T02 或其他责任包，回原审查对象及判据复验；无通用实例关系 |
| 恢复 | recover 可读取 ACT-T01 指针但不能区分两次不同场镜执行 | 独立 resume 命令重新读磁盘的 recovery，恢复原 P12、原文件/段/完成边界；不是恢复到任意横向任务 | recover 可读取 EDIT-T03 指针但不能恢复精确镜组/已核项或旧审查实例 |
| 完成/关闭 | 主分镜 revision/交付证据可登记；没有实例级完成状态转换 | resume 移除该 recovery，P12 恢复 in_progress；没有 CAM 专业验收历史/完成记录 | 只读报告/主产物现有审查区可留证；没有实例关闭契约，不能因此推进 P11 accepted |

### 4.1 现有摄影回退机制精确链路

参见 `tests/test_p10_p12_artifact_routing_acceptance.py:test_archive_lookup_missing_asset_and_original_task_recovery`，263–465 行。
- handoff: production_recovery.py:98–213。必须 upstream_authorized=true；original_task 固定 N2D-P12-T03、source_task 固定 N2D-P11-T03、specialist_task 固定 N2D-P11-CAM-T02；当前任务必须 active，工作线/范围匹配，源镜、完成边界、原段及引用唯一合法。拒绝第二个 pending recovery。
- 写入 open_questions 中序列化 recovery：recovery_id、original_task/phase、workline/range、path/artifact_id/segment_id、completed_boundary、source_task/phase/artifact_id/revision/sha256/record、question/return_condition、p11/specialist/p12 contexts。顶层 current_task 是纵向 P11-T03；CAM-T02 是内嵌专业任务。
- resume: 214–296 行。必须显式 upstream_complete 和 impact_reviewed；检查当前 P11-T03、恢复 ID、位置与范围、上游 revision/hash 至少有变化、原段在 affected 中；拒绝阻塞诊断；允许明确的未验证覆盖/陈旧引用，不能宣称全量影响已清除。恢复 P12-T03、移除该恢复记录并返回 resume_locator。fixture 随后手工更新 P12 引用到 r2。
- 负例：未授权、未改源、未确认上游、未审影响、错误当前任务、缺失恢复边界均拒绝且保留相应状态。
- AUD-D7-090 已 resolved，保持；AUD-D7-091/092 保持 confirmed，测试手工修改产物及部分查询断言范围限制不能被本次研究消除。仅证明机械恢复，不证明模型独立会话确曾完成专业修订。resume 关闭的是恢复上下文而非整个 P12 执行。

### 4.2 本次最小隔离复现实验

下载固定基线 production_state.py、两份 Schema，临时目录创建 synthetic script、独立 P11 配置（workline=a、scope=scene1、revision=v1），逐次以独立 Python 进程执行 init --apply、update-state --apply、recover；没有运行真实项目或修改仓库代码。

| 输入 | 实际结果 |
|---|---|
| init | exit 0；未创建 task-log |
| N2D-P11-ACT-T01/status=in_progress | update 0；recover 读回对应指针 |
| N2D-P11-CAM-T02/status=in_progress | update 0；recover 读回新指针 |
| N2D-P11-EDIT-T03/status=in_progress | update 0；recover 读回新指针 |
| N2D-P11-NOTREGISTERED-T99 | update 0；recover 亦读回，证明仅语法/阶段约束 |
| status=paused / completed | 均 exit 1，SCHEMA_INVALID $.status |
| task_instances=[] | exit 1，SCHEMA_INVALID $.task_instances |
| open_questions=[对象] | exit 1，SCHEMA_INVALID $.open_questions[] |

单指针连续覆盖是能力边界的证据，不是生产任务丢失事故。该实验只测试机械状态接口，不执行 ACT/CAM/EDIT 专业方法。既有集成测试仅静态阅读，未在本批重跑全套 CI 或独立 Harness。

## 5. 当前流程与缺口

```mermaid
flowchart TD
 A["正式输入与授权"] --> B["静态任务与资源装配"]
 B --> C["专业执行 / 协调"]
 C --> D["源产物与版本登记"]
 C --> E["当前任务指针"]
 C --> F["未决问题 / 特定恢复上下文"]
 F --> G["recover 读回配置及状态"]
 E --> G
 D --> G
 G --> H["调用者判断继续位置"]
```

缺口在 C→E/F→H：现有通用规范要求记录发起任务、未完成位置、原判据，却没有指定一般横向任务状态落点、身份区分和读取/关闭规则。实际跨阶段摄影例外已经有明确承载，不能将该例外泛化为全部 21 项。置信度：对 Schema/读写/旧模板非权威为高（直接源码加复现）；对专业执行实例完整性契约缺口为高（规范及接口交叉核验）；对真实 Harness 事故发生与频率未知。

## 6. 推荐方案（待用户确认）

| 方案 | 证据与优点 | 风险/选择 |
|---|---|---|
| 动态追加旧 task-log | 旧数组确实可人工追加 | 新 P0-B 不创建、不读它；会重建平行台账并触碰双总控分离，排除 |
| 仅依赖 current_task + artifacts | 无新增字段；能恢复单个任务定义和已登记产物 | 缺任务级身份/范围/暂停原因与返回关系；不能独立恢复只读审查，证据不足 |
| 复用 production-state 当前指针、既有未决上下文和产物/审查记录 | 特定 p11_task_recovery 已证明模式可持久化、取回和清理；保持唯一状态文件 | 需明确一般横向契约及验证规则，防止覆盖或将字符串当任意流水账；推荐 |
| 新实例表/调度器 | 可承载复杂并行 | 用户未要求并行调度；额外状态源和迁移成本，排除 |

**建议先采用单活跃执行、必要在途恢复的轻量契约**：沿用现行独立制作状态文件，不创建 task-log、旁路记录文件或调度器；不预置 21 项，更不预置未来 DIR。现有状态条目仅记录继续工作所需数据。下面的字段语义是提案而非当前已支持接口。

- 启动：明确制作项目 ID、工作线、正式剧本实际 revision/hash、任务完整 ID、场/节拍/镜/相位/事件定位、输入及消费版本、模式（设计/只读诊断/授权修订/独立审查）、适用条件；校验注册和权限。一次执行以实例标识区分同一 task_id 的不同范围/版本/再次执行；不为未启动任务生成实例。
- 持久化：顶层 current_task 仍标示当前执行或既定协调入口；在现有 open_questions 中使用一个明确类型、带版本的最小在途上下文（字符串序列化形式有既有先例），包含实例 ID、任务 ID、任务范围与完成边界、必要条件、授权和未决事项、责任源引用/版本、原任务身份和返回条件；直接任务和协调下子任务都需能够定位实际执行者。仅维护当前有效上下文，不追加历史。已有 p11_task_recovery 是其特定用途，不复制同一个恢复事实到两处；若相同上下文字段可复用便复用。实现设计须明确两种类型的互斥/引用规则，已有单例恢复不得被一般写入清除。
- 执行：任务资源装配仍只做读取，实际专业步骤及权限由对应技能完成；只读诊断/审查不修改责任源。开发代码不代替创作。
- 暂停：未决原因和已完成边界落位后再停止；等待外部决定使用现有 blocked，普通会话中断可保留 in_progress + 未完成定位，不增加顶层 paused 枚举。若转责任包，保存发起实例及原定位，禁止覆写唯一返回链；初期只支持一次明确返修链，嵌套冲突拒绝并保留原上下文。
- 复验：责任方改实际源、更新真实 revision 和消费依赖，按 project affected 审阅结果和未知覆盖；重新装配原任务、核对原判据及未完成位置；源变化后旧审查不能自动视为新版本通过。
- 完成：产物证据/专业审查结论写入已有 P11 主分镜所属专业区或既有审查交付；只读审查可交原有审查报告并保留版本定位，不要求修改原镜。仅在证据和返回条件满足后删除已完成在途上下文、恢复发起任务或清除 current_task；不等于阶段 accepted，也不必建立已完成实例历史表。阻塞未解不关闭。具体顶层状态应保持整体制作语义，不用专业完成来自动改 phases。
- 跨会话：recover 读取唯一 state/config，先核对项目、工作线、授权、剧本和源实际版本，再从现行上下文确定实例/当前专业/目标范围、已完成边界、待解决问题、返回条件；核对 task() 的正式 ID、定义版本和条件；版本/权限不一致时阻塞等待核对，不猜测、不重跑整场。
- 原 P12 恢复：保留现有 handoff/resume 的精确路径和保护，未来需要其他专业支持时以正式测试覆盖并明确作用域，不在本工单泛化 P10—P14 调度。

关键取舍：不设历史实例表，若后来用户确需查询全部历史执行，另行证明需求；既有产物及 Git 历史足以承担当前交付追溯。字符串结构可在不改 Schema 的最小方案中承载，但没有机械校验便容易被误写；不以字符串方案掩盖验证缺口。未来设计若证明需要严格结构化字段，应先论证同一 production-state 内的最小演进，提交用户确认；禁止第二套 Schema/台账。现阶段建议先明确契约并做小范围机械验证/保护，而非重构全局。

## 7. 后续实施边界和验收设计

需要独立实施工单及“执行实现”授权；本次只研究。不修改以下候选文件。建议一个最小契约与状态保护设计批，后续视证据再做代码/测试批：
- storyboard-director/SKILL.md 与 references/production-workflow-anchors.md、production-cli.md：指定启动、暂停、返修、复验、关闭、recover 的状态语义及承载位置；总控统一规则，七包不复制完整生命周期。
- storyboard-development/references/professional-review-contract.md：交叉审查/返回路径引用统一承载契约，不创建独立审查台账。
- storyboard-director/scripts/production_state.py、production_recovery.py（如验收证明需机械保护）：注册检查、上下文身份/范围/版本/互斥及关闭验证；保持现有摄影回退接口与原语义，先设计后实施。不要自动执行创作。
- tests/test_production_runtime.py、test_p10_p12_artifact_routing_acceptance.py、test_p11_specialist_integration.py：正负例隔离 fixture。Schema 默认不改，旧模板不改，既有项目不迁移；不恢复退役兼容入口。

验收矩阵（未来实施，不是当前结果）：
1. 新 P0-B 只创建配置/状态；所有 21 项的 ID、定义版本与入口可验证；未注册 ID 不得启动。静态资源解析不产生副作用。
2. 同一任务不同场镜/工作线/版本实例不混淆，第二个活动任务不得静默覆盖；可恢复已记录的实际位置，不重跑完成部分。
3. 设计→中断→跨进程读取→继续→交付关闭；诊断只读→等待授权→修订→影响复验→返原任务；审查只读→发现问题→授权返修→原版本判据复验→关闭。仅关闭相关上下文、保留其他未决项。
4. 拒绝缺位置、错误工作线/版本、无权限修订、未复验关闭、破坏既有 p11_task_recovery、错误原任务。状态不变；保留既有 #521 正负例。
5. 新会话使用相同真实配置及磁盘状态独立恢复；有条件时真实 Harness 记录工具轨迹与读取依据，未执行则标未验证。CI/fixture 不代替专业创作/用户验收。

## 8. DIR 接入

若 DIR 架构获批，其 N2D-P11-DIR-T01/T02/T03 与原七包共用相同启动/授权/暂停/恢复/关闭契约，不加 stage、不预置实例、不建台账。直接叙事任务可单独执行；整场 T01/T05 协调调用时记录发起者和实际专业实例。DIR 产物写现有 P11 叙事/节拍区及实际剧本消费引用；不改 P9/P10 事实，不吞并 ACT/CAM/BLOCK/EDIT，不把 P12/P13/P14 并入。状态契约经用户确认后，DIR 架构仍需另行确认并取得独立实施授权。

## 9. 阅读与验证覆盖

固定基线完整获取的核心文件：AGENTS.md；project-template/README.md、00-project/task-log.json、workflow-state.md；旧项目同名 task-log、production-state、workflow-state；storyboard-director/SKILL.md、references 下 p0-production-contract、p0-production-tasks、production-cli、production-phase-validation、production-workflow-anchors、p11-horizontal-routing、两份 production Schema、task-definitions；制作总控 scripts 中 production.py、production_state.py、production_project.py、production_recovery.py、production_resources.py、production_runtime.py、production_validation.py、production_compile.py；storyboard-development/SKILL.md、professional-review-contract、world-state-contract、storyboard-and-state-templates；shot-prompt-design/SKILL.md；七个横向 SKILL.md；现有审计索引、issue-register、D1—D7 框架、DIR 专项研究及审计。

相关测试源：test_production_runtime.py、test_production_runtime_reference.py、test_p11_specialist_integration.py、test_p11_cross_skill_reference_policy.py、test_p10_p12_artifact_routing_acceptance.py、test_cross_stage_skill_routing.py、test_n2d_registration_sharing.py、test_n2d_initialization.py、test_i_d_07_harness_acceptance_contract.py 及 i_d_07_harness_scenarios.json。区分已获取全文和本专项实际检查范围：重点检查状态初始化、update/recover、任务资源装配、手工产物回写、handoff/resume 和原任务恢复断言；不重审所有专业方法及无关测试。独立探针实际运行见 4.2；其余为静态代码/测试证据，不宣称运行 CI、真实跨会话 Harness 或生产任务。

结论：确认缺的是**现行横向状态承载和生命周期契约**，非旧模板预置项数量；保留现有工作成果，先审阅本方案，再明确独立实施范围。
