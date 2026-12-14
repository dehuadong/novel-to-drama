# P11-CLOSE-01：故事板场次/事件引用与状态前态校验收口报告

- Issue：[#516 P11-CLOSE-01](https://github.com/dehuadong/novel-to-drama/issues/516)
- 父工单：[#244](https://github.com/dehuadong/novel-to-drama/issues/244)
- 分支：`fix/p11-close-01-storyboard-state-invariants`
- 实施基线：`fa627a65139fefa23ad463b82c3336cfb4838949`（PR #514合并后集成基线）
- 本批Push CI提交：`edb840fc8f46deb8485b2c98ca7edc7a10ee0ae6`
- Push CI：[validate / run 49214646459](https://github.com/dehuadong/novel-to-drama/actions/runs/49214646459)
- PR：[ #517 ](https://github.com/dehuadong/novel-to-drama/pull/517)，PR CI：[validate / run 49214981111](https://github.com/dehuadong/novel-to-drama/actions/runs/49214981111)
- 报告状态：`implemented_ci_passed`；等待用户合并确认。

## 1. 范围与文件

严格按Issue #516，仅修改：

1. `scripts/n2d_storyboard.py`
2. `tests/test_n2d_storyboard.py`
3. `docs/audits/skill-system/issue-register.md`
4. 本验收报告及审查README索引。

未修改P11八包专业技能正文、任务/资源注册、总控路由、模板正文、P10/P12/P13/P14内容、真实作品/媒体或全局D7整改内容。

## 2. 缺陷修正

### AUD-D7-040：Phase一对多Shot正例

在`test_synthetic_97_shots_18_scenes_and_many_to_many_phase_mapping`增加PH-1同时引用SH001和SH002的正例，明确断言通过；保留原有多个Phase映射同一Shot及重叠区间合法行为。没有引入相位/镜头数量限制。

### AUD-D7-041：Shot/Beat场次归属

`validate`逐项解析Shot的beat_refs，并核对被引用Beat的scene_ref与Shot的scene_ref一致。错配时返回`SHOT_BEAT_SCENE_MISMATCH`，诊断包含shot、beat及双方scene ID。未知Beat仍由原引用解析诊断负责；同场单Beat/多Beat不受影响。

新增`test_shot_rejects_beat_from_another_scene`，精确断言诊断数量、代码和引用信息。

### AUD-D7-042：State Event双向Owner一致性

保留原有event→shot/phase回指检查；新增shot/phase→event检查：owner列出的每个已解析事件，其`shot_or_phase_ref.kind/id`必须指回当前owner。错配返回`EVENT_OWNER_MISMATCH`。比较kind/id而不要求locator对象只能含两个键，避免拒绝合法扩展元数据。

新增：
- `test_shot_cannot_reference_event_owned_by_another_shot`
- `test_phase_cannot_reference_event_owned_by_a_shot`

原有`test_state_event_requires_bidirectional_shot_mapping`继续保护event→owner反向引用缺失路径。

### AUD-D7-043：状态事件必须显式提供from

`apply_events`对当前值已知的字段要求transition显式包含`from`：
- 缺少`from`：`STATE_PRECONDITION_MISSING`；
- 当前状态缺失/None：继续返回`STATE_PRECONDITION_UNVERIFIED`，不猜测；
- `from`与当前值不一致：继续返回`STATE_PRECONDITION_CONFLICT`；
- 任一字段前置条件失败，整个事件不写入任何字段；独立事件仍按原有顺序处理。

新增`test_known_state_requires_explicit_from_and_keeps_event_atomic`，以多字段事件证明某字段缺少from时其他字段也不部分写入。

## 3. 自动化验收证据

Push CI于2026-12-14完成，结论success。Workflow按仓库现有`.github/workflows/validate.yml`执行：

| 检查 | 实际命令/结果 | 结论 |
|---|---|---|
| 完整开发与技能契约测试 | `python -m unittest discover -s tests -v`；Push CI 38.693s、PR CI 38.445s；均Ran 447 tests、OK | Push与PR CI均447/447通过 |
| P11故事板测试文件 | `test_n2d_storyboard`内20个方法全部通过，含本批4个新增方法 | 20/20通过 |
| 技能结构校验 | `python scripts/validate_skills.py --repo . --report-dir "$RUNNER_TEMP/n2d-skill-report"`；checks=82、errors=0 | 通过 |
| 风格索引只读校验 | `python .agents/skills/visual-asset-prompt-design/scripts/style_library.py validate`；status=OK、74 cards、814 slots | 通过 |
| GitHub Push CI | validate job completed / success | 通过 |
| GitHub PR CI | validate job completed / success；PR #517 | 通过 |

实际CI：[Push run 49214646459](https://github.com/dehuadong/novel-to-drama/actions/runs/49214646459)；[PR run 49214981111](https://github.com/dehuadong/novel-to-drama/actions/runs/49214981111)。

## 4. 代码范围复核

与本批实施基线`fa627a65139fefa23ad463b82c3336cfb4838949`比较，代码与测试差异仅两份文件：
- `scripts/n2d_storyboard.py`
- `tests/test_n2d_storyboard.py`

之后仅新增本Issue要求的问题登记与验收报告索引文档。没有混入八个专业包的方法测试整改、P10/P12其他问题、D7全局问题或Issue #512。

AUD-D7-040/041/042/043已在问题总登记中更新为resolved；状态依据是本报告列出的直接正反例和成功Push CI。AUD-D7-044及AUD-D7-045—077、088—092等其他条目保持原状态。

## 5. 限制与待完成门禁

- Push CI与PR CI均已成功；PR #517为open且mergeable。
- 本批未进行真实作品数据/媒体演练；实现仅验证显式结构引用与状态前态，不推断剧情或专业创作正确性。
- 未处理Issue #516非目标中列明的专业方法测试覆盖缺口、通用模板提取缺口、P10/P12/P13/P14内部问题或全局D7 A—F。
- 本批尚未合并；需用户第二次明确确认后才能合并PR、关闭Issue #516并更新父工单索引。
