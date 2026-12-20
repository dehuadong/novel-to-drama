# #728 已修项设计符合性核对与补齐

依据：[全任务门禁与用户决策设计](production-gates-and-decision-rights-design.md)；[机械门全量审查矩阵](production-mechanical-gates-audit-728.md)。本记录只核对已合并的修复项是否按照设计的契约执行，不把未修项算作完成。

## 结论

此前修复按发现 ID 推进、方向正确，但**不能标为完整设计验收通过**：多数新增失败仍只有 code/detail，缺设计的结构化门禁字段；V-01 曾存在边界预检与 validate_segment_sources 两套判据；也未建立 gate_id→文档/实现/测试映射。以下为已确认偏差与本轮可执行的补齐。

## 已合并项对照

| 发现 | 主要设计依据 | 已实现 | 设计符合性结论 |
|---|---|---|---|
| G-04 项目模型绕过 | §3 用户保留决定不得代填 | project_config 有 production_spec.video_model 才可 task | 部分：未绑定 decision_id/source=user/evidence 决策记录 |
| G-07 剧本摘要 | §4.1 输入版本、范围不可变 | checked_state 比较 state 记录的 sha 与实际文件 | 逻辑符合；诊断仍缺统一字段 |
| V-02 声线覆盖 | §4.1 装配/接缝覆盖 | 从对白事件推出必要声线集合并核对 voice_refs | 部分：诊断缺 owner/method 等字段 |
| V-03 span↔shot_map | §4.2 时间域与接缝 | 顺序/覆盖/区间/相位交叉核对 | 部分：诊断缺统一字段 |
| R-08 畸形 P11 引用 | §2.1 输出可定位 | 不再 TypeError，改为 INVALID_REFERENCE_LIST | 部分：未补设计字段 |
| V-01 登记视频跨阶段源校验 | §4.2, §5 唯一归属 | validate_segment_sources 接入并兼容 ordered_shots | 本轮移除重复边界预检后，判据唯一归属补齐 |
| G-01 音乐锚点 | §4.1 必读方法确实装配 | M03 包含音乐设计四子节 | 符合（内容覆盖） |
| G-03 context 来源 | §3 用户决定 vs 专业判断，§4.1 未知不当 false | 未注册 key 拒绝；未提供 optional 标 unknown + warning | 部分：unknown 警告缺 responsible_owner/required_method |

## 本轮补齐与仍列待办

1. **唯一归属（补齐）**：删除 registered_video_payload 的 entry/exit/source_versions 预检；只由 `validate_segment_sources` 判定。VIDEO_SOURCE_INVALID 的 detail 改带实际子诊断，保留定位。
2. **R-03（本轮修复）**：多生成段交付缺 continuity_review → `CONTINUITY_REVIEW_REQUIRED`；ordered_nodes 不覆盖 catalog 全部生成段 → `BOUNDARY_NODE_COVERAGE`；节点 scope 不符 → `BOUNDARY_SCOPE_MISMATCH`。

2a. **G-02（本轮修复）**：必填 context 缺项从 `NEEDS_DECISION` 改为 `CONTEXT_REQUIRED`（不再把专业 context 误报成用户决定）；已知用户保留的 `storyboard_artifact` 缺项仍返回 `NEEDS_DECISION`。允许值/责任方的结构化诊断字段仍属下文第3项未达标项。
2b. **G-05/R-04 部分守卫（本轮）**：生产与剧本 total state 的 phase 若 lifecycle=accepted 而 review_status 非 accepted（或反之），直接报 `ACCEPTED_REVIEW_STATUS_MISMATCH`；drama accepted 还须有非空 artifact_refs，否则 `ACCEPTED_WITHOUT_ARTIFACTS`。另加入 `ACCEPTED_WITHOUT_ARTIFACTS`: 任何accepted phase须有同phase登记的 artifacts（无artifact不能用accepted自述）。这只关掉最明显的自述矛盾；check 按真实记录重算 accepted、当前 P10 验收、合法撤回仍待完整 D 批实施。

