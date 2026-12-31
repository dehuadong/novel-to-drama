# P10—P14 制作阶段核验规范

本规范定义 `visual-asset-prompt-design`—`ai-production-prompt-development` 制作阶段状态与内容审查要求。

核验当前登记实物、引用版本、必读方法和有效授权。旧任务的字符额度不参与验收，缺原始依据仍须补证。每集独立核对范围、入口、站位、相位与相邻承接。同次检查内，仅在图像正文、图号、修订、依赖、方法、条件及授权一致时共用正文核验。存在分集覆盖、变体或依据不明时分开检查。归并结果仍须能逐集定位，不能代替专业复核或用户签收。

## 状态

阶段状态：pending、in_progress、blocked、ready_for_review、accepted。
内容审查状态：not_started、in_review、changes_requested、accepted。
项目辅助核验只有在实际执行时记录；未运行无需补造结果。机械检查通过不等于内容审查通过或用户验收。

## P0-B 与 P10 输入门槛

`visual-asset-prompt-design` 入口要求 storyboard-director 的 P0-B 已确认：
- 用户明确指定的可读取剧本文件路径；
- 非空修订/版本标识及适用范围；
- 用户授权的制作范围与规格；
- 外部文件的只读属性。

制作剧本输入必须由用户明确指定可读路径、修订/版本标识和适用范围，并登记为只读输入。

## 阶段内容审查

新版按工作线与单元独立核销。P11 核源镜、同版人工预演和所选专项、全场复核及 N2D-P11-T06 导演段，不取模型和 P12 文件。P12 先验已通过的导演段、声线和用户确认，再复算全部执行区间并核生产页、正文与终稿预演。P13 从实际执行段镜行核说话者、同步声与后期窗，技术细分不增切点或声桥。P14 从已批镜序正查、从终稿及声音逆查到同一源时窗，核所有页、图号与跨集边。区分必需结构化桥与合法无桥。计划、看图、实挂、媒体实测、用户签收分列，缺证不代签。

| 阶段 | 内容审查重点 |
|---|---|
| P10 | 剧本资产覆盖、身份/年龄/造型变体、可执行视觉描述、空间/道具/特效一致性 |
| P11 | 逐镜映射获准剧本；导演节拍、空间/站位/轴线、可见表演、摄影/运镜、按实际委托核动作分镜或独立效果、镜级状态增量、道具原子交接；故事板/预演面板用途映射；跨场状态继承/重置有据；时长仅为预算 |
| P12 | 镜/相位与状态引用完整；资产逻辑槽、表示和素材职责清楚；生成段、按 `shot-prompt-design` 的 N2D-P12-M05 核视频正文、跨段连续性及段内声画同步 |
| P13 | 角色声音基准、逐句配音、环境/动作声、音乐、剪辑/声桥/静默及声画预算；不重复维护 P12 原对白和生成内声音事实 |
| P14 | 范围覆盖、跨阶段连续性、引用展开、全量冲突审查、可维护源稿与独立执行稿；复用 P12 的唯一质量审查规则 |

检查当前工作线时，按启用阶段、登记清单和场次单元映射核齐文件。P10 核清单、风格、实际类别、条件白模及逐目标图号；P11 逐场核分镜；P12 写稿期只核当期对象。终稿后按 shot-prompt-design/references/storyboard-previsualization.md#N2D-P12-M04 逐单元核视频、接线、应交预演及逐段豁免，独审不改稿；P13 核声线与各单元声音；P14 按交付布局核清单和复核文件。声线可先行登记供 P12 读取。缺单元声音时可继续制作，不能报 P13 齐备。

阶段提交复用相同清单。文件齐备后仍须重算已启用上游、核实际内容并取得相应用户决定。P14 终审必读 `ai-production-prompt-development` 的 `prompt-assembly-and-review.md` 第 8 节，逐项回看冻结源稿与证据；登记方式见 `production-cli.md`。未决项回责任源，更新版本后回原工作线和单元复验。不得用包编译成功或状态自述代替签收。

## 事实源与回退

`visual-asset-prompt-design`维护静态视觉资产身份及计划素材事实；`storyboard-development`维护导演节拍、动态空间/表演/动作及世界状态；`shot-prompt-design`维护生成段、视频正文、跨段剪辑状态和段内声画同步；`audio-editing-design`维护独立后期声音/剪辑设计；`ai-production-prompt-development`负责汇总、展开与终审，不覆盖上游专业事实源。

发现上游设计错误时，返回对应责任技能修正，再按真实引用关系复核受影响的下游产物。局部修订不自动触发整阶段重做。剧本内容疑点提交用户裁定；本总控不修改只读剧本。

## CI 与媒体生成边界

CI只用于技能包、开发脚本、测试和工作流维护。`visual-asset-prompt-design`—`ai-production-prompt-development`创作内容不接入CI；手动辅助核验不是阶段门禁。交付为文字提示词、参考素材规划和必要的展开稿，不要求实际生图、生视频、配音或成片测试。

手动辅助核验：`production.py check` 是命令入口；将 `<SKILLS_DIR>` 替换为实际技能集合目录后，使用 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" check --config FILE --phase PHASE [--workline LINE]`；CI 未运行也不构成阶段阻塞。

## 局部凭证及原任务复验

按初始化契约登记批次决定。用 `recover --config FILE` 核对 result.batches 中 valid 的工作线、阶段、凭证与集号，以及 invalid 的退回原因。无批次凭证的旧项目保持原入口。检查逐集实物与只读依赖版本，重新运行原阶段门。剧本、范围、上游签收或依赖失效时，回到原责任任务补证并按原范围复验。两张单集凭证不证明其间接缝。没有同版上游依据时只作在制诊断，不正式放行。

从已授权原任务用 project handoff 交回。批次项目用 scope_id 指向原任务的制作授权。给出 original_task、unit、completed_boundary、source_task 及明确的 upstream_authorized。定声线交 N2D-P13-T01，另给 speaker_id，核对同版剧本、唯一基准声线及说明和锁的实物位置。入口站位交 N2D-P10-T04，沿用原镜、入口出现位置与站位检查。已经接受的范围须先获用户重开决定。

原任务暂停期间保留 recovery_id。核实补件完成并复查受影响范围后，按原工作线用 `project resume --config FILE --workline WL --id ID --upstream-complete --impact-reviewed` 返回。核对 resume_locator 和 next_check，回原发言或入口逐项复验，不能将返回动作登记成阶段接受。
