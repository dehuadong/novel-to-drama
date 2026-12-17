<!-- N2D-P12-M01 -->

# 视频模型能力配置与全能素材参考

## 专业方法

以已确认的分镜、生成目标和模型能力为输入，按生成段组织文字指令与必要的图片、视频、音频参考。每份素材承担明确的身份、空间、动作、运镜或声音职责。多主体、多场景、多镜头以及视频修改、延续等需求按实际导演设计组织。

## 能力配置

有制作项目时必须通过 storyboard-director 的 `task --config FILE` 读取当前项目已有视频模型引用；独立任务可传 `context.model_adapter`。生成段通过 `compile video`、`video-check` 的同一项目配置和工作线继承，或在独立输入中显式提供 `segment.model_key`。项目配置契约见 `storyboard-director/references/p0-production-contract.md#N2D-VIDEO-MODEL-REFERENCE`，命令见 `storyboard-director/references/production-cli.md#N2D-VIDEO-MODEL-CLI`。显式引用与项目引用一致时保留各来源，冲突即停止该次模型解析，不能自动换模型。

从 task 返回的 adapter_selection.capabilities 读取统一模型注册记录中的模型及版本、reference_types、max_reference_counts、max_duration_seconds、max_total_references、max_text_characters 及字段证据。registered 表示存在对应注册记录，不等于全部字段已确认；unspecified 表示没有引用，unregistered 表示有引用但没有对应记录。未知能力不猜测，不能仅凭模型登记顺序选择模型，也不生成用户模型选型问卷。新增能力事实必须有对应证据并维护在统一注册表，不复制进项目配置。

## 需求匹配

开始视频任务时从已确认分镜、生成目标和现有素材方案提取实际需求：单次计划生成时长、明确需要的参考类型、各媒体参考数量与综合数量、正文预计字符数。已知需求必须通过 task 的 context.video_requirements 传入（字段见 `storyboard-director/references/production-cli.md#N2D-VIDEO-MODEL-CLI`），不要求为读取能力先创建生成段；仅有部分事实时只提交该部分。需求缺失、未知、明确为零必须区分；引用数量按本段计划上传的媒体计数，不按正文重复提及次数计算；文字参考不占图片、视频或音频槽。任务字符数为估算/申报值，编译后按完整正文实际字符计数，计划时长不是实测生成时长。

读取 capacity_match.checks，逐项核对 field、requirement、requirement_source、limit、evidence_status、evidence、status 与 reason。satisfied 仅表示满足登记能力值，不是媒体效果或厂商能力实测；exceeded / unsupported 为明确硬约束不足，unknown 为已知需求缺少可用能力，not_evaluated 为需求或前置检查未完成，not_applicable 为明确无该类型的参考需求。总匹配状态 unmet / unknown / partial / not_evaluated 均不得称为完整满足；不因未知生成模型候选或常规选型问题。对影响实际任务的不足说明具体超限字段及依据，保留已有模型引用，不自动切换、不改变剧本或导演事实。后续编译与审查必须使用同一硬约束匹配规则，按实际段计划与已展开正文重新核验，不能拿任务估算代替最终检查。

<!-- N2D-P12-TPL-MODEL -->
模型标识及版本｜参考类型｜各类型数量上限｜单次生成时长上限｜综合参考数量上限｜文本字符上限｜能力依据及核验日期｜待确认项。

## 能力应用

- N2D-P12-M02 根据叙事节拍、动作及对白预算和单次生成时长上限规划生成段。
- N2D-P12-M03 根据参考职责、支持类型及数量上限选择素材，按实际平台引用语法组织接线。
- N2D-P12-M05 根据生成段及接线计划编写完整视频提示词。
- N2D-P12-M08 依据同一模型能力记录核对生成时长、参考容量及提示词质量。

容量是可用上限，实际使用量由创作需求决定。超出容量时优化参考组合或按动作、语义及剪辑边界调整生成段。能力尚未确认时记录设计假设，继续文字设计，容量核验标记 PARTIAL。
