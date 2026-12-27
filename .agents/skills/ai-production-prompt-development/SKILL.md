---
name: ai-production-prompt-development
description: 对P10—P13制作提示词进行全范围覆盖、跨阶段连续性、只读提取、导演与声画质检及交付验收（P14）。适用于制作提示词全量审查、跨阶段问题定位、局部或全量回归检查、核对源稿与独立执行稿。提交候选结论，由用户签收；发现专业源设计错误时退回对应P10/P11/P12/P13技能修正，不替代上游创作决策。
---

# N2D-ENTRY-P14｜AI影视制作提示词审查与验收

已建档的制作任务开工及交接前必读 `storyboard-director/references/production-cli.md#N2D-TASK-DELIVERY-AUDIT`。先按实际条件估算与列应交对象，登记后逐项核实；缺项回补后回原任务复验。

`ai-production-prompt-development`负责`visual-asset-prompt-design`—`audio-editing-design`产物的独立质检与交付复验。以 P0-B确认的可用只读剧本、版本、授权范围、启用阶段、工作线与 UNIT 为准。直接调用与 `storyboard-director` 调度使用同一组方法，不另建第二套路由表。不擅自修改正式剧本，不制作媒体。局部审查只报本范围结论。

**自然语言修改入口。** 收到“人物前后不一”“段落接不上”“声音错拍”等反馈，先定位实际文件、标题、版本、段镜与责任对象。只诊断时不写回。获准后，覆盖、定位或复验遗漏在本任务修正。P10/P11/P12/P13 专业错误先修专业来源，不能由 `ai-production-prompt-development` 直接改上游。资产回 `visual-asset-prompt-design`，源镜表演与画面设计回 `storyboard-development`，生成段及接线回 `shot-prompt-design`，后期配音、音乐与声桥回 `audio-editing-design`。复查关联对象后重跑原任务。剧本事实、授权或保留事项交用户裁定，缺证列未核范围和恢复条件。

## 正式产物归档

按 `storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT` 写正式产物文档头，列采用的任务与方法、覆盖范围、冻结版本及未决项。人读 delivery.md、review.md 放在 `P14-delivery/<WL>/`，同名 JSON 登记在 `records/<WL>/P14/`。启用 inventory.scene_unit_map 时两侧均追加 `<UNIT>/`，unit_ids 只含本单元。清单定位上游正本，审查记录机械、专业和媒体证据边界。

下列任务顺序承接。前四项仅核本项对象，按指定模板记录证据。所有包内模块和模板均位于 `references/prompt-assembly-and-review.md`。

### N2D-P14-T01｜全范围内容与目标覆盖

必读 N2D-P14-M01、N2D-P14-TPL-DELIVERY。用 project context 对照获准原稿、场次映射和实际登记，列应交与缺口，核交付清单。

### N2D-P14-T02｜跨阶段连续性审查

必读 N2D-P14-M02、N2D-P14-TPL-REVIEW 及模块指定的场稿、段界和声音方法。按 `visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE` 核风格基准与变更范围。对照清单和相邻段同版正文，将边界判断记入审查。

### N2D-P14-T03｜执行块只读提取与接线核验

必读 N2D-P14-M03、N2D-P14-TPL-DELIVERY。按冻结目标选择 review_target（image、video、audio，缺省 all），读取相应方法，核实际提取块与接线，回填清单定位。视频沿用项目模型，独立视频专项须有 model_adapter，未绑定时不判能力符合。

### N2D-P14-T04｜冲突与全量质量审查

必读 N2D-P14-M04、N2D-P14-TPL-REVIEW 及模块指定的导演、两板、模型、视频与声音方法。沿用项目模型依据，独立任务使用已确认的 model_adapter。按 `visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE` 对照实际转译，沿场镜核投喂与声画，记录冲突、责任及复验位置。

### N2D-P14-T05｜证据复验与用户签收

必读 N2D-P14-M05、N2D-P14-TPL-DELIVERY、N2D-P14-TPL-REVIEW。按 `visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE` 核风格证据。复验同版清单、审查和关联边，只提交候选结论与可导出范围。用户决定由 `storyboard-director` 记录，明确要求导出时才交总控办理。
