# N2D-P12-M01｜视频模型能力配置与全能素材参考

## 专业方法

本技能只维护一套模型中立的专业语义正文；Seedance 2.5 与 HappyWan 共用九标题内容、事实和素材职责。模型适配只在已确认登记的能力内处理素材数量、引用别名、可选符号与容量，不另写一份模型专属的剧本文法，也不以适配为由改变导演事实。

以已确认的分镜、生成目标和模型能力为输入，按生成段组织文字指令与必要的图片、视频、音频参考。每份素材承担明确的身份、空间、动作、运镜或声音职责。多主体、多场景、多镜头以及视频修改、延续等需求按实际导演设计组织。

## 能力配置

有制作项目时必须通过 storyboard-director 的 `task --config FILE` 读取当前项目已有视频模型引用；独立任务可传 `context.model_adapter`。生成段通过 `compile video`、`video-check` 的同一项目配置和工作线继承，或在独立输入中显式提供 `segment.model_key`。项目配置契约见 `storyboard-director/references/p0-production-contract.md#N2D-VIDEO-MODEL-REFERENCE`，命令见 `storyboard-director/references/production-cli.md#N2D-VIDEO-MODEL-CLI`。显式引用与项目引用一致时保留各来源，冲突即停止该次模型解析，不能自动换模型。

从 task 返回的 adapter_selection.capabilities 读取统一模型注册记录中的模型及版本、reference_types、max_reference_counts、max_duration_seconds、max_total_references、max_text_characters 及字段证据。registered 表示存在对应注册记录，不等于全部字段已确认；unspecified 表示没有引用，unregistered 表示有引用但没有对应记录。模型未确认或未注册时 task 必须返回 NEEDS_DECISION，先让用户确认并登记；未知能力不猜测，不得按模型登记顺序代选。新增能力事实必须有对应证据并维护在统一注册表，不复制进项目配置。

## 需求匹配

开始视频任务时从已确认分镜、生成目标和现有素材方案提取实际需求：单次计划生成时长、明确需要的参考类型、各媒体参考数量与综合数量、正文预计字符数。已知需求必须通过 task 的 context.video_requirements 传入（字段见 `storyboard-director/references/production-cli.md#N2D-VIDEO-MODEL-CLI`），不要求为读取能力先创建生成段；仅有部分事实时只提交该部分。需求缺失、未知、明确为零必须区分；引用数量按本段计划上传的媒体计数，不按正文重复提及次数计算；文字参考不占图片、视频或音频槽。任务字符数为估算/申报值，编译后按完整正文实际字符计数，计划时长不是实测生成时长。

读取 capacity_match.checks，逐项核对 field、requirement、requirement_source、limit、evidence_status、evidence、status 与 reason。satisfied 仅表示满足登记能力值，不是媒体效果或厂商能力实测；exceeded / unsupported 为明确硬约束不足，unknown 为已知需求缺少可用能力，not_evaluated 为需求或前置检查未完成，not_applicable 为明确无该类型的参考需求。总匹配状态 unmet / unknown / partial / not_evaluated 均不得称为完整满足，也不得编译或交付可投喂正文；只有逐项 satisfied 才可放行。模型缺失时按 task 的 NEEDS_DECISION 先向用户确认，不自动选择。对影响实际任务的不足说明具体超限字段及依据，保留已有模型引用，不自动切换、不改变剧本或导演事实。后续编译与审查必须使用同一硬约束匹配规则，按实际段计划与已展开正文重新核验，不能拿任务估算代替最终检查。

### N2D-P12-TPL-MODEL｜模型能力记录字段
模型标识及版本｜参考类型｜各类型数量上限｜单次生成时长上限｜综合参考数量上限｜文本字符上限｜能力依据及核验日期｜待确认项。

## 能力应用

- N2D-P12-M02 根据叙事节拍、动作及对白预算和单次生成时长上限规划生成段。
- N2D-P12-M03 根据参考职责、支持类型及数量上限选择素材，按实际平台引用语法组织接线。
- N2D-P12-M05 根据生成段及接线计划编写完整视频提示词。
- N2D-P12-M08 依据同一模型能力记录核对生成时长、参考容量及提示词质量。

容量是可用上限，实际使用量由创作需求决定。

## 既定模型内的调整与复核

对 capacity_match 中的每个 exceeded / unsupported，先定位原生成段或任务需求、具体字段、登记上限及证据，再判断能够保留创作事实的调整路径。下表仅指定必读的责任方法及处理边界，不是机械转换指令；多个不足同时存在时联合处理。

|已知不足|必须读取的责任方法|调整方向|
|---|---|---|
|单次生成时长超限|N2D-P12-M02|按实际动作结果、语义、叙事节拍与剪辑意图重组生成段及时间分配；先确认内容预算，不能只把计划毫秒数改小。|
|参考类型不支持|N2D-P12-M03|按必要参考职责核对现有支持的媒介能否确实承担相同控制；无等效依据时保留不足，不假装文字能替代必需媒体。|
|分类型数量或综合数量超限|`shot-prompt-design/references/reference-asset-mapping.md#N2D-P12-M03`|去除可证明冗余的槽位、合并职责兼容的参考；保留身份、空间、动作、声音等必要约束；需要重组生成段时再完整读取 `shot-prompt-design/references/generation-segment-planning.md#N2D-P12-M02`。|
|实际或预计正文字符数超限|`shot-prompt-design/references/video-prompt-template.md#N2D-P12-M05`|删去管理话术和无意义重复，保持九标题完整及获准对白/导演信息；仍超限且能按事实分段时再读取 `shot-prompt-design/references/generation-segment-planning.md#N2D-P12-M02`。|

