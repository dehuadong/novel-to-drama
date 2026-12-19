# P0-B：导演分镜提示词独立初始化契约

本契约只属于 storyboard-director，适用于 P10—P14。

## 剧本输入契约
剧本是只读制作内容输入。必须由用户明确指定可读文件路径、修订/版本标识和适用范围。项目外文件标记 external_read_only: true。只读输入不得被本技能修改。

## 配置与状态
- 配置：制作根下 production-project.json，符合 production-project.schema.json。
- 状态：制作根下 production-state.json，符合 production-state.schema.json。
- 两个文件只描述 P10—P14。
- 制作根由用户明确确认。

按 SKILL.md 的 N2D-P0B-T01—T05 执行。先生成 dry-run 内容，展示剧本输入引用、版本、只读属性、制作规格、启用阶段、输出目录和状态初始值；用户确认后才创建。已有文件必须先读取、比较和合并；不得覆盖或伪造 accepted 状态。

## P0-B 与 P10 风格职责边界

P0-B 只登记制作项目身份、只读剧本、制作范围及已确认规格，不执行 P10 视觉风格专业选型，不把风格列为建项必答项。项目已有 confirmed 风格时只登记其来源供下游继承；没有 confirmed 风格时不在初始化阶段追问。P10-T01 先提取剧本与资产视觉需求，P10-T02 才执行正式风格分析、检索、适配和推荐，并向用户确认后才写 confirmed。推荐完成后须在 P10-T02 取得用户明确采纳、另选或授权代选；只确认画幅、授权全流程或未回复都不等于确认风格。推荐未确认时保留 recommended／待确认，不作为已确认基准供下游锁定。

<!-- N2D-VIDEO-MODEL-REFERENCE -->
## 已有视频模型引用

`production_spec.video_model` 是可选引用对象，只在项目已确认视频模型或已有明确默认执行路径时登记，例如 `{"model_key":"实际注册标识","source":"confirmed"}`。source 为 `confirmed`（已确认）或 `default_execution_path`（已有默认执行路径），不是由注册表位置推断的默认值。无依据时省略整个字段，不要求新增模型选择或写入 open_questions；不在此字段复制能力、候选或平台参数。已确认来源的变更遵循原项目配置的授权规则。

视频任务使用当前项目配置中的引用，与 task context.model_adapter 或生成段 segment.model_key 的显式引用核对；一致时保留两项来源，不一致报告冲突，不静默覆盖。非视频任务不解析视频模型。能力由统一注册表读取，未指定或未注册均不得推断能力。下游只读继承，不回写项目配置。

## 制作状态登记与恢复

- `phases` 记录各启用阶段的生命周期和独立内容审查状态；`current_phase`、`current_task`、`status` 记载当前执行位置，不等同于阶段验收。
- `range` 继承已确认的剧本适用范围；`workline` 仅在已明确工作线时登记，不凭空生成。涉及工作线的查询、恢复或跨线引用必须有明确工作线。
- `artifacts` 是本制作状态内的产物登记，记录真实路径、身份、所属工作线及适用的文件修订、交付版本、阶段和依赖；跨线共享须明确 `shared_with`。文件修订与交付版本不混用。
- `open_questions` 保留未决事项及恢复所需的现有任务记录；不新增公共状态或额外台账。
- 初始化产物和未决事项为空，当前阶段取启用的最早阶段，状态为 pending；未开始具体任务时不填 current_task。后续不得以当前执行位置推断阶段验收。

<!-- N2D-PRODUCTION-DELIVERY-CONTRACT -->
## Schema 2 正式文件与记录契约

配置必须声明 schema_version=2，output_paths 固定恰为 assets=P10-assets、storyboards=P11-storyboards、video_prompts=P12-video-prompts、audio_prompts=P13-audio-prompts、delivery=P14-delivery；records_root=records。状态 schema_version=2。禁止路径覆盖、旧配置回落和目录扫描。工作线为 [A-Za-z0-9][A-Za-z0-9_-]*，禁止 shared。以下路径均相对制作根，WL 替换为真实工作线：

