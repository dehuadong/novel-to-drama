# P1—P9 剧本开发阶段与验收索引

本文件仅属于 drama-director。

| 阶段 | 责任技能 | 入口 | 任务范围 | 核心退出条件 |
|---|---|---|---|---|
| P1 | original-work-research | N2D-ENTRY-P1 | N2D-P1-T01—T06 | 完整、忠实、可读正文，经内容审查及用户验收冻结 |
| P2 | original-work-research | N2D-ENTRY-P2 | N2D-P2-T01—T04 | 整体结构、人物、事件及特色可解释，研究范围透明 |
| P3 | story-mining | N2D-ENTRY-P3 | N2D-P3-T01—T04 | 故事边界、原著位置、主支线和跨章关系明确 |
| P4 | story-mining | N2D-ENTRY-P4 | N2D-P4-T01—T05 | 每个故事事件链完整，事实/异文/推断/空白区分 |
| P5 | drama-adaptation-development | N2D-ENTRY-P5 | N2D-P5-T00—T07 | 改编依据、边界、结构、风险和创作新增明确 |
| P6 | drama-director | N2D-ENTRY-P6 | N2D-P6-T01—T04 | 用户明确选择/暂缓；未经授权不启动剧本创作 |
| P7 | ai-screenplay-development | N2D-ENTRY-P7 | N2D-P7-T01—T04 | 故事大纲和人物关系完成内容审查及用户确认 |
| P8 | ai-screenplay-development | N2D-ENTRY-P8 | N2D-P8-T01—T03 | 分集/分场结构完成审查及用户确认 |
| P9 | ai-screenplay-development | N2D-ENTRY-P9 | N2D-P9-T01—T08 | 正式剧本完成编辑、审稿、修订、内容审查和用户验收 |

## 依赖与回退
- `original-work-research` accepted 后才开放 `original-work-research`；`original-work-research`正文版本变化时复核 `original-work-research`—`drama-adaptation-development` 中实际受影响成果。
- `original-work-research`整体结构/人物关系变化时复核`story-mining`—`drama-adaptation-development`；`story-mining`故事边界变化时复核相关`story-mining`/`drama-adaptation-development`；`story-mining`档案变化时复核对应`drama-adaptation-development`。
- `drama-adaptation-development`方向由用户确认；`drama-director`记录用户决定与授权，不能代替用户选择。
- `ai-screenplay-development`/`ai-screenplay-development`/`ai-screenplay-development` 按各阶段自身已确认成果和用户授权推进；局部修订只复核真实受影响范围。
- `ai-screenplay-development` 验收后登记正式剧本及版本。

阶段状态：pending、in_progress、blocked、ready_for_review、accepted。内容审查状态独立记录：not_started、in_review、changes_requested、accepted。
