# N2D 统一命令行与开发工具

仅使用 Python 标准库，要求 Python 3.10+，无需安装第三方依赖。

## 新布局：统一入口

以下命令从技能仓库根目录运行，FILE、ROOT、INPUT均替换为实际路径，不规定配置文件名或目录名。

```bash
python scripts/n2d.py init --config FILE --root ROOT --input INPUT
python scripts/n2d.py init --config FILE --root ROOT --input INPUT --apply
python scripts/n2d.py config --config FILE --part production
python scripts/n2d.py task N2D-P0-T01
python scripts/n2d.py task N2D-P11-T01
python scripts/n2d.py task N2D-P11-T03 --context CONTEXT_JSON
python scripts/n2d.py resource p0-entry
python scripts/n2d.py storyboard validate --input STORYBOARD_JSON
python scripts/n2d.py storyboard apply-events --input STATE_EVENTS_JSON
python scripts/n2d.py project query --config FILE --workline LINE --kind storyboard --id STORYBOARD_ID
python scripts/n2d.py project query --config FILE --workline LINE --kind sound_event --id SOUND_EVENT_ID
python scripts/n2d.py compile package --input PACKAGE_JSON --config FILE --workline LINE
python scripts/n2d.py check --config FILE --part production --phase P10
python scripts/n2d.py check --config FILE --part production --phase P11 --workline LINE
```

当前统一文字编译入口支持 `compile image|preview|video|audio|package`。image复用九个锁定资产模板；preview按已确认面板映射逐页装配。既有template、storyboard及style-library入口保留。实际媒体生成不适用。

统一入口输出JSON；0表示本次机械操作成功，1表示检查失败，2表示未决或无法完成。PARTIAL/UNVERIFIED不是通过；参数解析错误输出INVALID_ARGUMENTS JSON诊断；--help仍输出帮助文本。scope、input_versions及coverage按实际操作返回任务、资源、配置契约版本、剧本版本及检查覆盖计数；未登记版本不推测。当前任务定义已登记P0、P10、P11、P12、P13、P14任务；P11条件资源按复杂空间、动作复杂度和术法/VFX实际需求调用。P13声音记录可通过共享项目查询索引；compile audio已支持基于显式P12/P13引用生成文字声音提示词；compile package已支持基于P10–P13显式来源与目标映射生成P14文字交付视图。不得把机械结果当内容验收或自动推进依据。


## 退出码

- `0`：没有错误级失败；仍可能有警告。
- `1`：存在错误级失败。
- `2`：参数、项目目录或报告输出不可用，无法完成核验。

## `check` 命令的实际范围

`python scripts/n2d.py check --config FILE --part PART --phase PHASE [--workline LINE]` 是当前保留的按需项目检查入口。它读取配置指定的状态文件，检查项目/阶段范围一致性；制作部分检查剧本输入、用户授权与制作范围是否已提供；P11—P14可按工作线核对上游阶段已登记的accepted产物及依赖记录。缺少证据时返回UNVERIFIED或PARTIAL，不推断内容正确，也不自动推进阶段。

该命令不是旧式全项目验收器，不执行以下工作：逐回正文校勘、完整剧本质量审稿、人物动机/因果判断、镜头空间与动作合理性判断、真实图像/视频/音频效果评价。此类事项由对应阶段专业技能完成。

## 其他工具边界

- `init`：按用户提供的配置初始化项目状态；预演默认不写入，只有明确使用`--apply`才执行写入。
- `config`：读取指定项目配置中的阶段部分。
- `task` / `resource`：解析注册任务及其资源，不自动判断项目产物是否已验收。
- `project query|context|affected`：读取项目索引、上下文或受影响产物关系；不自动重写下游产物。
- `compile image|preview|video|audio|package`：按显式输入和引用编译文字提示词/交付视图；编译成功不代表专业验收或媒体已生成。
- `storyboard validate|apply-events`：验证故事板结构或应用明确提供的状态事件。

项目状态、依赖和产物索引只是执行辅助信息；内容审查及用户验收始终独立。CI仅测试技能包、开发脚本和测试，不运行真实项目检查。

### project affected 局部影响（ME05-E-T14/T15）
变化输入可附加 `selector: {"kind":"field","path":["appearance","face"]}`；构建引用的 Ref.selector 使用同一结构。仅明确不相交的字段路径可排除直接构建边；父子路径、缺失或未知选择器保守纳入。选择器由调用者声明，不代表已核实实际差异；传递构建边仍保守传播，不自动重编或撤销验收。旧输入不变。

### 编译资源版本（ME05-E-T16）
`compile image` 可指定 `template_sha256`（锁定模板正文摘要）；图像、预演、视频、声音编译可声明 `style_ref: {"id":"01","version":"实际卡版本","sha256":"可选内容摘要"}`。风格摘要按完整卡 JSON 的 UTF-8、键排序、紧凑分隔符计算。版本不符拒绝编译；JSON 输出的 `input_versions.resources` 记录解析身份。未声明风格不推断，声明身份不证明专业参数已正确使用。未声明风格不推断；纯文本输出不包含管理封套。

## Production workflow state

P10—P14 task state, task suspension/resumption, artifact registration and user-confirmed phase handoff are handled by the shared workflow state. Stage artifact paths are supplied by the owning phase; P0 does not configure phase output directories.

Examples:

