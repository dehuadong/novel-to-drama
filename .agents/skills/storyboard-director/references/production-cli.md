> 将 `<SKILLS_DIR>` 替换为实际技能集合目录（包含各技能 ID 子目录的父目录）。它是文档占位符，不是字面目录名或环境变量；命令路径请整体保留引号。
> 运行时从当前脚本位置发现技能集合目录；仓库根目录默认通过 Git worktree 向上发现。技能包脱离 Git worktree 独立安装时，需显式设置 `N2D_REPOSITORY_ROOT` 指向项目根目录。

# storyboard-director 独立制作命令行

仅使用 Python 标准库，要求 Python 3.10+，无需安装第三方依赖。

## 只读分集与单场复核

先确认工作线、剧本修订和获准集序。按目录顺序用半角逗号列出本次明确复核的集号，不重复、不倒排。下列命令中的集场号须换成实际授权对象。

```bash
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" project context --config FILE --workline WL --units EP0001,EP0003
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" check --config FILE --workline WL --phase P11 --units EP0001,EP0002,EP0003
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" audit --config FILE --workline WL --phase P11 --units EP0001 --scene SC001001
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" project affected --config FILE --workline WL --input CHANGE_JSON --units EP0001
```

四个入口均可在单集后加 `--scene`，按获准来源中唯一归属核对。上下文和影响分析取当前阶段，检查与核销按目标阶段取上游。复核单场时保留同集必要的规划和依赖依据，不签整集。需要正式全剧检查时去掉选择参数，核销全剧用 `audit --all`。沿用原单集任务和导出入口，不向只读复核传入写入、导出或签收参数。

核对输出中的 `projection`。上下文与影响分析见结果的 coverage，阶段检查见结果正文，核销见顶层。先看 roster 的决定、修订、全剧集序、场数、未登记场和待核位置，再看 selected 的集场与原稿行。dependencies 只用于复查引用版本及支撑事实。缺引用、版本不符、跨线未共享、构建环和必要邻端缺证须返回具体来源处理。批外受影响位置见 outside_selection，不能据此改动邻集。相邻关系只按全剧原序读取，跳选的两集不产生接缝。未核边和未评估的接受状态不能折算为通过。

只读选择不生成用户决定，不回填验收。核对剧本与场稿是否同一事件，复查人物、持物、声线及邻端相位。当前错误就地复核，缺来源交回责任方，改动范围或已接受内容须由用户决定。无法继续时保留阻塞位置，补证后用原工作线、范围与阶段复验。

## 已验收旧项目授权重编

先按原配置只读运行 project query、context 和 affected，核原授权、源镜时窗、续接许可、旧板与免板、声音及交付引用。旧段号仅供定位。未经授权只读。获准后用原有暂存发布流程，保持项目、工作线、剧本及源镜顺序、时长、相位不变。保留原决定，为每个受影响的已验收阶段增加与原版和目标版精确对应的用户 reopen 决定。先核 P11 人工预演、专项和导演段，再由 P12 确认模型与模式，按相同源时窗重建执行、接线和预演，复跑声音和终审。

在项目外的暂存根准备新版 production-project.json、变更配对文件及同版交付立项包、总索引、共用登记与分集回放。配置仅更换规划契约及模型引用。用 update-state --config FILE --input STATE --staging-dir STAGE --migrate-planning 预检。核源时窗、受影响阶段与独立总审，确认后同参数加 --apply 重验并整体切换。旧生产板和 manual_previs 退出有效集合，保留历史文件。失败保留原配置、有效登记和返回位置，按首错补正再验，不逐文件覆盖。

## 独立入口

init 新建自动写入 director_segments_v1。P11 在无视频模型时可独立交付，先核专项选择再复核全场，最后按 N2D-P11-T06 定段。进入 N2D-P12-T01 须核同版用户明确确认的视频模型和模式，默认候选不等于确认。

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

