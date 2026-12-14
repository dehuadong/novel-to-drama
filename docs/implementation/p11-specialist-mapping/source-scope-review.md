# I01-A 来源范围核验

关联 Issue #244。固定来源树 `5b7befe9d5ecde9ee4e624adf4456d4fe89aca2f`。173 个 Blob 路径全部核对，92 个已登记候选、81 个范围复核对象，路径无交集，SHA 全部一致。以下为文件级范围分类，不是正文级排除或吸收裁决。后续 I01-B—F 必须追踪正文依赖；发现专业条款遗漏须补充索引。不得据此宣称专业方法已完整迁移。

| 来源路径 | 范围分类与后续核验 |
|---|---|
| `.gitignore` | 仓库说明、许可或非专业素材，不作为技能方法迁移对象 |
| `LICENSE` | 仓库说明、许可或非专业素材，不作为技能方法迁移对象 |
| `README.md` | 仓库说明、许可或非专业素材，不作为技能方法迁移对象 |
| `assets/dianzhong.png` | 仓库说明、许可或非专业素材，不作为技能方法迁移对象 |
| `assets/dogcoding.png` | 仓库说明、许可或非专业素材，不作为技能方法迁移对象 |
| `assets/himadrama.png` | 仓库说明、许可或非专业素材，不作为技能方法迁移对象 |
| `assets/omniboard.jpg` | 仓库说明、许可或非专业素材，不作为技能方法迁移对象 |
| `run_all_checks.py` | 机械实现参考；I01-E 核对实际接口，不直接移植 |
| `run_stage.py` | 机械实现参考；I01-E 核对实际接口，不直接移植 |
| `sd-asset-engine/SKILL.md` | P10 资产接口；I01-E 核对，不重建 |
| `sd-asset-engine/references/character-diversity-engine.md` | P10 资产接口；I01-E 核对，不重建 |
| `sd-asset-engine/references/character-portrait-templates.md` | P10 资产接口；I01-E 核对，不重建 |
| `sd-asset-engine/references/prop-template.md` | P10 资产接口；I01-E 核对，不重建 |
| `sd-asset-engine/references/scene-grid-template.md` | P10 资产接口；I01-E 核对，不重建 |
| `sd-asset-engine/references/three-list-extraction.md` | P10 资产接口；I01-E 核对，不重建 |
| `sd-decision-engine/SKILL.md` | 决策与情绪上下文候选依赖；I01-D 核对 |
| `sd-decision-engine/references/context-mapping.md` | 决策与情绪上下文候选依赖；I01-D 核对 |
| `sd-decision-engine/references/emotion-anchor-table.md` | 决策与情绪上下文候选依赖；I01-D 核对 |
| `sd-decision-engine/references/forbidden-zone-whitelist.md` | 决策与情绪上下文候选依赖；I01-D 核对 |
| `sd-feed-engine/SKILL.md` | P12 转译及生成接口；I01-E 核对 |
| `sd-feed-engine/references/asset-mapping-and-rules.md` | P12 转译及生成接口；I01-E 核对 |
| `sd-feed-engine/references/engineering-language-cleanup.md` | P12 转译及生成接口；I01-E 核对 |
| `sd-feed-engine/references/feed-mode-and-gates.md` | P12 转译及生成接口；I01-E 核对 |
| `sd-feed-engine/scripts/autofix_feed.py` | P12 转译及生成接口；I01-E 核对 |
| `sd-feed-engine/scripts/export_feed_bundle.py` | P12 转译及生成接口；I01-E 核对 |
| `sd-feed-engine/scripts/gate_check.py` | P12 转译及生成接口；I01-E 核对 |
| `sd-feed-engine/scripts/script_feed_diff.py` | P12 转译及生成接口；I01-E 核对 |
| `sd-qc-engine/scripts/validate_seedance_segment_map.py` | P12 转译及生成接口；I01-E 核对 |
| `sd-recon-engine/SKILL.md` | 外部研究能力，非本次专业包建设 |
| `sd-recon-engine/references/intel-card.md` | 外部研究能力，非本次专业包建设 |
| `sd-recon-engine/references/recon-evidence.md` | 外部研究能力，非本次专业包建设 |
| `sd-recon-engine/references/source-ladder.md` | 外部研究能力，非本次专业包建设 |
| `sd-script-engine/SKILL.md` | 剧本或声音阶段边界；I01-D 核对导演接口 |
| `sd-script-engine/references/dialogue-naturalization.md` | 剧本或声音阶段边界；I01-D 核对导演接口 |
| `sd-script-engine/references/episode-planning.md` | 剧本或声音阶段边界；I01-D 核对导演接口 |
| `sd-script-engine/references/external-script-polish.md` | 剧本或声音阶段边界；I01-D 核对导演接口 |
| `sd-script-engine/references/roundtable-review.md` | 剧本或声音阶段边界；I01-D 核对导演接口 |
| `sd-script-engine/references/shootability-and-pacing-v51.md` | 剧本或声音阶段边界；I01-D 核对导演接口 |
| `sd-script-engine/references/six-stage-pipeline.md` | 剧本或声音阶段边界；I01-D 核对导演接口 |
| `sd-script-engine/references/source-registration.md` | 剧本或声音阶段边界；I01-D 核对导演接口 |
| `sd-script-engine/references/story-bible-and-ip.md` | 剧本或声音阶段边界；I01-D 核对导演接口 |
| `sd-script-engine/scripts/rolling_checkpoint.py` | 剧本或声音阶段边界；I01-D 核对导演接口 |
| `sd-script-engine/scripts/validate_episode.py` | 剧本或声音阶段边界；I01-D 核对导演接口 |
| `short-drama-director/CHANGELOG.md` | 仓库说明、许可或非专业素材，不作为技能方法迁移对象 |
| `short-drama-director/LICENSE` | 仓库说明、许可或非专业素材，不作为技能方法迁移对象 |
| `short-drama-director/README.md` | 仓库说明、许可或非专业素材，不作为技能方法迁移对象 |
| `short-drama-director/references/agent-platform-adapters.md` | 运行平台适配，非专业方法 |
| `short-drama-director/references/asset-delivery-modes.md` | P10 资产接口；I01-E 核对，不重建 |
| `short-drama-director/references/asset-first-pipeline.md` | P10 资产接口；I01-E 核对，不重建 |
| `short-drama-director/references/character-lineage-and-sheets.md` | P10 资产接口；I01-E 核对，不重建 |
| `short-drama-director/references/color-card-and-image-models.md` | P10 资产接口；I01-E 核对，不重建 |
| `short-drama-director/references/comfyui-canvas-automation.md` | P10 资产接口；I01-E 核对，不重建 |
| `short-drama-director/references/dialect-voice-control-dictionary.md` | 剧本或声音阶段边界；I01-D 核对导演接口 |
| `short-drama-director/references/dialogue-doctor-7d.md` | 剧本或声音阶段边界；I01-D 核对导演接口 |
| `short-drama-director/references/model-adapters.md` | P12 转译及生成接口；I01-E 核对 |
| `short-drama-director/references/platform-safety-compliance-guide.md` | 平台约束边界；不替代专业方法 |
| `short-drama-director/references/prompt-feeding-checklist.md` | P12 转译及生成接口；I01-E 核对 |
| `short-drama-director/references/screenplay-gate-engine.md` | 剧本或声音阶段边界；I01-D 核对导演接口 |
| `short-drama-director/references/seedance-render-engine.md` | P12 转译及生成接口；I01-E 核对 |
| `short-drama-director/references/style-bible/director-param-library.md` | 既有风格体系接口；I01-D 核对复用，不重建 |
| `short-drama-director/references/style-bible/director-style-catalog-74.md` | 既有风格体系接口；I01-D 核对复用，不重建 |
| `short-drama-director/references/style-bible/director-to-prompt-protocol.md` | 既有风格体系接口；I01-D 核对复用，不重建 |
| `short-drama-director/references/style-bible/style-archetype-taxonomy.md` | 既有风格体系接口；I01-D 核对复用，不重建 |
| `short-drama-director/references/style-bible/style-bible-spec.md` | 既有风格体系接口；I01-D 核对复用，不重建 |
| `short-drama-director/references/style-bible/style-lock-protocol.md` | 既有风格体系接口；I01-D 核对复用，不重建 |
| `short-drama-director/references/style-bible/style-prefix-blocks.md` | 既有风格体系接口；I01-D 核对复用，不重建 |
| `short-drama-director/scripts/check_asset_blocks.py` | 机械实现参考；I01-E 核对实际接口，不直接移植 |
| `short-drama-director/scripts/check_locks.py` | 机械实现参考；I01-E 核对实际接口，不直接移植 |
| `short-drama-director/scripts/check_package.py` | 机械实现参考；I01-E 核对实际接口，不直接移植 |
| `short-drama-director/scripts/compile_feed.py` | P12 转译及生成接口；I01-E 核对 |
| `short-drama-director/scripts/generate_emotion_curve.py` | 机械实现参考；I01-E 核对实际接口，不直接移植 |
| `short-drama-director/scripts/project_bundle.py` | 机械实现参考；I01-E 核对实际接口，不直接移植 |
| `short-drama-director/scripts/sd_core.py` | 机械实现参考；I01-E 核对实际接口，不直接移植 |
| `short-drama-director/scripts/slice_context.py` | 机械实现参考；I01-E 核对实际接口，不直接移植 |
| `short-drama-director/scripts/style-lock-ladder.py` | 机械实现参考；I01-E 核对实际接口，不直接移植 |
| `short-drama-director/scripts/style-lock-recommend.py` | 机械实现参考；I01-E 核对实际接口，不直接移植 |
| `short-drama-director/scripts/test_p12_regression.py` | P12 转译及生成接口；I01-E 核对 |
| `short-drama-director/scripts/test_project_bundle.py` | 机械实现参考；I01-E 核对实际接口，不直接移植 |
| `short-drama-director/scripts/test_slice_stability.py` | 机械实现参考；I01-E 核对实际接口，不直接移植 |
| `short-drama-director/scripts/test_validator_stability.py` | 机械实现参考；I01-E 核对实际接口，不直接移植 |
| `short-drama-director/scripts/validate_prompt.py` | P12 转译及生成接口；I01-E 核对 |

## 验收边界

三个动作包入口与全部34份参考文件覆盖；四个横向包与 storyboard-development 已建立候选来源清单。共享资源按正式设计建设。文件级清单验收不替代条款级映射、实际依赖图、版本语义核验及七维集成验收。研究版本标签仅为研究标记，Git tree 与 Blob SHA 为确定身份。
