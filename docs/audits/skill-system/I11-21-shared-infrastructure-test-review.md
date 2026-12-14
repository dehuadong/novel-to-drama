# I11-21：D7共享基础设施测试断言语义补审（CI隔离、CLI、注册共享与资产索引）

- 子Issue：[#493](https://github.com/dehuadong/novel-to-drama/issues/493)
- 父工单：[#244](https://github.com/dehuadong/novel-to-drama/issues/244)
- 审查基线：I11-20 / PR #492合并提交 `b782c8aa7eb44beb386f33dc3538dee9b0bc0213`
- 审查分支：`audit/i11-21-shared-infrastructure-test-review`
- 目标集成分支：`implementation/p11-specialist-integration`
- 维度：D7（测试有效性）
- 报告状态：`reviewed_static_partial`
- 本批范围：4个目标测试文件22个方法，关联核对scope、旧Validator和CI workflow。

## 1. 结论摘要

本批完成4个目标测试文件当前全部22个测试方法的逐方法静态语义审查：

| 文件 | 方法数 | 结论 |
|---|---:|---|
| `test_ci_scope_policy.py` | 6 | CI职责边界断言方向正确；AST路径扫描仅能发现静态字符串字面量，不能证明动态路径/运行时访问隔离。 |
| `test_n2d_cli.py` | 6 | 当前统一CLI生命周期、退役入口、参数错误和资源元数据有明确断言；缺少对若干输入解析错误/异常配置边界的独立CLI用例。 |
| `test_n2d_registration_sharing.py` | 6 | 注册配对、项目边界、只读、共享可见性与构建授权、双方授权成功/失败、隐藏路径和无效grant均有针对性正反例。 |
| `test_n2d_assets.py` | 4 | 资产查询scope、Ref身份、跨工作线依赖、版本/摘要、记录解析及P10合成专业输入有较强集成断言；场景覆盖/自动失效仍被明确标记为未验证。 |
| **合计** | **22** | 全部目标方法均完成静态语义核对；没有运行测试。 |

**AUD-D7-034本批更正为resolved。** I11-20只依据`test_n2d_scope.py`唯一方法判断双方授权路径未被测试；但在同一基线的`test_n2d_registration_sharing.py`中，`test_stage_dependencies_require_both_sides`已经验证“来源方未授权失败、引用方未声明失败、双方授权成功”三个路径，`test_visibility_does_not_grant_build_permission`和`test_viewer_cannot_authorize_another_lines_edge`进一步覆盖可见性不等于构建授权及第三方viewer不能替代实际引用方授权。因此原问题“现有测试无法守住双方授权契约”不成立。不是实现代码变更，也不代表全部共享场景都已穷尽测试。

**AUD-D7-033保持probable/S2。** 本批没有发现对`validate_configured()`中scope/production_requirements/authorization truthiness（例如字符串`"false"`）的false-like输入测试，也没有找到足以确定Schema字段类型的依据。

**AUD-D7-011/S1与AUD-D7-012/S2保持confirmed。** 当前workflow仍运行`python -m unittest discover -s tests -v`，因此`test_n2d_validation.py`中的旧Validator测试仍处于CI发现范围；不能删除整个文件，因为其中包含现行`validate_skills`结构/入口检查。

新增AUD-D7-085（probable/S2）：CI隔离测试的AST扫描仅检查Python源码中的字符串常量，未覆盖动态拼接路径、环境变量、路径别名或运行时文件访问；这说明该测试不能证明完整沙箱隔离，但本批没有证据证明当前测试实际读取了真实作品目录，因此不升级为confirmed。

## 2. 必读依据与审查对象

已读取：
- `AGENTS.md`：技能开发/作品创作分流、分批授权、PR与验收规则；
- `docs/standards/skill-system-comprehensive-audit-framework.md`：七维框架，重点D6事实源和D7测试有效性；
- `issue-register.md`、审查目录`README.md`、I11-20全局覆盖报告；
- I11-08、I11-09及G01-01/05/07/09历史报告；
- 四个目标测试文件的完整源码；
- `scripts/n2d.py`、`scripts/n2d_core.py`、`scripts/n2d_project.py`、`scripts/n2d_validation.py`相关实现；
- `.github/workflows/validate.yml`、`test_n2d_scope.py`和`test_n2d_validation.py`关联测试。

基线核实：4个目标文件分别为6、6、6、4项测试方法，共22项；数量与Issue #493登记一致。

## 3. 逐方法语义审查

### 3.1 `tests/test_ci_scope_policy.py`（6项）

| 测试方法 | 保护契约及断言有效性 | 未覆盖边界/结论 |
|---|---|---|
| `test_github_actions_only_targets_skill_and_developer_tool_changes` | 检查workflow包含技能、scripts、tests、workflow路径，排除projects及旧项目validator入口/报告路径；能防止常见项目目录路径被直接加入触发器。 | 通过字符串包含/排除检查而非解析YAML；未验证push与pull_request两组paths是否同时正确，也未断言实际运行命令。需与当前workflow静态阅读结合，不能单独证明CI触发契约。 |
| `test_developer_tests_do_not_read_real_project_directories` | 遍历除自身外的tests下Python文件，使用AST检查字符串常量中的`projects`路径段；能捕获直接字面量路径。 | 不检测变量拼接、环境变量、路径别名、运行时计算、间接helper或通过外部模块访问；属于静态策略护栏，不是沙箱/运行时访问监控。 |
| `test_project_path_guard_detects_literal_path_variants` | 对Path拼接、ROOT分段、Path构造、joinpath等四种字面量形式构造正例，并以临时目录构造负例；能证明当前扫描器识别这些字面量形式。 | 没有动态字符串拼接、常量传播、环境变量或函数封装正例；不能把四种形式外推为完整路径检测。 |
| `test_project_phase_policy_explicitly_excludes_ci` | 检查phase-validation-spec含CI与创作阶段边界、P0—P14、不接入CI、手动运行、CLI及CI未运行不阻塞等关键词。 | 是文档文本契约，不验证文档完整语义，也不执行CLI；适合防止核心表述被删除，不是行为测试。 |
| `test_phase_acceptance_depends_on_content_review_not_automated_checks` | 检查workflow-anchors及总控技能强调内容审查决定阶段接受，辅助核验不作门禁。 | 断言只覆盖关键短语，未检测其他章节是否存在相反表述；需D5/D6跨文档审查配合。 |
| `test_other_phase_skills_do_not_make_ci_or_automatic_checks_a_gate` | 对剧本、改编、原著研究三个技能检查CI/自动核验不作为阶段门禁的文本。 | 只覆盖三个指定技能及指定措辞；不遍历P0—P14全部技能，也不验证真实用户阶段接受流程。 |

**文件结论：** 当前测试正确表达“CI仅负责技能包与开发工具；作品内容验收属于项目流程”的职责边界。但AST扫描范围过窄，故新增AUD-D7-085（probable/S2）。没有发现本批证据支持真实作品目录已被测试读取。

### 3.2 `tests/test_n2d_cli.py`（6项）

| 测试方法 | 保护契约及断言有效性 | 未覆盖边界/结论 |
|---|---|---|
| `test_production_lifecycle` | 使用临时项目配置真实子进程调用统一CLI；覆盖init dry-run不落盘、apply写入、重复apply拒绝、P10检查OK、P11无workline为PARTIAL、非法workline失败，以及P10-T03资源装配和不创建旧00-project目录。 | 端到端路径较强；但没有检查完整JSON envelope/schema，且只覆盖一个合法配置组合、一个无效workline。P10/P11状态断言是配置核验状态，不是作品内容验收。 |
| `test_task_and_missing_resource` | 验证已注册P0任务可执行，缺失资源返回RESOURCE_NOT_FOUND。 | 仅一个正向任务和一个缺失资源ID；未覆盖未知任务、任务锚点格式错误、资源依赖缺失/循环等边界。 |
| `test_retired_legacy_layout_entrypoints_are_not_available` | 验证legacy命令被拒绝、两个旧脚本不存在、文档不再引用旧入口，同时保留validate_skills开发工具。 | 对当前列出的入口/文档有效；不保证仓库其他脚本/外部文档不存在旧调用。 |
| `test_retired_project_argument_aliases_are_rejected` | 对project query与video-check的旧`--project`别名构造负例，断言INVALID_ARGUMENTS。 | 只覆盖两个已知别名组合，不是完整CLI参数兼容矩阵。 |
| `test_json_argument_errors` | 对空参数、缺少子命令参数、非法part、未知命令验证统一JSON错误状态和INVALID_ARGUMENTS。 | 测试的是argparse参数错误，不是JSON文件解析错误；未覆盖畸形JSON、重复键、NaN/Infinity、顶层非对象等`load_input/read_json`错误分支。方法名可能让读者误以为这些输入已覆盖，实际没有。 |
| `test_resource_metadata` | 对P0-T03检查phase、任务版本、资源ID、coverage数量、依赖顺序，并验证resource查询版本记录。 | 断言具体且有效，但只抽查一个任务与一个资源；不覆盖其他阶段/横向专业包的元数据契约。 |

辅助实现`CLITests.invoke()`统一断言退出码、stderr为空及stdout可解析为JSON，减少每项重复检查；但其本身不增加各命令语义覆盖。

**文件结论：** 当前统一CLI主路径与旧入口退役边界有明确测试；JSON参数错误方法实际只覆盖命令行参数解析，未覆盖输入JSON解析异常。该差异记录为本批剩余覆盖项，不据此修改代码或擅自扩大Issue范围。

### 3.3 `tests/test_n2d_registration_sharing.py`（6项）

| 测试方法 | 保护契约及断言有效性 | 未覆盖边界/结论 |
|---|---|---|
| `test_explicit_pair_and_recovery_without_synchronization` | 通过真实CLI check和临时项目，覆盖显式manifest/paired-artifact配对；缺manifest、缺state、重复记录、路径/版本/workline不匹配及成功路径；逐轮比较文件快照，证明check只读；最后覆盖源文件缺失。 | 正反例和只读快照明确；主要聚焦配对登记，尚未覆盖所有artifact_type及多paired IDs交叉组合。 |
| `test_pair_requires_explicit_identity_and_project_boundary` | 验证缺少project-manifest或paired-artifact不能执行配对核验；project_id不匹配与路径越界分别产生准确错误码。 | 明确覆盖身份和路径边界；未穷举符号链接、非字符串路径及所有manifest字段类型。 |
| `test_visibility_does_not_grant_build_permission` | 遍历目标资产是否向b共享、引用方shared声明None/False/整数1/True；分别断言query可见性与build dependency影响结果。证明共享可见性不自动授予构建引用权限，且声明必须是布尔True。 | 当前覆盖核心可见/引用分离；未穷举共享列表重复工作线、空字符串和所有角色类型。 |
| `test_viewer_cannot_authorize_another_lines_edge` | 构造a→b的引用边，再由第三方viewer c查询；覆盖资产授权给c但未授权b、授权b和c、引用边/Ref的shared声明组合。与`_edge_allowed()`中“引用方owner必须获得目标grant”逻辑对应。 | 能防止第三方viewer grant被误用；未覆盖任意多层viewer链和三方循环图。 |
| `test_stage_dependencies_require_both_sides` | 对`validate_configured()`的ARTIFACT_DEPENDENCY和INPUT_P10断言：来源未共享但引用方声明shared失败；来源共享但引用方未声明shared失败；双方授权同时存在成功。与`dependency_checks()`检查目标shared_with和dep.shared=True的实现一致。 | 这是AUD-D7-034要求的缺失双方授权正反例；I11-20仅看`test_n2d_scope.py`而漏看本方法。 |
| `test_hidden_path_not_opened_and_invalid_grants_rejected` | 删除隐藏来源文件后从无权工作线查询，返回空记录而未触发文件读取错误；并对shared_with为字符串、非字符串列表元素、空白元素断言INVALID_SHARED_SCOPE。 | 能验证授权过滤先于读取以及grant格式校验；没有文件访问mock/系统追踪，因此“未打开”由缺失文件仍成功返回空记录间接证明，而非运行时追踪。 |

**文件结论：** 共享/注册测试包含真实正向共享、缺少双方任一授权的失败路径、第三方viewer隔离、配对身份、只读和隐藏路径检查。没有发现本批范围内需要新增的共享授权缺口。

### 3.4 `tests/test_n2d_assets.py`（4项）

| 测试方法 | 保护契约及断言有效性 | 未覆盖边界/结论 |
|---|---|---|
| `test_scoped_queries` | 使用A/B两条工作线、asset_inventory与asset_supplement；覆盖别名歧义、context剧本读取、跨线资产隔离、共享补充资产、显式Ref影响追踪、版本/SHA、selector声明、跨线Ref错误、旧合并标题UNINDEXED_SOURCE、嵌套围栏忽略及损坏记录MALFORMED_RECORD；比较查询前后快照验证只读。 | 是覆盖面很广的集成方法；同时承担很多断言，失败定位较粗。场景映射只返回显式scene_refs，覆盖仍标记SCENE_COVERAGE_UNVERIFIED；affected也明确标记依赖覆盖未验证，不应解释为自动完整失效追踪。 |
| `test_unified_reference_identity` | 构造artifact级Ref和record级Ref，验证跨artifact错误、外部project unresolved、selector未验证；affected按记录级变更只影响显式依赖的记录。 | 覆盖统一身份核心字段；未穷举scope缺workline/record_id、空revision、重复artifact ID等全部组合。 |
| `test_invalid_reference_without_scope` | 直接调用`reference_targets()`，对仅含workline/id的非规范Ref断言canonical Ref错误。 | 精准验证Ref必须具备scope、artifact_id和revision的基本结构；只覆盖缺scope一种非法形式。 |
| `test_integrated_professional_input` | 读取P10-T01合成fixture中的连续场景，将其作为临时正式剧本输入；真实调用task/project context/query和image compile；验证资源装配、剧本版本、角色/场景/道具记录、身份母版衍生引用、identity mismatch及过期revision拒绝。 | 是合成P10集成演练，不是真实作品验收或模型生图验证；主要负例是identity不匹配和revision过期，未覆盖完整资产类型/模板/schema组合及SHA独立篡改。 |

**文件结论：** 资产测试能守住基本scope、Ref唯一身份、来源版本和P10专业输入装配；测试本身也正确暴露“显式映射覆盖”与“自动语义覆盖”之间的边界。场景完整性、自动失效和真实作品语义不在这些测试的证明范围。

## 4. CI workflow、旧Validator与真实项目隔离边界

当前`.github/workflows/validate.yml`在push和pull_request中监听：
- `.agents/skills/**`
- `scripts/**`
- `tests/**`
- `.github/workflows/**`
- `README.md`

其执行命令为：
```bash
python -m unittest discover -s tests -v
python scripts/validate_skills.py --repo . --report-dir "$RUNNER_TEMP/n2d-skill-report"
python .agents/skills/visual-asset-prompt-design/scripts/style_library.py validate
```

workflow注释及phase-validation-spec明确CI只负责技能包和开发工具；作品创作的P0—P14内容验收不接入CI。手动项目辅助核验与阶段内容审查/用户验收分离。

### 4.1 AUD-D7-011/012

`tests/test_n2d_validation.py`仍是活动测试文件，unittest discover会发现并执行它。该文件混合：
- 旧Validator/旧项目布局及P0—P14旧任务门禁测试（I11-20静态盘点约41项）；
- 现行`validate_skills()`测试（5项）；
- 技能锚点引用/重复定义检查（1项）。

因此：
- AUD-D7-011/S1、AUD-D7-012/S2继续confirmed；
- 不应删除整个`test_n2d_validation.py`；
- 后续若退役旧Validator测试，必须把现行技能校验测试迁移/保留在活动测试中；
- 本批未修改旧Validator、测试或CI，也未重新审查47项全部方法。

### 4.2 隔离策略

`test_ci_scope_policy.py`扫描测试源码的AST字符串常量，发现字面量路径中出现`projects`目录段时失败。它不具备：
- 对动态字符串/路径计算的静态数据流分析；
- 环境变量或外部配置的运行时追踪；
- 系统调用级文件访问审计；
- 文件系统沙箱/权限隔离。

故现状应描述为“静态字面量路径护栏”，不能描述为“测试无法访问真实作品目录”或“CI具有沙箱”。本批未发现实际访问证据，但也没有运行时证据排除动态访问可能。

## 5. AUD问题状态复核

| 问题 | I11-21结论 | 理由 |
|---|---|---|
| AUD-D7-002 | 保持needs_research/S1 | 本批补齐4个目标文件22项；其余全局文件/断言尚未完成。 |
| AUD-D7-011 | 保持confirmed/S1 | 旧Validator测试仍在unittest discover活动范围。 |
| AUD-D7-012 | 保持confirmed/S2 | 旧阶段/任务门禁测试仍活动；不能整文件删除。 |
| AUD-D7-033 | 保持probable/S2 | 未发现false-like字符串及字段类型边界测试；Schema正式类型契约仍未确认。 |
| AUD-D7-034 | **更正为resolved/S2** | `test_stage_dependencies_require_both_sides`已有双方授权失败/成功三路径；`test_visibility_does_not_grant_build_permission`和`test_viewer_cannot_authorize_another_lines_edge`覆盖可见性与第三方viewer边界。I11-20只检查`test_n2d_scope.py`造成漏判。 |
| AUD-D7-085 | 新增probable/S2 | CI AST扫描只覆盖源码字符串字面量，缺少动态路径构造/环境/运行时访问护栏；没有实际访问真实项目目录的证据，故暂不confirmed。 |

本批未新增其他问题ID，避免将CLI/资产测试的有限覆盖简单重复登记成多个相邻问题。

## 6. AUD-D7-002全局矩阵更新

I11-20基线：35个测试文件、479个方法；22个文件/280个方法有明确全文件逐方法审查证据，13个文件/199个方法仅部分审查、定向审查或证据不足。

I11-21新增全文件逐方法审查证据：
- `test_ci_scope_policy.py`：6项；
- `test_n2d_cli.py`：6项；
- `test_n2d_registration_sharing.py`：6项；
- `test_n2d_assets.py`：4项。

以上4个文件从“部分审查/证据不足”转为“全文件逐方法静态审查”。按I11-20去重矩阵的口径，更新为**26个文件/302个方法有明确全文件逐方法静态审查证据，9个文件/177个方法仍只有部分审查、定向审查或证据不足**。部分审查文件内已有的定向审查仍不能被简单解释为完全未读方法。

AUD-D7-002仍保持`needs_research / S1`。剩余重点包括：
- `test_cross_stage_skill_routing.py`；
- `test_module_reference_policy.py`；
- `test_n2d_style_task_assembly.py`；
- `test_n2d_templates.py`剩余方法；
- `test_n2d_resources.py` 86项的逐方法审查边界；
- `test_prompt_references.py`剩余方法；
- `test_skill_routing_consistency.py`剩余方法；
- `test_style_library.py`剩余方法；
- `test_n2d_registration_sharing.py`、`test_n2d_assets.py`本批已全量审查，不再作为未审查文件重复列入；
- 跨文件断言冲突反向审查和resolved问题证据核验。

后续I11-22至I11-25的任务拆分建议继续有效；I11-21不创建其他Issue。

## 7. 验证边界

已完成：
- 必读规范、前序报告、问题总登记和目录索引静态阅读；
- 4个目标测试文件22项方法逐方法静态审查；
- 关联读取共享/注册/CLI/资产实现及CI workflow；
- 复核AUD-D7-011/012/033/034并更新AUD-D7-002覆盖矩阵；
- 核对旧Validator测试与现行技能校验测试的活动边界。

未执行：
- Python/unittest、CLI子进程、GitHub Actions CI；
- 动态路径/运行时文件访问追踪或沙箱验证；
- 真实项目P0—P14流程、真实作品/媒体或模型调用；
- 任何技能、实现、测试、fixture、Schema、CLI、CI workflow或作品内容修改。

**报告状态：** `reviewed_static_partial`。静态审查不代表测试通过；workflow源码阅读不代表CI运行；合成P10 fixture不代表真实作品或媒体验收。

## 8. 最终结论

I11-21完成共享基础设施测试的限定全量方法审查，补齐4个文件22项方法的语义矩阵。注册共享与资产Ref核心正反例覆盖较充分；CI隔离仅有静态字面量护栏；CLI测试覆盖当前常见路径但未覆盖JSON输入解析错误的完整边界。AUD-D7-034经跨文件证据复核应更正为resolved；AUD-D7-033维持probable；AUD-D7-011/012继续confirmed；新增AUD-D7-085 probable/S2。AUD-D7-002继续开放，不能关闭。

本批只交付审查报告、问题总登记与README索引更新；不实施任何代码或测试整改。
