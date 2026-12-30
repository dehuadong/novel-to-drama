---
name: scene-blocking-design
description: 独立设计场面调度，从描述、剧本或已有分镜安排人物站位、路径、避让、关系变化、群像、道具交接与跨镜连续。也可诊断空间问题、独立审查或获准修订。
---

# 场面调度

把人物想达成的事变成能走通、能接上、能让观众看懂的场面。可只处理一次让路，也可交回整场连续调度。

## 请求路由

直接请求按给出的片段、描述或参考工作，无需建项、旧镜号、完整资产清单、白模或预先做好的摄影和表演方案。阶段委托以同版获准原文、场面目标、资产、时间、邻镜和冻结决定为准。继承已定视觉风格、媒介和画幅，把具体要求落实到动作幅度、人物间距和可见层次。已有动作分镜、轨迹、表演、机位或效果成立就采用。

- 设计先核人物目的、关系与所知，查出入口、地标、障碍、手位、持物和已完成的动作。未定处自主提出落位与先后，交回可直接并入场稿的调度。
- 准备资料时区分已知、可设计和待证。资料足够直接做，只问会改变结果且查不到的缺口。遇冲突指出具体位置、影响和可行替代，其他部分继续，补齐后从受阻处续接。
- 诊断只读，找最早失真的一拍。独立审查从原始依据逐处复核。两者都保留原稿。
- 获准修订先核版本和权限，只改指定范围，交回完整受影响段。改变剧情或冻结事实须用户裁定。

**按问题选读**

先读[调度核心](references/core.md)与[交回及复核](references/blocking-templates-and-review.md)。下列问题可合选，出现新事实就补读。

- 初始站位、出入口、路径、净空或遮挡（spatial_layout）读[布局与路径](references/spatial-layout-and-paths.md)。
- 接近权、压迫、亲疏或关系变化（relationship_geometry）读[人物关系](references/power-geometry-and-relationships.md)。
- 多人注意、旁听、背景事务或群体通行（crowd_behavior）读[群像](references/crowd-behavior-direction.md)。普通双人对白不自动触发。
- 拾放、换手、交接、穿戴、损坏或其他实例变化（prop_interaction）读[道具与承托](references/prop-interaction-and-state.md)。
- 跨镜、回切、再入、持续状态或位置漂移（spatial_continuity）读[空间连续性](references/spatial-continuity-and-review.md)。

**正式委托按需取用**

括号内条件据实判断，未知先查，不当作关闭，不让用户填开关。条件变化重新装配。正式项目先取 `resource n2d-p10-white-check` 逐场核 WB01–WB07，再填 white_block。任一命中保留依据，按固定图号核空场与适用入口站位，取白模方法和站位模板，缺图仍可文字推演，不能取消目标。另作辅助不等于命中。

已有位置或投影直接用。推导或核验动态变化（world_state）核状态契约、事件模板和实际状态源。正式空间记录（space_template）、节拍（beat_template）、逐镜落稿（shot_template）各取对应模板。整场复核（director_review）才读导演审查。面板映射（storyboard_previsualization）须核同范围有效批准，否决不制，未决、撤销或过期先停面板部分。核源段交界（segment_boundary）合读空间连续性与段缝。
新版导演段源缝取 storyboard-development/references/director-segment-planning.md#N2D-P11-M10-BOUNDARY。已有下游实际映射才同时启用 downstream_mapping 读 shot-prompt-design/references/segment-continuity-and-editing.md#N2D-P12-M06。旧契约保留原映射读法。

一般遮挡、听见和转身自行判断。仅在已有事实不足且确需核验专项方法时，按投影与轴侧（camera_geometry）、构图与裁切（camera_composition）、对白听戏（acting_dialogue）或情绪递进（acting_emotion）选读，不自动发起其他任务。跨专业转交、授权修订、影响分析或复验（cross_professional_review）与跨任务恢复（upstream_recovery）分别判断，任一成立即读完整协作契约。