当前独立文字编译入口支持 `compile image|preview|video|audio|package`。image复用九个锁定资产模板；preview按已确认面板映射逐页装配。既有template、storyboard及style-library入口保留。实际媒体生成不适用。

制作命令输出JSON；0表示本次机械操作成功，1表示检查失败，2表示未决或无法完成。PARTIAL/UNVERIFIED不是通过；参数解析错误输出INVALID_ARGUMENTS JSON诊断；--help仍输出帮助文本。scope、input_versions及coverage按实际操作返回任务、资源、配置契约版本、剧本版本及检查覆盖计数；未登记版本不推测。当前任务定义已登记P0-B、`visual-asset-prompt-design`、`storyboard-development`、`shot-prompt-design`、`audio-editing-design`、`ai-production-prompt-development`任务；`storyboard-development`条件资源依实际任务定义选择，如 N2D-P11-T03 按 style_fit 判断风格适配。独立动作与特效请求按横向路由调用。`audio-editing-design`声音记录可通过共享项目查询索引；compile audio已支持基于显式`shot-prompt-design`/`audio-editing-design`引用生成文字声音提示词；compile package已支持基于 P10 至 P13 的显式来源与目标映射生成`ai-production-prompt-development`文字交付视图。不得把机械结果当内容验收或自动推进依据。


## N2D-VIDEO-MODEL-CLI｜视频模型引用与统一读取

```bash
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" task N2D-P12-T01 --config FILE --workline LINE
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" compile video --config FILE --workline LINE --artifact VIDEO_ARTIFACT --record SEGMENT_ID
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" video-check --config FILE --workline LINE --artifact VIDEO_ARTIFACT --record SEGMENT_ID
```


`compile video` / `video-check` 使用 `--config --workline --artifact --record` 时，在既有登记、引用、容量检查之后执行 `shot-prompt-design` 完整交付校验：从登记读取同 UNIT 的 video、wiring 和应交 previs 独立 MD/JSON 及有效豁免，校验九标题正文（STYLE 八项、PERFORMANCE 四项、时段光影五要素、逐镜时码/镜号/五项镜头头/画面主体·声音，段内对白内联于画面主体的发声拍，声音写同步声与后期接口，不另设台词栏、对白原文与 4.5/6 字/秒预算、固定图号、@图片N 别名与中文名一致、正文无阶段代号与流程转指、声线锁、画外/后期归属、白模入口与颜色身份）、固定八列接线表与逐镜人工预演。登记预演的 `compile preview` 也须反查同版真实投喂块与完整预期段集。成功时 `result.p12_contract` 返回结构摘要，previs_evidence 按段列版本、定位、页格数或豁免依据。按 shot-prompt-design/references/storyboard-previsualization.md#N2D-P12-M04 专业复核，未见图保留未评；缺文件、错误 locator/版本/摘要或任一结构失败直接返回 ERROR。该摘要只代表机械结构检查，不是专业语义或媒体验收。编译与登记最终正文共用 `validate_feed_translation`：依来源屏蔽正式对白后，检查阶段代号、内部字段、旧 @中文名（图N）锚点、空泛职责标签和“按既定设计就位”等流程转指（P12_LEGACY_ANCHOR_SYNTAX / P12_INTERNAL_STAGE_REFERENCE / P12_FEED_PLACEHOLDER / P12_FEED_PROCESS_LANGUAGE，gate P12-FEED-TRANSLATION）；别名只用同号 @图片N，不按上传顺序重编号。

用 `task --config` 先验证配置和已有 `state.decisions`。`--workline` 如指定须与明确配置的工作线一致。下列任务解析 `production_spec.video_model` 并核对 `--context` 的 `model_adapter`。进入 P12 前须登记模型，路径未登记、授权无效或模型未注册时返回 NEEDS_DECISION，按模型引用契约核来源，不静默改用其他模型。

