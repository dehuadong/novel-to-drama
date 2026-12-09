# G01 第四批：测试断言语义审查（01）——旧核验器残留

- 审查维度：D4 / D7
- 范围：旧 `Validator` 实现、`tests/test_n2d_validation.py`、当前CLI调用关系、CI测试发现方式；并盘点共享开发工具测试文件
- 方法：当前 main 源码与测试断言静态对照
- 状态：`reviewed_static_partial`
- 问题总登记：[`issue-register.md`](issue-register.md)
- 强制审查依据：[`skill-system-comprehensive-audit-framework.md`](../../standards/skill-system-comprehensive-audit-framework.md)

## 1. 本批结论

确认旧布局核验器并未完全从技能仓库退役。PR #186删除了旧包装器和统一CLI的legacy子命令，但当前 `scripts/n2d_validation.py` 仍保留旧 `Validator` 项目核验实现及其旧 `cli()` 函数；`tests/test_n2d_validation.py` 仍测试这套实现，并由当前CI的全量unittest发现命令执行。

旧体系虽不再是新版 `scripts/n2d.py` 的正式调用入口，却仍作为活动测试契约和可导入的旧实现留在仓库中。这与“新项目只使用新版体系、不保留新旧兼容”的决定不一致。

本批只记录审查证据，不删除代码/测试、不修复旧核验器，也不改变当前测试集合。

## 2. 代码调用关系

### 当前新版入口

- `scripts/n2d.py` 当前只从 `n2d_validation` 导入 `validate_configured` 与 `check_prompt_references`。
- `scripts/validate_skills.py` 导入并执行 `skills_cli()`，用于技能仓库结构/引用检查。
- `validate_skills`、`skills_cli`、`validate_configured`、`check_prompt_references`仍有当前用途，不能因同文件含有旧核验器就整文件删除。
- `Validator`、旧项目数据模型、旧 `cli(mode, argv)`、旧阶段任务常量及旧项目清单检查，与当前新版 `n2d.py` 配置入口分离；当前CLI调用路径不使用它们。

### 当前CI

`.github/workflows/validate.yml`执行：

```sh
python -m unittest discover -s tests -v
```

因此 `tests/test_n2d_validation.py` 是当前技能开发CI自动发现并执行的测试模块，不是仅供历史参考的留档文件。

## 3. 旧核验器测试仍在执行的证据

`tests/test_n2d_validation.py` 导入：

```python
from n2d_validation import Validator, validate_skills
```

该文件大量测试实例化旧 `Validator`，直接调用 `run()`、`validate_phases()`、`validate_artifacts()`、`validate_original_text_bundle()`、`validate_edited_text_bundle()`、`validate_phase_inputs()`、`validate_prompt_delivery()` 等旧方法。

### 3.1 旧项目结构与P1历史门槛

测试继续构造 `00-project/project-manifest.json`、`workflow-state.md`、`artifact-manifest.json`、`source-manifest.json` 和 `task-log.json`，并断言：

- P1必须有来源登记及来源引用；
- P1必须满足旧式 original_text_bundle / edited_text_bundle 结构；
- P1验收需要冻结版及相关版本字段；
- P1审查需要旧式 edition apparatus 文件；
- P2入口检查P1正式编辑版/冻结状态。

这些断言与用户已确认的新版P1工作边界冲突：不要求建立独立来源登记或无关附属台账；以正文实际正确性、完整性和可供改编使用为核心；已完成校对成果应继承，不因旧核验器而重新建立旧式交付包。

### 3.2 旧P10阶段门禁

测试中的 `PromptPhaseTests` 仍实例化旧 `Validator`，以旧项目manifest模拟P10/P11入口和交付，测试旧授权字段、剧本输入、P10产物及旧任务状态门槛。该测试体系与新版production可独立启用、不强制依赖P9 accepted的决定不同。

