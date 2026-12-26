> 将 `<SKILLS_DIR>` 替换为实际技能集合目录（包含各技能 ID 子目录的父目录）。它是文档占位符，不是字面目录名或环境变量；命令路径请整体保留引号。
> 运行时从当前脚本位置发现技能集合目录；仓库根目录默认通过 Git worktree 向上发现。技能包脱离 Git worktree 独立安装时，需显式设置 `N2D_REPOSITORY_ROOT` 指向项目根目录。

# storyboard-director 独立制作命令行

仅使用 Python 标准库，要求 Python 3.10+，无需安装第三方依赖。

## 独立入口

以下命令使用实际技能安装目录（将 <SKILLS_DIR> 替换为实际目录），无需从技能仓库根目录运行，FILE、INPUT均替换为实际路径，配置为制作根下 production-project.json，状态为 production-state.json。

```bash
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" init --config FILE --input INPUT
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" init --config FILE --input INPUT --preview-id TOKEN --apply
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" config --config FILE
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" task N2D-P0B-T01
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" task N2D-P11-T01
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" task N2D-P11-T03 --context CONTEXT_JSON
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" task N2D-P11-T04 --context CONTEXT_JSON --decisions DECISIONS_JSON
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" resource p0b-entry
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" storyboard validate --input STORYBOARD_JSON
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" storyboard apply-events --input STATE_EVENTS_JSON
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" project query --config FILE --workline LINE --kind storyboard --id STORYBOARD_ID
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" project query --config FILE --workline LINE --kind sound_event --id SOUND_EVENT_ID
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" compile package --config FILE --workline LINE --artifact DELIVERY_ARTIFACT --record DELIVERY_RECORD
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" check --config FILE --phase P10
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" check --config FILE --phase P11 --workline LINE
```

当前独立文字编译入口支持 `compile image|preview|video|audio|package`。image 按图类复用九个锁定资产模板，独立静态特效走无模板分支。先读 `visual-asset-prompt-design/references/image-prompt-delivery.md#N2D-P10-M07`，按图核独立输入与登记来源。preview 按已确认面板映射逐页装配。既有template、storyboard及style-library入口保留。实际媒体生成不适用。

制作命令输出JSON；0表示本次机械操作成功，1表示检查失败，2表示未决或无法完成。PARTIAL/UNVERIFIED不是通过；参数解析错误输出INVALID_ARGUMENTS JSON诊断；--help仍输出帮助文本。scope、input_versions及coverage按实际操作返回任务、资源、配置契约版本、剧本版本及检查覆盖计数；未登记版本不推测。当前任务定义已登记P0-B、`visual-asset-prompt-design`、`storyboard-development`、`shot-prompt-design`、`audio-editing-design`、`ai-production-prompt-development`任务；`storyboard-development`条件资源按复杂空间、动作复杂度和术法/VFX实际需求调用。`audio-editing-design`声音记录可通过共享项目查询索引；compile audio已支持基于显式`shot-prompt-design`/`audio-editing-design`引用生成文字声音提示词；compile package已支持基于`visual-asset-prompt-design`–`audio-editing-design`显式来源与目标映射生成`ai-production-prompt-development`文字交付视图。不得把机械结果当内容验收或自动推进依据。


## N2D-VIDEO-MODEL-CLI｜视频模型引用与统一读取

```bash
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" task N2D-P12-T01 --config FILE --workline LINE
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" compile video --config FILE --workline LINE --artifact VIDEO_ARTIFACT --record SEGMENT_ID
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" video-check --config FILE --workline LINE --artifact VIDEO_ARTIFACT --record SEGMENT_ID
```


`compile video` / `video-check` 使用 `--config --workline --artifact --record` 时，在既有登记、引用、容量检查之后执行 `shot-prompt-design` 完整交付校验：从登记读取同 UNIT 的 video、wiring 和应交 previs 独立 MD/JSON 及有效豁免，校验九标题正文（STYLE 八项、PERFORMANCE 四项、时段光影五要素、逐镜时码/镜号/五项镜头头/画面主体·声音·台词、对白原文与 4.5/6 字/秒预算、固定图号、@图片N 别名与中文名一致、正文无阶段代号与流程转指、声线锁、画外/后期归属、白模入口与颜色身份）、固定八列接线表与逐镜人工预演。登记预演的 `compile preview` 也须反查同版真实投喂块与完整预期段集。成功时 `result.p12_contract` 返回结构摘要，previs_evidence 按段列版本、定位、页格数或豁免依据。按 shot-prompt-design/references/storyboard-previsualization.md#N2D-P12-M04 专业复核，未见图保留未评；缺文件、错误 locator/版本/摘要或任一结构失败直接返回 ERROR。该摘要只代表机械结构检查，不是专业语义或媒体验收。编译与登记最终正文共用 `validate_feed_translation`：依来源屏蔽正式对白后，检查阶段代号、内部字段、旧 @中文名（图N）锚点、空泛职责标签和“按既定设计就位”等流程转指（P12_LEGACY_ANCHOR_SYNTAX / P12_INTERNAL_STAGE_REFERENCE / P12_FEED_PLACEHOLDER / P12_FEED_PROCESS_LANGUAGE，gate P12-FEED-TRANSLATION）；别名只用同号 @图片N，不按上传顺序重编号。

`task --config` 读取验证后的配置和存在的 `state.decisions`（先验证用户决策记录）；可选 `--workline` 必须与明确配置的工作线一致。`shot-prompt-design` 各任务及 P14-T04 读取 `production_spec.video_model`（进入 P12 前必须已登记，见 P0-B 契约），并核对 `--context` 中的 `model_adapter`。路径未登记、未授权或模型未注册时 task 返回 NEEDS_DECISION，按模型引用契约核来源。无配置的 `task N2D-P11-T04` 和 `task N2D-P11-T05` 必须通过 `--decisions DECISIONS_JSON` 提供决策数组（或 `{decisions:[...]}`）；仅 `--context` 的布尔值不是确认证据。其他任务不装配模型能力。编译与检查的 `--config`、`--workline` 必须成对提供，生成段 scope 必须属于该项目及工作线；只在本次内存输入中继承模型，随后才作容量与正文检查。独立任务和独立生成段保留原有显式 model_adapter、segment.model_key 接口。

三入口共用 adapter_selection 的 key、status 与 sources。项目 confirmed 或旧默认引用核 decision_id。受控默认引用核 policy_ref 和 authorization_id，来源为 project_default_execution_path。详见 N2D-VIDEO-MODEL-REFERENCE。不重复选模。相同显式来源并列，不同返回 VIDEO_MODEL_CONFLICT。任务返回注册能力，编译及检查只带来源和容量结果。按 scope 和 input_versions.project_config_sha256 复核，不覆盖配置。

独立显式参数只供局部核查，不能替代项目授权或阶段签收。task 可返回未满足项供修正，容量 unknown/partial/not_evaluated 均不得投喂。复核原记录后重跑同片段 compile video、video-check 和阶段 check。

