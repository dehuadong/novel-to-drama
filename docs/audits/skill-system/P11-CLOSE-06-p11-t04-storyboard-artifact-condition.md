# P11-CLOSE-06：P11-T04 storyboard_artifact 条件资源装配核验

- 父工单：[Issue #244](https://github.com/dehuadong/novel-to-drama/issues/244)
- 子工单：[Issue #526](https://github.com/dehuadong/novel-to-drama/issues/526)
- 实施分支：`p11-close-06-t04-artifact-condition`
- 基线：`3ccb58c37eded7ef59ecbfaf94ae6c2acc441bcb`
- 对应问题：AUD-D7-044（本报告仅覆盖P11整场导演任务N2D-P11-T04的M08条件资源分支）
- 状态：PR CI全部通过；交付完成，等待用户确认合并。
- PR：[ #527 ](https://github.com/dehuadong/novel-to-drama/pull/527)
- CI：[Run 49230359422](https://github.com/dehuadong/novel-to-drama/actions/runs/49230359422)，head commit `7d125392116ed901cce48d67401741240a1c9a40`。

## 1. 本批范围

仅核验N2D-P11-T04的`storyboard_artifact`上下文是否正确控制`n2d-p11-m08`的资源装配，并验证缺失决策时的任务契约。没有扩展到P10自身任务、其他P11任务、其他阶段或D7全局整改。

## 2. 事实源核对

当前任务定义中，N2D-P11-T04声明：
- 必需资源：`n2d-p11-t04`、`n2d-p11-m07`、`style-translation`；
- 条件资源：当`storyboard_artifact == true`时装配`n2d-p11-m08`；
- 决策枚举：`storyboard_artifact: [true, false]`。

M08注册项：
- ID：`n2d-p11-m08`；
- 源文件：`.agents/skills/storyboard-development/references/storyboard-and-state-templates.md`；
- 注册锚点：`N2D-P11-M08`；
- `include_nested_anchors: true`。

原测试`test_c_resource_assembly`已经包含true/false两条M08 ID断言。因此，AUD-D7-044原描述“完全缺少T04 true/false成对断言”并不准确。本批没有重复添加相同的ID断言，而是补充独立、可定位的专用测试，直接调用生产任务装配入口`task()`并检查实际返回内容。

## 3. 新增测试

新增`test_p11_t04_storyboard_artifact_condition_loads_registered_m08`，覆盖三条路径：

1. **true路径**：直接调用`task("N2D-P11-T04", context={"storyboard_artifact": True})`；断言M08已装配、内容包含资源注册表声明的anchor，且内容长度大于200字符。
2. **false路径**：直接调用`task("N2D-P11-T04", context={"storyboard_artifact": False})`；断言M08未装配。
3. **缺失决策路径**：不提供`storyboard_artifact`；断言任务拒绝并返回`ConfigError.code == "NEEDS_DECISION"`。

新增测试不修改任务定义、资源注册、生产提取器、M08专业资源正文或其他技能实现。

## 4. 变更文件

- `tests/test_n2d_resources.py`：新增P11-T04独立任务级条件资源装配测试。
- `docs/audits/skill-system/issue-register.md`：纠正AUD-D7-044过时描述，记录本批P11-T04证据；其状态更新仅针对该条问题本身。
- `docs/audits/skill-system/README.md`：登记本报告。
- `docs/audits/skill-system/P11-CLOSE-06-p11-t04-storyboard-artifact-condition.md`：本报告。

## 5. 验收边界

- 本地测试：本次通过GitHub仓库文件接口实施，未声称在本地工作树执行测试。
- 目标测试：`test_p11_t04_storyboard_artifact_condition_loads_registered_m08`通过。
- 完整Python测试：452/452通过。
- 技能结构校验：82项检查，0错误。
- 风格索引只读校验：74 cards / 814 slots，通过。
- 最终PR head对应GitHub Actions Run 49230359422全部成功。
- 文本/结构测试不构成真实故事板或媒体内容的制作效果验证。

## 6. AUD-D7-044状态边界

本批补充P11-T04条件装配的独立任务级证据。AUD-D7-044原描述遗漏了已有通用测试中的true/false ID断言；本批进一步验证真实任务装配入口、M08注册anchor内容和缺失决策行为。该条问题登记为resolved仅表示P11-T04这一条件资源装配证据缺口已解决，不代表其他D7问题、其他阶段或D7全局整改已完成。

## 7. 后续门禁

等待目标测试、完整测试及PR CI完成后，补充实际结果并提交独立PR；在用户第二次明确确认前不合并PR、不关闭Issue #526。
