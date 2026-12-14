# P0-B：导演分镜提示词独立初始化契约

本契约只属于 storyboard-director，适用于 P10—P14。它不提供剧本开发配置，不读取剧本开发侧状态，也不共享公共 P0。

## 剧本输入契约
剧本是制作内容输入，不是总控间的工作流交接。必须由用户明确指定可读文件路径、修订/版本标识和适用范围。项目外文件标记 external_read_only: true。用户直接提供已有剧本时，不要求 P9 accepted、READY_FOR_HANDOFF、剧本开发配置或任何第一部分管理文件。只读输入不得被本技能修改。

## 配置与状态
- 配置：制作根下 production-project.json，符合 production-project.schema.json。
- 状态：制作根下 production-state.json，符合 production-state.schema.json。
- 两个文件只描述 P10—P14；不得包含 P1—P9 阶段状态、剧本开发授权或 screenplay 配置引用。
- 制作根由用户明确确认；不得从剧本开发配置读取或推断。

按 SKILL.md 的 N2D-P0B-T01—T05 执行。先生成 dry-run 内容，展示剧本输入引用、版本、只读属性、制作规格、启用阶段、输出目录和状态初始值；用户确认后才创建。已有文件必须先读取、比较和合并；不得覆盖或伪造 accepted 状态。