### 视频任务需求匹配

已取得分镜或明确需求时，在视频相关 task 的 --context JSON 中增加可选 `video_requirements`，例如：

```json
{
  "video_requirements": {
    "planned_generation_duration_ms": 12000,
    "reference_types": ["image", "audio"],
    "reference_counts": {"image": 3, "video": 0, "audio": 1},
    "total_references": 4,
    "prompt_characters": 2500
  }
}
```

仅使用真实已知需求；示例不代表默认值。字段均可省略或为 null，计数须为非负整数，计划时长须为正整数毫秒。reference_types 表示明确需要的媒体类型（image/video/audio），正数计数也表示该类型需求；类型已知但数量未知时可只声明类型。reference_counts 缺项/null 表示数量未知，显式 0 表示无该媒体需求；仅当三类数量都明确才自动求精确总量，否则只使用明确总量或能够证明超限的已知下界。矛盾、非法值返回 INVALID_VIDEO_REQUIREMENTS。task 的 prompt_characters 是预计/申报字符数；compile video 与 video-check 根据实际生成段（计划时间和媒体接线）及完整七段式正文重新计算，不取任务估算代替。尚无正文则文本容量未评估。

三入口返回 capacity_match：model_key、model_status、总体 status、checks 逐项需求/来源、对应注册字段/限制、证据状态及具体原因、diagnostics。逐项状态为 satisfied / exceeded / unsupported / unknown / not_evaluated / not_applicable；总体状态为 satisfied / unmet / unknown / partial / not_evaluated。未评估、未知或部分完成不能当作完整满足。task 对模型未确认/未注册返回 NEEDS_DECISION；成功读取资源也不等于匹配满足。编译对有项目视频段只以逐项 satisfied 放行；unknown/partial/not_evaluated/unmet 均拒绝出稿。失败无交付正文时在 JSON 封套外层返回 capacity_match 与模型来源，成功时在 result 中返回；video-check 在 result.capacity_match 返回实际检查报告。纯正文输出仍只含七段正文。不自动更换模型或改写输入。

结构检查与编译结果同时携带顶层 `capacity_gate`：`status` 为 PASS / FAIL / UNKNOWN / NOT_EVALUATED / PARTIAL（分别对应 satisfied / unmet / unknown / not_evaluated / partial），并带 `capacity_status`、`passed` 与 `blocking`。只有 satisfied 时 `passed=true`；它不替代总体 `status`，而让调用方可以直接判断能力结果未通过，不能把 PARTIAL、UNKNOWN 或已评估通过当作放行。

### 能力不足后的资源装配及复核

`shot-prompt-design` task 仍按原任务必需资源及显式条件装配。capacity_match 中出现已知 exceeded / unsupported 时，额外装配现有模型契约 `shot-prompt-design/references/model-adapters.md#N2D-P12-M01`、质量复核 `shot-prompt-design/references/prompt-quality-review.md#N2D-P12-M08` 及对应责任方法（时长→`shot-prompt-design/references/generation-segment-planning.md#N2D-P12-M02`；参考类型、分类或综合数量→`shot-prompt-design/references/reference-asset-mapping.md#N2D-P12-M03`；字符数→`shot-prompt-design/references/video-prompt-template.md#N2D-P12-M05`）。这仅依据已有逐项匹配事实补充 resources，不修改输入判断、任务 ID、模型、生成段或状态；若初始条件未识别该不足，实际匹配证据仍必须触发资源读取。unknown 补装配 `shot-prompt-design/references/model-adapters.md#N2D-P12-M01` 仅用于补齐能力证据，不自动选择调整方向，也不允许交付；not_evaluated 不额外装配修订方法。`ai-production-prompt-development` 等其他任务保持既有装配。

Agent 按上述责任方法和已有版本/记录机制形成经专业判断的修订输入；再次调用 task 提交修订后实际已知需求，再对各受影响段分别运行 compile video 与 video-check 核对实际计划及正文。复用原 capacity_match 与诊断，记录原方案/限制/调整依据和复核结果；无新命令、无自动拆段删改、无模型切换。机械检查通过仅代表文字结构和已登记能力契约，专业事实、语义与段缝仍按 N2D-P12-M08 复验。

## 初始化与状态命令

`init/config/state/update-state/recover` 的 JSON 结果使用 status、result 或 code/message；成功 0，失败 1。初始化和状态更新默认 dry-run，显式 --apply 才写入；普通 recover 只读取配置与状态。其他制作命令保留 scope、input_versions、diagnostics 和 coverage 封套；0 成功、1 错误、2 未决或部分完成。

首次建项把已取得的决定按 production-state.schema.json 的 decisions 数组写入临时输入 ANSWERS。每条保留 decision_id、key、value、scope、source=user、evidence、decided_at、revision。scope 中 project 必须匹配，局部授权不能扩大。先预览，展示实际差异，用户确认后将返回的 preview_id 原样替换 TOKEN 并提交。

```bash
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" init --config FILE --input INPUT --decisions ANSWERS
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" init --config FILE --input INPUT --decisions ANSWERS --preview-id TOKEN --apply
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" recover --config FILE
```

ANSWERS 中 production_requirements 的 value 例如 `{"aspect_ratio":"9:16"}`，仅表示画幅已确认。只建档可省略 --decisions，不会生成用户决定。机械操作 OK 后仍须核 result.readiness 中 missing 与 unconfirmed_spec；NEEDS_DECISION 时只补缺项。预览凭据只校验内容，不能代替用户授权。

尚未开始制作且无产物的项目，用下列命令追加新决定。只填配置中缺失且获项目级确认的画幅、表现形式和授权说明，不替换已有值。预览变化重核，旧工程和已开工项目不得静默改写。

```bash
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" update-state --config FILE --complete-spec --input ANSWERS
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" update-state --config FILE --complete-spec --input ANSWERS --preview-id TOKEN --apply
```

readiness.scope 标识项目、阶段、工作线与阶段修订，resume 记录当前任务与剧本修订。按当前范围核决策与待问键，不能用历史 open_questions 替代重核。

状态中的 accepted 阶段是冻结的验收记录，普通 update-state 不能修改。若用户明确授权撤回或重开，提交的新 state.decisions 必须增加一条 source=user、key=reopen_<PHASE>、scope 含 project 与 phase、value 精确为 `{phase,from:原phase对象,to:新phase对象}` 的决策记录（新 decision_id、evidence 写明用户依据）；update-state 与 staged publish 仅在精确授权时允许该阶段变更，否则返回 ACCEPTED_STATE_CHANGED。

