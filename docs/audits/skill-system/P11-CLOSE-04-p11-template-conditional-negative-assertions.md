# P11-CLOSE-04：P11模板条件资源关闭路径负向断言修正验收报告

- Issue：[#522 P11-CLOSE-04](https://github.com/dehuadong/novel-to-drama/issues/522)
- 父工单：[#244](https://github.com/dehuadong/novel-to-drama/issues/244)
- 分支：`fix/p11-close-04-template-negative-assertions`
- 实施基线：`a93f0fc19e9bb44e93b2ca7a53c5622a907de3a6`
- 报告状态：`implemented_pr_ci_passed`

## 1. 范围

本批仅处理AUD-D7-088中P11模板资源消费者的条件关闭负向断言。没有扩展到其他阶段、其他D7问题或全局整改。

实际修改：
1. `tests/test_n2d_resources.py`
2. `docs/audits/skill-system/issue-register.md`（只补充AUD-D7-088的P11子范围证据；状态仍为confirmed）
3. `docs/audits/skill-system/README.md`
4. 本报告

未修改资源解析器、任务/资源注册表、专业技能正文、CLI、CI配置、真实作品或媒体。

## 2. 缺陷与修正

原测试先判断`resource_id not in off_ids`，随后才执行`assertNotIn(resource_id, off_ids)`，使条件关闭断言恒真。

修正后，对每个P11模板消费者：
- 通过注册表的`required_resources`及资源依赖闭包计算`required_closure`；
- 若模板属于必需资源依赖闭包，关闭可选条件时仍断言模板存在，保护合法继承；
- 若模板不属于必需资源依赖闭包且存在条件消费者，则直接断言模板不在关闭条件后的实际装配集合中；
- 对注册表声明的每个条件分别开启，逐一断言模板实际装配。

同时新增受控负例：将非继承模板错误地放入关闭条件的资源集合，断言辅助逻辑必须抛出`AssertionError`；并验证合法必需依赖继承不会被误拒绝。

## 3. 覆盖边界

测试循环遍历资源注册表中所有锚点以`N2D-P11-TPL-`开头的模板，以及任务注册表中声明的全部消费者，而不是仅覆盖单个模板样例。

本批只证明P11模板消费者的条件开启/关闭及必需依赖继承断言有效。AUD-D7-088的全局登记范围尚未对其他阶段或非模板消费者完成审查，因此登记状态保持`confirmed/S2`，不能标记为全局resolved。

## 4. 自动化验收

GitHub Actions PR CI：[run 49224642245](https://github.com/dehuadong/novel-to-drama/actions/runs/49224642245)，结论success。

| 检查 | 实际结果 | 结论 |
|---|---|---|
| 完整Python测试 | `python -m unittest discover -s tests -v`；Ran 449 tests in 26.002s | 449/449通过 |
| P11资源测试文件 | `test_n2d_resources.py`发现并运行87项测试方法 | 87/87通过 |
| 本批两个直接测试 | `test_registered_p11_templates_are_extracted_and_reachable_from_consumers`、`test_p11_template_disabled_assertion_rejects_unexpected_inclusion`均出现在CI日志且为ok | 2/2通过 |
| 技能结构校验 | `python scripts/validate_skills.py --repo . --report-dir "$RUNNER_TEMP/n2d-skill-report"`；checks=82、errors=0 | 通过 |
| 风格索引只读校验 | `python .agents/skills/visual-asset-prompt-design/scripts/style_library.py validate`；status=OK、74 cards、814 slots | 通过 |
| PR CI | run 49224642245，validate job success | 通过 |
| 独立Push CI | 按最终提交SHA查询未返回push事件工作流记录 | 未取得证据，不宣称通过 |

CI静态资源装配测试不证明真实模型路由、专业创作质量或真实作品效果；本批没有执行真实作品或媒体测试。

## 5. 合并门禁

本报告随独立PR提交。目标测试、完整Python测试、技能结构校验、风格索引校验及PR CI均已通过。未取得独立Push CI记录，因此不将Push CI记为通过；当前PR CI已完整执行同一validate工作流。PR尚未合并，等待用户第二次明确确认。