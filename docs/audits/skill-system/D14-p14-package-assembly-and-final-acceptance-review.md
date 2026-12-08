# 第十四批审查：P14提示词组装与最终验收反向核验

- 批次：第十四批
- 审查维度：D1能力定义；D2阶段任务；D3跨阶段路由；D4任务/资源装配；D5专业规则落实；D6事实源边界；D7测试有效性
- 审查范围：P14专项技能、M01—M05、P14任务定义与资源注册、I06-02C P14 package契约、`n2d_package.py`、`n2d.py compile package`、`test_n2d_package.py`、P14资源/契约测试、P10—P13引用和P14路由登记
- 审查方式：研究设计—专业规则—任务装配—机械实现—项目索引—测试断言反向核对
- 状态：`reviewed_static_partial`
- 本批为静态审查，未运行测试、CLI或CI；未生成图像、视频、音频或真实媒体。
- 审查依据：[七维审查框架](../../standards/skill-system-comprehensive-audit-framework.md)
- 问题总登记：[issue-register.md](issue-register.md)

## 1. 总体结论

P14不只是文档层的总审。仓库已有I06-02C交付覆盖/文字汇编契约、`scripts/n2d_package.py`、统一CLI的`compile package`入口，以及独立的`tests/test_n2d_package.py`。实现覆盖批准目标范围、批次顺序、来源目录、项目/工作线范围、来源revision、selector、跨工作线共享授权、目标—来源映射、执行正文可用性、计划素材与未提供素材状态区分、临时输出和失败不覆盖等机制。上一轮只从P14技能正文出发，若认为“没有P14汇编机械层”是不准确的；本批已经找到并核对这套实现，明确纠正这一判断。

P14技能的职责边界正确：P10—P13保留各自专业事实源；P14负责覆盖、连续性、冲突、引用展开和交付；源稿是唯一可编辑源，独立执行稿为派生稿；P14只做文本审查，不声称实际媒体生成、混音或听审完成。

本批仍发现一个明确的测试覆盖缺口：P14 package项目索引集成测试只验证正式剧本输入和P10资产记录，未在同一端到端包中验证P11故事板、P12生成段/素材映射及P13声音记录的组合消费。P14虽已有结构化编译和引用检查，但当前测试没有把P10—P13四类上游来源作为一个完整交付包进行集成回归。

## 2. P14能力定义与任务流程

### 2.1 Description及职责

P14 description明确承担P10—P13制作提示词的全范围覆盖、跨阶段连续性、引用展开、冲突审查和最终交付验收；适用于全量审查、问题定位、修订后回归和独立执行稿整理。

技能正文明确：
- P14不是上游专业设计的替代执行方；
- 修改人物/场景/道具回P10，修改导演节拍/站位/表演/动作/镜头回P11，修改生成段/时间轴/素材接线回P12，修改配音/音效/音乐/声桥回P13；
- 先修专业来源，再复核受影响的下游引用；
- P14不另建第二套路由表，遵循总控技能的全局阶段与任务对象路由；
- 只生产文字、参考素材规划和必要提示词展开稿，不实际生成媒体，不擅自修改正式剧本。

description与正文职责一致，没有把P14误写成重新创作P10—P13内容的阶段。

### 2.2 五项任务链

| 任务 | 正式职责 | 资源装配 | 静态结论 |
|---|---|---|---|
| P14-T01 | 正式剧本及全范围目标覆盖 | T01 + M01 | 一致 |
| P14-T02 | 跨阶段连续性 | T02 + M02 | 一致 |
| P14-T03 | 提示词展开与可复制性 | T03 + M03 | 一致 |
| P14-T04 | 冲突与全量质量审查 | T04 + M04 + P12-M08 | 缺少技能明确要求的P12-M05及Seedance adapter，AUD-D4-015 |
| P14-T05 | 汇编交付与用户验收 | T05 + M05 | 任务资源本身一致；与package CLI的显式执行衔接仍需核实 |

P14任务定义、资源注册和五个任务锚点齐全。P14-T04资源漏载已由AUD-D4-015/AUD-D7-020登记，本批复核后不重复创建问题。

### 2.3 P14-T05与package CLI的入口关系待进一步明确

I06-02C已经定义：
`python scripts/n2d.py compile package --input FILE [--config FILE --workline LINE] [--output PATH] [--format json|text]`

代码和测试也已存在。但P14-T05正文及P14-M05当前主要规定源稿/执行稿内容契约、汇编前版本冻结、临时输出、失败不覆盖、引用闭合和交付验收，没有明确指出：
- 哪些正式P14任务场景必须使用`compile package`；
- package输入JSON由哪个P14源稿/交付清单派生；
- P14-T05何时只做人工文档汇编，何时应调用机械package编译；
- package结构编译PARTIAL/ERROR如何回流P14任务状态和验收记录；
- package输出如何与用户可读的可维护源稿、独立执行稿、交付索引关联。