- `shot-prompt-design` 各任务及 `ai-production-prompt-development` 的 N2D-P14-T04 均解析。
- `ai-production-prompt-development` 的 N2D-P14-T03 按 `review_target` 判断。video 必须解析，all 在项目启用 P12 或显式提供 model_adapter 时解析。image、audio 不装配视频能力。

无配置的 `task N2D-P11-T04` 必须通过 `--decisions DECISIONS_JSON` 提供决策数组（或 `{decisions:[...]}`），仅 `--context` 的布尔值不是确认证据。编译与检查的 `--config`、`--workline` 必须成对提供，生成段 scope 必须属于该项目及工作线。只在本次内存输入中继承模型，再作容量与正文检查。独立任务和独立生成段保留显式 model_adapter、segment.model_key 接口。

旧契约只读核对时，三入口共用 adapter_selection 的 key、status 与 sources。项目 confirmed 或旧默认引用核 decision_id。受控默认引用核 policy_ref 和 authorization_id，来源为 project_default_execution_path。详见 N2D-VIDEO-MODEL-REFERENCE。不重复选模。相同显式来源并列，不同返回 VIDEO_MODEL_CONFLICT。任务返回注册能力，编译及检查只带来源和容量结果。按 scope 和 input_versions.project_config_sha256 复核，不覆盖配置。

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

`init/config/state/update-state/recover` 的 JSON 结果使用 status、result 或 code/message；成功 0，失败 1。初始化和状态更新默认 dry-run，显式 --apply 才写入；recover 默认只读取配置与状态。其他制作命令保留 scope、input_versions、diagnostics 和 coverage 封套；0 成功、1 错误、2 未决或部分完成。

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

暂存发布先在项目外准备成对正文、记录和候选状态。用 `update-state --config FILE --input STATE --staging-dir STAGE` 试运行，核对变更清单与授权后加 `--apply`。剧本始终按原配置所在项目解析，根外输入必须已获只读授权。保持原路径、修订及摘要，不把剧本复制到暂存目录。提交前输入、旧状态或目标变化时，保留现场，按原版本核对冲突后重新试运行。

正式发布先核备份与候选，替换变更文件，最后切换状态。若进程中断并返回 `PUBLICATION_INTERRUPTED`，停止读取或继续写入，保留项目内的 `.production-rollback`。确认恢复原版后用 `recover --config FILE --rollback-publication` 在项目锁内回退此次发布，再以普通 recover、project context 和原阶段检查复核工作线、工件双摘要、返回位置及未决项。备份损坏或已切换文件又被改动时保留标记，核实冲突来源，禁止手删标记强行放行。未完成的本地发布不得作为仓库提交或用户签收依据。

状态中的 accepted 阶段是冻结的验收记录，普通 update-state 不能修改。若用户明确授权撤回或重开，提交的新 state.decisions 必须增加一条 source=user、key=reopen_<PHASE>、scope 含 project 与 phase、value 精确为 `{phase,from:原phase对象,to:新phase对象}` 的决策记录（新 decision_id、evidence 写明用户依据）；update-state 与 staged publish 仅在精确授权时允许该阶段变更，否则返回 ACCEPTED_STATE_CHANGED。

任何新写成 accepted 的阶段都先按真实登记记录重算门禁：`update-state` 用候选状态重跑该阶段检查及其已 accepted 上游，staged publish 在临时发布副本中重跑同一入口；任何非 PASS 检查返回 `ACCEPTANCE_GATE_FAILED` 且不写状态。`state.decisions` 每条记录必须有 decision_id、key、value、scope、source=user、evidence、带时区的 decided_at 与 revision；同作用域同键按 decided_at 取最新（制作规格逐字段，同刻冲突待核），值变为空/`withdrawn` 即撤回。`video_model`、`scope/production_requirements/authorization` 与 `storyboard_artifact` 都从这些记录取值；证据字段不能由默认、推测或“继续”代填。