问题不是修改旧门禁使其兼容新版，而是旧门禁及其测试不应继续作为当前活动测试契约。

### 3.3 仍应保留的现行技能检查

同一文件也包含对 `validate_skills()` 的测试，例如技能frontmatter、技能名称及入口/链接检查、任务锚点唯一性检查，以及锚点引用文本不应误判为重复定义。这些测试验证当前开发工具功能，应保留；不能因旧 `Validator` 与现行 `validate_skills` 暂时位于同一测试文件，就整文件删除而丢失现行技能检查。

## 4. 退役边界建议

| 代码/测试 | 处理建议 | 理由 |
|---|---|---|
| `Validator` 旧项目核验类及旧项目检查方法 | 退役删除，不修复、不兼容 | 不属于新版项目入口 |
| 旧 `cli(mode, argv)` 项目核验函数及旧常量/数据模型 | 退役删除 | 仍接受旧 `--project` 和旧布局门禁 |
| `validate_configured()` | 保留 | 当前新版CLI实际调用 |
| `check_prompt_references()` | 保留 | 当前新版CLI实际调用 |
| `validate_skills()` / `skills_cli()` / 必要的通用报告工具 | 保留并单独验证 | 当前技能仓库开发校验入口仍依赖 |
| `tests/test_n2d_validation.py` 中旧Validator测试 | 退役删除 | 不应继续把旧项目规则作为CI契约 |
| 同文件中的现行 `validate_skills` 测试 | 拆分或迁移到现行技能测试文件 | 保留真实仍使用的开发能力测试 |

不得粗暴删除整个 `n2d_validation.py`；也不得仅从CI排除旧测试却把旧 `Validator` 当作受支持工具保留。代码与测试应按真实调用关系一并清理。

## 5. 当前测试审查进度

当前 `tests/` 包含31个Python测试文件及4份JSON fixture。本批先对共享开发工具与P0—P9相关测试做文件级入口盘点，并对 `test_n2d_validation.py` 深入核查。

已列出以下文件的测试函数入口，尚未完成每个断言的语义逐项核对：

- `test_n2d_core.py`
- `test_n2d_initialization.py`
- `test_n2d_resources.py`
- `test_n2d_cli.py`
- `test_n2d_validation.py`
- `test_n2d_configured_validation.py`
- `test_n2d_integration.py`
- `test_n2d_scope.py`
- `test_n2d_resource_versions.py`
- `test_n2d_build_relations.py`

因此 `AUD-D7-002`继续保持 `needs_research`。本报告不代表31个测试文件、全部测试函数或4份fixture已完成语义审查。

## 6. 问题登记更新

- `AUD-D4-016`：从已解决状态重新确认为 `confirmed`。旧包装器/legacy子命令和参数别名已删除，但旧 `Validator` 实现与旧项目CLI函数仍留在模块中，且旧测试仍被CI执行。
- `AUD-D7-011`：从 `not_an_issue` 更新为 `confirmed`。旧P1来源登记、冻结版和附属文件断言仍在活动测试模块中执行。
- `AUD-D7-012`：从 `not_an_issue` 更新为 `confirmed`。旧任务范围、阶段门禁及项目清单状态断言仍由旧 `Validator` 测试执行。
- `AUD-D7-002`：保持 `needs_research`，后续按测试文件和规则域分批完成全量语义审查。

## 7. 本批边界

- 未修改任何旧核验器代码或测试。
- 未修改新版CLI、配置验证、提示词引用检查或技能校验。
- 未修改真实作品及项目文件。
- 未运行测试/CI；依据是当前CI workflow实际命令和测试源码静态调用关系。
- 后续应先完成测试语义审查与旧测试归类，再提交完整退役整改设计；不得边审边擅自修改执行行为。

**本批结论：** 旧核验器退役未彻底收口；旧实现与测试仍在仓库活动代码/CI范围内。该发现有明确源码证据，应纳入后续G01整改，而不是重新修复旧核验器。
