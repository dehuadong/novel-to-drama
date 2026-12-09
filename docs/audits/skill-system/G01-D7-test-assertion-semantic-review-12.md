# G01 第四批：测试断言语义审查（12）——P13声音与P14交付包测试逐项核对

- 审查维度：D4 / D5 / D7
- 范围：`tests/test_n2d_audio.py`全部20项测试方法；`tests/test_n2d_package.py`全部25项测试方法
- 对照对象：`scripts/n2d_audio.py`、`scripts/n2d_package.py`、P13声音/Cue规则、P12声音引用、P14交付包来源/覆盖/证据边界
- 方法：逐方法核对测试输入、断言、编译器和来源解析实现
- 状态：`reviewed_static`
- 问题总登记：[`issue-register.md`](issue-register.md)
- 强制审查依据：[`skill-system-comprehensive-audit-framework.md`](../../standards/skill-system-comprehensive-audit-framework.md)

## 1. 本批结论

本批完成P13音频测试20项及P14 package测试25项的逐项静态审查。声音记录类型、对白不去重、并行声音时间、Cue与P12引用、素材/听审/版权状态、P14交付覆盖状态、版本/selector/工作线授权、失败不覆盖等断言总体符合当前规则。

发现一项P14 Cue来源身份测试缺口，登记为`AUD-D7-032`（S2，confirmed）：package中的Cue证据边界测试把P13 `bgm_cue`载荷放进了`p12-segments`来源记录，没有验证Cue必须来自P13声音计划来源。

## 2. P13音频记录与编译（AudioCompilerTests）

已核对：

- 四类常规记录voice_profile、utterance、sound_event、edit_link保留来源记录，编译结果标记`NEEDS_REVIEW`，不宣称实际音频已生成。
- 相同对白文本在不同场次/语境下不被自动去重。
- 不同源镜头的并行声音事件不被错误累加为总时长。
- 空声音计划不被解释为“无声”，输出明确保留“不据此推断无声”的边界。
- 逐句配音缺少原对白等必需字段时拒绝；布尔值不能充当时间整数；同工作线重复记录ID拒绝。
- Cue与P12生成段通过revision、sha256、selector等引用字段锁定；引用版本或selector失效时报告未解析。
- Cue可选；设计状态、音频素材状态、文字审查/实际听审状态、版权状态和时间依据分别管理。
- 不存在的素材、未完成的实际听审或未知版权不能被编译结果自动提升为已生成/已听审/权利已确认。
- schema_version和scope显式校验；缺失版本、错误类型、显式null/畸形scope、错误record形状均有拒绝路径。
- 共享编译入口正确区分P13 audio请求与P12 video请求。

判断：与“P12负责段内声画同步，P13负责独立配音/音乐/声音设计及后期接口；Cue可选，证据状态独立，不以文字编译成功冒充音频完成”一致。

## 3. P13项目来源与P12声音引用

已核对：

- 项目模式从登记的P13声音计划读取记录，并解析P12 generation_segment中的sound_refs。
- 返回来源版本和跨阶段覆盖数量，输出引用到的声音事实。
- P12记录引用只选择被明确引用的P13声音记录，不把同工作线所有非相关声音事件混入。
- 同工作线Cue按其独立设计范围纳入，不要求每条Cue都必须由P12逐条引用。
- P12来源revision不匹配时拒绝，不把过期声音计划当作当前事实。

判断：测试覆盖P12→P13声音事实传递和P13独立Cue层，不把两阶段声音记录混为同一来源。

## 4. P13 CLI与输出保护

CLI测试验证：

- 标准输入JSON envelope与文本输出。
- 编译结果的operation、semantic_status和记录覆盖数量。
- 显式输出文件成功写入；不允许覆盖输入源文件。
- 重复JSON键拒绝。
- 编译失败时保留既有有效输出，不留下临时文件。

判断：符合只读源稿、显式输出授权、失败不破坏既有成果的机械边界。

## 5. P14交付包覆盖、引用和证据

### 5.1 目标覆盖状态

