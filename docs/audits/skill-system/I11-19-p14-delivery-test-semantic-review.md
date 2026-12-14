# I11-19：P14全量制作提示词审查、引用展开与交付验收测试断言语义审查（D7）

- 批次：I11-19
- 子Issue：[#489](https://github.com/dehuadong/novel-to-drama/issues/489)
- 审查维度：D7测试有效性；交叉核对D2/D4/D5/D6相关接口
- 审查基线：`8431ea3448ea7399918784a8b284c91734c95a9b`（I11-18 / PR #488合并提交）
- 审查分支：`audit/i11-19-p14-test-review`
- 目标集成分支：`implementation/p11-specialist-integration`
- 状态：`reviewed_static_partial`
- 方法：P14技能规则—T01—T05—M01—M05—任务/资源注册—package/项目索引实现—活动测试输入与断言逐层反向核对
- 本批未运行Python测试、CLI、CI、项目辅助核验或真实项目/媒体验证。

## 1. 总体结论

P14正式入口、五项任务、五个模块及其资源注册均可追踪；package编译器和项目索引具备有效的结构、引用、工作线、版本、覆盖、状态及输出保护检查。已有测试能证明若干机械契约，但不能证明P14的全量专业审查、内容判断和执行稿质量行为已经得到验证。

本批新增三项D7测试覆盖缺口，均为`confirmed / S2`：

- **AUD-D7-082：** P14-T01/M01剧本事实与目标内容覆盖、T02/M02跨阶段视觉/声音连续性，缺少专业行为级正反例；现有测试主要证明目标ID映射、源记录引用及下游机械校验。
- **AUD-D7-083：** P14-T03/M03提示词引用展开、独立可复制性及T05/M05源稿派生执行稿，缺少未展开ID/占位符/“同上”/内容冲突/源稿版本漂移等正反例；package编译只检查执行正文非空并原样拼接。
- **AUD-D7-084：** P14-T04/M04跨专业冲突诊断、模型能力证据和P11/P12/P13事实归属，缺少P14层面的合成行为正反例；现有P14测试主要验证M08资源装配和跨阶段来源记录可消费。

以上均是测试覆盖缺口，不表示P14专业技能本身已被证明错误。

另重新核对历史 **AUD-D7-032**：问题仍然存在，保持`confirmed / S2`，不重复创建ID。其测试将P13 `bgm_cue`载荷放入artifact_id仍为`p12-segments`的source_catalog记录，且仍断言package状态为OK；P14 package校验依据载荷kind调用Cue校验，没有验证承载该记录的来源artifact属于P13声音计划。该错误来源负例仍未建立。

## 2. P14入口、任务、模块与注册链

### 2.1 正式职责

`.agents/skills/ai-production-prompt-development/SKILL.md`定义P14只负责P10—P13制作提示词的覆盖、连续性、冲突、引用展开和交付总审；不替代上游专业设计，不修改正式剧本，不生成真实媒体。发现专业事实源错误时返回P10/P11/P12/P13修正，再复核受影响引用。

`references/prompt-assembly-and-review.md`分别定义：
- M01：剧本覆盖及事实边界；
- M02：人物、空间、道具、动作、光线和声音连续性；
- M03：资产/视频/音频提示词展开及独立复制；
- M04：视频提示词质量、跨阶段声音归属、证据/版权/听审边界；
- M05：唯一可维护源稿、派生执行稿、批次交付、版本冻结、原子发布与验收提交。

### 2.2 五任务及资源注册

| 任务 | 任务资源 | 必需模块 | 关键职责 |
|---|---|---|---|
| P14-T01 | n2d-p14-t01 | M01 | 正式剧本与目标范围覆盖 |
| P14-T02 | n2d-p14-t02 | M02、style-translation | 跨阶段视觉/声音连续性 |
| P14-T03 | n2d-p14-t03 | M03 | 引用展开与独立可复制性 |
| P14-T04 | n2d-p14-t04 | M04、P12-M08、P12-M05、P12-M01、style-translation | 冲突审查、模型能力与唯一质量规则 |
| P14-T05 | n2d-p14-t05 | M05、style-translation | 源稿/执行稿交付与验收 |

task-definitions.json中P14-T01依赖P13-T04，T02—T05顺序依赖；T04的P12-M08复用关系在资源注册及任务装配测试中可追踪。没有发现P14任务或模块注册漏载。

## 3. 测试文件与函数盘点

本批按Issue范围盘点7个测试文件，共 **221个测试函数**。其中P14直接相关测试逐项检查；共享文件全量函数完成盘点，并按实际调用关系审查P14边界，不把其他阶段已完成的专业方法重复计入。

| 测试文件 | 函数数 | 本批审查方式 | 主要P14相关覆盖 |
|---|---:|---|---|
| `test_n2d_package.py` | 24 | 全部逐函数静态审查 | Cue边界、风格基准、批次顺序、覆盖映射、状态区分、selector、跨工作线、CLI、输出保护 |
| `test_n2d_integration.py` | 1 | 端到端测试逐项审查 | 正式剧本、P10资产、P11故事板、P12生成段、P13声音到P14 package |
| `test_n2d_p12_integration.py` | 31 | 全部函数盘点；P14 package消费及影响追踪接口定向审查 | 全来源族消费、版本/SHA、工作线、affected package |
| `test_n2d_resources.py` | 86 | 全部函数盘点；P14注册/装配/职责测试逐项审查 | P14任务/模块注册、M08单源复用、T01—T05路由、M05源稿/执行稿契约 |
| `test_n2d_validation.py` | 48 | 全部函数盘点；阶段验收通用契约定向审查 | 有通用accepted需审查证据测试；没有P14专属阶段交付正反例 |
| `test_n2d_audio.py` | 20 | 全部函数盘点；P13来源作为P14输入的接口定向审查 | Cue状态、P12引用、声音记录版本 |
| `test_production_prompt_contract.py` | 11 | 全部函数盘点 | P14唯一专属测试仅验证技能引用文件存在 |

### 3.1 package测试的有效覆盖

`test_n2d_package.py`的24项全部逐函数核对。有效覆盖包括：
- 多批次按声明顺序汇编，目标覆盖、缺失目标、重复目标和来源映射；
- `not_provided`、`not_applicable`、缺失与未索引状态区分；
- 来源revision、selector、record_id歧义、工作线授权；
- 风格基准结构、继承一致性及分组理由；
- 空目标拒绝、重复JSON键拒绝、JSON/text输出；
- 禁止覆盖项目源文件、失败时保留原有有效输出；
- 编译结果保持`NEEDS_REVIEW / NOT_ACCEPTED`，不会将机械编译成功冒充用户验收。

其中`test_valid_multi_batch_package_and_order`验证批次顺序和覆盖计数，但不检查场景/镜头正文是否真正满足剧本事实；`test_cli_json_envelope_and_text_output`只检查JSON语义状态及文本输出开头，不检查执行稿是否完整展开；`test_failed_compile_preserves_existing_output`有效保护失败时的既有输出。

### 3.2 P10—P14端到端及跨阶段输入

`test_script_to_p14_package_through_shared_index`构造正式剧本、P10资产、P11故事板、P12 reference plan/segment、P13 voice/utterance/sound/edit记录，分别运行对应编译，再把8类来源汇编至P14 package。断言检查覆盖数、来源版本、提示词存在、源文件未被改写以及最终状态仍为`NEEDS_REVIEW / NOT_ACCEPTED`。这是有效的结构化端到端来源消费测试，但不证明P14逐项检查了剧情因果、人物在场、动作/对白完整或跨镜连续性。

`test_p14_package_consumes_all_production_source_families`构造剧本、P10—P13来源记录及P13 Cue，验证7类目标来源可进入package、来源版本/SHA和工作线错误可被拒绝。它证明来源族接线，不等于验证声音事实是否归属正确或冲突诊断是否准确。

### 3.3 资源、阶段状态与契约测试

`test_n2d_resources.py`的P14专属检查主要是：
- `test_p12_p13_p14_task_and_module_registration`：任务/模块锚点与注册；
- `test_p14_quality_review_reuses_p12_single_source`：T04装配P14-M04和P12-M08；
- `test_p12_p13_p14_task_routes_match_module_responsibilities`：T01—T05与模块映射；
- `test_p14_delivery_module_contains_source_and_execution_contract`：M05/M04关键文字契约存在；
- `test_p14_entry_does_not_require_p9_phase_acceptance`：P14制作入口独立性。

这些测试对D4资源与职责契约有效，但没有执行P14专业审查的输入—判断—结果正反例。`test_n2d_validation.py`没有P14专属测试；`test_production_prompt_contract.py::test_p14_assembly_review_reference_is_wired`只验证SKILL引用及文件存在。

## 4. 关键实现路径核对

### 4.1 package编译

`scripts/n2d_package.py`：
- `validate_package()`（约48行起）检查schema、scope、expected_targets、ordered_batches、显式target映射、来源匹配、工作线授权、Cue结构、P12声音引用、风格基准、revision/SHA、selector及执行正文是否提供。
- `compile_package()`（约264行起）按批次顺序拼接已提供的`execution_text`，输出状态固定为`NEEDS_REVIEW / NOT_ACCEPTED`。
- `apply_project_index_diagnostics()`（约284行起）将未索引、无记录、selector未核实和畸形记录等诊断映射为warning/error。

编译器不负责语义生成执行稿，也不检查文本是否残留“同上”、内部ID或互斥要求；当前执行稿文本由调用方提供，编译器只验证非空并原样拼接。这与“机械编译不替代专业内容审查”的职责相容，但相关P14专业检查缺少行为级测试。

### 4.2 项目索引

`scripts/n2d_project.py::records()`（约74行起）按工作线读取已登记资产、故事板、生成段、参考计划及声音计划，提取显式N2D-RECORD，记录revision与SHA-256，并校验基础记录字段、Cue结构和声明引用。query/context输出来源记录及诊断。

### 4.3 SHA与Cue来源边界

- package对已索引且有SHA的来源，若引用未固定SHA，产生`UNPINNED_REFERENCE` warning并将整体结果降为PARTIAL；SHA不一致则产生`STALE_REFERENCE`。此行为不会把未固定来源静默判为完整OK。
- 但当前package测试没有隔离验证“缺SHA→PARTIAL”分支；既有测试主要验证SHA错误/过期时拒绝。
- Cue验证检查载荷自身的`source_layer=P13`及Cue证据字段；P14 package消费时未验证Cue记录所在的来源artifact类型必须为`audio_editing_plan`。

## 5. 新增问题

### AUD-D7-082 — P14-T01/M01与T02/M02缺少内容覆盖及连续性专业行为正反例

- 维度：D7
- 阶段/任务/模块：P14-T01/M01、P14-T02/M02
- 状态/严重度：`confirmed / S2`
- 证据：
  - `.agents/skills/ai-production-prompt-development/references/prompt-assembly-and-review.md`：M01约34行起，M02约58行起。
  - `tests/test_n2d_package.py::test_valid_multi_batch_package_and_order`（约98行）：仅检查batch顺序及目标covered计数。
  - `tests/test_n2d_integration.py::test_script_to_p14_package_through_shared_index`（约36行）：检查8类来源进入package及文本/版本存在，没有P14剧情事实覆盖或连续性错误正反例。
- 当前行为：测试证明目标ID映射、上游记录存在和机械汇编；没有测试证明正式剧本人物在场、事件顺序/因果、对白/动作/道具/声音覆盖正确，也没有验证人物造型/伤损、空间、持有物、站位、光线和声音连续性冲突的发现与负例拒绝。
- 影响：机械覆盖计数可能被误读为专业内容覆盖；跨阶段来源接通不代表内容连续性已经核实。
- 建议修复事实源：后续若批准整改，在P14审查层建立小型合成审查fixture及独立正反例；不修改P10—P13事实源，不要求机械编译器推断创作语义。

### AUD-D7-083 — P14-T03/M03与T05/M05缺少执行稿展开及源稿派生一致性测试

- 维度：D7
- 阶段/任务/模块：P14-T03/M03、P14-T05/M05
- 状态/严重度：`confirmed / S2`
- 证据：
  - `prompt-assembly-and-review.md`：M03约15行起；M05约103行起。
  - `scripts/n2d_package.py::validate_package()`：约255行附近只检查`execution_text`是否非空；`compile_package()`（约264行起）原样拼接该文本。
  - `tests/test_n2d_package.py::test_cli_json_envelope_and_text_output`（约242行）仅检查输出开头；`test_plan_only_reference_does_not_require_real_media`只检查缺正文时PARTIAL。
  - `tests/test_n2d_resources.py::test_p14_delivery_module_contains_source_and_execution_contract`（约709行）只检查M05关键措辞存在。
- 当前行为：没有P14专业正反例证明执行稿已展开必要引用、无“同上/见前文”、无仅靠资产ID的描述、无未解析占位符、无互斥要求；也没有测试冻结源稿派生执行稿时的来源版本/文本关系和局部修订后仅更新受影响交付的行为。
- 影响：非空且可编译的执行文本可能仍不可独立复制或与可维护源稿漂移。
- 建议修复事实源：后续整改在P14内容审查/交付边界补充合成执行稿fixture与版本回归；保持源稿为唯一编辑事实源，不在P14建立第二份事实台账。

### AUD-D7-084 — P14-T04/M04缺少跨专业冲突与事实归属行为正反例

- 维度：D7
- 阶段/任务/模块：P14-T04/M04，涉及P11-M07、P12-M07/M08、P13-M01—M04
- 状态/严重度：`confirmed / S2`
- 证据：
  - `prompt-assembly-and-review.md`：M04约65—101行，规定模型能力、P12-M08复用、P11/P12/P13声音来源、重复/替代、实际听审及版权证据边界。
  - `tests/test_n2d_resources.py::test_p14_quality_review_reuses_p12_single_source`（约670行）只验证资源装配。
  - `tests/test_n2d_resources.py::test_p14_delivery_module_contains_source_and_execution_contract`（约709行）只检查文本存在。
  - `tests/test_production_prompt_contract.py::test_p14_assembly_review_reference_is_wired`（约139行）只检查引用链接。
  - 历史`AUD-D7-032`仍confirmed：`test_cue_evidence_boundary_in_package`（约47行）把P13 Cue载荷放在P12 segments来源上仍断言OK。
- 当前行为：没有P14层合成测试验证同一声音事件跨阶段重复登记、P13替代P12但缺少依据、模型能力未知却声称通过、镜头/生成段冲突或Cue来源阶段错误时能定位责任源并拒绝通过。
- 影响：模块装配正确不代表总审正确；来源族被消费也不代表其事实归属和冲突关系被核验。
- 建议修复事实源：后续整改以P14引用式审查为中心构造跨阶段冲突fixture；P11/P12/P13规则仍由其各自专业源维护。P12-M08自身覆盖缺口继续由AUD-D7-078追踪，本项不重复登记。

## 6. 历史问题与边界

- **AUD-D7-032：** 重新核对仍confirmed/S2，错误来源Cue fixture未修复；不创建重复问题。
- **AUD-D7-078/079：** P12问题，保持原状态；本批只检查P14如何消费P12输出，不重复P12专业方法审查。
- **AUD-D7-080/081：** P13问题，保持原状态；本批只检查P14如何消费P13声音/Cue来源。
- **AUD-D7-027：** P10—P14端到端来源族消费已有测试，按resolved继承；本批未重新打开。
- **AUD-D7-002：** 继续`needs_research / S1`。I11-19完成P14限定范围审查，不等于测试目录全部函数/断言或D7全量验收完成。
- **AUD-D4-006：** P13-T04跨阶段资源条件装配历史问题，按既有状态追踪，不因本批复核改变。

## 7. 本批覆盖与未覆盖边界

已完成：
1. P14入口、T01—T05、M01—M05、任务定义和资源注册交叉核对。
2. 七个指定测试文件共221个测试函数盘点。
3. `test_n2d_package.py`全部24项逐函数静态审查。
4. P14端到端测试、P14 package消费测试、资源装配/职责测试及相关Cue/声音接口测试定向审查。
5. package编译器、项目索引、来源revision/SHA、工作线、Cue和原子输出实现路径核对。
6. 新增AUD-D7-082—084；重新确认AUD-D7-032仍未解决。

未完成/未执行：
- 未运行Python测试、CLI、CI或项目辅助核验；本报告不能表述为测试通过。
- 未进行真实P14项目审查、模型盲测、实际提示词投喂、图像/视频/音频生成或听审。
- 未修改技能正文、任务/资源注册、Schema、实现、测试、fixture或作品内容。
- 未证明P14全量专业方法正确；当前状态仅为`reviewed_static_partial`。

## 8. 后续建议

I11-19只登记D7覆盖缺口，不在本批实施整改。后续应将AUD-D7-082—084与AUD-D7-032及既有P12/P13问题去重汇总，纳入D7总审查及整改设计；AUD-D7-002在剩余测试函数/断言审查完成前保持开放。