仅历史登记：`storyboard_artifact` 旧布尔 false 仅免生产板，不免终稿人工预演。明确关闭两板用同一 value 对象 `{storyboard_artifact:false, final_previs:false}`。单板选择、逐段例外及专项 selections 分别核授权范围和版本。启用时在对象中记 `storyboard_artifact:true`、`basis`（`user_confirmed` 或 `user_delegated`）和非空 `selections`，每项记录 selection_kind 和 scope_refs 中的 kind、id。未指定 final_previs 时仍须终稿预演。每个已登记分类型面板的 `panel_coverage.decision_ref` 必须等于该 decision_id，`basis` 必须等于已确认 basis，专项范围须逐项匹配。生产板从场稿完整源镜推导应交格，实际组板从视频执行计划推导，逐格复验正文，剧情格逐场核销，不能只交所选子集。决策 scope 可含 `revision`；它与当前 P11 阶段 revision 不符，或同 key 出现更晚的撤回记录时，旧确认失效。

### 分集建档

按 references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT 从已确认的集目构造决定。例中项目、范围、修订、时间与证据须替换为实际值，只登记已授权单元。首次随 ANSWERS 传入，已有项目按上述状态更新规则核实决定。

```json
{"decision_id":"units-main-1","key":"delivery_units","source":"user","evidence":"用户指定第一、二集原文位置","decided_at":"2026-01-01T00:00:00Z","revision":"1","scope":{"project":"demo","workline":"main","revision":"v1"},"value":{"scope":"全稿","units":[{"id":"EP0001","title":"递灯","range":"场一至二","duration_ms":90000,"seam":"递灯后接持灯动作"},{"id":"EP0002","title":"接灯","range":"场三至四"}]}}
```

```bash
python "<SKILLS_DIR>/storyboard-director/scripts/audit_contract.py" --init --config FILE --workline main --unit EP0001
python "<SKILLS_DIR>/storyboard-director/scripts/audit_contract.py" --init --config FILE --workline main --unit EP0001 --preview-id TOKEN --apply
```

总控等价入口为 scripts/production.py audit，后接相同参数。先核 result.documents、changes 和 export，确认后以本次 result.preview_id 代替 TOKEN。例如 EP0001 尚未制作，索引仅列集号与状态，不生成空页或链接。重建仍用上述命令，续集更换单元号重新预览。返回 0 仅说明本次操作成功，1 表示确定错误，2 表示待决或无法核实。未完成预算、核销和专业复核不能报通过。

写入时先核输入及锁，最后刷新索引。仅在标记区外补人工内容。遇预览变化或中断先重读，不覆盖人工记录；重复标识、基准不符、旧稿混放时保留原件并回来源核实。独立运行 scripts/audit_contract.py --init --legacy FILE 只列旧文标题、建议归属及回执疑点，返回 2，不支持写入；逐项核首集混排、跨集变体和原始机检记录后再按授权建档。

### 单元任务依据交接

仅在需要交接时操作。只切换有实际任务依据的旧档。先只读预览，核对 archive、sources 的原行与任务、facts 中的承诺和实例、missing、conflicts、决定引用和恢复点。旧单元仍以原登记为准。补齐无法映射的证据，同版冲突须回原责任人确认有效修订，不按行序猜测。对照一致并单独取得该工作线、该单元切换许可后才执行第二条。TOKEN 取本次 preview_id。

```bash
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" audit --switch-basis --config FILE --workline WL --unit UNIT
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" audit --switch-basis --config FILE --workline WL --unit UNIT --apply --preview-id TOKEN
```

回读确认 changed 为 false，再按原任务、阶段和责任范围复验。此后使用原任务命令，只有获准写入且有效事实改变时更新状态，不再追加完整请求。专业说明按摘要回到分集原文。独立承诺的用户决定 task_obligation 使用精确 scope 字段 project、workline、unit、task、object_id，有实例时还须 instance_id。exempt 表示免交，cancelled 表示撤回承诺，撤回免交后重新核对。原稿及阶段硬要求继续有效。

