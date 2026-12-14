# D7-A-01：旧Validator活动测试退役与现行技能结构测试迁移验收

- 工单：[Issue #508](https://github.com/dehuadong/novel-to-drama/issues/508)；父工单[#244](https://github.com/dehuadong/novel-to-drama/issues/244)，设计[#504](https://github.com/dehuadong/novel-to-drama/issues/504)。
- 设计：[D7全局整改设计](D7-global-remediation-design.md) A包；已验收预研：[D7-PRE-01](D7-PRE-01-s1-and-probable-issue-triage.md)（PR #507）。
- 实施基线：集成分支 `implementation/p11-specialist-integration`，`c9a2e82fd49df4139952dc5f1bf0df78da9fe099`。
- 依据：AGENTS.md、七维审查框架、[新版唯一执行决策](new-project-only-no-legacy-compatibility.md)、[G01-07](G01-D7-test-assertion-semantic-review-07.md)、[I11-20](I11-20-d7-global-test-coverage-review.md)、[问题登记](issue-register.md)、历史CI run 49067417713/job 150932895310。
- 结论：本地隔离开发测试通过；AUD-D7-011/012的活动测试退役有实测证据，提议随本批合并置resolved；不关闭关联AUD-D4-016，不改变AUD-D7-002状态。远端CI结果以对应PR和Issue的最新验收记录为准。

## 1. 实际变更范围

- 删除活动模块 `tests/test_n2d_validation.py`（原blob d048b1db16f0052f76b38b5e4897a7de5b5d1c78）；完整历史由Git保留。无skip、无discover过滤、无新的legacy测试入口。
- 新增 `tests/test_n2d_skill_validation.py`，只保留六个现行检查及必要合成技能目录helper。不再导入Validator/TASKS，不继承旧00-project的setUp/tearDown。
- 更新本验收报告、问题总登记与README索引。未修改生产验证脚本、技能、fixture、项目模板及CI workflow，也未改变作品或其他包的实现。
- 旧源码 `scripts/n2d_validation.py` 的Validator、TASKS与旧cli仍物理存在（历史留档）；不恢复旧入口、不修复旧体系。本批不宣称已将其物理删除。

## 2. 原48项的实际分类与迁移

原文件AST和实际unittest发现均为48项，而I11-20写作47项（其中41旧/6新）。G01-07按类与方法范围审查，不提供足以判定哪一方法漏计的独立逐项序列；历史覆盖统计保留为历史记载，不假造审查覆盖重算。当前实际为42旧、6新。六个原方法名全部迁移（类名由ProjectValidationTests调整为SkillValidationTests，模块名调整，映射一一对应）。

| 保留原方法名 | 原检查 | 当前检查 |
|---|---|---|
| test_skills_validator_detects_wrong_skill_name_and_missing_entry | SKILLS.NAME.MATCH、SKILLS.PHASE_ENTRY负例 | 原断言及合成输入保持 |
| test_skills_validator_checks_all_horizontal_specialist_entries_without_changing_vertical_p11 | 7横向入口、P11纵向入口与TASKS五任务 | 入口检查原样；五任务改从现行task-definitions.json经n2d_resources.index读取，按完整N2D-P11-Tnn筛选，精确比较原五个ID顺序 |
| test_skills_validator_rejects_each_missing_horizontal_specialist_entry_independently | 七个独立缺失入口的subTest、唯一失败及另外6项通过 | 原样 |
| test_skills_validator_rejects_duplicate_horizontal_specialist_entry_globally | 全局重复入口负例、错误信息 | 原样 |
| test_skills_validator_checks_frontmatter_and_links | 合法frontmatter/本地链接，错误数为0 | 原样 |
| test_skill_anchor_references_do_not_count_as_duplicate_definitions | 锚点引用不计入定义重复 | 原样 |

唯一逻辑替换是旧TASKS["P11"]断言转向当前正式任务注册事实源；实际执行时初次专项测试发现index根参数误传为references目录（5通过/1错误），已按现行index契约修正传入仓库根，随后6项全部通过。现行五任务链和七专业独立入口未被削弱。

下面列出实际退役方法（原方法名，按TestCase分组）；均退出活动发现范围：

### P11TaskLogContractTests（7项）

- `test_completed_t05_requires_evidence`
- `test_horizontal_specialist_tasks_are_not_vertical_requirements`
- `test_p11_duplicate_t05_is_rejected`
- `test_p11_missing_t05_is_rejected`
- `test_p11_t05_present_with_valid_state_passes`
- `test_p11_validator_requires_exactly_five_vertical_tasks`
- `test_project_template_has_each_vertical_p11_task_once`

### ProjectValidationTests（28项）

- `test_accepted_requires_review_evidence`
- `test_artifact_marker_phase_must_match_manifest`
- `test_artifact_path_traversal_rejected`
- `test_blocked_phase_requires_blocker_record`
- `test_entry_checkpoint_does_not_require_future_task_completion`
- `test_missing_dependency_rejected`
- `test_missing_task_is_error`
- `test_p1_accepts_user_approved_source_register_waiver`
- `test_p1_cannot_be_accepted_without_frozen_edition`
- `test_p1_edited_text_candidate_detects_full_text_mismatch`
- `test_p1_edited_text_candidate_validates_full_text_and_chapters`
- `test_p1_original_text_bundle_rejects_empty_or_unindexed_text`
- `test_p1_original_text_bundle_requires_real_indexed_txt`
- `test_p1_primary_working_text_bundle_accepts_unidentified_witness`
- `test_p1_review_requires_edition_apparatus_files`
- `test_p1_text_derivatives_do_not_inflate_chapter_coverage`
- `test_p2_entry_rejects_accepted_but_unfrozen_edited_text`
- `test_p2_entry_requires_p1_original_text_bundle`
- `test_p4_execution_log_is_not_required_to_have_story_sections`
- `test_p4_story_dossier_accepts_existing_dossier_section_layout`
- `test_p4_story_dossier_requires_core_story_sections`
- `test_p5_requires_accepted_p4_artifact`
- `test_phase_entry_requires_registered_upstream_artifact`
- `test_unaccepted_upstream_blocks_phase`
- `test_unregistered_source_reference_rejected`
- `test_valid_p0_passes`
- `test_waiver_requires_approval_record`
- `test_workflow_state_manifest_mismatch_rejected`

### PromptPhaseTests（7项）

- `test_p10_delivery_requires_completed_tasks`
- `test_p10_delivery_requires_core_output`
- `test_p10_entry_valid`
- `test_p10_marker_and_dependency`
- `test_p10_missing_authorization`
- `test_p10_missing_script`
- `test_p11_missing_accepted_asset_library`

## 3. 活动入口及新版核验保留

对脚本、tests、技能、workflow、根README、AGENTS.md进行调用/导入及旧文件名检索。删除旧模块后，无活动入口/测试导入或调用旧Validator/TASKS/cli；旧cli仅在原脚本内部实例化旧类，不由现行统一CLI暴露。现行入口：
- `scripts/validate_skills.py` 导入skills_cli，`scripts/n2d_validation.py` 中validate_skills、Report/save_report均原样保留。
- `scripts/n2d.py` 的check / prompt-check使用validate_configured / check_prompt_references；n2d_preview、n2d_compile沿用现行引用检查；paired_registration_checks、scoped_artifacts、dependency_checks未修改。
- 新版配置、路径、外部剧本、作用域、共享授权、版本、P11专业装配、引用和CLI回归均由原有432项其他开发测试继续保护。旧P5等规则不得反向固化；新版P5独立行为测试缺口仍归B包。
- `.github/workflows/validate.yml` 完全未变，仍执行 `python -m unittest discover -s tests -v`、技能结构检查、风格库只读验证。

## 4. 验收证据

### 实际发现集合与历史数量口径

隔离副本仅取得基线完整树中405个非作品文件（全部Git blob SHA核对成功），不含projects目录；Python 3.12.16。本地复制不修改GitHub基线。用unittest.defaultTestLoader.discover递归展开TestSuite比较完整测试ID（无loader errors），结合AST进行静态计数。

| 项目 | 历史I11-20 | 本批实施前实际 | 实施后实际 |
|---|---:|---:|---:|
| 活动test文件 | 35 | 35 | 35 |
| 静态test定义 | 479 | 480 | 438 |
| unittest发现 | 非同一基线，#452历史运行472 | 480 | 438 |
| 混合旧文件 | 47 | 48 | 0 |
| 迁移现行检查 | 6 | 6 | 6 |
| 其他活动测试 | 不从历史推算 | 432 | 432 |

实际发现ID逐一比对：删除原模块48个ID、新模块新增6个迁移ID、42个旧方法没有对应新ID，其他432项ID的顺序及内容完全相同。未跳过、未隐藏旧测试。历史#452的472实际运行数为旧基线，不与本批480推定相同；I11-20的479为历史静态数量，本批不以差值伪造新的全文件覆盖结论。

### 实际命令与结果
| 验证 | 实际结果 |
|---|---|
| python -m unittest discover -s tests -p test_n2d_skill_validation.py -v | 修正index根参数后6/6通过，exit 0 |
| python -m unittest discover -s tests -v | 438/438通过，31.985s，exit 0（未跳过） |
| python scripts/validate_skills.py --repo . --report-dir ../d7-a01-skill-report | 82 checks、0 errors，exit 0 |
| python .agents/skills/visual-asset-prompt-design/scripts/style_library.py validate | OK，74卡/814槽，exit 0 |
| 运行前后非作品文件Git blob比对（除本批退役/迁移） | 基线文件未被改写；已确认无projects目录 |

开展完整开发测试覆盖了本Issue要求的configured_validation、prompt_references、CLI、core、initialization、registration_sharing、skill_routing_consistency、resources等回归，无需另以重复逐模块运行冒充额外覆盖。远端CI按原workflow自动触发后另核对对应PR实际运行。隔离副本没有作品目录，但不宣称对任意动态文件访问提供运行时沙箱；AUD-D7-085独立保留probable。

## 5. 状态结论、边界与后续依赖

- AUD-D7-011/012：原问题为旧测试仍参与活动CI/开发测试，现已退出完整发现集合，与六个迁移现行检查形成清楚边界；在不改CI发现范围前提下，本地完整438项通过，提供resolved的直接依据。待PR合并后更新父工单索引；PR未合并不描述为集成分支已修复。
- AUD-D4-016：旧Validator类和旧cli仍物理存在，当前活动入口核对未见调用。保留原始问题及confirmed状态，注明本批已完成旧测试退出，后续是否清理源码由独立批次处理，不恢复兼容。
- AUD-D7-002：保留先前覆盖证据关闭口径与历史差异记录，本批仅核实活动测试集合，不重新做D7全量审查。其余AUD不变。
- 下一批建议A包AUD-D7-029（Seedance来源错配字符上限，关联D5-005），独立计划及用户授权尚未取得，不提前实施。用户批准PR合并前不得关闭#508。
