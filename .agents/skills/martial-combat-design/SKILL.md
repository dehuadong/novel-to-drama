---
name: martial-combat-design
description: 为获准剧本中的武侠身法、兵器表现、招式风格、动作编排、多人交锋及武侠动作摄影提供影视化设计、诊断、修订和专业审查；适用于物理武侠动作与角色武学风格，不负责普通写实动作机制、超自然术法或现实兵器操作教学。
---

# P11 武侠动作专业技能

<!-- N2D-ENTRY-P11-MARTIAL -->

本技能是纵向 P11 下的横向独立专业入口，不是新的纵向阶段。用户可直接指定武侠打戏、身法、兵器、招式、动作风格、群战或武侠动作镜头进入；不要求先完成P11整场T01—T05。题材名称本身不决定调用：只要场面机制属于物理武侠动作即可使用，超自然机制另由FANTASY处理。

## 任务入口

- **设计｜`N2D-P11-MARTIAL-T01`**：依据正式剧情、人物能力、武学设定、兵器资产和环境设计武侠动作构思、动作节拍、招式/风格、多人组织及摄影意图。
- **诊改｜`N2D-P11-MARTIAL-T02`**：诊断动作目的与因果、身法/兵器表现、连续性、节奏失衡、动作摄影或角色风格漂移。
- **审查｜`N2D-P11-MARTIAL-T03`**：按武侠专业方法审查剧情依据、动作可读性、角色差异、节奏护栏、状态连续、摄影与职责边界。

## 专业资源与强制阅读

以下路径相对本技能目录。所有武侠动作设计、诊断、修订和审查必须读取核心；交付及审查必须读取模板资源。实际对象触发对应专业扩展。

| 专业对象/任务条件 | 必须完整读取 |
|---|---|
| 任何武侠动作构思、诊断、修订或审查 | `references/core.md`（`N2D-P11-MARTIAL-M01`）及共享动作构思/负载资源（涉及动作因果、节奏或负载时） |
| 身法、兵器表现、动作编排、动作短语、连续性或结果表达 | `references/movement-and-weapon-choreography.md`（`N2D-P11-MARTIAL-M02`） |
| 武侠动作摄影、视觉高潮、冲击表现或摄影瑕疵诊断 | `references/camera-and-impact.md`（`N2D-P11-MARTIAL-M03`）；涉及摄影几何、光学或运镜时同时调用 `../cinematography-design/SKILL.md` 对应方法 |
| 招式、角色武学风格、兵器或场景视觉预设 | 先完整读取 `references/moves-and-presets/index.md`（`N2D-P11-MARTIAL-M04`），再按索引读取 `references/moves-and-presets/character-martial-styles.md`、`references/moves-and-presets/scene-and-visual-style-presets.md`及明确对应资源 |
| 多人交锋、群战、主行动线、群体焦点或跨段多人连续 | `references/group-action.md`（`N2D-P11-MARTIAL-M05`）；空间/群像分配同时调用 `../scene-blocking-design/SKILL.md` |
| 所有交付、诊改、专业审查、授权修订及复验 | `references/templates-and-review.md`（`N2D-P11-MARTIAL-M06`） |
| 涉及人物/兵器/道具动态状态、持有、位置、伤损或跨镜连续 | `../storyboard-development/references/shared/world-state-contract.md`、`N2D-P11-M07`、`N2D-P11-TPL-STATE`及实际状态源 |
| 复杂动作构思、因果或负载 | `../storyboard-development/references/shared/combat-construction-and-load.md`及对应P11动作模板 |
| 跨专业返修、授权、影响分析和原任务恢复 | `../storyboard-development/references/shared/professional-review-contract.md` |

## 机制分流、输入与职责边界

按实际动作机制分流：普通写实身体动作归REAL；武侠物理身法/兵器表现归MARTIAL；术法、法宝超自然机制归FANTASY。混合场面按真实镜头/动作任务协作。输入核对正式剧本、人物能力、武学/兵器设定、P10资产、P11场镜与状态、导演决定和授权范围。不得从角色姓名、服饰、兵器外观或题材标签推断未确认能力、伤害或剧情结果。

输出沿用既有P11动作、节拍、镜头、状态和预演模板；不新建招式状态账，不复制完整专业库到提示词。招式/风格索引只供专业选择，不是固定动作清单。

纯诊断/审查不写回；授权修订只修改MARTIAL责任源。正式动态状态由N2D-P11-M07责任方确认写回；按既有版本与 `project affected` 分析影响、复验并恢复原任务。剧情结果、胜负、伤损或角色能力不明确时提交用户裁定。所有内容限于虚构影视表达，不提供现实兵器操作、攻击步骤或训练教程。