- 多批次输出顺序稳定，目标、批次及来源映射可追踪。
- 缺失目标、重复覆盖、缺失来源映射均不能静默通过。
- `not_applicable`、`not_provided`、missing、unindexed、malformed/invalid来源分别表达，不互相折叠。
- `not_provided`目标不能伪装成已被来源覆盖。
- 空expected_targets拒绝。
- plan-only reference可保留，不要求真实媒体文件；但缺少可用执行正文时状态为PARTIAL。
- 结构包编译成功仍固定为`NEEDS_REVIEW`、`NOT_ACCEPTED`，不自动等同专业验收或用户验收。

### 5.2 来源与授权

- revision过期、selector不存在、record_id缺失导致引用歧义时拒绝或报告诊断。
- 跨工作线引用必须由索引源记录显式授权shared；仅在请求中写shared=true不足以授权。
- 项目索引诊断区分未索引、格式损坏及来源缺失。
- CLI可解析项目剧本和P10资产来源；端到端的P10—P14多来源组合另由报告09核对。
- 项目源文件不能作为package输出目标；失败编译保留原输出。

### 5.3 风格基线

- 标记style_required的目标必须提供风格基线。
- 同一交付包不同批次的风格ID/版本/摘要须保持一致；确需风格组差异时要求明确理由。
- 风格基线字段类型、媒介分支和摘要格式均有负例。
- 风格基线结构通过仍不代表导演风格选择已完成专业确认。

判断：覆盖状态、来源引用、素材状态和风格基线测试与P14作为只读交付视图、保留证据缺口而不自动验收的规则一致。

## 6. 新发现：P14 Cue来源身份没有被测试

`test_cue_evidence_boundary_in_package`将`source_catalog[1].payload`直接替换成`bgm_cue`，但该source_catalog项原本的`artifact_id`仍是`p12-segments`；对应batch ref也仍指向`p12-segments`。测试没有建立独立P13 audio_editing_plan来源，也没有验证Cue的来源artifact/record身份。

这意味着测试只证明package会对一个载荷形状为`bgm_cue`的payload检查字段，不证明它能识别P13 Cue的正确来源，更不能作为P13→P14 Cue来源身份闭环的回归证据。

当前`n2d_package.validate_package()`对payload.kind为`bgm_cue`时调用`validate_cue()`，但这段测试没有建立“Cue必须来自P13声音计划记录”的来源负例。P13音频侧的`validate_audio_sources`另有P12引用解析测试，不能替代P14 package自己的来源身份测试。

- 问题：`AUD-D7-032`（S2，confirmed）。
- 建议：修正测试夹具，增加独立P13来源artifact及bgm_cue记录，package ref指向该P13来源；再增加把同一Cue错误挂在P12生成段artifact下的负例。应核对来源kind/阶段与record payload kind的一致性。
- 本批不擅自修改package实现；先通过测试契约明确P13 Cue来源身份，再按实际实现决定是否需要机械校验。

## 7. 本批问题判断

- 未发现把P13文字提示词编译通过等同实际配音/音频生成或听审完成的断言。
- 未发现空声音计划被解释成静音的断言。
- 未发现P12与P13声音事件/音乐Cue被强制合并为同一事实源的断言。
- 未发现P14覆盖完整即自动验收通过的断言。
- `AUD-D7-032`是本批唯一新增问题：P14 Cue来源身份测试使用了错误的P12 artifact上下文。
- `AUD-D7-017`原Cue结构/状态问题已由现有P13 Cue实现和对应测试覆盖；本批发现不重新打开Cue字段本身问题，而是补充P14来源身份回归缺口。

## 8. 边界

- 本批逐方法审查两个测试文件全部45项方法及关键编译/来源校验路径。
- 未运行测试/CI；结论为静态语义审查。
- 未修改音频/交付包脚本、技能、测试、fixture或真实项目。
- `AUD-D7-002`继续保持`needs_research`；仍有其他测试模块尚未逐方法审查。

**本批结论：** P13声音记录及P14交付覆盖测试总体符合现行规则；P14 Cue来源身份测试存在P12/P13来源混用，需补充独立P13来源与错误来源负例。