所有已知不足必须同时读取 `shot-prompt-design/references/prompt-quality-review.md#N2D-P12-M08`；`shot-prompt-design` task 按实际匹配行补装配上表资源及 `shot-prompt-design/references/model-adapters.md#N2D-P12-M01`、`shot-prompt-design/references/prompt-quality-review.md#N2D-P12-M08`，包括初次任务判断未识别、但匹配后已出现的不足。仅装配资源，不自动执行其他任务，不改变显式上下文、模型或源输入。若 compile video 或 video-check 首次揭示实际生成段/正文不足，亦须依据该次报告在修改前完整读取对应方法（通过 task 或已注册 resource），保留实际报告中的需求来源，不能用先前估算掩盖超限。unknown 只说明现有证据不足，必读本模块、记录设计假设及待核项，但不得编译或交付可投喂正文；not_evaluated 表示需求或前置检查缺失，须补齐已知事实并复核，不能当作满足。

调整只在`shot-prompt-design`职责内完成；若不能保留必要参考职责、导演设计、动作/对白时间或其他获准事实，明确尚不能解决的字段、原需求、限制、尝试过的处理及仍不足的原因。按本技能上游专业回退与原任务恢复规则处理事实源问题；缺少模型确认或模型引用冲突时必须向用户确认/取得决定，不得从注册表自行代选。未获授权不改上游，不假设存在其他可用模型。

以原方案的真实版本/生成段或任务定位、capacity_match 的不足及证据作为修订依据，沿现有产物记录和版本机制记录实际调整及其理由；不另建能力事实副本或进度台账。调整计划后用同一模型引用重新提交实际已知 video_requirements；对每个受影响生成段再运行 compile video 和 video-check，核对实际字符数、已知容量、源Ref、素材职责、时间域及受影响段缝。检查报告和修订理由置于正文外，不把任务估算或一次匹配当实际复核。已知不足未消除时不交付超限正文；unknown、partial 或 not_evaluated 一律保留未决/未评估，不得编译或交付可投喂正文，也不得称为容量通过。最终按 N2D-P12-M08 复验实际影响范围。

## I02 九标题正文字符与模型表达

`shot-prompt-design` 的最终投喂正文是 N2D-P12-M05 的唯一九标题结构（画幅风格 + STYLE + 场景资产 + 核心人物 + PERFORMANCE + 站位声明 + 时间轴分镜 + 音效 + 强制禁止项）。容量核验按整段实际展开的九标题正文字符数进行，不按 JSON 大小、字段值数量或摘要长度。已确认 Seedance 2.5 的 max_text_characters=15000；达到上限时按本模块“既定模型内的调整与复核”先收敛重复并保留九标题、原对白与导演决定；仍需删必要内容时按 N2D-P12-M02 评估生成段重组。不得机械截断、伪造未确认能力或擅自换模型。画幅风格栏对 Seedance 2.5 写 model=seedance-2.5。

图像参考的稳定图号来自 `visual-asset-prompt-design` inventory 的既有固定图号；投喂正文用同号别名 `@图片N` 引用，中文名和用途在同一句写清，不按分段或上传顺序重编号。别名不是已上传证明；平台实际槽位只在有真实媒体并核实后按接线单记录 actual_slot，不得把工作线图号当上传槽位或虚构挂载证据。只使用已确认或已登记的参考类型与数量；未确认能力保持 unknown。

视频延长：Seedance 2.5 与 HappyWan 都支持向前／向后延长（HappyWan 另有双向及视频补齐）；差异主要在参考素材的引用方式及声音、文字可选记号，不是有无延长功能。按实际入口的时长、方向、素材职责与输出规则核对，详见 docs/model-guides/README.md。

## 模型声音表达（可选记号）

依据 Seedance-2.5 指南 §1.3 与 HappyWan 指南 §5.6.1.1–2：自然语言表达清楚即可，不为套符号增加声音、音乐或字幕；不得因未使用推荐符号、缺少固定动词或动作关键词判失败。以下只是同一声音事件的表达建议，不是事件身份或归属的依据。

| 模型 | 台词 | 音效 | 其他建议 |
|---|---|---|---|
| Seedance-2.5 | `{原文}` | `<音效>` | 音乐 `（音乐）`，字幕 `【文字】` |
| HappyWan | `「原文」` | `{音效}` | 非语言发声可用 `<抽泣>`，如 `「<抽泣>原文」`；字幕用双引号并说明位置 |

同一拍三种等价表达（实际只选一种）：

```text
1–2.2s 林晚伸手去拉周砚，急声对他喊：等等我！
1–2.2s 林晚伸手去拉周砚，急声对他喊：{等等我！}
1–2.2s 林晚伸手去拉周砚，急声对他喊：「等等我！」
```

按需说明声源远近、起落、遮蔽与人声优先级。控制指令不是朗读内容；原文中的引号、括号或字段字样与特殊符号冲突时保留原文，改用自然语言。不得从括号形状推定事件类型，也不得把上段示例的括号语法移植为固定规则。