任何新写成 accepted 的阶段都先按真实登记记录重算门禁：`update-state` 用候选状态重跑该阶段检查及其已 accepted 上游，staged publish 在临时发布副本中重跑同一入口；任何非 PASS 检查返回 `ACCEPTANCE_GATE_FAILED` 且不写状态。`state.decisions` 每条记录必须有 decision_id、key、value、scope、source=user、evidence、带时区的 decided_at 与 revision；同作用域同键按 decided_at 取最新（制作规格逐字段，同刻冲突待核），值变为空/`withdrawn` 即撤回。`video_model`、`scope/production_requirements/authorization` 与 `storyboard_artifact` 都从这些记录取值；证据字段不能由默认、推测或“继续”代填。

建档与更新均先读 storyboard-development/references/storyboard-and-previs.md#N2D-P11-BOARD-SCOPE，按原决定登记两板。分类型面板的 panel_coverage.decision_ref 必须等于生效 decision_id，basis 与原决定一致。旧决定或错域文件不抵扣。

原开工记录仅误把场号或集号填作 production 选择时，逐字回读 evidence。只有明确逐段全开、终稿预演开启、无任何局部限定或未明委托时，才用以下输入预览技术更正。INPUT 是单一对象，repair_board_selection 填原 decision_id，evidence 填完整原文，confirmed_all_segments 为执行者核读结论，不是新决定。对照 readiness.previous_board_decision 与候选 state，确认只清除错误选择、原值留在 previous_selections，原决定身份、时间及范围不变。核对后才追加 --preview-id TOKEN --apply。已签收先按原门重开。原意不明保留原件，暂停受影响项。

```json
{"repair_board_selection":"原决定号","evidence":"原证据全文","confirmed_all_segments":true}
```
```bash
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" update-state --config FILE --complete-spec --input INPUT
```

回读原状态和分集登记，刷新受影响的立项内容，复核本集正式段、专项、邻接和下游，不能沿用旧预览。

### N2D-PRODUCTION-ROOT-IDENTITY｜配置根与配对发布

建档和续作先核 production-project.json 所在真实目录。production_root 用点号或该目录的确切绝对路径。拒绝异根、越界折返和链接别名。只读剧本的相对路径以工程根解析，外部来源须有明确授权。确认原文版本与摘要，不能靠修改授权或搬移剧本消错。

按当前工作线在工程外准备候选正文及配对记录。先运行 `update-state --config FILE --input STATE --staging-dir STAGE` 预检，核对变更清单与剧本来源，已获本次写入授权才加 `--apply`。临时副本按自身位置读取候选和内部剧本，外部剧本仍指原只读来源。正式配置与决定保持原样。暂存成功只确认配对发布，阶段验收、专业复读与用户决定另核。

- CONFIG_LOCATION 或 PUBLICATION_ALIAS 查配置、工程根及候选真实位置。PUBLICATION_CHANGED 保留当前版本，对照被改动的来源和候选，重取同版输入后复验原任务。
- PUBLICATION_SWAP_FAILED 先用 recover 核实原状态及登记。PUBLICATION_ROLLBACK_FAILED 时停止写入，保留诊断所指备份，不删除或覆盖现场。先核原配置、状态、剧本及配对摘要，经授权恢复后再核原任务、分集和阶段。其他配对、来源错误按对应责任方法处理。

### N2D-INVENTORY-PATH-REPAIR｜仅修复已登记盘点路径

普通 recover 报 INVALID_DELIVERY_PATH 时，先查配置、原状态中的工作线和唯一 asset_inventory 登记。只有当前 P10 尚未签收、无受管返修，且错误局限于同目录正文文件名时，才能做以下预检。不得打开误指文件、搜索同名材料或直接替换状态。

```bash
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" recover --config FILE --repair-inventory-path --workline WL --artifact ID
```

从 result 核对 scope、原任务 current_task、原状态 status 和 value 内旧路径、唯一标准路径 P10-assets/WL/inventory.md、版本及摘要。按原登记找到 records/WL/P10/inventory.json，核正文和记录摘要、定位、身份、来源及版本。P10-INVENTORY-REPAIR 只核路径修复资格。缺件、摘要不符或引用过期回原资产责任方核实同版实物，不重算摘要迁就错误。越界、其他损坏、已签收或有受管任务时停止写入并报告原位置。

只有用户明确允许制作写入且另行授权这次具体差异，才执行应用。核原 authorization 与配置 authorization_note 一致，确认授权原意涵盖写入。只读、一般继续、风格决定均不能代替。将本次决定及适用的后续决定作为项目外独立 JSON 数组 PROOF，不写入坏状态。每条保留用户证据 evidence、带时区 decided_at、唯一 decision_id、source=user、key=repair_inventory_path。scope 和 value 原样取自本次预检，revision 取 value.revision。不得由预检自动生成用户决定。用当前有效决定号替换 DECISION，用 value.state_sha256 替换 SHA。

```bash
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" recover --config FILE --repair-inventory-path --workline WL --artifact ID --expected-state-sha256 SHA --decisions PROOF --decision-id DECISION --apply
```

旧预览、撤回、并发或证据不符均不得写入。复读失败回滚，先核原状态再处理。成功核 applied、decision_id 和 after_sha256，只允许盘点 path 改变。保留回执，重跑普通 recover、project context、原集盘点核销及 check --phase P10。复核原用户决定、实物及开口问题，回原任务继续。路径恢复不代表阶段通过或签收。

### N2D-FIRST-ENTRY｜首次站位调度与回传

先必读 visual-asset-prompt-design/references/style-library-fit-and-selection.md#N2D-STYLE-FIT 的选定决定登记与读回。直调和总控均核同版风格正本、适用决定及逐图绑定。缺项回选型原位复验，不能以编译成功代替。

按 visual-asset-prompt-design/references/image-prompt-delivery.md#N2D-P10-FIGURE-REGISTER 逐条核本集应有状态和活跃图，按固定图号读 figures 的 lineage（从所属记录到母版）。先核本集缺口再审静态依据。同一外观的两件道具各自保留 prop_ref，按原场在入态、相位事件及出态复演两条承托关系。资产与实用图分别作实例引用时，同一件跨镜保持同一引用，不能临时换号或用素材别名充当实例。依据变化须重新预览，旧回执回原场核绑定，再查分集、邻集、全片和实际投喂。

预检逐图核 figures 的 ref、asset、units、sources 与版次。交稿前按 storyboard-development/references/world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT 分开核人物与实用图，再验证受限稿。

仅限正在执行的 `visual-asset-prompt-design/SKILL.md#N2D-P10-T04` 或 `visual-asset-prompt-design/SKILL.md#N2D-P10-T05`。先读 `visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#N2D-P10-WHITE-CHECK`。无站位需求走原流程，已核场稿先复用或按已有段入口增补。旧受限稿按下述重入。两端下列命令默认预检，复核后对同一命令加 `--apply` 才写入。

```bash
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" project handoff --config FILE --workline WORKLINE --input REQUEST.json
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" project resume --config FILE --workline WORKLINE --id RECOVERY_ID --upstream-complete --impact-reviewed --input REVIEW.json
```

