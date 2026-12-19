# N2D-P11-DIR-OUTPUT-TEMPLATES｜DIR 导演叙事输出模板与 P11 事实源映射

本文件只定义 DIR 任务的输出结构、证据定位、正式落盘和下游消费。十项专业方法的适用条件、执行步骤及判断标准，以各自方法模块为唯一正本；本文件不复述方法，不构成新的事实数据库、状态台账、JSON Schema 或导演总控。

## 1. 输出权限与共同约束

### 1.1 三类任务的输出权限

| DIR 任务 | 输出 | 写回权限 | 正式承载位置 |
|---|---|---|---|
| N2D-P11-DIR-T01 导演叙事设计 | 导演读本及本次实际触发的叙事分析、下游依据 | 在用户授权的设计范围内建立/更新现有 `storyboard-development` 叙事内容；不改正式剧本或其他专业事实 | 现有 `storyboard-development` storyboard artifact 的 Markdown 正文 |
| N2D-P11-DIR-T02 诊断/授权修订 | 可定位问题、证据、首因、影响、建议及复验结论 | 诊断只读；仅在明确授权后修订 DIR 责任范围 | 诊断登记为独立 professional_review artifact；获准修订写回原 storyboard artifact |
| N2D-P11-DIR-T03 独立专业审查 | 审查范围、判据、证据、问题性质、责任方、影响及未决项 | 只读，不修改被审对象 | 与被审源不同的独立 professional_review artifact |

T02/T03 的启动、暂停、恢复和授权沿用既有 production-state.json 横向实例机制。T02 以 `diagnosis` 模式只读诊断、T03 以 `review` 模式独立审查时，完成必须有独立、已登记且与当前实例匹配的 professional_review evidence artifact（§12）；T02 以 `revision` 模式获准修订时不登记为独立诊断证据，按共享专业审查契约记录修订与复验。不新增状态 Schema。

### 1.2 来源信息

交付时优先引用已有生产配置、artifact 登记及独立 records JSON，不复制另一套元数据。必须能核实：

- 项目身份、workline、DIR 完整任务 ID 与任务定义版本；
- 用户指定的正式剧本真实路径、revision、SHA-256 及实际覆盖范围；
- `storyboard-development` storyboard artifact 的真实路径、artifact_id、record_id、revision；
- 实际覆盖的 scene/beat/shot/phase/panel 稳定 ID；
- 仅在实际依赖时引用 `visual-asset-prompt-design` 资产及其他专业源的 ID/版本；
- 证据来自剧本、`storyboard-development` 结构对象、专业源稿、真实媒体还是推断。

直接消费剧本时，按 storyboard-development 现行契约取得真实 script-input revision/SHA-256，并在 `storyboard-development` 独立 records JSON 的 `uses` 中登记 Ref（scope、artifact_id、record_id、revision、sha256）。间接消费沿既有 build_dependency 追踪。不得猜版本、用文件名代替版本、刷新旧消费基线或发明新引用字段。

### 1.3 事实与解释

所有输出均须区分：

- **剧本事实**：获准剧本明确写出的事件、人物、关系、台词、因果、时空和结果。
- **已批准设计事实**：已获授权并写入现有 `storyboard-development` 源稿的导演叙事决定。
- **导演阐释/体验目标**：对事实的解释及希望观众注意、理解或感受的内容，不自动成为世界事实。
- **推断/候选解释**：证据支持但尚未确认的理解，标明依据和反证条件。
- **待裁定/未验证**：缺少原文、版本、专业证据或用户决定，不得填成肯定事实。

不得新增剧情、台词、人物动机、世界规则、道具或视觉资产来填模板。真实观众体验只有经过真实媒体及相应观众验证才能报告为实测；文字推演不能替代实测。

### 1.4 方法正本索引

