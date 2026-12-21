# N2D-P11-DIR-OUTPUT-TEMPLATES｜导演叙事输出模板与分镜事实源映射

## 1. 按任务确定写权与证据

|任务|模式|交付与权限|
|---|---|---|
|N2D-P11-DIR-T01|`design`|按授权在所属场稿建立或更新叙事段，交付读本和触发的分析。|
|N2D-P11-DIR-T02|`diagnosis`|只读，不修改被审稿。问题、首因和建议单独登记为 `professional_review`。|
|N2D-P11-DIR-T02|`revision`|明确授权后仅修改原场稿获准的叙事段，记录变更与复验，不登记为只读证据。|
|N2D-P11-DIR-T03|`review`|只读，不修改被审稿。按原判据独立核查并登记 `professional_review`。|

从生产配置和登记核对项目、工作线、任务与定义版本、用户指定剧本的真实路径、revision、SHA-256 和覆盖范围。剧本只读。正式分镜直接消费时，用 `project context --config FILE --workline WORKLINE` 核实剧本，在记录 `uses` 填 scope（{project: 实际项目ID}）、artifact_id=script-input、record_id=SCRIPT 及实际 revision、sha256。间接消费沿有效 build_dependency 逐级核到剧本。禁止猜版本或把旧消费改记为最新版。只读证据按第 12 节引用。

标明原文事实、已批准设计、导演阐释与体验目标、有依据但可反驳的推断、待裁定或未验证项。不得补造情节、动机、对白、规则或资产。区分原文、源稿、真实媒体和观众实测，文字推演不能证明观众反应。

执行任务时必读对应方法，结论填入下列现有栏目。只填适用项，缺少必需证据须注明缺口。

|方法正本|落点|
|---|---|
|`N2D-P11-DIR-M01` 剧本解读|第 3 节命题、解释与反证|
|`N2D-P11-DIR-M02` 视角|第 4 节聚焦及转换|
|`N2D-P11-DIR-M03` 信息差|第 5 节知识变化与揭示|
|`N2D-P11-DIR-M04` 戏剧行动|第 3 节主行动、策略改变与节拍出入口|
|`N2D-P11-DIR-M05` 张力|第 6 节体验路径|
|`N2D-P11-DIR-M06` 叙事时空|第 3 节按故事时序与叙述顺序标跳转，第 4 节定位感知变化|
|`N2D-P11-DIR-M07` 视觉修辞|第 7 节载体与变奏|
|`N2D-P11-DIR-M08` 类型与媒介|第 3 节承诺、尺度与交接|
|`N2D-P11-DIR-M09` VO/OS|第 4 节声部身份与感知渠道，第 5 节声画带来的信息增量|
|`N2D-P11-DIR-M10` 专业审查|第 8 节诊断、修订与复验|

## 2. 按场归档与引用

全剧、单集、连续场和局部结论均按所属场次写入 `storyboard-development` 的同一 storyboard artifact，以稳定标题和原文定位关联。核真实路径、artifact_id、record_id、revision 和已有 scene/beat/shot/phase/panel 标识。尚无场稿或镜号时先用剧本段落或行定位，由分镜按配置建立主稿后补核身份。不得编造编号占位、另建读本或台账。

工作线人读稿根目录为 `P11-storyboards/<WL>/`，记录根目录为 `records/<WL>/P11/`。启用 `inventory.scene_unit_map` 时在两个根目录下分别追加该场所属 `<UNIT>/`。用实际六位编号场号替换 `<SC>`。分镜 `<SC>.md`、审查 `reviews/<SC>.md`、仅所选面板 `panels/<SC>/<selection_kind>.md` 各与记录根目录下同相对路径的独立 JSON 对应（扩展名换为 `.json`）。禁止回落到首场、其他单元或批次路径。

### 正式分镜登记

必读 `storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07` 核动态世界状态。按 scene_id 核 entry_state、state_events、exit_state、style_ref、white_block_check。`ordered_shots` 逐镜核 shot_id、duration_budget_ms（正整数毫秒）、phase_ids、locator、professional_refs、camera、sound_refs。面板按 panel_id、selection_kind、source_refs 回查。分析留在场稿正文，不新增 JSON 字段。

### 独立结构校验

以下集合仅供独立查引用，禁止代替正式登记。节拍不等于镜头、面板、动作相位或生成段。

- `scenes[].id` 定位场。`beats[].id` 经 scene_ref 归场，核 script_refs、narrative_function、action_refs。
- `shots[].id` 核 scene_ref、beat_refs、camera、state_event_refs。planned_duration 可缺，提供时为非负数，禁止替代正式毫秒预算。
- `phases[].id` 核 shot_refs、state_event_refs 及适用的 action_ref、interval。动作标识不证明完成，按 instances、state_events 回查实例和事件，不另建状态副本。
- `panels[].id` 核 source_refs、selection_kind、适用的 projection_ref，creates_cut 不得为真。面板数量不定镜数，相位或面板边界不授权切点。结构通过仍须核原稿与叙事依据。

## 3. 导演读本与叙事阐释

按实际覆盖层级写，局部判断须交代继承条件与未覆盖范围。

