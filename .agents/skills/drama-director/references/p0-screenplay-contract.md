# P0-A：剧本开发独立初始化契约

本契约只属于 drama-director，适用于 `original-work-research`—`ai-screenplay-development`。

- 配置：项目根下 screenplay-project.json，符合 screenplay-project.schema.json。
- 状态：项目根下 screenplay-state.json，符合 screenplay-state.schema.json。
- 两个文件仅描述剧本开发。
- 项目根由用户明确确认；不得依据仓库路径推断。

按 SKILL.md 的 N2D-P0A-T01—T05 执行。先生成 dry-run 内容，展示文件路径、输入、启用阶段、输出目录和状态初始值；用户确认后才创建。已有文件必须先读取、比较和合并；不得覆盖、重置或伪造 accepted 状态。仅为本次明确启用的 `original-work-research`—`ai-screenplay-development` 阶段创建状态记录；未启用阶段不创建空目录或虚假状态。