1. REQUEST.json 填 mode=first_entry，project、workline、range、revision 原样取项目、工作线、已准范围和剧本修订。填 unit、scene_id、original_task、completed_boundary、question，写清已完成到哪里及待核事实。master 是场景母版图记录 ID，geometry_revision 取母版，scene_scheme 和 decision_id 取有效选择。camera 对应 `storyboard-development/SKILL.md#N2D-P11-T03` 的 real_action、martial_action、fantasy_action、style_fit 四个布尔条件。不得预填段、镜或出现序号。查用户制作授权确实覆盖该场导演准备才填 upstream_authorized=true，不能据此扩大项目权限。
2. 先按 `production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT` 逐项判定 required_tasks，补齐每项专业自己的条件和依据并重新预检。按 recovery.basis.figures 的图号、正文和记录逐项打开复核。把预检 recovery.basis_id 原样填入 basis_id，换版后重新预检。应用时补 static_review 对象，键为各图记录 ID，值写本场可用依据和限制。缺项回资产责任源，复验同场，互不依赖的场次可先做。保留已应用回执的 recovery.recovery_id。
3. 逐项 start、执行、提交待核结论后调用 `storyboard-development/SKILL.md#N2D-P11-T02`，按 `storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07` 写原路径 P11-storyboards/工作线/单元/场号.md 和配对记录。场头写原任务与边界、来源、几何版本及分区，白模栏只引已核实的空场或实景母版图号。镜行写双锚、朝向、占手、落点与可见性，段意图与段落镜定位源镜、相位和出现次序。记录 blocking_draft 填恢复 ID，uses 引同版剧本和实际静态来源，white_block_check 保持触发码与 scene_scheme。entry_state 引母版并写 geometry_revision，按实际事件和 segment_plan.spans 回算入口。仅用 update-state 暂存发布这一场，不写正式板或视频记录。
4. 按调用契约逐项复验。另请独立复读者逐镜重演并指出影响。阻断项先退修。REVIEW.json 给同版 record_sha256 与 independent_review，后者按完整任务 ID 列明实际复读意见。核实人员独立性、具体落栏和适用性后才恢复。checked_entries 按段和出现序号返回源镜、相位与入口状态，resume_locator 返回原任务及边界。依据有误修正原稿再复核，换版须重新核准，不改状态绕行。按白模方法回填首入口，盘点升版后沿真实依赖逐项同步风格、静态图与场稿引用，使用同批次版本重新核入口，复验全套资产。完整签收后正式分镜沿原场稿升版，重核全场、段界、入口与两板，移除 blocking_draft 后才交正式稿。事实变更按授权重开并按段回补。

**P10-ENTRY-REBIND｜已回传场稿随资产回填**

直接与总控均从原资产断点用上面两条命令。普通发布命中回传依赖会报 ENTRY_REBIND_REQUIRED，已过期工程保留原诊断。此时禁止普通重入、删除引用或补写回执。先 recover 取 state_digest；保存原配对、决定、预检和各次复读输出到工程外。按同档、风格取用、状态与图号、场间承接反查到最后一个消费者。无关更新走原路。共享边缺权、决定冲突、现行原件损坏先停写回来源处理。

1. REQUEST.json 用 mode=rebind_entry，填 project、workline、range、revision、original_task、completed_boundary、state_digest、upstream_authorized=true（有权时）。staging_dir 是工程外绝对目录，只放受影响的已登记路径下的新版正文和记录，不放状态。scenes 按场号给 unit、首次 recovery_id、camera 实际条件；分离另按段内每次出现依序列 targets 记录号，复用也逐次列。融合逐项核 entry_layout_ref、entry_span_id、entry_bindings。以跨集原场序一次一位写者，先定版次，再依次核盘点、风格、空场、站位和场稿，更新真实 uses、文头、事件、段版和同档来源。盘点 director_basis 可留空缺或保留旧值，由总控从最终场稿派生。禁止猜摘要。
2. 重装原专业，按实际触发补齐 entry_methods。改定位时在该场 mapping_revisions 按原设计任务号提交受权修订，含同专业修订 task_id、独立 instance_id、parent 原实例号、context、revision_authorized=true、原映射 mapping_sha256、reason、impact 和候选同一 shot、phase、event、event_id、column、field。映射摘要取原对象按 Python json.dumps(sort_keys=True, ensure_ascii=False) 的 UTF-8 字节做 SHA-256。核本镜实际摘句和动作前后，禁止仅交栏名。
3. handoff 预检核 recovery.proof 的 changes、references、stale 和 scenes。仅追加或换引用也须复读差异。旧证不足或事实变化按 full 从原相位重演，核视线、光路、持物、受力、声音与相邻段边，必要时退回重做。每次写入都把本次 result.preview_id 加到原输入再加 --apply。首次应用只登记交接，检查、编译与审计暂停消费。
4. recover 看 rebind_entry 的 reviewed、pending、current_tasks、原断点及 candidate_intact。按首个待核场用 rebind: 恢复号 resume，REVIEW.json 取本场 scene_id、unit、首次 recovery_id、record_sha256，按 figures 逐图写 static_review，按 tasks 逐专业给 judgments 与独立复读者本版 independent_review，另写 impact。机械核齐备和定位；复读者判断实际效果，证据不足或有异议不得提交。每场各自预检再应用。漂移或丢失须同范围 resume 用 {"cancel":true} 预检再应用，恢复原状态（含原过期阻塞），重做预检。撤权立即冻结。
5. 全部核清再单独用 {"publish":true} 预检、应用。总控复算绑定与回执，一次交换，重开失败回滚。保留输出，返回原资产任务逐图编译、核人物板、分集和全片，按原预算复装。重绑不产生签收。

旧交接先 recover 看状态摘要和版本差异。同一恢复号还没有稿时，原 handoff 加 revalidate=true 与 recovery_id，保留原边界和保护值，重读方法后重新预检及应用。历史受限稿按原身份和恢复号加 reentry=true，核原授权、源和依赖，保留旧版后重新执行，另升版。未核稿不能复用。正式分镜只在资产签收后升版，去掉临时标记和映射。

源或授权失效时停写，核实仍有状态写入权限才用 project resume --return-incomplete，带原 --id、--config、--workline 及 --input，输入含 recover 的 state_digest、unit、scene_id 与 reason。禁止同时声明完成。预检与应用均检查原断点。返回原任务并保留阻塞及旧稿，补件后重核原场。

### 分集建档

按 references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT 从已确认的集目构造决定。例中项目、范围、修订、时间与证据须替换为实际值，只登记已授权单元。首次随 ANSWERS 传入，已有项目按上述状态更新规则核实决定。

```json
{"decision_id":"units-main-1","key":"delivery_units","source":"user","evidence":"用户指定第一、二集原文位置","decided_at":"2026-01-01T00:00:00Z","revision":"1","scope":{"project":"demo","workline":"main","revision":"v1"},"value":{"scope":"全稿","units":[{"id":"EP0001","title":"递灯","range":"场一至二","duration_ms":90000,"seam":"递灯后接持灯动作"},{"id":"EP0002","title":"接灯","range":"场三至四"}]}}
```

