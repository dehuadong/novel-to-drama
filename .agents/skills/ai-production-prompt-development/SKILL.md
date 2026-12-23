---
name: ai-production-prompt-development
description: 对P10—P13制作提示词进行全范围覆盖、跨阶段连续性、只读提取、导演与声画质检及交付验收（P14）。适用于制作提示词全量审查、跨阶段问题定位、局部或全量回归检查、核对源稿与独立执行稿。提交候选结论，由用户签收；发现专业源设计错误时退回对应P10/P11/P12/P13技能修正，不替代上游创作决策。
---

# N2D-ENTRY-P14｜AI影视制作提示词审查与验收

已建档的制作任务开工及交接前必读 `storyboard-director/references/production-cli.md#N2D-TASK-DELIVERY-AUDIT`。先按实际条件估算与列应交对象，登记后逐项核实；缺项回补后回原任务复验。


`visual-asset-prompt-design`—`audio-editing-design`分别调用视觉资产、故事板导演、镜头生成提示词和声音剪辑技能。`visual-asset-prompt-design`以P0-B确认的可用只读剧本、实际范围、制作规格及授权为输入；后续阶段消费各自实际需要且已验收的上游成果。只生产文字、参考素材规划和只读提取的执行内容，不实际生成媒体，不擅自修改正式剧本。

## 制作域跨阶段任务分流

`ai-production-prompt-development`负责`visual-asset-prompt-design`—`audio-editing-design`产物的覆盖、连续性、冲突与交付总审，不是上游专业设计的替代执行方。用户在`ai-production-prompt-development`或其他制作阶段要求修改人物/场景/道具资产时，回到 `visual-asset-prompt-design`；修改导演节拍、站位、表演、动作或镜头时，回到 `storyboard-development`；修改生成段、时间轴或素材接线时，调用 `shot-prompt-design`；修改独立配音、音效、音乐或声桥时，调用 `audio-editing-design`。读取对应任务锚点和完整模块后，先修专业来源，再复核受影响的`storyboard-development`/`shot-prompt-design`/`audio-editing-design`引用及本技能相关审查项。全局制作阶段路由与跨阶段任务对象路由由 `storyboard-director` 负责；本技能不另建第二套路由表。

**自然语言修改入口：从结果描述回源。** 用户说“第三段提示词不连贯、人物衣着前后不一、声音对不上”时，先定位实际交付、段镜、源版本和责任事实，判断是 `visual-asset-prompt-design`/`storyboard-development` 及对应横向专业/`shot-prompt-design`/`audio-editing-design` 源错误，还是 `ai-production-prompt-development` 的覆盖、引用或回归遗漏；先从责任技能完整方法修正源，再只复核受影响的交付与审查项，不能由 `ai-production-prompt-development` 直接改上游。只做审查或“为什么”不写回；证据不足标注未验证，必要澄清只问可识别对象、范围或保留项。


### N2D-P14-T01｜全范围内容与目标覆盖

开工和签收前必读 storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT 与本包 N2D-P14-M01。用 project context 列原稿义务，漏项回补后重跑本阶段 check 及受影响下游。

六节导航只链接实物，不重写生产正文。从获准剧本、启用阶段和当前单元的实际登记列出应交对象，再反查交付清单。逐项核人物、事件、对白、动作、场景、道具、特效和声音，不能用文件首条或清单总数代替。

### N2D-P14-T02｜跨阶段连续性审查

必读 N2D-P14-M02 指定的场稿、段界及声音剪辑方法。读取 `visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE`（N2D-STYLE-TRANSLATE），核对已确认风格基准与实际变更范围。检查人物视觉身份、造型、场景空间、站位、动作、道具、光线和声音的连续性。调用 `ai-production-prompt-development/references/prompt-assembly-and-review.md#N2D-P14-M02`。 跨镜、跨场、跨集和跨生成段的成对复核按 `ai-production-prompt-development/references/prompt-assembly-and-review.md#N2D-P14-M02`：用 `continuity_review.ordered_nodes` 的批准顺序和 `pairs` 的逐对记录，合并同一边界的证据；`judgment` 仅由专业复核给出，文字有歧义时保持 `needs_review` 或 `not_verified`，不以合法性检查冒充内容通过。

### N2D-P14-T03｜执行块只读提取与接线核验

按实际对象必读 N2D-P14-M03 指定的图像、视频或声音方法，只读提取同版独立块，缺内容退回原作者；不得残留“同上”“见前文”、未解析占位符或仅供内部识别的缩写。调用 N2D-P14-M03。 独立执行稿必须复核实际展开后的正文，不得用源稿审核或结构编译通过代替：遮住源稿只读正文，复述首帧、动作、持物、声源和末态，再与记录逐镜对照查漏增；不得残留 P10—P14 阶段编号、任务号、字段名、工作线或“按既定设计”“按P11”等流程转指，合法来源原文中的同形字样原样保留。转译问题回责任源修订，重验受影响段和最终执行稿。

