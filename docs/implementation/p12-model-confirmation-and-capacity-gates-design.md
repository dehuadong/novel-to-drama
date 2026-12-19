# P12 模型确认与容量门禁实施方案（#726）

关联 [工单 #726](https://github.com/dehuadong/novel-to-drama/issues/726)。本方案只改本仓库的技能、运行时与测试，不修改 `E:\story\story05` / `E:\story\story10` 或任何作品项目。

## 事故证据摘要

- story10 `production-project.json` 没有 `production_spec.video_model`；P12 曾标为 accepted。
- `records/main/P12/EP0001-video.json` v15 的 4 个 generation_segment：67000 / 59000 / 46000 / 56000 ms，`model_key` 全为 null；超过注册表 seedance25 的 30 秒上限。
- P12-T01 无模型时返回 task status OK（adapter unspecified）；compile/video-check 仅给出 PARTIAL/exit 2，仍返回 prompt。
- `check --phase P12` 原先只查状态、上游、引用；不重算模型容量，不检查模型是否确认。
- 内容质量另有“既定对白”占位（8 处）。本批先修模型/容量门；语义质量门进入后续全任务审查。

## 已确认的规则

1. **模型确认是 P12 的前置决策门。** 用户必须在 P12-T01 开始前确认一个已注册视频模型，并登记 `production_spec.video_model`（`source=confirmed`，或已有明确授权的 `default_execution_path`）。未登记/未注册时 `task` 返回 `NEEDS_DECISION`；Agent 不得从注册表自选、按名字猜或用 `unknown` 先出稿。
2. **容量逐项 satisfied 才是编译门。** `planned_generation_duration_ms`、参考类型、分类与综合数量、完整九标题正文实际字符数，逐项以同一已确认模型核验。`satisfied` 才能编译或交付；`exceeded/unsupported` 按既有责任方法调整后再验。`unknown`、`partial`、`not_evaluated` 均不得输出可投喂正文。
3. **check --phase P12 及其后阶段是阶段放行门。** 必须从实际登记记录重算：`VIDEO_MODEL_CONFIRMED` 检查模型确认登记，`VIDEO_CAPACITY` 对每个 generation_segment 重新编译核验并附 capacity_match；任一 FAIL/UNVERIFIED → 整个 `check` 失败或 PARTIAL，不能把 P12 当 accepted 交付。
4. **兼容边界。** 此前 #717 对只有一个 EP 且无 `scene_unit_map` 的旧单 UNIT 项目误要求映射；修正为仅多 UNIT 时必填。story10 的旧布局可继续原样读取，不靠修改作品数据绕过。
5. **本批不改作品目录。** 不修 story10 的提示词、不重切其分段、不写任何作品项目；由用户决定是否重新生产。

## 运行时落点

- `production_resources.task`：所有 `resolve_model_adapter` 任务在模型未 registered 时抛 `NEEDS_DECISION`（不返回成功结果）。
- `production_video.compile_video` / `validate_video`：完整容量匹配非 `satisfied` 时抛出 `VideoCapacityError`（不再仅 `MODEL_TEXT_LIMIT_EXCEEDED` 或 unmet）。
- `production_compile.registered_video_payload`：未指定/未注册模型分别给 `VIDEO_MODEL_SELECTION_REQUIRED` / `VIDEO_MODEL_UNREGISTERED`；已注册但容量非 satisfied 给具体 error 或 `VIDEO_CAPACITY_NOT_SATISFIED`。
- `production_validation.validate_configured`：为 phase≥P12 追加 `video_release_checks`，重算已登记段。
- `p0-production-contract.md`、P12 SKILL、model-adapters、generation-segment-planning、prompt-quality-review、production-cli 同步收紧旧“未知可继续文字设计”措辞。

## 验收与回归

- 事故级反例：模型未知或未注册时 task NEEDS_DECISION；`compile video` 与 `video-check` 均 ERROR，无 prompt 结果。
- seedance25 下 67000/59000/46000/56000 ms 段均触发 `MODEL_DURATION_EXCEEDED`；拆到 ≤30000ms 且 satisfied 才可过。
- 模型确认但某容量 unknown/partial/not_evaluated 时仍不得交付。
- `check --phase P12` 对缺模型确认的项目返回 VIDEO_MODEL_CONFIRMED FAIL；已确认模型但超限的登记段返回 VIDEO_CAPACITY FAIL。
- 旧单 EP 无 `scene_unit_map` 的 story10 形状仍通过基础布局校验；多 UNIT 仍必须显式映射。
- 全量测试与 validate_skill_references 共同验证。
