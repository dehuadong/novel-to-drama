# P10—P14 制作阶段核验规范

本规范定义 `visual-asset-prompt-design`—`ai-production-prompt-development` 制作阶段状态与内容审查要求。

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

| 阶段 | 内容审查重点 |
|---|---|
| P10 | 剧本资产覆盖、身份/年龄/造型变体、可执行视觉描述、空间/道具/特效一致性 |
| P11 | 逐镜映射获准剧本；导演节拍、空间/站位/轴线、可见表演、摄影/运镜、遇写实动作、武打或术法时必读对应动作包方法、镜级状态增量、道具原子交接；故事板/预演面板用途映射；跨场状态继承/重置有据；时长仅为预算 |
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
