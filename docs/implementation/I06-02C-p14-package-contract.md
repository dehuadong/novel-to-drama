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
