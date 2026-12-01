# N2D Python 核验工具

仅使用 Python 标准库，要求 Python 3.10+，无需安装第三方依赖。

## 命令

在技能仓库根目录执行：

```bash
# 技能开发侧：Frontmatter、相对 Markdown 引用、任务锚点重复
python scripts/validate_skills.py --repo .

# 阶段开始前：项目状态和上游 accepted 门禁
python scripts/validate_project.py --project /path/to/project --phase P4 --checkpoint entry

# 阶段交付：阶段任务锚点覆盖、任务状态和证据登记
python scripts/validate_project.py --project /path/to/project --phase P4 --checkpoint delivery

# 产物深度检查：文件、阶段标记、来源引用、依赖及版本
python scripts/validate_artifacts.py --project /path/to/project --phase P4

# P0—P6 全阶段核验
python scripts/validate_project.py --project /path/to/project
python scripts/validate_artifacts.py --project /path/to/project
```

`--phase` 可指定 `P0` 至 `P6`。省略时检查全部阶段。项目报告默认写入 `<project>/.n2d/reports/`；技能核验报告默认写入 `<repo>/.n2d-skill-reports/`。可用 `--report-dir` 覆盖。

## 退出码

- `0`：没有错误级失败；仍可能有警告。
- `1`：存在错误级失败。
- `2`：参数、项目目录或报告输出不可用，无法完成核验。

## 当前检查范围

- 项目清单必需字段、契约版本和相对路径安全（拒绝绝对路径、目录穿越及越出项目根目录的符号链接）。
- `workflow-state.md` 与 `project-manifest.json` 阶段状态同步。
- 阶段状态、自动核验状态、内容审查状态及 accepted 验收凭据。
- 阶段入口所需的上游产物类型和 accepted 状态门禁；P2 必须同时具备 P1 source_register 与 original_text_bundle。
- P1 交付必须包含真实、非空、逐章拆分的来源转录 TXT；规范阅读文本与现代汉语译文以 text_derivative 独立登记。校验所有 TXT 的 README 索引、产物登记、来源转录层覆盖状态（complete/partial）和缺失单元清单，派生文本不重复计入回目数。
- 上游阶段 accepted 门禁；P5 不得依赖未验收的 P4 故事档案。
- 阶段任务锚点覆盖、唯一性、完成状态和证据登记。
- 产物 ID、必需字段、文件存在、阶段标记路径一致。
- 来源 ID、产物依赖 ID 和依赖版本引用。
- 技能 frontmatter、Markdown 相对引用和技能内任务锚点重复。

## 检查点

- `entry`：开始阶段前运行，检查上游阶段和对应登记产物是否 accepted，不要求本阶段任务已完成。
- `delivery`：阶段交付时运行（默认），要求本阶段任务完成或逐项说明不适用。

## 边界

脚本不判断原文解释、故事边界是否合理、人物动机是否准确、事件链是否完整或改编是否优秀。任务日志和阶段状态是执行记录，不是内容真实性证明。阶段必须另行完成专项内容审查及必要的用户验收。