不据此断言CLI没有被使用，也不要求每个简单任务都强制执行CLI。新增AUD-D4-017（S2，needs_research）：I06-02C package机械契约已实现，但P14-T05技能任务没有显式说明其适用条件、输入派生来源和编译结果回写边界；需要研究是否补充任务调用说明及最小条件路由，避免机械入口与技能流程各自独立。

## 3. 源稿与独立执行稿：单一事实源核对

P14-M03规定独立执行稿必须逐条完整展开，不能残留资产ID、内部缩写、“同上”、未解析素材占位或对其他文件的隐式依赖。P14-M05明确：
- 可维护源稿保留资产ID、版本、剧本定位、镜头关系、素材计划及连续性；
- 独立执行稿从冻结源稿及确认资源派生；
- 不手工维护两份互相漂移的正文；
- 分批独立编辑/审查，完整稿按需派生；
- 只修源，不只修派生稿；
- 计划素材占位可留在规划稿，但执行稿不能伪装成素材已经存在；
- 当前只验收文本，不声称真实媒体已就绪。

I06-02C package实现与上述设计基本一致：package是派生视图，不是第二份事实源；artifact_refs保留来源映射，execution_text作为已确认的可执行正文输入；编译器只按批次顺序输出文本，不将内部artifact_id/record_id管理映射写进正文；未提供正文显示明确未汇编提示，不以“同上”替代；编译状态固定为NEEDS_REVIEW、NOT_ACCEPTED、NOT_APPLICABLE，不自动推进阶段或接受交付。

这里需要保留一个重要的证明边界：package编译器能证明引用身份、版本、范围、目标覆盖和执行正文是否提供，不能仅凭来源引用自动证明`execution_text`语义上忠实于该来源。这个判断仍由P14专业内容审查完成，不能将机械编译成功称为源文一致性或专业质量通过。

## 4. P14 package机械实现核对

### 4.1 已实现的能力

`scripts/n2d_package.py`包含：
- schema_version严格要求为整数1；
- project/workline scope显式校验；
- expected_targets、ordered_batches、目标ID、批次ID和重复覆盖检查；
- 每条artifact_ref显式声明covers_target_ids；
- 来源目录按project/workline/artifact_id/revision及可选record_id解析；
- 多条记录匹配时要求明确record_id；
- selector按JSON Pointer定位来源payload；
- 跨工作线引用同时要求调用项shared=true和项目索引access.shared=true；
- 可选sha256锁定来源内容，索引有sha256而引用未提供时降为PARTIAL；
- baseline_refs版本漂移检查；
- 执行正文缺失时报告EXECUTION_TEXT_UNAVAILABLE；
- not_provided、not_applicable、missing、unindexed_source分开统计；
- 输出按ordered_batches顺序组织，不自动生成不存在的正文。

### 4.2 CLI项目索引集成

`scripts/n2d.py`的`compile package`在同时提供`--config`与`--workline`时：
- 读取production状态及已登记项目索引；
- 把项目索引作为只读source_catalog；
- 读取项目配置中登记的实际剧本输入；
- 校验包scope与项目/工作线一致；
- 记录配置、生产状态、已索引来源和剧本输入的写入保护快照；
- 仅把批次实际引用的来源版本放入resolved input_versions，不把整个查询目录误报为实际消费来源；
- 编译前后校验源文件摘要，输出不得覆盖项目源文件；
- 通过临时文件原子替换输出；失败清理临时文件并保留原有有效输出。

这些机制与I06-02C/02D-4/02D-5设计相符。

### 4.3 项目索引来源覆盖的边界

当前`n2d_project.records`只索引显式N2D-RECORD结构化记录；P10—P13未登记结构化记录不会被自动推断为不存在，而是产生UNINDEXED_SOURCE等诊断。这是正确的保守处理。

但P14包中的execution_text必须由已确认专业来源和相应专业编译结果提供。package不会自动把任意JSON payload转换为人物/场景/视频/音频提示词，也不会替代P10—P13专业模块。这是有意的职责边界，不应为了“自动汇编”把专业判断塞进package编译器。

## 5. P14 package测试覆盖

### 5.1 已覆盖的正向和负向场景

`tests/test_n2d_package.py`当前有以下测试：
- 多批次包按顺序编译；
- 目标缺失、重复覆盖及目标—来源映射缺失；
- baseline版本过期；
- 跨工作线引用及共享授权；
- not_applicable、not_provided、missing和unindexed_source状态区分；
- selector存在/不存在；
- artifact级歧义引用要求record_id；
- 计划素材不要求真实媒体；
- expected_targets为空拒绝；
- JSON重复键拒绝；
- CLI JSON封套与text输出；
- CLI从项目索引解析剧本和P10资产引用；
- 禁止覆盖项目源文件；
- 编译失败时保留原有有效输出并清理临时文件。