2c. **R-01 audio 半部（本轮）**：`validate_audio` 必填字段删除旧 `script_locator/speaker_ref` 字符串契约，改为现行 record schema（sound_event_ref/speaker_ref/voice_profile_ref/script_ref/interval/performance_locator 等），同步更新 audio_input 夹具；登记 audio compile 已调用 `validate_audio_sources`，新增陈旧 sound_ref 回归。package 半部（登记 package 路径未调用 validate_package）因 manifest record 与 package payload 仍不同形，待后续统一后接入。

2d. **R-02（本轮）**：`validate_audio_bridges` 补 endpoint.segment_ref.record_id 与 edit_link.from_span/to_span 一致、endpoint scope 与 edit_link scope 一致、window.domain 等于 `segment:<record_id>`，新增两个负例。字段仍只有旧 code/location/detail，统一诊断契约仍未完成。

2e. **R-07（本轮）**：style recommend 的 UNRANKED 不再顶层 OK/空诊断；style_library CLI 与 storyboard style recommend 均返回 PARTIAL、退出2、诊断 `NO_EXPLICIT_METADATA_MATCH`，保留 recommendation_status 与 candidate_count，不误判为无候选。

2f. **R-05（本轮）**：`not_provided` 目标不再静默计作 OK；每项产生 warning `TARGET_NOT_PROVIDED`，包状态为 PARTIAL，coverage仍保留not_provided计数，不混入not_applicable/missing。

2g. **R-06 / G-09（本轮）**：无 sound_refs 时 validate_audio_sources 默认只选本 workline 音频，不再混入他线共享 record；historical=true 不再静默跳过，而产出 `UNVERIFIED` + `HISTORICAL_DEPENDENCY_NOT_RECHECKED`。

2h. **R-10（本轮）**：storyboard beat.script_refs 的元素必须为非空字符串（空串/None/Ellipsis等拒绝）；preview panel_mapping 复制 projection_ref 字段。新增对应断言。

2i. **V-06（本轮）**：`_speech_char_count` 不再只数ASCII/CJK字符；假名/韩文/扩展CJK按字，非CJK按word token，括号内舞台提示不计；新增回归。

2j. **V-09（本轮）**：摄影 angle/movement/purpose 的比对由双向子串包含改为规范化后严格相等，不再允许“平视”冒充“南侧略低平视”；新增负例。

2k. **用户决策记录（本轮基础）**：state schema 增加可选 decisions；production_decisions.validate_decisions 验证 decision_id/key/value/scope/source/evidence/decided_at/revision，decision_id唯一且source只能是user，并接入 checked_state；新增有效user/agent伪造/重复ID回归。仍未接入 task 消费/决策失效/与G-04/G-06/G-08联动。

2l. **G-06 部分（本轮）**：P11-T04 带 project_config 的 task 现在要匹配 state.decisions 中 key=storyboard_artifact、source=user 且 value 与 context 一致的记录；CLI 读取并验证 state decisions 后传入 task；无记录/值不符返回 NEEDS_DECISION。新增回归。尚未覆盖无 config mode、workline/time/scope 失效、panel_coverage 与完整范围验证。

2m. **G-05 部分（本轮）**：上游accepted不再只因state自述就标PASS；`validate_configured` 的 INPUT_Pxx 改为 UNVERIFIED + ACCEPTED_RECHECK_REQUIRED，直到真实门禁重算实现。这是fail-closed占位，不等于完成重算。

2n. **V-08（本轮）**：相位时码不再用所有时码总数，只统计同一镜`subject`中`镜内相位`标记之后的窗口，数量必须≥shot_map.phase_refs数量；台词时窗不能冒充相位时码。修正一个旧夹具（登记PH1+PH2却只有1个相位窗）。

2o. **G-10（本轮）**：SCOPE/PRODUCTION_REQUIREMENTS/AUTHORIZATION不再以config truthy判PASS；必须匹配state.decisions中同key、同value且source=user的记录才PASS，否则UNVERIFIED+USER_DECISION_RECORD_REQUIRED。新增匹配正例；更新旧all PASS断言。