预览过期须重读。发布中断按原 rollback-publication 恢复同批文件，核对旧摘要和断点。遇人工修改或冲突先只读保留双方。旧工具不得回写带新字段的状态，回退工具须整体恢复同版配置、状态、登记及正本对，不能单删字段。

### N2D-TASK-DELIVERY-AUDIT｜任务开工预算与逐对象核销
查阅已登记成果时，运行 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" project views --config FILE --workline WL --views-root TEMP`。TEMP 选作品外独立临时目录。默认只比对，先看 changed、obsolete 和 diagnostics。需要重建时在同一命令加 `--apply`，再去掉该参数复查。输入或输出变化时暂停使用旧副本。手改、路径冲突或格式不兼容时保留原目录，另选空目录。缺登记对时回原版本补证，不能用查阅件恢复正式记录。

比对通过后从 html_entry 打开 `TEMP/查阅/WL/index.html`，按集切换到 `分集/UNIT/index.html`。用 / 搜索当前栏目，按类别与场次筛选，左右键切换，Esc 返回列表。从镜头核对前后相位和接缝两端。复制前核原题、版本及输入摘要，剪贴板不可用时手动复制选中原块。孤立快照只表示生成时的登记，离线未比对。入口缺失或过期时先重建，历史稿不参与现行计数。

禁脚本时从页内链接或 `TEMP/查阅/WL/00_全剧资产索引.md` 按图号进入卡片，核原题、原块与版本，按集进入制作导航、素材接线单和接缝素材单。保留查阅目录与正本的相对位置。读 index.json 时按工作线、工件、记录及修订回源。候选不算指定，支撑不算挂载。沿接缝核前段交出和后段接入，缺端保留未核。PARTIAL 时逐条查证，未核卡片不得复制。出图文本不授权视频投喂，查阅结果不代替阶段验收。


