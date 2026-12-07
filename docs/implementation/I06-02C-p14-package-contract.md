# I06-02C：P14交付覆盖与文字汇编契约

状态：实现候选，待测试与PR验收。依据R06 §3/§5/§7、ME05-D2/D4/E1–E5及I05跨阶段声音研究。

## 命令

`python scripts/n2d.py compile package --input FILE [--config FILE --workline LINE] [--output PATH] [--format json|text]`

- 默认只读；仅显式 `--output` 写入。
- `FILE=-` 从stdin读取。
- JSON封套遵循统一 `schema_version/operation/scope/input_versions/status/result/diagnostics/coverage`。
- 文本格式只输出派生执行稿正文。
- 结构编译不等于专业审查；输出固定声明 `semantic_status=NEEDS_REVIEW`、`acceptance_status=NOT_ACCEPTED`、`media_readiness=NOT_APPLICABLE`。

## 输入契约（schema_version=1）

- `scope`: 显式 `project`、`workline`。
- `baseline_refs`: 可选的基线键到冻结revision映射。
- `source_catalog`: 从共享项目查询索引取得的来源目录，每项含 `scope`、`artifact_id`、`revision`、可选 `record_id`。它是解析目录，不复制专业正文。提供 `--config` 与 `--workline` 时由CLI实时读取项目索引并覆盖输入中的目录；两参数必须同时提供，且输入scope必须匹配。
- `expected_targets`: 用户/项目已批准的实际交付目标范围；每项至少含唯一 `id`，可选 `kind`、`status`。状态支持planned/reviewed/accepted/not_applicable；计划素材合法，不构成媒体门禁。
- `ordered_batches`: 按交付顺序排列的批次。每批含唯一 `id`、`target_ids`及可选 `artifact_refs`。
- `artifact_refs`: 每项含 `ref`（scope/artifact_id/revision及可选record_id/selector）、可选 `baseline_key`、可选 `shared=true`及派生的 `execution_text`。引用须在source_catalog中按项目/工作线/产物/revision/record_id解析；跨工作线引用须显式shared。revision与baseline不一致报告STALE_REFERENCE。

## 诊断与状态

检查目标缺失/重复、批次重复、未知目标、来源引用无效或未解析、基线版本漂移、跨工作线引用、执行正文未提供。错误返回ERROR及退出码1；存在未提供执行正文等警告返回PARTIAL及退出码2；完整结构返回OK及退出码0。未提供正文不伪造正文，也不把计划媒体视为缺失媒体。引用无法解析不得静默算作已闭合。

## 输出与事实源边界

每批按ordered_batches顺序生成独立标题与可复制正文；正文不包含artifact_id、record_id等管理映射。未提供执行正文的批次显示明确未汇编提示，不以“同上”代替。package是派生视图，不是可编辑事实源；修订须回到P10/P11/P12/P13对应源稿。不得从文本相同推断原对白或事件相同。不得自动更新旧依赖、撤销历史验收、推进阶段或标记accepted。

本批不执行完整artifact-manifest迁移、不实现通用affected传播、不读取/生成真实媒体。实际项目接线及跨阶段CLI集成回归由I06后续批次验收。


## I06-02D补充：项目索引引用解析
使用 `--config` 与 `--workline` 时，CLI将读取production状态中已登记的P10资产、P11故事板、P12生成段/参考计划、P13声音记录，并把只读索引结果交给package验证器；同时登记项目配置明确指定的实际剧本输入（artifact_id缺省时使用`script-input`，record_id缺省时使用`SCRIPT`）。不创建新台账。
Ref按project/workline/artifact_id/revision及可选record_id精确解析；索引记录提供sha256时，引用必须携带同一sha256才能冻结内容，缺少摘要报告UNPINNED_REFERENCE并降为PARTIAL，摘要不一致报告STALE_REFERENCE；若未提供record_id且匹配多条记录，报AMBIGUOUS_REFERENCE。selector采用记录payload内JSON Pointer（如`/id`、`/ordered_spans/0`）；不存在即报UNRESOLVED_SELECTOR。跨工作线引用必须同时满足调用项`shared=true`及索引记录`access.shared=true`。可选sha256不匹配报STALE_REFERENCE。CLI封套记录本次解析到的来源revision与sha256。
注意：当前索引器只解析已经使用N2D-RECORD锚点登记的结构化记录；未索引的P10–P13内容仍报告项目索引诊断，不推断不存在。执行正文仍须由已确认来源及相应专业编译结果提供，package不把任意JSON payload自动改写成专业提示词。


