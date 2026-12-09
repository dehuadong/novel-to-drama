# G01 第四批：测试断言语义审查（07）——旧Validator测试契约完整范围

- 审查维度：D4 / D7
- 范围：`tests/test_n2d_validation.py`中旧`Validator`测试与同文件仍有效的技能仓库校验测试
- 方法：逐段核对测试类、测试方法及其调用目标
- 状态：`reviewed_static`
- 问题总登记：[`issue-register.md`](issue-register.md)
- 强制审查依据：[`skill-system-comprehensive-audit-framework.md`](../../standards/skill-system-comprehensive-audit-framework.md)

## 1. 本批结论

旧`Validator`测试残留范围比先前报告举例更完整：当前活动测试文件不仅保留P1/P2和P10/P11相关断言，还保留P0、P4、P5等旧项目布局、任务日志、阶段状态及交付门禁断言。它们仍通过CI的unittest discover执行。

同一文件还包含新版仍使用的`validate_skills`测试和锚点引用检查，不能整文件删除。后续退役应按测试调用目标拆分：旧项目Validator测试随旧实现一起删除；技能仓库校验测试迁入当前技能开发测试文件并保留。

## 2. 旧Validator测试覆盖范围

`tests/test_n2d_validation.py`中的旧项目测试构造`00-project`目录及`project-manifest.json`、`artifact-manifest.json`、`source-manifest.json`、`task-log.json`、`workflow-state.md`，并直接实例化`Validator`。

逐段核对确认其覆盖：

- **P0**：固定任务清单、任务日志、项目/工件manifest同步、阶段标记、来源引用、依赖登记、接受状态审查证据。
- **P1/P2**：旧original_text_bundle、edited_text_bundle、source_register、底本文本章节/全本、章节覆盖率、来源引用豁免、edition apparatus、P2依赖P1冻结文本包。
- **P4/P5**：故事档案固定栏目、P4产物注册、P5必须依赖accepted P4工件。
- **P10/P11**：旧P10授权字段、剧本输入、P10交付产物、五项P10任务完成状态、旧P10/P11阶段工件及版本依赖。
- **通用旧门禁**：阶段入口、任务完成、blocked/waiver记录、未来任务检查点、旧项目路径安全及manifest状态同步。

这些测试不是只检查旧参数被拒绝的CLI负例，而是在当前CI里实际执行旧`Validator`方法并将旧项目结构作为活动契约。

## 3. 同文件中应保留的现行测试

以下测试目标是`validate_skills(root)`，不是旧项目`Validator`：

- `test_skills_validator_detects_wrong_skill_name_and_missing_entry`
- `test_skills_validator_checks_frontmatter_and_links`
- `test_skill_anchor_references_do_not_count_as_duplicate_definitions`

它们验证技能名称、frontmatter、阶段入口、相对链接及锚点引用不应被误判为重复定义。这些是技能仓库开发检查，仍有当前用途，应迁入现行技能校验测试模块并保留。

## 4. 对旧核验器退役的直接要求

1. 删除旧`Validator`项目核验实现及其旧项目专用CLI，不修复、不兼容。
2. 删除本文件中所有实例化旧`Validator`或调用其旧方法的测试，包括P0/P1/P2/P4/P5/P10/P11测试。
3. 将三项`validate_skills`测试迁入现行技能校验测试文件，确保当前CI仍执行。
4. 保留新版`n2d.py`拒绝legacy子命令、旧包装器、旧`--project`参数的负例测试。
5. 保留新版`validate_configured`、`check_prompt_references`、作用域/依赖图和技能仓库校验所需共享函数；不能因它们与旧类同处`n2d_validation.py`而整文件删除。

这与已确认的“未来新创作项目只使用最新体系，不保留旧体系兼容”一致。无需另建兼容层或迁移旧项目。

## 5. 登记状态

- `AUD-D4-016`：保持confirmed，旧项目Validator实现及旧CLI仍留在活动源码。
- `AUD-D7-011`：保持confirmed，P1旧来源登记/冻结版/附属文件测试仍在活动CI。
- `AUD-D7-012`：保持confirmed，旧P0/P4/P5/P10/P11任务、阶段与工件门禁测试仍在活动CI。
- `AUD-D7-002`：保持needs_research。本批只对一个旧测试模块完成逐段核对，不代表其余30个测试文件已完成全部断言审查。

## 6. 边界

- 本批只做测试语义核查和退役范围界定，不删除实现或测试。
- 未运行测试/CI；依据是CI工作流的自动发现命令和当前测试源码调用关系。
- 未修改真实项目作品。
- 不恢复旧体系，不为旧测试保留兼容执行路径。

**本批结论：** 旧Validator及其P0/P1/P2/P4/P5/P10/P11测试仍是当前CI活动契约，必须与旧实现一起退役；同文件中现行技能校验测试应拆分保留。