```bash
python "<SKILLS_DIR>/storyboard-director/scripts/audit_contract.py" --init --config FILE --workline main --unit EP0001
python "<SKILLS_DIR>/storyboard-director/scripts/audit_contract.py" --init --config FILE --workline main --unit EP0001 --preview-id TOKEN --apply
```

总控等价入口为 scripts/production.py audit，后接相同参数。两端均可直接启动。已有受限场稿也须核原始配对、恢复号与在途修订。遇 P0B-INIT-RUNTIME 先按下方 N2D-OPENING-REPLAY 恢复装配。先核 result.documents、changes 和 export，确认后以本次 result.preview_id 代替 TOKEN。续集更换单元号并重新预览。返回 0 仅说明本次操作成功，1 表示确定错误，2 表示待决或无法核实。未完成预算、核销和专业复核不能报通过。

写入时先核输入及锁，最后刷新索引。仅在标记区外补人工内容。遇预览变化或中断先重读，不覆盖人工记录；重复标识、基准不符、旧稿混放时保留原件并回来源核实。独立运行 scripts/audit_contract.py --init --legacy FILE 只列旧文标题、建议归属及回执疑点，返回 2，不支持写入；逐项核首集混排、跨集变体和原始机检记录后再按授权建档。

### N2D-OPENING-REPLAY｜开工任务逐项复核

建档准备：P0B-INIT-RUNTIME 报 INIT_RUNTIME_UNAVAILABLE 时，按 evidence 核工作线、集和失败模块，对照 limit 的登记路径与 actual 的来源或导入错误。缺件恢复同版安装与依赖；同名冲突或越界时停用错误来源。保留受限稿及恢复位置，不删状态、改引用或借其他工程补载。新进程重跑原集预览；若转为授权、基线或场稿问题，按实际差异回原决定或对应场次核实。核准后用新令牌应用，回读原集、索引与在途位置。

开工逐项复核仅在获准且已按集建档后执行。对照当前任务正文实读原件和七节立项包，逐项核身份与剧本、范围规格和授权、目录与初始文件、已有成果和版本、初始化交付与恢复位置。每次只核当前一项，不能由第五项代替前四项。按 N2D-TASK-DELIVERY-AUDIT 准备预算和专业依据，TASK 取当前完整任务号，JOB 的 objects 只填同号对象，kind 为 brief，basis 写本项实据，review 另写专业结论和回补位置。

```bash
python "<SKILLS_DIR>/storyboard-director/scripts/audit_contract.py" --estimate --config FILE --workline WL --unit UNIT --task TASK --input JOB
python "<SKILLS_DIR>/storyboard-director/scripts/audit_contract.py" --phase P0-B --config FILE --workline WL --unit UNIT --task TASK --input JOB
```

估算仅排预算。正式预览也可用同目录 production.py check 接第二条的全部参数。核准后仅对该次正式预览追加 --preview-id TOKEN --apply。回读本集登记、总索引与原任务，再以 production.py audit --phase P0-B --config FILE --workline WL --unit UNIT 重核五项。缺回执或依据过期按原任务重新预览核销。任务核销不替代专业判断或签收。

缺建档摘要回查原授权版本和已留存的输入摘要，不能以当前文件自证。REFRESH_INIT 先查差异，按分集建档步骤用 --init 另做预览，获准才刷新。缺节或冲突回原件核对，不覆盖人工记录。失败和未核回执仍可按授权追加，不能作完成依据。索引刷新中断先看集档是否已写，再刷新索引，禁止重复追加。原稿、授权或依据改变后重做预览，不能沿用旧令牌。

### N2D-TASK-DELIVERY-AUDIT｜任务开工预算与逐对象核销

