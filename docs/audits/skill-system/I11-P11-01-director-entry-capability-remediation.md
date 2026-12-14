# I11-P11-01：导演总包入口诊断与专业审查能力描述收口

- Issue：[#515 I11-P11-01](https://github.com/dehuadong/novel-to-drama/issues/515)
- 父工单：[#244](https://github.com/dehuadong/novel-to-drama/issues/244)
- 关联问题：AUD-D1-002
- 基线：`8cd90a4d0970411262ed8a8a2331d8e671e31238`
- 分支：`fix/p11-director-entry-capability-description`
- PR：[ #519 ](https://github.com/dehuadong/novel-to-drama/pull/519)，目标分支为`implementation/p11-specialist-integration`。
- PR CI：[validate / run 49217771199](https://github.com/dehuadong/novel-to-drama/actions/runs/49217771199)，success。
- 当前验收阶段：PR CI通过，等待用户合并确认；未执行真实模型盲测。

## 1. 原问题与范围

I11-02（Issue #455 / PR #456）静态能力定义审查发现：`storyboard-development`正文T02/T03/T04/T05已有导演层局部诊断、专业审查、授权返修及复验能力，但frontmatter description未明确暴露“整场与分镜诊断”“导演层专业审查”意图，只声明整场协调、镜头取舍、连续性和分镜局部修订。这会削弱不带任务编号的整场导演审查请求的入口识别。

本批严格限于P11纵向导演入口声明和对应静态测试保护，不重审七个横向专业包，不扩展至P0—P9、P10、P12—P14或全局D7整改。

## 2. 实施修改

### `.agents/skills/storyboard-development/SKILL.md`

仅调整frontmatter的单行description，补充：
- 整场与分镜诊断；
- 导演层专业审查；
- 获授权的局部修订；
- 修订后复验。

保留原有：
- 导演节拍、空间调度、表演、动作/术法、摄影、文字分镜及按范围决定的故事板预演；
- 整场协调、镜头表现与取舍、世界状态及跨镜连续性；
- 独立表演、摄影、调度、剪辑或动作请求直接分流至对应横向专业技能；
- 不负责静态资产母版或P12视频生成段编译。

没有修改正文T01—T05、任务编号、路由表、资源注册、总控技能或任何横向技能。

### `tests/test_skill_routing_consistency.py`

新增`test_p11_director_description_exposes_diagnosis_review_and_authorized_repair`，保护：
- description包含整场/分镜诊断、导演层专业审查、获授权局部修订、修订后复验；
- 保留整场协调与镜头取舍职责；
- 独立专业请求仍分流至横向专业技能；
- P10静态资产及P12编译边界不变；
- 正文T05专业审查任务、纯诊断不写回、获准返修，以及七个横向T03审查入口仍存在。

该测试验证静态入口声明与仓库路由/正文契约一致，不将字符串断言或人工阅读等同于真实模型盲测。

## 3. 问题登记

仅更新`AUD-D1-002`为resolved，并记录上述静态证据及其验证边界。未改变其他AUD条目状态。

## 4. 验收结果

PR CI于2026-12-14完成并成功，实际执行仓库现有`.github/workflows/validate.yml`：
- 完整测试：`python -m unittest discover -s tests -v`；实际`Ran 448 tests in 31.078s`，结果OK（448/448）。
- 本批新增测试`test_p11_director_description_exposes_diagnosis_review_and_authorized_repair`：通过；既有`test_p11_director_dispatch_and_recovery_boundaries`：通过。
- 技能结构：`python scripts/validate_skills.py --repo . --report-dir "$RUNNER_TEMP/n2d-skill-report"`；82 checks、0 errors。
- 风格索引只读检查：`python .agents/skills/visual-asset-prompt-design/scripts/style_library.py validate`；status OK、74 cards、814 slots。
- PR CI：[run 49217771199](https://github.com/dehuadong/novel-to-drama/actions/runs/49217771199)，completed/success。
- GitHub未返回该head SHA对应的独立push事件CI记录（push run list为空）；因此不声称Push CI通过。PR CI已完整执行同一validate工作流并通过。

## 5. 非目标与未验证边界

- 不执行真实模型盲测；不能据此宣称自然语言入口识别率已通过实测。
- 当前可核验的CI证据为PR CI成功；未取得独立Push CI记录。
- 不调整七个横向专业包职责、路由、任务或资源。
- 不改P10/P12/P13/P14专业体系、模型参数、项目作品或媒体。
- 不推进Issue #512或D7全局A—F整改。
- 不因本条AUD-D1-002解决而宣称P11八包全部最终验收完成。

PR合并前仍需用户第二次明确确认。