| 方法锚点 | 唯一专业对象 |
|---|---|
| `N2D-P11-DIR-M01` | 导演读本与剧本事实/叙事阐释 |
| `N2D-P11-DIR-M02` | 叙述来源、聚焦对象与认知视角 |
| `N2D-P11-DIR-M03` | 观众/人物知识关系、悬念与揭示 |
| `N2D-P11-DIR-M04` | 戏剧行动、策略变化与节拍边界 |
| `N2D-P11-DIR-M05` | 观众体验、情绪路径与张力传播 |
| `N2D-P11-DIR-M06` | 故事时序、叙述顺序与叙事空间 |
| `N2D-P11-DIR-M07` | 视觉母题、象征、隐喻、对照与留白 |
| `N2D-P11-DIR-M08` | 类型承诺、媒介策略与叙事尺度 |
| `N2D-P11-DIR-M09` | VO/OS 声部身份、叙事功能及声画信息关系 |
| `N2D-P11-DIR-M10` | DIR 诊断、授权修订与独立专业审查 |

表格只用于定位权威方法，不替代方法正文。模板按本次实际任务选用；不要求每次任务执行或填写全部十项方法。

## 2. P11 主产物与结构事实源

### 2.1 唯一主产物

`storyboard-development` 正式分镜固定为 P11-storyboards/<WL>/SC000001.md（一场一文件，SC六位稳定编号）；多集 `inventory.scene_unit_map` 启用时，分镜、面板及审查路径在 `<WL>/` 后加入所属 `<UNIT>/`，机器记录同相对迁移；实际生产面板按 selection_kind 分文件使用 panels/<SC>/<selection_kind>.md 与同相对 records JSON（只建所选类型），独立审查使用 reviews/SC000001.md；每文件与 records/<WL>/P11/ 下同相对路径 JSON 一一对应，不使用分集源稿、批次号或旧路径回落。

DIR 不建立第二个导演读本文件、信息矩阵数据库、情绪曲线文件、视觉母题台账或单独的导演版本。T01 正式设计写入对应 storyboard Markdown 源稿的稳定标题正文，以稳定标题、范围定位及 scene/beat ID 关联；不得把自然语言分析塞入结构化 JSON。项目尚无 `storyboard-development` storyboard artifact 时，按现有 `storyboard-development` 项目配置/登记流程建立主产物，不另开目录。

### 2.2 既有结构对象的引用边界

| 对象 | 可引用的既有字段/身份 | DIR 不得推定 |
|---|---|---|
| scenes | `scenes[].id`、场次范围与顺序 | 未登记的场入口快照字段语义 |
| beats | `beats[].id`、`scene_ref`、`script_refs`、`narrative_function`、`action_refs` | 节拍等于镜头、面板、动作相位或生成段 |
| shots | `shots[].id`、`scene_ref`、`beat_refs`、`camera`、`planned_duration`、`state_event_refs` | 机位、构图、焦段、切点或时长实测由 DIR 决定 |
| phases | `phases[].id`、`shot_refs`、`state_event_refs`、`action_ref`、`interval` | 相位自动构成节拍边界、剪辑切点或生成段 |
| actions | 现有动作 ID | 动作 ID 证明动作已完成或状态已改变 |
| instances/state_events | 现有实例、事件 ID 及引用字段 | DIR 自建状态副本或修改 `visual-asset-prompt-design` 静态资产 |
| panels | `panels[].id`、`source_refs`、`projection_ref`、`selection_kind`、`creates_cut` | 面板数量等于镜头数；面板边界自动授权切点 |

矩阵、分析和解释均为 Markdown 工作内容，以既有 ID 和剧本定位建立可追溯关系。不得增加 `director_notes`、`perspective`、`tension_score`、`motif_id`、`reveal_order` 等 JSON 字段。结构校验通过不代表叙事语义正确。

### 2.3 落盘与下游消费