## I06-02D补充：交付目标—来源映射
每条batch的artifact_ref必须显式提供`covers_target_ids`，且只能指向本批次`target_ids`中的适用目标。目标列入批次但没有任何来源引用映射时报告TARGET_WITHOUT_SOURCE_MAPPING，不计入covered；目标未列入批次报告MISSING_TARGET_COVERAGE。状态为`not_applicable`的目标不要求批次覆盖，也不能被来源映射为实际交付目标，单独计入`not_applicable`。该映射只表达来源覆盖关系，不自动判断专业语义完整性。


## I06-02D-2：P12生成段专业编译的项目索引接线
`compile video --input SEGMENT.json --config PROJECT.json --workline LINE`在原有七段式结构验证与编译基础上，调用既有`validate_segment_sources`，从共享项目索引解析P11故事板边界、P12参考计划及P10资产引用。项目/工作线必须与配置一致；跨工作线资产仅在项目索引明确`shared_with`授权时允许。将跨阶段诊断和引用版本写入编译封套；不重写P11/P10事实，不生成实际媒体，不改变七段式正文规则。未传`--config/--workline`时保持既有独立编译行为。


## I06-02D-3：P13声音编译的项目索引接线
`compile audio --input AUDIO_REQUEST.json --config PROJECT.json --workline LINE`从共享项目索引读取P13 `voice_profile`、`utterance`、`sound_event`、`edit_link`记录，作为P13唯一声音事实源；不从请求文件复制或重建专业声音正文。按当前项目/工作线核对scope，并检查P12 `generation_segment.sound_refs`对P13 `audio_editing_plan`记录的显式引用、revision及可选sha256；跨工作线仅接受索引明确授权的共享记录。若P12有声音引用，则只编译被引用的P13记录；无P12声音引用时允许编译当前工作线全部P13声音记录。编译封套记录实际使用的来源版本，包括产生该声音引用的P12生成段记录及被消费的P13声音记录。此接线只做结构/引用完整性检查，不进行试听、配音、混音或版权法律验收。未提供项目参数时保留原独立音频编译行为。


## I06-02D-4：P14状态区分与来源安全保护
P14目标状态新增`not_provided`，与`not_applicable`分开统计：not_provided表示目标仍在批准范围但当前尚无可交付来源/正文，不计为covered，也不误报为缺失或不适用；not_applicable表示经确认不适用。二者均不得映射为已有来源覆盖。未登记结构化记录的项目源报告`UNINDEXED_SOURCE`（PARTIAL），结构化记录损坏/重复/非法则ERROR；未提供执行正文仍报告`EXECUTION_TEXT_UNAVAILABLE`，不与源未索引混淆。P14 coverage分别统计`not_provided`、`not_applicable`及`unindexed_sources`。
项目配置模式下，汇编前固定生产状态文件、所有被索引来源文件及剧本输入的SHA256；临时文件写入前和替换目标前再次校验。任一源文件在编译期间变化/删除即失败，保留原输出；项目源文件本身不得作为输出目标。临时文件无论成功或失败均清理。该保护是写入前快照校验，不宣称能锁住外部进程在最后校验瞬间之后的文件变更。


## I06-02D-5：实际消费来源版本清单
项目配置模式下，`source_catalog`是只读查询目录，可能包含当前包未引用的项目记录；`input_versions.resolved`只列出`ordered_batches[].artifact_refs[]`实际引用且唯一解析的来源版本，不把目录中未消费的记录误报为本次交付输入。项目配置、生产状态及索引源仍可纳入写入保护快照；保护范围不等于实际消费清单。P14仍是派生交付视图，不复制或重建P10–P13事实源。

## I06 后续：显式依赖影响分析（PR #134）

`project affected` 的变更输入可附已有P14 package请求对象（`package`），scope须一致。既有uses及P12入口/出口/参考计划和资产引用用于追踪，返回`affected_batches`及对应target_ids。CI #7256通过286项测试，合并提交`054a65ed`。只读，不自动发现所有包、不自动重编、不撤销历史验收；未登记依赖及选择器精确影响仍需专业复核。

## I06 后续：P12条件整句输入（PR #135候选）

`compile video` 的七节仍支持原字符串，或每节使用`{"ordered_nodes":[{"kind":"text","text":"固定正文。"},{"kind":"conditional","condition_status":"include","text":"\n已确认适用整句。"}]}`（JSON中换行须转义）。条件状态仅include/exclude；未决拒绝。整句自身包含标点及换行，不解析表达式；最终正文仍执行原七节、素材token和未解析槽检查。专业条件由调用者确认，不因计划媒体未生成而排除引用。此处为接口候选说明，测试通过及技能入口接线须另有证据。
