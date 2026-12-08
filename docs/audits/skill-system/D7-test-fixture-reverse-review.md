# 测试与Fixture反向审查：用户确认规则回归覆盖

- 批次：第七批（D7反向核对）
- 范围：当前tests目录全部Python测试文件、四份JSON fixture、CI workflow，以及已确认的P1、P10—P14关键规则
- 审查方式：测试方法清单盘点、关键断言抽查、fixture内容与专业事实源对照、CI触发范围核对
- 状态：`reviewed_static_partial`
- 未运行测试/CI；不把源码检查表述为自动化测试实际通过/失败。
- 审查依据：[七维审查框架](../../standards/skill-system-comprehensive-audit-framework.md)
- 问题总登记：[issue-register.md](issue-register.md)

## 1. 审查覆盖

本轮读取并盘点了当前tests目录全部31个Python测试文件及3份JSON fixture，重点反向检查：

- 用户明确确认的P1正文工作范围与来源登记边界；旧布局核验器仅作为历史退役代码核对，不属于当前P1执行/验收规则；
- P10四格身份母版、八格补充细节板、母版衍生提示词和模板投喂纯净纪律；
- P11文字分镜为主产物、白模/故事板/预演按需、面板边界不自动切镜、动作/术法模块按需；
- P12唯一七段式、Seedance 2.5全能参考、非一镜一提示词、计划素材占位及非实测时长；
- P13声音来源分离、Cue Sheet按需、素材/听审/版权状态分开；
- P14复用P12唯一质量控制器、引用式声音终审和源稿/执行稿派生；
- CI仅用于技能包、开发脚本和测试，不把项目创作内容纳入CI。

## 2. 正向回归覆盖较好的部分

| 规则域 | 相关测试 | 当前覆盖 |
|---|---|---|
| CI边界 | test_ci_scope_policy.py | 检查workflow触发路径、项目目录不被开发测试读取、创作阶段不接入CI、内容审查优先于自动化 |
| P10提示词编译 | test_n2d_templates.py、test_p10_prompt_examples.py、test_prompt_references.py | 九类模板输出、固定版式/背景/照明、计划参考、母版衍生及提示词管理文字剔除 |
| P10风格库 | test_style_library.py | 74卡基线、Schema、参数槽、catalog一致性、查询/推荐/媒介分支及阶段提取 |
| P11分镜状态 | test_n2d_storyboard.py | 条件模块、状态事件、镜/面板/相位映射、未知距离不造值、面板边界不自动形成剪辑点 |
| P12视频结构 | test_n2d_video.py | 七段式顺序、缺段/多段、时间域、计划素材、挂载证据、原对白和未知时长处理 |
| P12跨阶段接线 | test_n2d_p12_integration.py | P10/P11/P12记录引用、版本、工作线隔离、计划素材和受影响生成段追踪 |
| P13声音记录 | test_n2d_audio.py、test_n2d_sound_records.py | 四类声音记录、P12声音引用、版本一致性、跨工作线隔离和记录字段 |
| P14交付 | test_n2d_resources.py、test_production_prompt_contract.py | P14模块、P12-M08复用、P14-M05交付源稿/执行稿规则接线 |

这些测试证明相应的结构化契约有覆盖，但不能证明艺术质量、实际媒体效果、模型自然语言路由或所有专业例外都已验证。

## 3. 已确认的反向冲突与缺口

### 3.1 P1旧布局测试仍固化已取消的附属交付

`tests/test_n2d_validation.py`仍包含：

- `test_p1_edited_text_candidate_validates_full_text_and_chapters`及相关候选包测试要求`base_source_refs`；
- `test_p1_review_requires_edition_apparatus_files`明确验证缺少校勘/定稿附属文件时失败；
- `test_p1_accepts_user_approved_source_register_waiver`仍以“来源登记豁免”作为核验场景；
- 旧布局P1核验路径还存在T07引用；该路径已退役，不构成新版任务定义缺陷。

当前P1技能已明确：唯一核心交付是完整、忠实、可读、排版统一的正文，不建立来源登记、版本档案或逐字校勘数据库；阶段任务为T01—T06。

这是旧布局核验器及其测试仍保留历史契约的问题，沿用`AUD-D5-003`、`AUD-D7-011`、`AUD-D4-009`。不能据此把旧布局测试要求重新带入当前P1通用技能。

### 3.2 P10八格fixture缺少四格母版引用

`tests/fixtures/p10_prompt_examples.json`中的CHAR-8样例：

- `reference_status=planned`；
- `references=[]`；
- 正文没有说明图像输入侧引用对应四格身份母版；
- `test_p10_prompt_examples.py::test_all_nine_templates_have_independent_examples`只检查模板数量、文字占位符、画幅、计划状态和版式短语，没有检查CHAR-8必须引用四格母版。