```text
## 导演叙事｜导演读本与叙事阐释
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

逐次说明谁通过什么渠道感知。涉及知识差时必读 `N2D-P11-DIR-M03`，对照第 5 节。

```text
## 导演叙事｜叙事视角与聚焦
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
与摄影、剪辑、表演的交接边界：
未决/待裁定：
```

## 5. 观众信息矩阵与悬念/揭示

只列影响理解或决策的命题，按实际人物分列。分开核对观众推断、事实证实与各人物获知，误信仍按信念记录。

```text
## 导演叙事｜观众信息与悬念矩阵
范围与剧本消费版本：
关键事实命题｜原文证据｜scene/beat/shot/phase：
| 事件/定位 | 观众知识 | 人物知识（逐人分列） | 证据状态 | 叙事策略/风险 |
| ... | 未知/察觉/相信未证实/已证实/误信 | ... | ... | ... |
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

分析张力必读 `N2D-P11-DIR-M04` 核行动和节拍，信息差驱动时还须读 `N2D-P11-DIR-M03`。用变化依据说明体验，不评分。

```text
## 导演叙事｜观众情绪与张力路径
范围与剧本消费版本：
观众在意的具体关系/承诺/风险：
| scene/beat | 观众已知 | 未决问题/代价 | 可能性变化 | 体验状态及依据 | 下场承接/释放 |
| ... | ... | ... | ... | ... | ... |
张力主要驱动：目标 / 不确定性 / 时限 / 代价 / 信息差 / 价值冲突（按实际选择）
累积、缓和、骤变、释放或余波的因果：
需要持续观察/留白的位置及其意义：
不能以表演或音乐替代的文本证据：
人物情绪与观众体验的差异：
下游交接：表演 / 剪辑 / 摄影 / 声音（按对象选择）
未验证项（无真实观众测试时明确说明）：
```

## 7. 视觉母题与叙事修辞

只用已确认的实体、行为和空间事实。依赖资产时核真实身份与版本，有回收才核回收证据。

```text
## 导演叙事｜视觉母题与叙事修辞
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

## 8. 诊断、授权修订与独立审查

按第 1 节选择模式。只读时记录建议和待验条件，不填实际修订或声称已经修复。获准修订后按第 11 节复验。

```text
## 导演叙事｜专业诊断/修订/独立审查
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

## 9. 与整场节拍模板的关系

交 `storyboard-development/SKILL.md#N2D-P11-T01` 协调整场取舍。按 `storyboard-development/references/director-decision-and-beats.md#N2D-P11-TPL-BEAT` 将已批准的行动、信息变化和叙事目的交回相应场与节拍，保留依据定位，避免逐拍复制读本。独审结论交 `storyboard-development/SKILL.md#N2D-P11-T05` 汇总。

## 10. 按实际消费交接

按源稿版本和位置交接已批准意图。导演叙事不直接决定镜头 camera、时长、切点或状态事件。

- 观众体验交 `acting-performance-design` 落到人物可见行为和反应，动作机制交对应动作专业核实。
- 聚焦交 `cinematography-design` 选择观察位置、构图与运镜。叙事空间交 `scene-blocking-design` 核站位、路径与交接。静态资产身份、拓扑与造型由 `visual-asset-prompt-design` 维护。
- 信息顺序交 `editing-and-transition-design` 设计组接、转场与切点，由 `storyboard-development` 整场授权后采用。
- `shot-prompt-design` 按批准的镜头、相位和状态引用组织生成段，不把分析模板投喂。声音叙事意图交 `audio-editing-design` 落实。跨阶段验收归 `ai-production-prompt-development`。

## 11. 交付前核对与恢复

- [ ] 对照第 1、2 节核权限、版本、归档、证据性质与下游消费位置。缺依据标未验证，涉及取舍请求用户裁定，必需来源不可得时说明阻塞和恢复条件。
- [ ] 专业转交、授权修订、影响分析或复验设 `cross_professional_review=true`。授权内的叙事缺陷在原段最小修正，其他问题交责任源。跨阶段或跨任务回退续接另设 `upstream_recovery=true`。用 `project affected` 查影响，依赖未核实不得判无影响。实际复核或修订后才更新 revision 与消费引用，核相邻连续性，重跑原门、适用阶段检查和原判据专业复验。
- [ ] 保留未决项和历史证据，按原工作线、对象、版本、位置与完成边界续接。只读任务先核第 12 节。

## 12. 独立只读证据登记

诊断与独审必读 `storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE`，跨专业、核权或恢复时读全文。按第 2 节在同场审查稿和配对记录中按 instance_id 追加 `professional_review`（phase_anchor=N2D-P11），保留各实例历史，同一实例不得重复登记。

- 外层填 id、kind、`locator`（审查章节的 heading 与 block）、uses（空数组）、data。不得建立生产构建依赖。
- `data.target_locator` 取当前实例的被审位置。data 同填 instance_id、task_id、definition_version、mode、range、script_revision、script_sha256、source_refs（源稿 artifact_id、revision、sha256）、conclusion、findings。
- 无问题时 findings 为空数组。有问题时 `findings[].locator` 标问题位置，逐项填 criterion、evidence、finding、responsibility。
- 用 `project query --kind professional_review` 核项目、工作线、实例和源稿。与被审稿同 ID 或同路径（`TASK_READONLY_EVIDENCE_REQUIRED`）、缺目标、错位或旧版均不得完成。提交独立证据版本和哈希，按 `origin_locator` 返回原任务。历史不阻塞生产索引，任务关闭不能代替证据，专业结论不代替阶段验收。
