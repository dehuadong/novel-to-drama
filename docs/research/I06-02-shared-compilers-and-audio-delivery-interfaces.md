# I06-02：共享编译与P13/P14跨阶段接口实施记录

<!-- N2D-I06-02-SHARED-COMPILERS-AUDIO-DELIVERY -->

## 1. 依据与实施边界

依据：
- `docs/research/R06-integrated-implementation-plan.md` §3、§5、§6。
- `docs/research/ME05-p10-p14-mechanical-design.md` ME05-D1、D2、E。
- `docs/research/R06-A-project-initialization-design.md`。

本批目标是将R06明示的五类文字编译入口接到已有专业事实源，补足P13声音记录查询及P14派生交付汇编。不是媒体生成阶段，不创建新的可编辑管理账本，不自动推进任务或登记accepted。

## 2. 已实施接口

| 接口 | 实施 | 唯一来源与边界 |
|---|---|---|
| `compile image` | `n2d_templates.compile_template`适配器 | 复用P10现有九模板，不新增模板或风格卡 |
| `compile preview` | 新增`n2d_preview.py` | 按P11 M08面板映射与P12 M04文字预演职责编译；面板不是镜头/切点，不生成图片 |
| `compile video` | 保留原`n2d_video.compile_video` | 不改变P12唯一七段式及既有校验 |
| `compile audio` | 新增`n2d_audio.py` | 从P13 RecordEnvelope编译文字声音/配音/剪辑执行稿，不生成音频；P12生成内声音不在P13重复建档 |
| `compile package` | 新增`n2d_delivery.py` | 以显式目标、批次、来源引用和审查引用派生P14交付视图及独立执行稿；不创建第二份可编辑manifest |

统一CLI保留既有`--input`、stdin `-`、`--format json|text`、显式`--output`及原子写入/源版本复核保护。默认不写入任何文件。

## 3. P13共享项目记录

`scripts/n2d_project.py`扩展：
- artifact kind：增加`audio_editing_plan`。
- record kind：增加`voice_profile`、`utterance`、`sound_event`、`edit_link`。
- `project query --kind`支持四类记录，仍返回既有RecordEnvelope（id/kind/scope/source_locator/version/payload）。
- 继续按显式project/workline隔离；引用核对版本与内容摘要；未验证selector范围明确报告。
- 支持ME05 Relation角色`uses`、`derived_from`、`represents`、`covers`、`continues`的结构校验；只有显式`derived_from`构建边参与无环检查。影响分析沿显式uses/derived_from引用传播，不自动撤销accepted或推断语义影响。

不新建P13台账。P13 Markdown源稿通过现有artifact-manifest中的`audio_editing_plan`登记，记录由现有N2D-RECORD锚点+JSON围栏索引。

## 4. 编译输入与状态契约

### 4.1 image

输入：`{template_id, values, scope?}`。模板ID必须来自现有P10九模板，values只填现有槽位。输出文字prompt、模板摘要和槽位覆盖；`semantic_status=NEEDS_REVIEW`、`media_readiness=NOT_APPLICABLE`。

### 4.2 preview

输入包含`schema_version=1`、显式project/workline scope、面板列表。每个面板须提供稳定ID、P11用途、shot/phase/beat来源映射，以及完整`previs_prompt`/prompt，或构图、主体动作、空间、光影、保留项、禁止新增项等结构字段。

可同时提供完整P11 storyboard对象；此时调用现有P11结构验证并核对面板ID/来源映射。未提供完整源storyboard时，输出`mapping_status=UNVERIFIED`、`status=PARTIAL`，不把引用字符串冒充已验证映射。拒绝`creates_cut=true`。

### 4.3 audio

输入：`{schema_version:1, scope, source_diagnostics, records}`。records是P13四类RecordEnvelope；必须有同一project/workline、source_locator及revision/content SHA。utterance保留original_text，要求script_locator和source_spans；重复相同台词只要source_spans不同即作为不同原文位置保留。计划区间使用明确domain及毫秒半开区间；未知区间不填假时间；actual区间必须附证据引用。

拒绝把`generated_internal`声音事件重复登记为P13独立后期事件。输出标记：
- `recording_status=NOT_CLAIMED`
- `source_text_verification=NOT_PERFORMED`（定位字段已带入，但编译器未声称重新核对剧本正文）
- `media_readiness=NOT_APPLICABLE`
- `semantic_status=NEEDS_REVIEW`、`acceptance_status=NOT_ACCEPTED)

必须显式提供项目源索引诊断；缺失诊断时返回PARTIAL，存在关键脏数据时拒绝编译。并行声音区间不被累加为作品时长。

### 4.4 package

输入：`{schema_version,scope,compiler_version,source_records,source_diagnostics,baseline_refs,expected_targets,ordered_batches,artifact_refs,coverage,execution_drafts,review_refs}`。

校验：
- 项目/工作线scope一致。
- RecordEnvelope来源、版本及SHA一致；引用可解析且无旧版本。
- expected_targets唯一；ordered_batches无重复批次、无重复目标、无缺失目标。
- coverage每个目标恰有一个来源引用，且必须出现在artifact_refs中。
- 每份execution_draft恰好对应一个目标，batch_id与实际批次一致，来源引用与coverage来源一致。
- 源索引诊断包含严重错误时拒绝；未提供诊断时返回PARTIAL。
- review_refs只表示存在引用，输出`REFERENCED_UNVERIFIED`，不宣称审查证据已读/已核。
- 永远输出`acceptance_status=NOT_ACCEPTED`、`media_readiness=NOT_APPLICABLE`；不写回artifact-manifest。

交付稿是派生视图及独立可复制执行稿，不是新的可编辑事实源。用户接受后由现有项目流程登记状态，本编译器不代办。

## 5. 测试覆盖

新增`tests/test_n2d_audio_delivery.py`，使用临时项目、合成RecordEnvelope和真实CLI子进程。覆盖：
- P13原对白保留、不同source_spans的重复原句不合并、计划/未知/实际区间与证据、并行声音区间、P12生成内声音重复拒绝。
- P14正常多批次、缺批、重复目标、draft批次错配、旧版本、跨工作线、来源诊断缺失/脏数据、审查引用未验证、失败不覆盖既有有效输出。
- P11面板映射与源storyboard核验、无源映射PARTIAL、面板不构成切镜。
- P10模板适配、五种compile CLI路由、JSON/text输出、P13项目记录查询及影响追踪、ME05 derived_from循环检测。

既有`test_n2d_p12_integration.py`和CLI兼容测试继续覆盖P12视频编译及旧接口。本批不复制这些测试、不运行真实作品CI。

## 6. 已知限制与I06-03交接

- P13编译只验证RecordEnvelope结构和明确输入诊断；`source_text_verification=NOT_PERFORMED`，需由I06-03端到端链路携带剧本版本/源区间及项目查询证据进一步验证。
- P13声音专业质量、表演、混音及音频文件不在机械编译器验证范围。
- P14 review_refs当前为引用状态，不读取/判定审查正文；仍需专业审查与用户验收。
- P14 package是显式传入的派生视图，不直接读取并重写artifact-manifest，也不新增delivery_manifest持久文件。
- preview必须提供完整P11源storyboard才标记映射已验证；否则PARTIAL。
- 本批新增针对性测试，完整P0/P10/P11/P12/P13/P14端到端真实CLI子进程链路留给I06-03。

**I06-02状态：实现候选已提交，等待自动化开发测试及PR审查；在CI实际结果返回前，不宣称测试通过。**