`test_n2d_resources.py`还检查P14五项任务/五个模块注册、P14-T04复用P12-M08、M05源稿/执行稿契约及P14入口不要求P9验收。P14专项契约测试检查参考文件接线。

### 5.2 新确认的端到端覆盖缺口（AUD-D7-027）

当前`test_n2d_package.py::test_cli_resolves_script_and_asset_refs_from_project_index`的项目索引集成样例只登记：
- 项目配置中的正式剧本输入；
- P10资产记录。

它没有在同一个package编译用例中同时登记并消费：
- P11 storyboard记录；
- P12 generation_segment及其镜头/素材映射；
- P13 voice_profile、utterance、sound_event、edit_link声音记录；
- P12 generation_segment.sound_refs到P13声音记录的来源闭合；
- 对上述来源的跨批次target映射、revision/sha256锁定和执行稿正文派生。

因此，当前测试能够证明package对剧本和P10资产索引有项目集成能力，却不能证明P10—P13四阶段来源在P14最终交付包中可组合消费。各阶段单测分别通过也不能代替P14全链路包集成测试。

新增AUD-D7-027（S2，confirmed）：P14 package CLI项目索引集成测试只覆盖剧本输入和P10资产，没有覆盖同一P14 package对P11故事板、P12生成段/参考映射及P13声音记录的组合消费，缺少P10—P13完整来源族端到端回归。

测试补充应使用合成项目与合成记录，不读取真实作品目录，不生成真实媒体；覆盖至少一个多批次包，并验证resolved来源版本只列实际消费项、P12→P13声音引用不被重复登记、无效/过期引用导致正确诊断。

## 6. D3横向路由与专业问题回退

P14技能明确把修改对象回退到P10/P11/P12/P13专业源，再执行受影响范围的P14复核。此前14个路由fixture已覆盖P10—P14的部分修改场景，但仍缺少P14最终审查发现声音证据冲突后的分流：
- P12生成内声音与P13后期Cue重复时，分别定位P12/P13源；
- P13 Cue实际时间、素材状态、听审或版权证据不足时，回P13补证；
- 视频提示词七段式或Seedance模式错误时，回P12修源；
- 人物/场景/道具事实冲突时回P10；
- P11人物站位、动作连续性或镜头事实错误时回P11。

该自然语言路由覆盖缺口沿用AUD-D3-001，不重复登记。D7-027只登记package端到端集成测试缺口，不与D3路由缺口合并。

## 7. 本批问题状态

| 问题ID | 本批结论 |
|---|---|
| AUD-D4-015 | 继续confirmed：P14-T04漏载P12-M05及Seedance adapter |
| AUD-D7-020 | 继续confirmed：P14-T04资源回归测试没有发现上述漏载 |
| AUD-D4-017 | 新增S2 needs_research：P14-T05与package CLI的适用条件/输入派生/结果回写关系未明确 |
| AUD-D7-027 | 新增S2 confirmed：package项目集成测试未覆盖P10—P13四阶段来源族组合消费 |
| AUD-D3-001 | 继续confirmed：P14发现跨阶段冲突后的自然语言回退场景不足 |
| AUD-D7-017 | 继续confirmed：P13可选BGM Cue Sheet尚无独立结构化索引和Cue级回归 |

## 8. 旧核验器和状态常量的排除说明

本批看到`scripts/n2d_validation.py`中历史TASKS常量与当前P11/P12/P14正式任务数量不一致。该脚本属于旧布局验证器，问题总登记AUD-D4-011/AUD-D7-012已明确其退役，不作为新版任务覆盖或交付验收依据。因此本批不将该常量差异重新登记为新版P14问题，也不要求修复旧体系以保持兼容。

新版P14实际任务数量以task-definitions.json、resource-registry.json和对应测试为准：五项任务、五个专业模块。

## 9. 本批未完成范围及边界

- 未运行测试、CLI或CI；本报告只核对实现代码与测试断言。
- 未执行真实项目的P14 package编译；未读取或重写真实作品提示词包。
- 未验证execution_text与来源内容的语义等价；该项属于P14专业内容审查，不是结构编译器能够单独证明的结论。
- 未验证真实模型是否完全遵循展开稿；未生成图像、视频或音频。
- 未将P14 package编译成功等同于用户验收、阶段accepted或媒体就绪。
- 未修改P14技能、任务定义、资源注册、package编译器、测试或路由fixture。

**本批结论：** P14已有真实的package机械层和较完整的结构测试，不能把它误判为只有Markdown流程。当前主要剩余问题是P14-T04上游专业资源漏载（已登记）、P14-T05与package CLI的流程衔接需明确，以及package项目索引集成测试尚未覆盖P10—P13四类来源的完整组合。下一步应完成P0—P14跨阶段集成与七维问题归并，形成一次完整整改设计，而不是在本批直接改技能。