1. **T01 整场/单集/局部设计**：写入对应 `storyboard-development` storyboard artifact 的 DIR 叙事段；局部设计仍写入所属场次的同一主产物，不另建副本。
2. **T02/T03 只读交付**：登记为独立 professional_review artifact，引用被审 artifact 路径、revision、精确对象 ID 和剧本定位；不得修改被审稿或以普通 Markdown、open_questions、任务关闭状态替代正式证据。
3. **T02 授权修订**：仅修改获准的 DIR 叙事段；影响节拍/镜头结构对象时由 storyboard-development 协调对象责任方处理。更新实际 revision、消费引用及既有 project affected 结果，并按原判据复验。
4. **整场消费**：storyboard-development T01 消费已批准 DIR 结论，结合 `N2D-P11-M01` 与其他专业交付作整场协调；T05 汇总 DIR-T03 结论。只有现有产物索引可检索的独立 evidence artifact 才是持久化审查证据。
5. **下游消费**：ACT/CAM/BLOCK/EDIT/REAL/MARTIAL/FANTASY 只消费与自身职责相关的已批准叙事意图；`shot-prompt-design` 消费已批准镜头/相位/状态引用及必要叙事意图，不复制本文件作为生成提示词；`audio-editing-design`/`ai-production-prompt-development` 按既有阶段契约读取所需引用。

## 3. 导演读本与叙事阐释

方法正本：`N2D-P11-DIR-M01`。仅记录本次实际覆盖层级，不把局部输入伪称全剧读本。

```text
## DIR｜导演读本与叙事阐释
范围：全剧 / 单集 / 连续场 / 单场 / 局部
剧本消费：真实路径｜revision｜SHA-256｜workline
P11 主产物：artifact_id｜record_id｜revision｜真实路径
覆盖定位：scene ID｜beat ID｜原文段落/行
叙事命题：
主行动与关键选择/代价：
本范围继承的承诺/未决问题：
各场/节拍入口 → 行动/信息变化 → 出口：
关键解释及原文证据：
反例/其他可成立解释：
观众理解目标与必须保留的证据：
暂不揭示/不可改变项：
导演阐释（与剧本事实分开）：
待核实/用户裁定：
下游交接及责任方：
未覆盖范围：
```

## 4. 叙事视角与聚焦

方法正本：``director-narrative-design/references/narrative-perspective.md#N2D-P11-DIR-M02``；涉及观众/人物知识差时同时读取 ``director-narrative-design/references/audience-information-and-suspense.md#N2D-P11-DIR-M03``。摄影观察位置与镜间视点实现分别归 CAM/EDIT，不在此模板中设计摄影参数或切点。

```text
## DIR｜叙事视角与聚焦
范围与剧本消费版本：
涉及 scene/beat/shot/phase：
叙述来源：
聚焦对象及理由：
观察/感知渠道（视觉、听觉、陈述、回忆等）：
关键区间：
- 起点/触发事件｜来源与聚焦｜观众可知｜角色可知｜不可知/未证实｜证据定位
聚焦转换：前态 → 触发 → 新聚焦 → 保留的旧信息：
不可靠/主观材料及其验证边界：
必须呈现的证据：
不得提前暴露的内容：
与 CAM/EDIT/ACT 的交接边界：
未决/待裁定：
```

## 5. 观众信息矩阵与悬念/揭示

方法正本：`N2D-P11-DIR-M03`；事实命题、角色信念和观众推断分开记录。只为影响当前理解/决策的关键命题建立工作矩阵，不形成状态数据库。

```text
## DIR｜观众信息与悬念矩阵
范围与剧本消费版本：
关键事实命题｜原文证据｜scene/beat/shot/phase：
| 事件/定位 | 观众知识 | 角色A知识 | 角色B知识 | 证据状态 | 叙事策略/风险 |
| ... | 未知/察觉/相信未证实/已证实/误信 | ... | ... | ... | ... |
信息策略：同知 / 观众先知 / 观众后知 / 有依据的多义：
最早可推知位置：
正式证实位置：
人物获知位置：
悬念对象与赌注（若实际存在）：
惊奇揭示及回看成立的前置线索（若实际存在）：
潜在泄漏/过晚说明/误导风险：
后续回收位置及因果影响：
未证实信息与责任方：
```