```bash
python scripts/n2d.py workflow status --config path/to/production-config.json
python scripts/n2d.py workflow task-set --config path/to/production-config.json --task N2D-P12-T03 --status in_progress
python scripts/n2d.py workflow suspend --config path/to/production-config.json --task N2D-P12-T03 --by-task N2D-P10-T03 --reason "人物服饰资产需要修订" --resume-condition "P10资产审查完成" --resume-locator "P12生成段03/镜头C03提示词段落"
python scripts/n2d.py workflow resume --config path/to/production-config.json --task N2D-P12-T03 --condition-met
python scripts/n2d.py workflow artifact-register --config path/to/production-config.json --artifact-id A-P10-CHAR-001 --owner-phase P10 --path "custom-assets/人物/角色母版.md" --revision r1 --kind asset_supplement --workline yonger
python scripts/n2d.py workflow phase-submit --config path/to/production-config.json --phase P10 --report-path "custom-assets/P10阶段报告.md" --artifact-ref A-P10-CHAR-001
python scripts/n2d.py workflow phase-confirm --config path/to/production-config.json --phase P10 --decision accepted --note "用户确认P10阶段交付"
```

Add `--workline` and `--range` when operating on a non-default scope. Before a phase handoff, all registered tasks for that phase and scope must be completed or explicitly cancelled. Handoff records bind the submitted report and artifact versions by SHA-256. Before `phase-submit`, mark every task registered for that phase and workline/range as `completed` or explicitly `cancelled` with a reason. The submit operation records the exact task list, report digest and artifact digests; confirmation rechecks them. P13 may be submitted without artifacts only when the user will explicitly confirm `not_applicable`.

### P11 storyboard archive registration

P11 owns the actual storyboard source path and organization. The complete text storyboard remains the professional source of truth; its machine-readable `storyboard` record is embedded in the same Markdown source, preserving scene/beat/shot/phase/instance/state-event/panel relationships. Shot IDs, phase IDs, panel IDs and storyboard IDs are distinct. The shared artifact registry stores only the actual locator and P11 task/range ownership.

Register a storyboard source only after it contains a valid top-level `N2D-RECORD` with `kind=storyboard`, a project/workline scope, a `uses` list of canonical P10 asset refs (empty only when the storyboard uses no P10 assets), and a payload accepted by `n2d_storyboard.validate`:

```bash
python scripts/n2d.py workflow artifact-register --config path/to/production-config.json --artifact-id A-P11-STORY-001 --owner-phase P11 --owner-task N2D-P11-T04 --path "P11-分镜故事板/第01集/文字分镜.md" --revision r1 --kind storyboard --workline line-a --range episode-01
python scripts/n2d.py project query --config path/to/production-config.json --workline line-a --range episode-01 --kind storyboard
python scripts/n2d.py compile preview --config path/to/production-config.json --workline line-a --range episode-01 --input preview-request.json
```

The preview request's `scope` must include the same project, workline and range; `storyboard_ref` must identify the registered P11 storyboard artifact and current revision. P10 asset references in `uses` must include their source range as well as artifact_id, record_id and revision. Missing or stale P10 refs are diagnostics, not grounds to invent replacement assets in P11. Return to the relevant P10 task, archive the asset there, then resume the original P11 task.

P14 package compilation that consumes batch-scoped P10/P11 sources must also specify `--range RANGE` (or `--range '*'` for explicit all-batch coverage). The package resolver matches only the scope fields declared by each canonical Ref; when a legacy ref omits range, it is accepted only if it resolves uniquely in the scoped source catalogue.

### P10 asset archive registration

P10 owns its asset archive path and source organization; P0 does not configure them. Existing P10 Markdown sources are reused. New projects may use the P10 default root `P10-视觉资产/` or a project-specific path. The source Markdown contains the professional `N2D-RECORD` records; the shared production artifact registry stores only the actual source locator, phase/task owner, revision and scope (not a duplicate asset ledger).

Register a P10 master inventory or incremental supplement only after its Markdown source exists and contains valid top-level `asset`, `variant` or `image_target` records:

```bash
python scripts/n2d.py workflow artifact-register --config path/to/production-config.json --artifact-id A-P10-ASSET-INV-001 --owner-phase P10 --owner-task N2D-P10-T01 --path "P10-视觉资产/资产总盘点.md" --revision r1 --kind asset_inventory --workline line-a --range all
python scripts/n2d.py workflow artifact-register --config path/to/production-config.json --artifact-id A-P10-ASSET-SUP-001 --owner-phase P10 --owner-task N2D-P10-T04 --path "P10-视觉资产/补充资产/第01-04集.md" --revision r1 --kind asset_supplement --workline line-a --range episodes-01-04
```

Query by explicit workline and range:

```bash
python scripts/n2d.py project query --config path/to/production-config.json --workline line-a --range episodes-01-04 --kind asset
python scripts/n2d.py project query --config path/to/production-config.json --workline line-a --range episodes-01-04 --kind variant
python scripts/n2d.py project affected --config path/to/production-config.json --workline line-a --range episodes-01-04 --input changed-source.json
```

`--range '*' ` on a project query performs an explicit all-batch scan for impact analysis; omitting `--range` on batch-scoped P10 sources returns a coverage warning instead of claiming complete coverage. `range=all` on an artifact denotes a master source valid across all ranges. Batch-specific sources are visible only in that range unless explicitly listed in `--shared-with-range`. P10 registration requires `--owner-task` and `--range`; the tool validates record structure and rejects content changes made without advancing the revision. It does not create directories or generate creative asset content.

The workflow command records explicit state changes only. It never advances the current phase automatically. The `resume` command requires `--condition-met`; phase confirmation requires an existing submitted report. P13 may be confirmed as `not_applicable` only when the user explicitly decides not to use that phase.