2p. **R-09（本轮）**：validate_package在continuity_review有内容时，将catalog规范化为bridge索引并调用validate_audio_bridges，required桥不再只验形状，端点/窗口/scope/版本缺口会被实际解析；bridge诊断补severity。修正boundary_setup为合法窗口域与sound_event目录并新增window越界负例。

2q. **V-05（本轮，部分）**：capacity非satisfied不再一律VIDEO_CAPACITY_NOT_SATISFIED：unknown→VIDEO_CAPACITY_UNKNOWN，not_evaluated→VIDEO_CAPACITY_NOT_EVALUATED，partial→VIDEO_CAPACITY_PARTIAL（unmet仍保留具体diagnostic code）；compile与registered video两路共用capacity_failure_code。其余状态汇总仍待审。

2r. **R-01 package半部（本轮）**：注册compile package路径把delivery_manifest的coverage/target_map/artifact_refs适配为validate_package的source_catalog/expected_targets/ordered_batches并在主路径实际调用；ERROR→PACKAGE_STRUCTURE_INVALID，valid返回package_validation。新增主路径OK和错误拒绝回归。R01中audio路径此前已修，现两半都有实调。

2s. **G-08 授权重开（本轮部分）**：accepted 阶段变更不再只有一刀切拒绝：新 state.decisions 必须有新 decision_id、source=user、key=reopen_<PHASE>、scope含project+phase、value精确为{phase,from:原phase对象,to:新phase对象}，update-state与publish_pairs共用authorize_accepted_changes；无此授权/复用旧decision_id/删除旧accepted阶段仍 ACCEPTED_STATE_CHANGED。仍欠accepted前真实门禁重算、R04(drama)、P10分支等。

2t. **R-04 drama授权重开（本轮部分）**：screenplay-state schema增加decisions并校验source=user/唯一decision id等（drama自带实现，不导入storyboard runtime）；drama.py update-state改为authorize_accepted_changes，accepted变更需新decision_id、key=reopen_<PHASE>、scope含project+phase、value精确{phase,from,to}，旧decision id复用/缺失仍ACCEPTED_STATE_CHANGED。新增正反例。仍欠accepted真实重算等。

2u. **G-09字符串依赖（本轮）**：depends_on的字符串/无version条目不再永远UNVERIFIED；当唯一可解析目标确为accepted且有version时，按目标已接受版本重算为PASS并标version_unpinned/reason=UNPINNED_VERSION_RESOLVED_TO_ACCEPTED；未accepted或显式版本不符仍FAIL。新增正反例。

2v. **G-06 scope（本轮）**：task的storyboard_artifact决策匹配从项目级扩大到decision_scope；CLI读state decisions时传phase=P11和有值时workline。决策scope不含或不匹配phase/workline即NEEDS_DECISION，新增workline不符负例。

2w. **V-10 说话人归因（本轮部分）**：_speaker_at不再取全文最早名字；先排除“朝/向/对/跟/同/冲/望着/望向/看向/看着/盯着”后的受话者，优先最后分句的候选说话人，最后分句无候选时回退最早候选；并加“朝周砚说仍算林晚”“A看B，B说选B”正反例。原文仅查substring及source定位仍待。

2x. **V-04 多匹配code（本轮）**：合并同一sound-bridge判据为唯一gate_id SOUND-BRIDGE-ENDPOINTS（R-02/R-09同实现，保留两测试）；NEEDS_DECISION多匹配改为metadata_for_diag按message路由：storyboard_artifact→P11-STORYBOARD-DECISION、video_model→P12-PROJECT-MODEL、其余→TASK-CONTEXT-REQUIRED；无法确定仍不猜。新增路由回归。

2y. **V-07（本轮）**：6字/秒豁免不再靠任意关键词；必须同拍明确写全普通+短促+未指定演法+次要对白，并拒绝“不是/并非/不短促/非普通”等否定。独立关键词如“6字/秒”“次要”“无指定演法”不再豁免。新增6项判定回归。

