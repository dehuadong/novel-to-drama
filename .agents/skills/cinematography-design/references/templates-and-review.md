# N2D-P11-CAM-M07｜摄影交付、诊断、审查与复验

按 `SKILL.md#N2D-ENTRY-P11-CAM` 逐项选读摄影方法，核实当前实例、完成边界与返回位置。只处理摄影如何呈现已确认事实。

## 设计与落稿

1. 定位项目、工作线、场次与获准剧本版本和原文。初建用剧本位置和观看目标提出候选，已有稿补节拍、镜、相位、路径和 revision。
2. 列观众必须同时看清、先后辨认及暂不可见的信息，核镜头任务与授权。缺关键事实标出受阻范围，不补造旧镜号或源稿。
3. 对照 `visual-asset-prompt-design` 的媒介、画幅、固定结构和光源，引用适用摄影方法、当前状态事件与相关专业结论的版本。沿起幅、关键相位、终幅核观察位置、遮挡、清晰目标和受光。
4. 获准落稿后按 `storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-SHOT` 保留正式栏位。摄影栏写景别、等效焦段、机位与角度、运镜及用途。写清方向、高度、运动目标、路径和速度。固定写固定，构图交代层次、景深与遮挡，光影写继承或变化。分析参数可定性，不虚构设备值，不另建台账。
5. 标明实际验证范围。无对应版本媒体只报文本、结构和几何推演，不能宣称焦点、曝光、运动或成片已实测。
6. 列待核风险、责任方、授权状态与影响。面板仅按入口已确认范围映射批准镜头、相位、状态及资产，不能借预演改镜头。

## 只读诊断与独审

诊断从症状追到首个偏差，独审按指定范围逐项核原判据。保留原文、字段或实际媒体位置，对照同版事实区分已证缺陷、待核疑点和优化建议。写明未覆盖部分、责任源、最小建议和复验位置。审美偏好不单列缺陷。

`diagnosis` 与 `review` 均不得改写被审稿。按 `storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE` 追加 `professional_review`，保留历史。`target_locator` 指被审对象，外层定位指证据章节。核实例、版本、摘要和来源，用 `project query --kind professional_review` 回查登记，登记失败先查旧记录，纠正后重跑登记与查询，不重复追加。提交有效证据后按完成边界返回。证据不建生产依赖，不代替阶段验收。

## 授权修订与恢复

- 未落稿候选可在获准目标内自调。前肩盖住交接点，先在可达侧换机位，复查两手同时可辨且未提前露字。若人物路径穿墙，带原位置、版本与阻挡证据交 `scene-blocking-design`，状态事件交 `storyboard-development`，不能靠裁切掩盖。
- 表演交 `acting-performance-design`，动作机制按对象交 `realistic-combat-design`、`martial-combat-design` 或 `fantasy-combat-design`。固定资产交 `visual-asset-prompt-design`，组接建议交 `editing-and-transition-design`，整场取舍交 `storyboard-development`，声音交 `audio-editing-design`，生成段和模型表达交 `shot-prompt-design`。涉及冻结方案变更，列候选、代价及待定范围，请用户决定。
- 按入口分别判定协作和回退，命中先完整读 `storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT`。保存原任务、位置、完成边界、授权与版本。只在明确授权后以 `revision` 修改指定摄影源，保留原版、差异与依据，提交新版本，不作独立诊断登记。
- 用旧源引用运行 `project affected`，核实际消费版本。接回新源后重跑原失败检查，按原判据复查症状、前后镜方向、交接状态、光源、面板和受影响派生。缺依赖、摘要不符或覆盖未知时列缺口和解除条件，暂停相关交付，补证后重查，不推定无影响。
- 将新引用、影响和复验证据带回父实例。原问题已消除且必要检查通过后，恢复原任务及受影响下游，从保存位置续接。未通过则保留失败证据，退对应责任源。