### N2D-P14-T04｜冲突与全量质量审查

必读 N2D-P14-M04 及其中的导演、生产板、预演和声音方法。复用 `shot-prompt-design/references/video-prompt-template.md#N2D-P12-M05`；视频提示词审查按 `shot-prompt-design/references/model-adapters.md#N2D-P12-M01` 的统一模型引用契约，通过 task --config 继承当前制作项目模型，独立任务可显式提供 context.model_adapter。核对已有生成段的明确引用与项目是否一致，并读取统一能力配置；未指定或未注册时不推断能力。

按 N2D-STYLE-TRANSLATE（`visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE`）检查视觉记录的基准缺失、冲突及独立范围依据。检查不同提示词之间是否互相冲突，特别是场景母版是否无人、人物提示词是否混入剧情身份、视频提示词是否引入未经`storyboard-development`设计及`shot-prompt-design`生成段规划确认的切镜或机位变化（合法单镜、多镜及镜内相位拆分均可通过）、光线是否有来源、参考素材职责是否清楚。复用 N2D-P12-M08 的唯一质量审查规则，调用 N2D-P14-M04；不得复制第二套质量控制器。

对白与声画同步须逐拍复核：对照 `storyboard-development` 镜头/台词依据、实际编译的 `shot-prompt-design` 正文和 `audio-editing-design` 声音事件归属，逐拍核对说话人、对象、原文、时段与动作相位、听者反应、停顿、主次及声源；在审查记录中写明实际文件、段镜、时段与判断依据。文本检查通过不代表已验证成片同步。

### N2D-P14-T05｜证据复验与用户签收

按 N2D-STYLE-TRANSLATE（`visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE`）核对交付风格证据，机械匹配不等于专业验收。必读 N2D-P14-M05 第8节，按六节导航逐块回读，在九项中分别核记录、摘录与事实。专业依据允许同义表述，事实冲突须退回责任源，补证后回本项复查关联边及用户决定。核可维护源稿和独立执行稿，只交候选结论和可导出范围。未要求导出不合册；用户决定由 storyboard-director 记录。沿用覆盖复核结果，逐目标核对冻结来源、独立提取结果与未决项，完成文本审查后提交用户验收。

## 模块导航

- N2D-P14-M01：references/prompt-assembly-and-review.md，正式剧本与全范围覆盖。
- N2D-P14-M02：references/prompt-assembly-and-review.md，人物/空间/状态及跨阶段连续性。
- N2D-P14-M03：references/prompt-assembly-and-review.md，实际投喂块只读提取与独立复制。
- N2D-P14-M04：references/prompt-assembly-and-review.md，提示词冲突、声画与全量终审；复用 N2D-P12-M08。
- N2D-P14-M05：references/prompt-assembly-and-review.md，可维护源稿、独立执行稿及交付验收。

终审遵守 `references/prompt-assembly-and-review.md`。

视频提示词按 N2D-P12-M05 审查；同时依据实际模型能力配置核对参考容量及生成时长。

验收只覆盖文本准确性、完整性、一致性和可执行性；不声称实际生图、生视频、配音、混音或成片验证通过。创作阶段不运行CI；技能开发测试与作品创作验收分开。发现剧本事实问题须提交用户裁定。

## 正式产物归档

Schema 2 固定路径：P14-delivery/<WL>/delivery.md 与 review.md；对应 records/<WL>/P14/ 同名 JSON。多集启用 `inventory.scene_unit_map` 时，交付和审查均按 UNIT 放在 `P14-delivery/<WL>/<UNIT>/delivery.md`、`review.md`，对应 `records/<WL>/P14/<UNIT>/` 同名 JSON，manifest 的 `unit_ids` 恰为该单元。 按 storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT 一一配对登记，不内嵌机器 JSON 或建立第二套产物目录。delivery.md 固定六节（覆盖范围、`visual-asset-prompt-design` 资产与风格、`storyboard-development` 导演分镜、`shot-prompt-design` 视频/接线/预演、`audio-editing-design` 声音、实际缺失/未验证项）；review.md 固定（逐项验收结果、问题与责任源、用户验收待确认状态），逐条对应 DLV-01—09 并给实际冻结文件/定位证据。终审只引用冻结的人读源稿，不复制第二份正文；真实 Agent 未运行不得冒充，最终交付验收的两组真实自然语言端到端必须真实完成。

## 正式产物文档头

`ai-production-prompt-development` 正式交付 Markdown 按 `storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT`「制作产物文档头（人读）」及 `ai-production-prompt-development` 对应行写：权威源列实际采用的审查/汇编方法、完整任务 ID 与 Markdown 标题标识；delivery/review 写覆盖范围与冻结版本、被审对象、机械/专业语义/真实媒体证据边界及未决事项。不能把机械通过写成专业验收或媒体验证。