## 6. 观众情绪与张力路径

方法正本：``director-narrative-design/references/audience-emotion-and-tension.md#N2D-P11-DIR-M05``；需要分析戏剧行动时读取 ``director-narrative-design/references/dramatic-action-and-beats.md#N2D-P11-DIR-M04``，信息差驱动时读取 ``director-narrative-design/references/audience-information-and-suspense.md#N2D-P11-DIR-M03``。不得评分或把人物情绪等同观众体验。

```text
## DIR｜观众情绪与张力路径
范围与剧本消费版本：
观众在意的具体关系/承诺/风险：
| scene/beat | 观众已知 | 未决问题/代价 | 可能性变化 | 体验状态及依据 | 下场承接/释放 |
| ... | ... | ... | ... | ... | ... |
张力主要驱动：目标 / 不确定性 / 时限 / 代价 / 信息差 / 价值冲突（按实际选择）
累积、缓和、骤变、释放或余波的因果：
需要持续观察/留白的位置及其意义：
不能以表演或音乐替代的文本证据：
人物情绪与观众体验的差异：
下游交接：ACT / EDIT / CAM / P13（按对象选择）
未验证项（无真实观众测试时明确说明）：
```

## 7. 视觉母题与叙事修辞

方法正本：`N2D-P11-DIR-M07`；只引用已存在或已确认的资产、行为和空间事实。资产、空间、摄影及组接分别由 `visual-asset-prompt-design`、BLOCK、CAM、EDIT 负责。

```text
## DIR｜视觉母题与叙事修辞
范围与剧本消费版本：
叙事命题/关系：
载体（已有资产/行为/空间关系）及 P10 ID/版本：
| 出现定位（scene/beat/shot/panel） | 字面事实 | 当时观众可知 | 语境/关联 | 与前次相比的变奏 | 叙事作用 |
| ... | ... | ... | ... | ... | ... |
修辞类型：母题 / 象征 / 隐喻 / 对照 / 留白（可并存，给依据）
初次建立关联的证据：
重复/变奏及回收证据：
有意未回收的理由（若适用）：
可能误读/提前泄漏：
资产/空间/摄影/剪辑责任交接：
未获确认的新资产/文化含义/解释：
```

## 8. DIR 诊断、授权修订与独立审查

方法正本：`N2D-P11-DIR-M10`。本模板只收集审查证据与交付信息，不重复该方法的诊断步骤、判据矩阵或跨专业返修流程。T02/T03 的只读证据按 §12 登记。

```text
## DIR｜专业诊断/修订/独立审查
任务：N2D-P11-DIR-T02 / N2D-P11-DIR-T03
对象：storyboard artifact ID｜record ID｜路径｜revision
剧本消费：路径｜revision｜SHA-256｜workline
审查范围：scene/beat/shot/phase/panel ID 与原文定位
实际读取的方法/判据：
原批准叙事意图：
发现：可观察差异/症状：
证据：事实源、版本、精确定位：
问题性质：确认缺陷 / 待核实 / 优化建议 / 用户裁定 / 不适用
首因及责任源：
影响范围及已验证依赖：
建议的最小修订（未授权时仅建议）：
授权状态与允许写回范围：
实际修订源及新 revision（仅已授权修订填写）：
原判据复验及证据：
未解决项/阻塞/未覆盖范围：
原任务恢复定位与条件：
真实媒体/观众验证状态：
```

DIR 不直接决定 shot 的 camera、planned_duration、切点或 state_event_refs；这些字段及其专业判断仍归各自责任源。\n\n## 9. 与整场节拍模板的关系

`N2D-P11-TPL-BEAT` 继续是 storyboard-development 整场导演协调的节拍模板，字段和责任不变。DIR 结论为其提供上游叙事依据；不要求把所有分析复制进每个 beat，也不要求每场填写全部模板。