| 人读目录 | 固定文件 |
|---|---|
| P10-assets/WL | inventory.md、style.md、characters/protagonists.md、characters/recurring-supporting.md、characters/episodic-characters.md、characters/ensembles.md、characters/extras.md、scenes.md、props.md、static-vfx.md、white-blocks.md |
| P11-storyboards/WL | SC000001.md；面板按 selection_kind 分为 panels/<SC>/production.md、panels/<SC>/story_deduction.md、panels/<SC>/manual_previs.md、panels/<SC>/line_art.md、panels/<SC>/action_previs.md（只建所选类型）；审查 reviews/SC000001.md |
| P12-video-prompts/WL | UNIT-video.md、UNIT-wiring.md、UNIT-previs.md |
| P13-audio-prompts/WL | voice-profiles.md、UNIT-audio.md |
| P14-delivery/WL | delivery.md、review.md |

P11 面板五类按 `selection_kind` 各成独立 MD/JSON 对：`P11-storyboards/<WL>/panels/<SC>/<selection_kind>.md` 与 `records/<WL>/P11/panels/<SC>/<selection_kind>.json`，`<selection_kind>` 仅取 `production`、`story_deduction`、`manual_previs`、`line_art`、`action_previs`；只建已确认类型。旧 `panels/<SC>.md` 只作既有 artifact 的只读兼容，不用于新产出，不自动迁移。每格一条 panel 记录；每文件恰一条 `panel_coverage`（同 artifact 的 JSON records，非新文件），`selection_kind` 与文件一致，`scope_refs` 为已确认必须覆盖的精确目标，同文件 `panel.source_refs` 并集须覆盖全部 `scope_refs`。`scope_refs` 按类型自身单位（镜头、节拍或相位），不设固定全镜或全场节拍数量。

SC 为六位稳定正整数，镜为 SC000001-SH0001，段为 SEG000001，UNIT 分集为 EP0001、非分集为 SC000001；新增不重排。每份 MD 对应 records/WL/阶段/同相对文件名.json，不创建第二份机器记录库。只创建实际授权对象。

每个 artifact 登记 phase_anchor、kind、workline、artifact_id、revision、path、record_path、sha256、record_sha256，原 shared_with、depends_on、交付状态继续保持。JSON 顶层恰为 schema_version、artifact_id、workline、phase、kind、revision、document（path、sha256）、records。每记录恰为 id、kind、locator（heading、block）、uses、data；heading 是唯一真实标题文字，block=0 为章节，正整数为该节纯文本代码块序号。data 保存专业结构化事实，禁止复制完整长提示词或机器记录到 Markdown。稳定图号从 inventory.image_figures 查询对应 image_target_ref；不得更改旧号或停用后复用。白模目标使用明确的 white_block 结构及入口状态引用；专业触发与正文由对应阶段执行。

发布前在项目根之外的临时目录按正式相对路径准备候选 MD/JSON 及新状态（两份文件摘要和 revision 一致）。使用现有 update-state --config FILE --input STATE --staging-dir STAGE 默认预检；用户授权写入后加 --apply。失败不替换现有正式对和状态。正常查询读取唯一已登记 record_path，检查摘要、locator 和引用。

旧 schema 1 仅能通过 project migrate-layout --config FILE 迁移预检，明确授权后 --apply；冲突、缺少确定目录映射、专业字段或 locator 时报告阻塞，不能凭空补写。成功后原件保留为迁移备份，不作为正常读取路径。


P11 空间白模匹配使用场分镜中的 entry_state（scene_ref、geometry_anchors、occupants、prop_positions）；角色 identity_ref、道具 prop_ref 的稳定 record_id 对应原 state_events.instance_ref，沿用 changes.from/to、story_order 和 shot_or_phase_ref。事件在完整镜/相位结束后进入下一入口状态；镜内切分必须有相位或明确 at_ms（镜内毫秒）作为证据，不能假定中途已完成事件。P12 按实际进入场的 span_id 检查触发覆盖，并与已登记白模几何、人和道具位置比较；缺失或不匹配拒绝使用旧站位图。文字和图片内容的语义一致性仍需专业验收。

P14 coverage 使用 expected_target_ids 与 target_map（目标ID→完整 canonical Ref 数组），不复制提示词；artifact_refs 保存完整 canonical Ref，按实际引用登记及摘要核验。target_map 必须覆盖预期目标且不引用清单外记录或版本，并按项目/工作线/产物/记录完整身份比对，不能按同名记录匹配；unverified_items 非空时输出部分验证，不能表示用户已验收。

P11 professional_review 数据的 target_locator 表示被审查的原任务定位，与外层 locator（本审查章节位置）分离。同场依次追加独立审查记录，发布前核对已有记录及原文前缀，不覆盖既有审查结果；专业审查查询与普通制作上下文分离。