2z. **V-08相位语法/区间（本轮补齐）**：新增_phase_time_windows，只认镜内相位后直接“时窗+冒号”或分号续接的相位窗；标记后说话者文本未在时窗后直接冒号的对白时窗不再冒充相位窗。窗口数量须≥phase_refs、每个须落在本镜local_interval内，越界报P12_PHASE_TIMECODE_OUT_OF_SHOT；两个码登记入P12-SPAN-SHOTMAP。新增越界与标记后对白负例；并修正i4旧fixture（原先只有1个真实相位窗，靠对白时窗凑数，已补第2个真相位窗）。

2aa. **V-04 底层validator覆盖（本轮）**：新增contract_result装饰器，production_storyboard.validate / production_audio.validate_audio / validate_audio_sources / production_package.validate_package的直接返回也接enrich_envelope；新增storyboard INVALID_REFERENCE_LIST→P11-REFERENCE-SHAPES、package CONTINUITY_REVIEW_REQUIRED→P14-CONTINUITY-REVIEW字段断言。仍未全量覆盖。

3. **统一诊断字段（仍未完成）**：已修项新增的错误/警告需按设计 §2.1 补 gate_id、field、actual、limit、requirement_source、evidence、responsible_owner、required_method。不得把旧 {code,detail} 当达标。
4. **门禁登记表（仍未完成）**：逐 gate 记录权威文档锚点、实现函数、阈值/算法来源、测试名称与判定层级；解决设计 §5 的防漂移。
5. **用户决策凭证（仍未完成）**：decision_id/key/value/scope/source=user/evidence/decided_at/revision 与 accepted 重算属尚未实施的 G-02/G-05/G-06/G-08/R-04；目前不能称用户锁已完成。
6. **批次命名**：此前 PR“A批”指审查报告的 P1 优先组；设计 §7 的 A=只读审查，B=统一门禁输出，C=决策记录，D=阶段接缝，E=全量回归。后续改称发现 ID 与优先级组，避免与设计批次混淆。

本记录不修改设计规范，只记录实际符合性和补齐；执行进展以 #728 工单与各 PR 为准。

## 后续改进顺序（防丢失）

本顺序也已写入 #728 正文，按用户要求保留防止长任务丢失。

1. 冻结零散修复：PR #737 为唯一整改分支，不另开PR、不请求合并。
2. 先补规范设计基础：统一诊断对象；gate_id 登记表；用户决策记录；accepted 按真实记录重算及合法撤回/重开。
3. 回填已修项：已合并8项及PR #737待合并修复逐项接入统一诊断和门禁登记；未达契约不得标“已完成”。
4. 完成剩余A批P1：G-05完整、G-06、G-08完整、R-01 package、R-04完整。
5. 完成剩余P2/P3：G-10、V-04、V-05、V-07、V-08、V-10、R-09，以及G-09字符串依赖。

验收：矩阵ID → 设计条款 → gate_id → 实现 → 正反例测试；覆盖假PASS方向；全量回归通过、#728逐项勾清后，才对PR #737一次性请求合并确认。

## 门禁登记表（开发登记与运行时分離）

开发侧的审查登记保留在 [production-gate-registry-728.json](production-gate-registry-728.json)：含 gate_id、audit_id、codes、requirement_source（设计/审查依据）、implementation、tests、judgement、responsible_owner、required_method，供开发验收追溯。

技能运行时的最小契约单独放在 [mechanical-gate-contract.json](../../.agents/skills/storyboard-director/references/mechanical-gate-contract.json)，只含 gate_id、codes、requirement_source（技能文档/锚点）、responsible_owner、required_method、judgement；不含 docs/implementation、tests、audit、issue 编号或实现函数信息。gate_id 用语义名（如 P12-SPAN-SHOTMAP）而非工单号。runtime 契约与开发登记的 gate_id 一致，并由 tests/test_production_gate_registry_728.py 断言 runtime 不含开发字段。production_gate_contract.py 只读 runtime 契约。

这完成了设计 §5 登记的初始骨架（诊断补全仅覆盖 registered codes 的 CLI 输出与部分 validator；多匹配 code、旧诊断全量回填仍未完成；用户决策记录、accepted 真实重算与完整重开仍未完成），因此第2步不能视为完成。