CHAR-8正式模板明文要求图像输入侧引用对应四格人物身份母版；P10主技能也明确八格不能替代四格。因此该fixture作为独立示例是不完整的，可能把补充细节板误示范成独立身份板。

该问题归入`AUD-D4-013`（任务缺少四格母版前置检查）及`AUD-D7-004`（测试/fixture未验证前置条件），不新增重复问题ID。

### 3.3 P10单次模板选择测试的正确解释

`test_p10_resources.py::test_board_selection`与`test_n2d_resources.py::test_p10_actual_resource_selection`断言单次编译只加载当前选择的CHAR-4或CHAR-8模板。这本身符合“一条提示词只生成一个图像目标”的模板编译方式，不能据此声称测试禁止先生成四格、再生成八格。

真正缺少的是：CHAR-8任务执行前，核实对应四格身份母版已存在或已规划，并将其作为图像输入侧引用。已修正`AUD-D7-004`的过度表述。

### 3.4 P12/P13/P14调用缺口

- P12-T01的Seedance adapter只有独立读取测试，未验证T01默认装配，沿用`AUD-D4-003`、`AUD-D7-005`。
- P13 Cue Sheet字段、状态独立性、P12补充/替代关系及P14证据审查缺少专门测试，沿用`AUD-D7-017`。
- P14-T04没有验证P12-M05及Seedance adapter实际装配，新增`AUD-D4-015)、`AUD-D7-020`。
- 跨阶段fixture测试只验证锚点存在，不执行真实任务资源装配，沿用`AUD-D7-009`。

### 3.5 测试自身维护问题

- `test_skill_routing_consistency.py::test_agents_remains_short_and_contains_only_the_generic_source_guard`硬编码AGENTS.md小于1600字符；实际文件为1696字符。应测试规范内容/职责，而非任意长度，沿用`AUD-D7-018`。
- `test_witness_fidelity.py`和`scripts/validate_witness_fidelity.py`是WUGUO四十回专用历史工具测试，不是当前通用P1工作流契约，沿用`AUD-D7-007`。
- 总控路由测试没有对照workflow-anchors的P0—P14完整映射，沿用`AUD-D7-019`。
- P0—P9自然语言任务对象路由未进入现有14项跨阶段fixture，沿用`AUD-D7-001`、`AUD-D7-016`。

## 4. CI范围核对

当前`.github/workflows/validate.yml`只在技能目录、scripts、tests、workflow和README变更时运行技能/开发工具测试；没有触发项目目录、项目阶段核验器或项目内容审查。

`tests/test_ci_scope_policy.py`对应检查了：

- CI仅覆盖技能和开发工具变更；
- 测试不得读取真实projects目录；
- P0—P14创作不接入CI；
- 阶段验收依赖内容审查，而不是自动化检查。

本轮抽查未发现CI边界与用户决定冲突。技能开发测试与项目创作内容验收必须继续保持分离。

## 5. 本批仍未完成的范围

- 本轮盘点全部31个Python测试文件和3份JSON fixture，三份fixture均已读取并与高影响用户规则反向核对；尚未逐行语义审查每个测试函数的所有分支。
- 没有运行测试套件/CI，不能确认当前分支自动化测试是否全绿；静态确认的矛盾不等于已实测失败。
- 未对自然语言路由做真实模型盲测。
- 未完成全部历史研究结论、旧文档和项目模板的逐条反向回归。
- 未实施任何测试或技能整改。

**本批状态：** `reviewed_static_partial`。已完成全测试文件/fixture盘点和关键用户规则反向抽查；`AUD-D7-002`继续needs_research，直至全部测试断言及历史fixture完成逐项审查。


## 后续纠正记录（第八批复核）

本报告原第3.1节把旧布局P1测试中的历史断言作为待整改缺陷描述；用户随后明确决定旧体系整体退役，不修复旧核验器、不维护新旧兼容。因此AUD-D5-003、AUD-D7-011及AUD-D4-009已调整为`not_an_issue`（当前新版不适用），对应旧测试保留历史代码身份，不作为新版P1契约。第3.1节仅作历史审查证据，不再构成修复任务。

本报告原第5节及第1节对测试/fixture数量的表述有“4份fixture”与“3份fixture”不一致；第八批重新盘点确认当前仓库为31个Python测试文件、3份JSON fixture。此前“全部31个测试文件及4份fixture”的数量表述应以3份fixture为准。当前目录核对确认Python测试文件数为31，而非34；本报告中此前34的数字一并更正。

另，第八批发现旧CLI与旧测试仍被当前CI执行，且有测试读取真实作品目录，详见[第八批复核报告](D8-legacy-retirement-and-ci-test-isolation-review.md)及问题总登记AUD-D4-016、AUD-D4-017、AUD-D7-021。
