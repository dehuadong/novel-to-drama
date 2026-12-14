# P11-CLOSE-05：ACT/CAM/BLOCK/EDIT注册模块源内容等值验收

- 父工单：[Issue #244](https://github.com/dehuadong/novel-to-drama/issues/244)
- 子工单：[Issue #524](https://github.com/dehuadong/novel-to-drama/issues/524)
- 实施分支：`p11-close-05-module-source-equivalence`
- 基线：`1b83f30184e724845b79857ecb0897ee50ee50dc`
- 对应问题：AUD-D7-089（confirmed/S2；本报告仅证明P11四个横向专业包的范围）
- 状态：PR CI已全部通过；交付完成，等待用户确认合并。
- PR：[ #525 ](https://github.com/dehuadong/novel-to-drama/pull/525)
- CI：[Run 49228621906](https://github.com/dehuadong/novel-to-drama/actions/runs/49228621906)，commit `e44675e98451f64a448aa320a39fb5ebc87fb3cf`。

## 1. 本批范围

只处理P11横向专业包ACT、CAM、BLOCK、EDIT的注册模块提取完整性测试。没有扩展到P10/P12/P13/P14、REAL/MARTIAL/FANTASY、全局D7整改或其他AUD问题。

本批没有修改资源提取器、资源注册表、任务定义、专业资源正文、CLI、CI配置或作品文件。

## 2. 注册模块盘点

从当前`resource-registry.json`按完整ID枚举注册项，共26个模块、26个独立源文件：

| 专业包 | 模块数 | ID范围 |
|---|---:|---|
| ACT | 6 | N2D-P11-ACT-M01—M06 |
| CAM | 7 | N2D-P11-CAM-M01—M07 |
| BLOCK | 7 | N2D-P11-BLOCK-M01—M07 |
| EDIT | 6 | N2D-P11-EDIT-M01—M06 |
| **合计** | **26** | **全部逐项核验** |

26项均配置`include_nested_anchors: true`。每个源文件具有唯一对应的P11模块锚点和单一一级标题；因此，独立读取源文件全文作为该注册模块的预期内容，并与消费者实际取得的`resource(id)["content"]`逐字符比较。预期值直接由注册路径读取，不通过生产`extract()`或`resource()`生成，避免同源算法造成恒真比较。

测试同时断言：
- 注册模块数量及各专业包数量符合当前注册表；
- 每项注册锚点在对应源文件中恰好出现一次；
- 每个源文件只有一个一级标题，且没有第二个ACT/CAM/BLOCK/EDIT模块锚点；
- 实际提取内容与完整源文件内容严格相等，包含文件末尾换行。

## 3. 新增测试

在`tests/test_n2d_resources.py`新增两项测试：

1. `test_p11_act_cam_block_edit_modules_match_complete_source_files`
   - 逐项核验26个注册模块；
   - 按注册路径直接读取独立expected；
   - 核验锚点、嵌套配置、文件边界和完整内容等值。

2. `test_p11_module_source_equality_rejects_truncation_and_boundary_leak`
   - 先验证真实模块完整内容；
   - 以截去末尾字符的受控样本验证等值断言失败；
   - 以追加伪造下一模块锚点及正文的受控样本验证边界泄漏断言失败。

这两项测试不更改生产提取算法；生产提取行为仍由既有测试覆盖。

## 4. 变更文件

- `tests/test_n2d_resources.py`：新增26项逐模块完整源内容等值检查及两个受控负例。
- `docs/audits/skill-system/issue-register.md`：仅补充AUD-D7-089的P11四包证据，不把本批扩大解释为D7全局整改。
- `docs/audits/skill-system/README.md`：登记本报告。
- `docs/audits/skill-system/P11-CLOSE-05-p11-module-source-equivalence.md`：本报告。

## 5. 验收要求与当前证据边界

- 26/26模块逐项进入等值检查：测试代码已加入。
- 独立expected：直接读取注册源路径；不调用生产提取器生成expected。
- 截断/边界泄漏负例：测试代码已加入。
- 目标测试、完整Python测试、技能结构检查、风格索引只读检查：须以PR CI实际结果为最终依据；未以代码提交冒充测试通过。
- 本批不验证真实视频/图像效果，不改变专业规则或技能执行路径。

## 6. AUD-D7-089状态边界

本批提供的是AUD-D7-089所述P11 ACT/CAM/BLOCK/EDIT四包测试缺口的逐项证据。该证据不构成其他D7问题、其他阶段或全局D7 A—F整改的关闭依据。全局问题登记状态应按既定问题登记范围和CI验收结果单独维护。

## 7. 后续门禁

PR CI全部通过后提交完整验收报告，等待用户明确确认合并。未取得第二次确认前，不合并PR、不关闭Issue #524，也不启动下一批。