先运行 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" project context --config FILE --workline WL`，无登记也从 coverage.source 列出授权内场次和每次发言。尚未登记范围与授权时，配置全稿的只读查询仍可核对输入，coverage.source 保持 UNVERIFIED，不得据此开工或签收。登记损坏另修原错误。阶段复验运行 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" check --config FILE --phase PHASE --workline WL`。按 PRODUCTION-SOURCE-COVERAGE 的原行、次序、最早责任阶段核实际去向。缺失或错指须修复，未决须补证。没有引用边也须从该段重列下游义务，复查原失败项、同工作线和受影响的后续阶段，回到原任务断点。单条预览不能代替整阶段签收。

交付任务从直接技能或总控进入都执行以下步骤。先按 references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT 核工作线、授权、剧本修订和集档。按 TASK-INPUT-BUDGET 逐批复原方法，保留阶段原有必读方法与专业命令。单纯查询资料不写项目。

1. 开工先从原稿与任务清单列必交对象，不等已有成品反推。把真实 task 上下文、应交的记录 ID 和依据交给预算命令。每轮只处理一个单元、任务及一组一致的条件。按返回 methods 依次完整阅读；标明未提供的可选条件，不能将未知当作已排除。超额回合法分界修复。
2. 逐项对照专业方法产出正文，按原路径登记成对文件。提交阶段前以同一任务、对象和条件重算并读实物。review 写具体专业依据、遗漏和处置，不能以机检替代判断。缺输入回上游，缺方法回装配，缺对象回责任技能。修后重跑原命令，查看原失败、复验位置及实际块。
3. 每次先预览，然后在获准范围以本次 preview_id 追加到集档，失败与未核结果同样留存。中断先查看是否已有本次回执，再刷新索引；禁止重放旧令牌。完整阶段仍须执行原 check 和用户决定检查。

核交付来源时，把本次 task 返回的方法路径、锚点与正文逐条对照交付稿。条件依据取本次 context，复验后按既有步骤记入对应集档。横向调用在 objects 指明实际作用的场稿或审查记录。阶段 check 重读当前安装章节并复用集档中的复算输入。查看 ARTIFACT_PROVENANCE_HEADER 的 evidence，按 claims 的条目号与行号找到声明，按 targets 回到同版实物。误引回本任务改正，缺条件回原任务按事实重新装配，安装缺页先修复资源。复跑同一对象、阶段和受影响的总审，再返回中断位置。保持用户决定与专业结论分开。

TASK 使用完整任务 ID。JOB 是临时 JSON 输入，以下为人物四格示例，额度按实际环境提供，不能照抄。P11 在 JOB 的 speakers 数组列已核实的发声身份 speaker_id，包含已知后续发言者和旁白。确认无发声人时传空数组，缺省保持未核。P13 声线前置任务仅取本阶段基准和上游资产，不等后续场稿。inputs 可额外指定同工作线本单元上游记录，不能省去自动装配的必读内容。

```json
{"context":{"character_board":"char-4","group_board":false,"appearance_variant":false},"budget":{"limit":80000,"reserve":4000,"output":6000},"inputs":[],"objects":[{"id":"CHAR-1-T","kind":"image_target","basis":"第一场人物一，图2身份母版"}],"review":"核对四个视图与同一人物身份依据"}
```

```bash
python "<SKILLS_DIR>/storyboard-director/scripts/slice_context.py" --estimate --config FILE --workline WL --unit UNIT --task TASK --input JOB
python "<SKILLS_DIR>/storyboard-director/scripts/audit_contract.py" --phase P10 --config FILE --workline WL --unit UNIT --task TASK --input JOB
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" check --phase P10 --config FILE --workline WL --unit UNIT --task TASK --input JOB
```

核销命令二选一，阶段改为实际值，初始化任务用 P0-B。总控 audit --estimate 也可估算。写入时在相同命令后加 `--preview-id TOKEN --apply`。0 仅表明本次预算可装入或本组对象已执行所列检查，1 为错误，2 为未核。分别看 checks、professional、pending、failures、index；OBJECTS_CHECKED 不等于阶段验收。索引更新中断用原分集建档命令预览并恢复。

#### TASK-INPUT-BUDGET｜实际送读与原位恢复

直接调用与总控均按本节逐批工作。先从同版授权行、原任务未完义务和本次对象列清单。inputs 仅增补本集有权读取的记录。运行上述估算，逐批只将 readings 中对应字符串原样交给执行者。以批首的任务、单元、分界和对象为准；先看全批，按原顺序读。methods 标头后是完整正文。method-ref 行按路径、锚点、版本在同批实发父章中读回整节，父章可在后。末三数为父方法零基序号、正文内零基起点、长度，按码点回取，不含标头。仅同源同版同位置完整内含且定位更短才复用，定位全计包装。单取资源仍读全文，再发另计。缺父章、定位或摘要不符回原资源重装。unicode-codepoint-v3 须重估并预览，旧回执只供追溯。预算表和诊断留给调度核对，不能把整个命令输出连同重复材料塞进批内。需实际通读某份原档时在请求 full_paths 数组列正文或配对记录路径，成对整档重估。档内有未授权记录先补定位，禁止借整档扩大范围。

- 取本集盘点、确认风格、有效图和共享依据。沿同版引用核母版、变体、方案与场稿回传。对照标题、解释、图号、正文和配对记录逐一读回。按前后相位复演入镜、遮挡和交接。指代不清、图文错位或跨块依据未入批，回源补明确引用与独立标题，再按原对象复算。机器核原件双摘要；核验整档不代表执行者读过整档。
- 横向修订以本场完整场稿及原文为底，核本轮要求、同场未解意见和所引版本。调度复走支点、动线与遮挡，剪辑连读切前动作和切后声画，摄影核轴线与机位，表演核刺激、反应和余势，写实动作追到受力与恢复。按场稿、镜号和意见定位把修正写回原处。已解决且无引用的异专业旧审查只核登记。跨场承接另核必要前后证据，缺证回补，不凭本批成功签收。
- 每批可用字符为 limit 减 reserve 再减 output。对最终字符串按 Unicode 码点计数，包括换行、标头、重复、转义和请求。按 budget.batches 核来源、字符数、摘要、剩余和最大贡献。等额可装入。超出先核同源同版同位置是否实际只发一次，再按已核原场、既定段或可独立交付的图分批。逐批重读完整方法与共享依据，按原序核无遗漏、无重复核销并复查接缝。禁止拆场内动作、截文、删方法或自动升额。
- PART_OVER_LIMIT 时按缺口和最低需要量回原分界。共享输入或最小对象仍超限，保留在途位置并报告真实阻塞。版本、授权、方法、对象或配对变化，回原任务重估、预览与复验。集档仅记定位、批界与摘要，旧版报账不得转用。中断先核已写回执及索引，重读原件重建同批，复跑阶段、单集和全片。机检不证明专业完成，授权变动须由用户决定。

#### P10 分集图号核销与原集档更正

按 visual-asset-prompt-design/references/image-prompt-delivery.md#N2D-P10-FIGURE-REGISTER 先核全片唯一图号和完整目标引用。P10-FIGURE-UNIT 先看获准集目、源文场次、全片库存、资产与变体、实际入口和下游引用，再按目标 unit_ids 取本集。明确承诺与源义务不得取交集消失。无集档历史也要核实际清单。缺图回资产，错接只修消费端，范围不明先查证，不能向每集复制缺图。

1. 运行本节原任务预算和核销，核对 figure_scope 的图号、适用集、版本和正文引用。核销回执逐图列适用或排除原因，结合对象表的编译结果与 review 核共用和专用。当前 objects 只报本集真实义务，禁止去掉 unit_ids 或复制图稿迁就旧回执。
2. 旧集档按任务、集、条件、原请求与原行摘要逐条检查。仅终审自动带入且未在原请求声明、未交、图号吻合、现有同版证据明确属于他集的行可自动列入 corrections。原承诺、曾经交付的对象和 visual-asset-prompt-design/SKILL.md#N2D-P10-T04 的历史均先看 review_required。逐项打开对应场次、版本、图稿与原请求，区分真实需要、旧范围误记和临时排错报账。核人物朝向、动作时点、持物与交接。仅有同址、同名或相似图面不足以改归属。
3. 确认误记时，在同条件核销 JOB 内写 figure_reviews 对象。每个键为 review_required 中一条 replaces 摘要，值写明原稿行、实际适用集及更正理由。另填本次 review。先预览，再在授权内以 preview_id 追加回执。涉及已签收内容先获用户授权重开。真实承诺仍须交付，歧义或缺证不更正。保留旧行、失败和替代关系，禁止删行、重复更正或引用更正行作为原行。
4. 更正正式写入前阶段仍可因原义务阻断。保存后去掉临时 figure_reviews，按原条件重新核销，重跑单集、全片、独立总审以及受影响的后继任务。复核原承诺、更正原因和版本。过期或冲突须回源，旧成功回执不能证明本次通过。入口仍待导演确认时，保留待补状态。

### 任务资源锚点边界

`resource-registry.json` 的资源项默认只读取其锚点所属的独立区段；遇到子锚点即停止。这用于让`visual-asset-prompt-design`等按对象条件装配的模板继续独立控制，避免读取一个模块时顺带装配所有互斥模板。

当一个专业模块的内部子锚点属于该模块不可拆分的完整方法/模板内容，且调用模块就必须读取这些子章节时，资源项可声明 `include_nested_anchors: true`。此时读取器保留内部子锚点，直到下一个完整的阶段任务锚点或模块锚点才停止。只有模块自身确实包含的内部章节才使用该字段；条件调用的独立模板不得借此绕过资源路由，应继续作为独立资源登记。

本次`storyboard-development`/`shot-prompt-design`完整模块使用该字段；`visual-asset-prompt-design`对象模板仍由独立资源条件控制。

### 独立总审、跨集复验和离线交付

#### P10-AUDIT-READ-SCOPE｜独立复核读取范围

独立复核报告 version 2。首次调度在途，先以完整登记核原任务、恢复号、限定集场和有序保护摘要，再按工作线、阶段和集读取。P10 不读取前置声线或在途场稿。draft_content 为 NOT_ASSESSED 时仅核登记，不能证明稿件有效。需要核稿时在获准的 P11 范围复核场号、恢复号、正文与配对，再由导演核实际入口。入口未齐仍按 SCENE_ENTRY_PENDING 回原断点。

先核剧本修订、授权决定、工作线与集目。共档正文与配对完整读验，按盘点、场集映射、适用图和实际段内出现逐条分清共享、本集与邻集义务。只在所属集及全片追邻集专属回传，不能拿相邻场或同名图顶替。共享与本集依赖仍逐条核。归属不明标未核，缺本次必要图回资产补齐。

逐次按「集场｜段与出现序号｜源镜、相位及起点｜空间版、方案、图号｜场稿定位与双摘要｜恢复号与独立复核」读回 return_evidence。分离方案从源镜重放到该相位，对照当次站位图；融合方案逐次对照同版实景绑定。复用一图仍分别核每次出现。仅核证已发布且同链回传的对应关系，普通引用仍查原件。不得把核证场稿计入任务输入、交付或签收。AUDIT_RETURN_INVALID 时回原场核回执及重绑，撤权先恢复合法依据。

沿固定地标核轴线与远近，再从机位回看遮挡前后、目光落点、持物手及承托。人物被遮住却要求看见表情、视线越过实体或道具无支撑时，即使引用成立也退回场面调度，补可见反应或调整位置，再复演前后两次出现。

AUDIT_SCOPE_CHANGED 时丢弃旧视图，重读现场。保护变更回首次调度核原登记，禁止重算保护值覆盖现场。read_scope 为 UNVERIFIED 时先按首错修配对或集别，再重跑原单集、全片和相邻阶段。未读到的对象和相关段边暂不判缺；读取成功确为空才按应交对象追补。不得据此签收。

#### 独立复核与离线交付命令

直接进入专业阶段和恢复原任务时，先读 references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT，按上节复算预算与对象。阶段收口按启用顺序核到本阶段，单集终审核其全部到期内容，全片终审另按每条工作线的授权集序复核集间承接。以下命令默认只读，production.py audit 与独立入口使用同一参数。带单元且不带任务的 production.py check 也执行独立核查。

```bash
python "<SKILLS_DIR>/storyboard-director/scripts/audit_contract.py" --config FILE --workline WL --unit UNIT --phase P11
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" audit --config FILE --workline WL --unit UNIT
python "<SKILLS_DIR>/storyboard-director/scripts/audit_contract.py" --config FILE --all
python "<SKILLS_DIR>/storyboard-director/scripts/audit_contract.py" --self-test
```

读 reports 中每个单元的 issues、objects、tasks、edges、user 和 recovery。0 仅表示声明范围机械通过，1 有明确错误，2 缺证、未核完或输入不可读。自测只查预算、邻接和离线读回，不签收项目。获准保存时向原命令追加 `--apply --preview-id TOKEN`，写集档后刷新索引。缺档或索引中断先按分集建档步骤修复。原任务没有复算输入时，用原条件、预算和对象重跑任务核销。

发现失败时按对象和责任方法回源，复查该对象、原阶段及 recheck 所列下游，重跑原范围。授权、预算、阶段门仍有效且有原定位时才继续。横向任务按本文件的实例恢复步骤走，原有专项恢复按其原入口走。待决、缺外部输入、变更已批准事实或需要重开时保留断点。缺定位先重定位，不自动改状态或签收。

仅用户点名导出时，在单集终审命令末尾按交付顺序逐个加 `--export RECORD_ID`。先核同版清单、复核与签收。由原决定数组记录 delivery_export，scope 恰含 project、workline、phase（P14）、revision（剧本修订）、unit，value.records 是有序执行记录 ID 数组，value.versions 将各 ID 映射到对应 record_sha256。沿用原用户证据、时间与版本。未获准的依赖列缺口，不自动扩大选择。仅导出清单内可定位的执行文本块及相对索引。整节、上下文、机检记录和原稿不外发。获准写入后离线打开交付索引和各引用，对照图号、顺序及正文。断链、版本变动或目标含未知文件时停止，保留原包。未要求导出时不检查是否有包。

## `check` 命令的实际范围

`python "<SKILLS_DIR>/storyboard-director/scripts/production.py" check --config FILE --phase PHASE [--workline LINE]` 用于只读复核指定阶段。核对交付前须指定工作线，文件范围见 `production-phase-validation.md`。它读取配置指定的状态文件，检查项目/阶段范围一致性、剧本输入、用户授权与制作范围。对每个已 accepted 的上游阶段（`INPUT_P10`…）不再凭状态自述给 PASS：用实际登记记录递归重算该阶段全部门禁，全部 PASS 才为 PASS，任一 FAIL/UNVERIFIED 传播到下游。当前阶段的工作线检查还包含 P10 记录诊断/依赖、P11 分镜交付决定与面板范围、P12 模型确认与逐段容量、P13 音频源、P14 交付包门禁。缺少证据时返回UNVERIFIED或PARTIAL，不推断内容正确，也不自动推进阶段。

P14 按 `ai-production-prompt-development` 的终审正本完成专业复核。每份复核以 `manifest_ref` 关联同目录同版清单，`items` 逐项登记 `criterion_id`、`status` 与非空 `evidence`。未决保持待复核。仅文本验收在 DLV-09 记录 `text_reviewed` 并说明媒体未验；要求实测媒体时须有 `verified` 和相应证据。按 ai-production-prompt-development/references/prompt-assembly-and-review.md#N2D-P14-M05 先核 delivery.md 六节和实际展开对象，候选编译不要求先签收。终审另逐项回读 review.md、配对记录与被审块，专业人员复核不同表述是否指向同一事实，修复后重查受影响单元、相邻边和本版决定。T03 的 review_target 取 image、video、audio 或 all（默认），涉及视频时提供 video_requirements 对照项目模型，局部复核不能替代全范围。

取得用户明确签收后才将复核的 `review_status` 登为 `accepted`。在现有 `decisions` 中登记 `key=delivery_acceptance`，`scope` 明确项目、P14 和工作线，`value.target` 按用户签收范围填 `text_only` 或 `media`，`value.records` 将该线所有清单和复核的 artifact_id 映射到本版 record_sha256。保留用户原文、时间与版本。先前的制作授权不能充当签收。范围不符、撤回、摘要变化或仍有未决项时，先核对失败对象并恢复同版证据，再复查并提交，禁止自动改签。

所有返回的诊断至少带 `gate_id`、`field`、`actual`、`limit`、`requirement_source`、`evidence`、`status`、`reason`、`responsible_owner`、`required_method`；缺失事实以 null 和 `*_status:not_structured` 标明，不编造实际值或上限。命名门按运行时机械契约定位；尚未单独命名的旧 code 使用 `RUNTIME-DIAG-<code>` 并由诊断 owner/当前操作技能负责，给出对应 SKILL.md 的阅读要求，不能因此当作通过。

该命令不是旧式全项目验收器，不执行以下工作：逐回正文校勘、完整剧本质量审稿、人物动机/因果判断、镜头空间与动作合理性判断、真实图像/视频/音频效果评价。此类事项由对应阶段专业技能完成。

### 显式核对同一制作产物的两处登记

仅当同一文件同时承担项目清单交付与生产查询职责时，在现有检查命令上同时提供两个选项。项目清单路径相对配置解析出的项目根目录，产物 ID 可重复指定。只核对所属工作线和当前阶段，不能用共享可见性代替所有权。

```bash
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" check --config FILE --phase P11 --workline LINE --project-manifest PATH --paired-artifact BOARD_ID
```

检查按清单中的 `artifact_manifest` 读取登记，逐项返回 `PAIRED_REGISTRATION`。缺侧、重复、路径不一致、源文件缺失或共同字段冲突返回失败。用 `project query` 单独核实实际记录，登记检查不解析镜头内容，也不按文件名推断两处必需登记。默认命令不寻找额外清单。失败时按[登记与恢复规则](p0-production-contract.md)修复后复查。

### 共享引用与影响分析

文件所有方的 `shared_with` 控制查询范围。跨工作线构建还需引用方显式声明共享。仅可见但引用未授权的记录会报告 `CROSS_WORKLINE_REFERENCE`，不会沿该边传播变更。目标未进入索引时保留未解析诊断。查询或影响分析返回部分结果时检查诊断，不能据此断言不存在下游影响。

## 其他工具边界

- `init`：按用户提供的配置初始化项目状态；预演默认不写入，只有明确使用`--apply`才执行写入。
- `config`：读取独立制作项目配置。
- `task` / `resource`：解析注册任务及其资源，不自动判断项目产物是否已验收。
- `project query|context|affected`：读取项目索引、上下文或受影响产物关系；不自动重写下游产物。
- `compile image|preview|video|audio|package`：按显式输入和引用编译文字提示词/交付视图；编译成功不代表专业验收或媒体已生成。
- `storyboard validate|apply-events`：验证故事板结构或应用明确提供的状态事件。

项目状态、依赖和产物索引只是执行辅助信息；内容审查及用户验收始终独立。CI仅测试技能包、开发脚本和测试，不运行真实项目检查。

### project affected 局部影响（ME05-E-T14/T15）
变化输入可附加 `selector: {"kind":"field","path":["appearance","face"]}`；构建引用的 Ref.selector 使用同一结构。仅明确不相交的字段路径可排除直接构建边；父子路径、缺失或未知选择器保守纳入。选择器由调用者声明，不代表已核实实际差异；传递构建边仍保守传播，不自动重编或撤销验收。旧输入不变。

### 编译资源版本（ME05-E-T16）
`compile image` 可指定 `template_sha256`（锁定模板正文摘要）；图像、预演、视频、声音编译可声明 `style_ref: {"id":"01","version":"实际卡版本","sha256":"可选内容摘要"}`。风格摘要按完整卡 JSON 的 UTF-8、键排序、紧凑分隔符计算。版本不符拒绝编译；JSON 输出的 `input_versions.resources` 记录解析身份。未声明风格不推断，声明身份不证明专业参数已正确使用。未声明风格不推断；纯文本输出不包含管理封套。

## P11 横向任务生命周期

沿用 `update-state`；`--horizontal-action` 时 INPUT 为本次动作请求 JSON 而非完整状态。默认 dry-run，确认授权后 --apply。状态仍写唯一 production-state.json；在 open_questions 中保存一个带版本的 `p11_horizontal_task` 字符串上下文，不新增任务台账。未启用 `storyboard-development` 或未明确 workline 时不得启动。

```bash
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" update-state --config FILE --horizontal-action start --input REQUEST --apply
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" recover --config FILE
```

start 请求必需字段（以真实值填充）：instance_id（本次稳定且不同于另一执行的标识）、task_id（完整登记 ID）、mode（design/diagnosis/revision/review）、project、workline、range（制作授权范围）、locator（精确场/节拍/镜/相位）、completed_boundary（实际已完成边界，尚未执行可写明确起点）、return_condition、authorization（用户授权依据）、script_revision、script_sha256、definition_version、context（实际注册条件键）、source_refs（消费产物引用数组，单项 artifact_id/revision/sha256；设计无既有源可为空）。存在发起 current_task 时提供 origin_locator。revision 还必须有 revision_authorized=true，且源为同工作线已登记 `storyboard-development` 责任源。

| 动作 | 请求额外字段与约束 |
|---|---|
| checkpoint | instance_id、completed_boundary；只在 in_progress |
| pause | instance_id、completed_boundary、question；保存 blocked |
| repair | instance_id、repair（完整 start 请求，独立 instance_id、mode=revision、明确授权；目标为原任务消费源子集，locator 相同或以 / 分隔的子位置，revision 本身不得再开返修）；只允许一个 blocked 父任务 |
| resume | instance_id、resolved=true；返修返回还须 reviewed=true、impact_reviewed=true、source_refs（与返修更新后的实际源一致），并按原判据复验；revision 写源后中断可提供当前 source_refs 与 reviewed=true，但保留原版本作为完成基线 |
| complete | instance_id、reviewed=true、evidence（真实登记且可读取的 artifact_id/revision/sha256 数组）；revision 还须 source_refs（实际更新后的同一组源）和 impact_reviewed=true；诊断/审查证据不能是被审源本身 |

recover 返回 horizontal_context，包括实例、原任务、范围、条件、版本、未完成位置；horizontal_source_check=matched 才表示源版本匹配，unverified 时保留上下文并核对，不能继续猜测。返修完成返回父实例为 blocked，复验后 resume；一般任务完成时返回 resume_locator 并恢复原任务指针和状态，按定位继续原记录，不新增阶段。普通 update-state 可登记产物，但不能覆盖在途上下文、阶段状态、当前任务或工作线；既有 p11_task_recovery 同样受保护。禁止与既有 `shot-prompt-design` 专项恢复上下文同时创建一般实例。字段 reviewed、impact_reviewed、resolved、authorization 是调用方实际授权和人工专业检查的声明，不是机械自动评价。

## Schema 2 已登记产物执行入口

正常作品项目使用 `compile image|preview|storyboard|video|audio|package --config FILE --workline WL --artifact ARTIFACT_ID --record RECORD_ID`，只读取已登记的独立 JSON 与定位的 Markdown 专业文字，禁止再次复制整份正文到独立 input.json。无配置的 --input 入口保留给开发纯数据夹具；不能作为作品发布路径。旧配置使用 `project migrate-layout --config FILE` 预检，明确授权后加 --apply。候选对的原子发布使用 `update-state --config FILE --input STATE --staging-dir STAGE`，默认 dry-run；授权后 --apply。路径、摘要、定位或结构失败不发布。