先运行 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" project context --config FILE --workline WL`，无登记也从 coverage.source 列出授权内场次和每次发言。尚未登记范围与授权时，配置全稿的只读查询仍可核对输入，coverage.source 保持 UNVERIFIED，不得据此开工或签收。登记损坏另修原错误。阶段复验运行 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" check --config FILE --phase PHASE --workline WL`。按 PRODUCTION-SOURCE-COVERAGE 的原行、次序、最早责任阶段核实际去向。缺失或错指须修复，未决须补证。没有引用边也须从该段重列下游义务，复查原失败项、同工作线和受影响的后续阶段，回到原任务断点。单条预览不能代替整阶段签收。

交付任务从直接技能或总控进入都执行以下步骤。先按 references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT 核工作线、授权、剧本修订和集档。保留阶段原有必读方法与专业命令。单纯查询资料不写项目。

1. 开工先从原稿与任务清单列必交对象，不等已有成品反推。把真实 task 上下文、应交的记录 ID 和依据交给预算命令。每轮只处理一个单元、任务及一组一致的条件。按返回 methods 依次完整阅读；标明未提供的可选条件，不能将未知当作已排除。超额回合法分界修复。
2. 逐项对照专业方法产出正文，按原路径登记成对文件。提交阶段前以同一任务、对象和条件重算并读实物。review 写具体专业依据、遗漏和处置，不能以机检替代判断。缺输入回上游，缺方法回装配，缺对象回责任技能。修后重跑原命令，查看原失败、复验位置及实际块。
3. 每次先预览，在获准范围用本次 preview_id 提交。任务和独立总审同版同事实不重复写入，失败与未核保留摘要和定位。预算、方法、上游明细及完整诊断从当次返回读取，不追加到集档。未切换单元保留原复算输入和应交对象。中断先查看是否已有本次回执，再刷新索引；禁止重放旧令牌。完整阶段仍须执行原 check 和用户决定检查。

核交付来源时，把本次 task 返回的方法路径、锚点与正文逐条对照交付稿。条件依据取本次 context，复验后按既有步骤记入对应集档。横向调用在 objects 指明实际作用的场稿或审查记录。阶段 check 重读当前安装章节，按单元从现行依据取得适用条件。查看 ARTIFACT_PROVENANCE_HEADER 的 evidence，按 claims 的条目号与行号找到声明，按 targets 回到同版实物。误引回本任务改正，缺条件回原任务按事实重新装配，安装缺页先修复资源。复跑同一对象、阶段和受影响的总审，再返回中断位置。保持用户决定与专业结论分开。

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

预算以 Unicode 字符计数，不能直接填模型 token 上限。limit 是每批总额，reserve 是每批保留，output 是每批预计输出。实际投料用 budget.assembly.shared 原串，按该批 batches[].parts 顺序直接拼接 assembly.parts 中的原串。共享串含任务条件、决定、实读方法和所需上游块，每批重计。正文按登记定位，记录按依赖选择，整份发送才计整份。按解码后的串计 Unicode 码点，已含包装与换行。context_size、method_size、upstream 各路径之和为 shared，另加本批各段 size 得 input。可用量 available = limit − reserve − output。PART_OVER_LIMIT 时不返回发送串。若 reason 为 SHARED_OVER_LIMIT，拆场无效，先核实范围和可用量。读取配对文件作完整性校验的字节与 Agent 输入分开统计，模型正文、媒体和时长仍按各自硬限制核查。全读量以整份输入剧本为参照，切片量只计授权行。单元无法放入时，按已核实的场或段边界补齐分界，不截断方法或剧本。

### 任务资源锚点边界

`resource-registry.json` 的资源项默认只读取其锚点所属的独立区段；遇到子锚点即停止。这用于让`visual-asset-prompt-design`等按对象条件装配的模板继续独立控制，避免读取一个模块时顺带装配所有互斥模板。

当一个专业模块的内部子锚点属于该模块不可拆分的完整方法/模板内容，且调用模块就必须读取这些子章节时，资源项可声明 `include_nested_anchors: true`。此时读取器保留内部子锚点，直到下一个完整的阶段任务锚点或模块锚点才停止。只有模块自身确实包含的内部章节才使用该字段；条件调用的独立模板不得借此绕过资源路由，应继续作为独立资源登记。

本次`storyboard-development`/`shot-prompt-design`完整模块使用该字段；`visual-asset-prompt-design`对象模板仍由独立资源条件控制。

### 独立总审、跨集复验和离线交付

直接进入专业阶段和恢复原任务时，先读 references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT，核对原条件、对象和来源。仅在重新执行任务时按本次额度估算。阶段收口按启用顺序核到本阶段，单集终审核其全部到期内容，全片终审另按每条工作线的授权集序复核集间承接。以下命令默认只读，production.py audit 与独立入口使用同一参数。带单元且不带任务的 production.py check 也执行独立核查。

```bash
python "<SKILLS_DIR>/storyboard-director/scripts/audit_contract.py" --config FILE --workline WL --unit UNIT --phase P11
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" audit --config FILE --workline WL --unit UNIT
python "<SKILLS_DIR>/storyboard-director/scripts/audit_contract.py" --config FILE --all
python "<SKILLS_DIR>/storyboard-director/scripts/audit_contract.py" --self-test
```

只读查阅可用以下命令。第一条只取指定记录和它引用的依赖，保留授权单元剧本及覆盖信息。第二条按同版核验分组，units 列出涉及单元，coverage 仍按原检查计数。去掉 --brief 可逐集展开图号、修订、定位与诊断。两者均不授予签收权限。

```bash
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" project context --config FILE --workline WL --units UNIT --id RECORD
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" check --config FILE --workline WL --phase P10 --units EP0001,EP0002 --brief
```

独立复验中 tasks 的 budget 为 null，表示本次没有安排发送。历史额度不决定实物结论。读 reports 中每个单元的 issues、objects、tasks、edges、user 和 recovery。0 仅表示声明范围机械通过，1 有明确错误，2 缺证、未核完或输入不可读。自测只查预算、邻接和离线读回，不签收项目。获准保存时向原命令追加 `--apply --preview-id TOKEN`，写集档后刷新索引。索引中断按分集建档步骤重建。已开工缺档时先恢复原证据，不得补空页。原任务没有复算输入时，以原条件和对象、当次可用额度重跑任务核销。

发现失败时按对象和责任方法回源，复查该对象、原阶段及 recheck 所列下游，重跑原范围。授权、当次执行额度、阶段门仍有效且有原定位时才继续。横向任务按本文件的实例恢复步骤走，原有专项恢复按其原入口走。待决、缺外部输入、变更已批准事实或需要重开时保留断点。缺定位先重定位，不自动改状态或签收。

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

## 多来源命令

在本技能 scripts 目录用 `python production.py script inspect --input request.json` 只读受理。首次请求示例：

```json
{"revision":"set-2","scope":"all","select":["EP0001","EP0002"],"sources":[
  {"path":"原稿.md","revision":"r1","lines":[4,12],"unit":"EP0001"},
  {"path":"来稿.md","revision":"r3","unit":"EP0002","kind":"revised"}
]}
```

相对路径基于请求文件，标准输入 `--input -` 基于调用目录。消息用 message（稳定标识）和 text 代替 path，仅在用户允许保留原消息时写入配置。文件路径保留实际位置。lines 为从 1 开始的闭区间。合集按自然集头识别，未编号用 unit，分片按同一 unit 的 part 从 1 排序。选集用 select 按授权顺序列出；需要检查缺集必须明确预期集目。scope 是所选正文的制作范围，all 指所选组合。来源 kind 取 original、final、delivery 或 revised，回签类必须用 revised。不要修改返回的字节位置、行号或摘要。首次看 scanned_bytes 与 returned_chars，按 units 阅读；命令不作专业裁决。

核定组合后把结果的 script_input 放入建项输入，并在其内部添加 choice。source 取 user，project 对应 production_project_id，decision_id 与 evidence 指向真实决定及原话，selection_sha256 原样取 inspect 同名结果。value 为 use（明确采用）或 sign（明确回签并采用，须覆盖组合内所有改稿）。原稿采用不意味着自动批准下游任务。保留原有 init 预览、确认及 apply 约束。state 只固定组合摘要和决定绑定，配置持有原件定位。单文件原配置继续可用。

以下命令另带 `--config production-project.json --workline 工作线 --input request.json`：

- `script read` 输入 `{"select":["EP0003"]}`。按已选位置读取，loaded_bytes 为正文读盘字节，returned_chars 为返回正文字符。origins 给原件行号及对应返回行号。scope 为单元清单时仅可读其中的单元，行级等较窄范围改用 project context。局部查阅不证明未读范围有效，正式校验重读完整获准组合。
- `script impact` 输入含候选 script_input。仅比较用户指定稿，changes 给场次及前后行文，adjacent 给相邻边界，review 给实际引用与传递依赖，unverified 给待定位项。按临近场次核因果和交接。可在单元来源上用 provides 与 requires 指明正文已证实的退出和进入事实键值，joint 列共同改动的单元号。跨集冲突回原文提请补交接、调整后场或保留旧版，不猜事件。
- `script select` 输入同上，补齐用户决定。保持同域，提交完整有效组合并使用新的组合 revision。先检查差异、旧授权、受影响记录和未定位项，已验收阶段先按原机制取得重开许可。预览后用同一请求加 `--apply --preview-id 预览值` 才切换。切换只更新本制作项目的配置和状态，旧制作产物不自动变为新版证据。中断沿用 recover 的事务恢复，缺失原件先恢复同版再验。
