# I11-18：P13声音、配音、音乐与声画剪辑专业方法测试断言语义审查（D7）

- 批次：I11-18
- 子Issue：[#487](https://github.com/dehuadong/novel-to-drama/issues/487)
- 审查维度：D7测试有效性；同时交叉核对D2/D4/D5/D6相关接口
- 审查基线：PR #486合并提交 `ac3fb80e028678dc23f3d6ee6fdcfaa9f12608a3`
- 审查分支：`audit/i11-18-p13-test-review`
- 状态：`reviewed_static_partial`
- 方法：技能规则—任务定义—资源注册—记录Schema—编译/索引实现—测试输入与断言逐层反向核对
- 本批未运行Python测试、CLI、CI或真实音频/配音/音乐媒体验证。

## 1. 总体结论

P13正式入口及T01—T04、M01—M04的资源注册完整；四类基础声音记录和可选BGM Cue记录均已进入结构化索引/编译路径。T03三项音乐子任务有显式决策字段，T04对P12-M07与P13-M03采用条件装配。没有发现新的P13任务/模块注册漏载，也不重新打开已解决的AUD-D7-017（Cue结构化记录）或AUD-D7-026（输入信封校验）。

本批发现两项新的测试断言语义缺口，均为confirmed/S2：

- **AUD-D7-080：** Cue证据状态负例测试被多个同时存在的前置缺陷干扰，无法证明各个证据门槛分别生效。
- **AUD-D7-081：** 逐句配音记录的剧本来源定位与原对白逐字一致性没有可验证的正反例；当前测试只证明`script_locator`是dict且`original_text`存在/可编译。

这两项均是测试覆盖不足，不据此认定P13专业设计本身错误，也不把文本编译通过等同真实音频完成。

## 2. 审查范围与覆盖盘点

### 2.1 专业入口、任务和模块

完整核对：
- `.agents/skills/audio-editing-design/SKILL.md`：P13入口、T01—T04、模块导航及P12/P13事实边界。
- `references/voice-sound-music-editing.md`：M01—M04、可选BGM Cue Sheet、Cue字段纪律、音乐检索/原创音乐提示词和剪辑声画关系。
- `task-definitions.json`：P13-T01—T04全部四项。
- `resource-registry.json`：P13入口、四项任务、M01—M04全部九个资源ID。
- P12-M07对白/声音同步、P12-M02生成段时间预算及P11 EDIT-M05声画剪辑接口。

| 任务 | 必需模块 | 条件决策/资源 | 静态核对 |
|---|---|---|---|
| P13-T01 | M01 | 无 | 角色声音基准 |
| P13-T02 | M02 | 无 | 逐句配音、原对白 |
| P13-T03 | M03 | `bgm_cue_sheet`、`music_search`、`original_music_prompt`三项显式决策 | 可选Cue/检索/原创音乐分支 |
| P13-T04 | M04 | `segment_audio`为true时装配P12-M07；`music_cue`为true时装配P13-M03 | 跨阶段条件装配 |

T03三个选择共享M03正文资源，因而true/false时M03均被装配本身不是漏载；技能正文要求按各决策跳过不存在的子任务。T04缺失决策会触发NEEDS_DECISION，启用与禁用分支的模块选择有对应测试。

### 2.2 测试文件盘点

| 文件 | 函数数 | 本批审查 |
|---|---:|---|
| `tests/test_n2d_audio.py` | 20 | 全部逐项审查 |
| `tests/test_n2d_sound_records.py` | 10 | 全部逐项审查 |
| `tests/test_n2d_resources.py` | 86 | 全部盘点；3个P13专属任务/装配测试逐项审查 |
| `tests/test_n2d_integration.py` | 1 | 端到端P10—P14共享索引测试及P13消费链 |
| `tests/test_n2d_p12_integration.py` | 31 | 全部盘点；只检查P12/P13声音引用边界，不重复I11-17完整P12审查 |
| `tests/test_production_prompt_contract.py` | 11 | 全部盘点；P13项为入口引用/文件存在性检查 |

另按实际调用读取`scripts/n2d_audio.py`与`scripts/n2d_project.py`中的记录校验、Cue校验、编译、索引、查询、版本引用和P12声音引用解析。

### 2.3 现有有效覆盖

**音频编译与记录：**
- 显式记录类型编译、来源保留、重复对白不去重、并行声音事件不机械累加时长、空声音计划不等于静默。
- 缺少utterance必需字段、布尔值冒充时间整数、重复记录ID、错误Schema/scope/记录形状的拒绝路径。
- Cue记录的可选创建、Cue ID/version、P13 source_layer、P12引用、时间/资产/审查/版权状态字段，以及编译输出保持NEEDS_REVIEW。
- 项目索引支持voice_profile、utterance、sound_event、edit_link、bgm_cue，按kind/ID查询，携带revision/SHA-256并隔离工作线。
- P12 sound_refs可按记录/来源版本解析；过期revision与无效selector有拒绝路径。
- P10—P14端到端测试构建P13声音记录和Cue，经过共享索引、P12声音引用及P14 package来源消费。

**任务资源：**
- P13四项任务和M01—M04注册、锚点装配有覆盖。
- T03缺少决策会阻断；三项决策分别有true/false装配路径。
- T04缺少决策会阻断；P12-M07、P13-M03各有启用/禁用分支。
- `test_p13_audio_reference_is_wired`只证明技能引用文件存在，不作为专业方法行为测试。

## 3. 新增问题

### AUD-D7-080 — Cue证据状态负例被其他前置条件混淆

**状态：confirmed / S2**

证据：
- `tests/test_n2d_audio.py::test_optional_cue_and_independent_evidence_states`
- `tests/test_n2d_sound_records.py::test_optional_cue_index_query_and_version`
- `scripts/n2d_audio.py::validate_cue`

当前测试先创建一个`audio_asset_status=not_created`、`review_status=text_reviewed`、`rights_status=unknown`、`time_basis=estimated`、`relation_to_p12=none`的Cue，然后逐一修改字段并只断言整体status为ERROR：

1. 将review_status改成audio_reviewed时，因audio_asset_status仍为not_created且缺少audio_review_evidence而失败；测试没有构造已创建素材但缺听审证据的隔离负例。
2. 将rights_status改成verified时，同样因素材仍为not_created且缺rights_source而失败；没有隔离验证“素材已存在但缺授权来源”。
3. 将time_basis改成actual时，同时缺少actual_in_out和actual_time_evidence；没有分别验证时间区间和实际时间证据门槛。
4. 将relation_to_p12改成replace时，同时缺少p12_audio_refs与relation_basis；没有隔离验证替代关系的原因、范围、批准依据及来源引用。

因此这些断言只能证明“该组合整体无效”，不能证明每项状态规则分别拒绝了其对应的缺失证据。sound-record索引测试把rights_status改为verified时，素材状态仍为not_created，也存在相同混淆。

**缺失测试：** 为每个证据状态准备其余字段均有效的基线；每次只移除/破坏一个目标证据字段并断言对应诊断；同时提供满足该项证据条件的正例。保持`text_reviewed`不等于`audio_reviewed`、声明来源不等于证据真实性已核实的边界。

### AUD-D7-081 — 逐句配音未验证正式剧本来源定位及原文一致性

**状态：confirmed / S2**

证据：
- P13-M02要求每句保留正式剧本原对白，不擅自增删改写。
- `scripts/n2d_audio.py::validate_audio`只要求utterance的`script_locator`为dict、`speaker_ref`和`original_text`为非空字符串；编译器直接输出传入的`original_text`。
- `scripts/n2d_project.py::records`对utterance的`script_locator`也只做dict类型检查；`build_refs`没有把该字段作为剧本事实源引用解析。
- `tests/test_n2d_sound_records.py`的合成script_locator包含artifact_id/revision/selector，但没有断言其能解析到项目正式script_ref或对应原文。
- `tests/test_n2d_audio.py::test_missing_required_utterance_field_fails`只测试original_text缺失；`test_duplicate_dialogue_text_is_not_deduplicated`只验证相同文字的两条记录都保留。
- `tests/test_n2d_integration.py`端到端P13声音记录消费未提供剧本原文不一致的负例。

当前测试不能防止错误/过期script_locator、错误台词原文、称谓/否定词/句尾被改写或记录指向另一句台词时仍通过结构编译。

**缺失测试：** 至少覆盖有效正式剧本Ref与定位的正例、script_locator缺字段/过期版本/错误来源的负例，以及original_text与被引用剧本片段不一致的负例；重复台词需以不同源定位区分，不能按文本去重。具体机械校验边界需与正式script_ref/selector契约一致，不在本审查批次擅自设计或修改实现。

## 4. 历史问题去重与继承

- AUD-D7-017保持resolved：当前Cue已成为第五种结构化记录类型，支持索引/查询/版本及字段校验；本批080仅针对测试断言未隔离验证各证据门槛，不重新打开Cue结构化能力问题。
- AUD-D7-026保持resolved：当前缺失schema_version与scope类型负例已在现有测试覆盖，本批不重复登记。
- AUD-D7-027保持resolved：现有P10—P14端到端共享索引测试已覆盖P13声音/Cue来源消费。
- AUD-D7-032继续confirmed：属于P14 package中Cue来源身份正反例，非本批P13专业方法范围。
- AUD-D3-001继续追踪P13自然语言路由局部修改、音乐检索/原创分流及版权回退，不重复登记。
- AUD-D4-006继续needs_research：跨阶段专业模块条件装配与项目源记录查询的职责边界，不在本批扩大装配。
- AUD-D7-002继续needs_research / S1；本批指定文件审查完成不代表全测试集逐条断言审查完成。

## 5. 未发现与未验证事项

**未发现：**
- P13正式入口、T01—T04或M01—M04资源注册缺项。
- Cue结构化记录kind缺失（AUD-D7-017已解决）。
- T04跨阶段资源在已声明条件下无正反向装配测试。
- P12声音引用版本与工作线隔离的明显新增缺口。

**未验证：**
- Python unittest/pytest、CLI、GitHub Actions/CI。
- 真实配音、声音表演、音效设计、音乐生成/检索、实际剪辑、混音、播放和听审。
- 实际素材授权与版权证据真实性。
- 真实项目P13完整任务演练及真实模型是否遵守每项音乐子任务选择。

因此报告状态为`reviewed_static_partial`。读取测试源码不代表测试已运行通过；结构编译不代表声音专业质量或真实媒体验收通过。

## 6. 交付边界

本批仅新增本审查报告，并更新问题总登记与README索引。未修改P13技能正文、专业资源、任务定义、资源注册、Schema、脚本、测试、fixture、项目配置或作品内容。

## 7. 最终结论

I11-18完成Issue #487范围内P13 D7静态测试断言语义审查。P13入口/任务/模块注册及Cue结构化索引已有覆盖；新增AUD-D7-080与AUD-D7-081，均confirmed/S2，分别要求补齐Cue证据状态的隔离正反例，以及逐句配音的正式剧本来源/原文一致性正反例。

本报告不构成测试运行、CI、真实音频或P13全流程验收。AUD-D7-002继续needs_research/S1。