整场导演仅在现有字段语义匹配时使用 `narrative_function`、`script_refs`、`action_refs` 等字段。结构化字段不足以表达的分析留在同一 storyboard Markdown 正文，以 beat/scene ID 关联，不扩展 JSON Schema。DIR 不决定 shot 的 camera、planned_duration、切点或 state_event_refs。

## 10. 职责边界

- 正式剧本事件、人物关系、对白及因果以用户指定剧本和版本为准；DIR 只读引用，不改写剧本。
- `visual-asset-prompt-design` 维护静态人物/场景/道具/VFX 身份、造型、固定拓扑、材质和风格；DIR 不修订资产母版。
- N2D-P11-M07 维护动态世界状态、instance 与 state_event；DIR 不建状态副本。
- ACT 负责人物可见情绪、行为、对白/听戏/反应；DIR 负责观众体验目标及叙事原因。
- CAM 负责摄影机观察位置、焦点、构图、光学与运镜；DIR 的叙事聚焦不等于摄影 POV。
- BLOCK 负责真实空间、站位、路径、群像与道具交接；DIR 的叙事空间不等于空间坐标。
- EDIT 负责镜间组接、实际切点、转场与剪辑节奏；DIR 的信息顺序不等于剪辑执行。
- REAL/MARTIAL/FANTASY 分别维护对应动作机制；DIR 不代替其机制判据。
- `shot-prompt-design` 负责生成段、时间域、模型能力与提示词编译；本文件不是投喂模板。
- `audio-editing-design` 负责后期配音、音效、音乐和混音；DIR 只判断 VO/OS 的叙事功能。
- `ai-production-prompt-development` 负责跨阶段制作交付验收；DIR 专业审查不替代 `ai-production-prompt-development`。

## 11. 交付前核对

- [ ] 剧本真实路径、revision、SHA-256、workline 和实际范围可核实。
- [ ] `storyboard-development` storyboard artifact 身份、revision 和落盘路径可核实。
- [ ] scene/beat/shot/phase/panel 引用均为真实稳定 ID。
- [ ] 剧本事实、已批准设计、导演阐释、推断和待裁定已区分。
- [ ] T02 diagnosis/T03 review 保持只读并登记独立证据；T02 revision 仅在授权范围写回，修订与原任务恢复边界清楚。
- [ ] T01 写入现有 `storyboard-development` storyboard Markdown，不创建平行主产物。
- [ ] T02 diagnosis/T03 review 证据登记为独立 professional_review artifact；T02 revision 不冒充只读审查。
- [ ] 下游责任方及消费位置明确。
- [ ] 未混淆节拍、镜头、面板、相位和生成段。
- [ ] 未把文本推演、CI 或资源装配写成真实媒体/观众验收。

## 12. 独立只读证据登记

`storyboard-development` 独立只读诊断（T02）与专业审查（T03）须在既有 `storyboard-development` 输出路径登记独立 `professional_review` artifact（phase_anchor=`N2D-P11`），每工作线每场使用 reviews/SC000001.md 及独立 JSON 对，同一文件按 instance_id 保存各次正式审查记录。记录包含 id、kind、instance_id、task_id、definition_version、mode、range、locator、script_revision、script_sha256、source_refs（artifact_id/revision/sha256）、findings（每项 locator/criterion/evidence/finding/responsibility，可空列表）、conclusion。项目及工作线由登记提供。使用 `project query --kind professional_review` 查询；完成时提交该证据 artifact 的版本及哈希，必须匹配当前任务及源稿。

不得写回被审对象、建立生产构建依赖或将专业结论等同阶段验收。历史证据保留，不阻塞生产索引。同源 artifact ID 或路径拒绝（`TASK_READONLY_EVIDENCE_REQUIRED`）；证据身份或版本不匹配不得完成。
