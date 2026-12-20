# 正式产物文档头机械门禁（#740）

关联 [#740](https://github.com/dehuadong/novel-to-drama/issues/740)、[#712](https://github.com/dehuadong/novel-to-drama/issues/712)。依据：`p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT`。

## 问题

#712 的现有测试只检查合同文本含字段、SKILL 提及合同；没有生产脚本读取实际产物头。盲读样稿亦仅直接调用文本校验函数，没有经过 task→compile→video-check，不满足正式产物格式。

## 本次修复（P12 注册交付 + 通用阶段检查）

1. 新增正式产物头检查模块，从标题后第一个围栏块之前的文本读 `权威源`、`输入来源`；有 `@图片N` 等素材别名时 `资产引用` 必填。只接受完整行字段，不把提示词代码块中的同名字样当作头。
2. `权威源`必须含存在的完整阶段任务 ID、已登记的 Markdown 方法锚点和 `.md` 资源路径；未知引用、空值或占位、重复字段均失败。不判断专业内容真实性、充分性，不作媒体验收。
3. 接入 P12 实际登记交付校验：`compile video` 和 `video-check` 经由同一验证读 video、wiring、previs 三份实际 Markdown。缺头或无效返回 `P12_PROVENANCE_HEADER_INVALID`；`production_validation.validate_configured` 对 P10—P14 工作线正式 Markdown artifacts 做通用 `artifact_header_checks`，失败返回 `ARTIFACT_PROVENANCE_HEADER_INVALID`，统一由 `ARTIFACT-PROVENANCE-HEADER` 登记。
4. 测试必须经 `production.py compile video --config ... --workline ... --artifact ... --record ...`，分别验证合规头通过、删去 video 头失败、删去 wiring 头失败，以及提示词块内伪头不计。

## 范围与未覆盖

已接入 P12 注册最终交付和 production check 的 P10—P14 工作线 artifact 文档；只验证共用头字段、引用任务及锚点，不逐类验证此前的类型专属字段或专业内容充分性。旧项目不回写；story10 未改。文档头是交付合规门，不等于专业质量或媒体验收通过。

### 类型专属信息（已接入）

`artifact_provenance_issues(text, artifact_kind, path)` 按 artifact kind/path（包括 voice-profiles 与 UNIT-audio、白模与普通出图）检查必需的 `类型信息` 行及词项组；完整词项表在 p0-production-contract 的「类型信息的机械检查词项」。覆盖五技能全部正式类别：P10 inventory/style/asset/白模；P11 场分镜/panel/专业审查；P12 video/wiring/previs；P13 voice-profiles/UNIT-audio；P14 delivery/review。此处仍是词项存在性检查，不替代专业判断。