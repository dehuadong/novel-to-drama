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

P0-B 只登记制作项目身份、只读剧本、制作范围及已确认规格，不执行 P10 视觉风格专业选型，不把风格列为建项必答项。项目已有 confirmed 风格时只登记其来源供下游继承；没有 confirmed 风格时不在初始化阶段追问。P10-T01 先提取剧本与资产视觉需求，P10-T02 才执行正式风格分析、检索、适配和推荐。推荐本身不构成用户待确认事项，按 storyboard-director 注册的 P10 风格适配资源及其真实决策条件处理。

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
