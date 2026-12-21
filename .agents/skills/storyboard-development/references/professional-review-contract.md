# N2D-P11-PROFESSIONAL-REVIEW-CONTRACT｜跨专业审查协作契约

## 1. 触发与必读

单专业设计、诊断或审查先读该专业完整适用方法、审查模块和同版对象。独立诊断与审查只读被审稿，按本文件的 N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE 登记证据。读取入口、得到模板或提出方案均不授予修改权。

出现以下任一情况，必须先完整读取本契约。中途发现依赖立即补读，不能因起初只查一项而跳过。

- 多方审同一交付、转交专业问题或下游发现上游事实错误。整场协调、汇总与返工另读 `storyboard-and-state-templates.md#N2D-P11-M09`。
- 需要核实修订授权、责任源、依赖影响，或修后复验并恢复原任务。

横向任务发生专业转交、授权修订、影响分析或复验时设 `cross_professional_review=true`。跨阶段或跨任务回退续接设 `upstream_recovery=true`。两项分别判断，不代替状态条件。独立审查、暂停、授权返修及复验均须按 `storyboard-director/references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT` 核实当前实例、完成边界与返回条件。允许从局部问题直接进入，不补做无关阶段。

## 2. 审查对象与版本定位

固定审查模式、项目、工作线、对象类别、稳定标识、真实源路径与 revision。明确集、场、节拍、镜、相位、事件、面板、生成段或交付目标，必要时补章节与行范围。无标识用真实路径和精确内容定位，不造编号。列实际覆盖、未覆盖及无法核实的部分。

核对已登记的来源、实际消费版本、build_dependency 与对应下游对象。版本变化后旧结论只适用于旧版。查询或重新编译不能刷新其他产物的消费基线。

## 3. 事实与证据引用

- 剧情、关系、对白、行动及结果逐项对照获准剧本的 revision、SHA-256 与原文位置。静态身份、固定拓扑、材质与风格查 `visual-asset-prompt-design`资产ID、实际版本及字段。不以`storyboard-development`推断覆盖`visual-asset-prompt-design`已确认事实。
- 动态事实查 `storyboard-and-state-templates.md#N2D-P11-M07` 的场入口及 N2D-P11-TPL-STATE 生效事件。触及持有、姿态、伤损、位置或持续效果时合读 `world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT`。摄影投影、执行稿及审查意见不能改变前后态。
- 导演决定查 N2D-P11-M01，专业结论查各自交付、版本及适用范围。将已批准事实、待定提议、候选原因分列，推断不能直接写回。
- 文本引到可复核章节或对象，只证明写了什么。真实媒体须有实际文件、版本、检查位置及观察结果。没有媒体只能判断文本、结构、引用和设计逻辑，不能声称运动、口型、光影或音质已验证。

## 4. 判据归属与责任回退

按问题选择下表对应行。完整执行该专业审查任务，读审查模块及任务入口按条件列出的全部适用方法。逐项核实条件，缺方法先补读，不能用首尾模块、摘要或他人的结论代替。诊断或获准修订走同一专业的局部诊改入口。共享动作构思与负载另读 `combat-construction-and-load.md#N2D-P11-COMBAT-CONSTRUCTION-AND-LOAD`。

|专业审查与必读判据|判断与回源|
|---|---|
|导演叙事，调用 `director-narrative-design`（`director-narrative-design/SKILL.md#N2D-P11-DIR-T03`），读 `director-narrative-design/references/narrative-review-and-cases.md#N2D-P11-DIR-M10`|按读本、聚焦、观众知情、节拍、张力、时空、修辞、类型媒介及旁白关系核对揭示时点。信息提前泄露由本专业判断，整场目标、节拍取舍和切点授权回分镜导演。|
|人物表演，调用 `acting-performance-design`（`acting-performance-design/SKILL.md#N2D-P11-ACT-T03`），读 `acting-performance-design/references/templates-and-review.md#N2D-P11-ACT-M06`|以 `acting-performance-design/references/core.md#N2D-P11-ACT-M01` 核意图怎样可见，按需查身体事务、对白听戏、情绪递进及 `acting-performance-design/references/facs-and-micro-expression.md#N2D-P11-ACT-M05` 的微表情。增删反应镜交剪辑与导演。|
|摄影与镜头语言，调用 `cinematography-design`（`cinematography-design/SKILL.md#N2D-P11-CAM-T03`），读 `cinematography-design/references/templates-and-review.md#N2D-P11-CAM-M07`|以 `cinematography-design/references/camera-core.md#N2D-P11-CAM-M01` 核景别、机位可达性与连续性，分查几何、光学、运动、构图和 `cinematography-design/references/lighting-color-and-texture.md#N2D-P11-CAM-M06` 的光影。人物实际位置交调度。|
|场面调度与空间站位，调用 `scene-blocking-design`（`scene-blocking-design/SKILL.md#N2D-P11-BLOCK-T03`），读 `scene-blocking-design/references/blocking-templates-and-review.md#N2D-P11-BLOCK-M07`|用 `scene-blocking-design/references/core.md#N2D-P11-BLOCK-M01` 和 `scene-blocking-design/references/spatial-continuity-and-review.md#N2D-P11-BLOCK-M06` 核空间基准、方位、通道、关系、群像、承托及跨镜连续。个体反应交表演，状态变更交分镜确认。|
|剪辑与连续性，调用 `editing-and-transition-design`（`editing-and-transition-design/SKILL.md#N2D-P11-EDIT-T03`），读 `editing-and-transition-design/references/editing-templates-and-review.md#N2D-P11-EDIT-M06`|依 `editing-and-transition-design/references/core.md#N2D-P11-EDIT-M01` 核授权和切点，按触发复核组接、节奏、转场、镜间边界及 `editing-and-transition-design/references/audiovisual-editing.md#N2D-P11-EDIT-M05` 的声画关系。切接不能改写动作或空间事实。|
|写实动作，调用 `realistic-combat-design`（`realistic-combat-design/SKILL.md#N2D-P11-REAL-T03`），读 `realistic-combat-design/references/templates-and-review.md#N2D-P11-REAL-M06`|查身体运动、接触、反馈、连续性及安全的非操作性呈现。摄影投影与模型负载分别回摄影和视频提示词。|
|武侠动作，调用 `martial-combat-design`（`martial-combat-design/SKILL.md#N2D-P11-MARTIAL-T03`），读 `martial-combat-design/references/templates-and-review.md#N2D-P11-MARTIAL-M06`|从 `martial-combat-design/references/core.md#N2D-P11-MARTIAL-M01` 核身法、兵器、招式、角色武学风格和结果，多人读 `martial-combat-design/references/group-action.md#N2D-P11-MARTIAL-M05`。真实身体与超自然机制分别复核。|
|玄幻与超自然，调用 `fantasy-combat-design`（`fantasy-combat-design/SKILL.md#N2D-P11-FANTASY-T03`），读 `fantasy-combat-design/references/templates-and-review.md#N2D-P11-FANTASY-M07`|从 `fantasy-combat-design/references/core.md#N2D-P11-FANTASY-M01` 核术法、媒介、能量、尺度、群战及持续效果，法宝和招式读 `fantasy-combat-design/references/arsenal.md#N2D-P11-FANTASY-M06`。固定造型回资产，遮挡与投影分查调度和摄影。|

- 静态源错调用 `visual-asset-prompt-design`，后期配音、音效、音乐或混音调用 `audio-editing-design`。先核原件与派生稿，若只有执行稿服装写错或漏动作后态，只回实际派生源修复。
- 生成段与时间域、模型容量、参考接线、声画同步或提示词质量调用 `shot-prompt-design`，读 `shot-prompt-design/references/prompt-quality-review.md#N2D-P12-M08`，按其六步检查和三步复验执行。仅模型装不下，先调生成段与表达，不删已批准剧情或改动作机制。
- 交付包汇编、可复制性、剧本覆盖、资产与视觉连续、提示词及声音来源与版权证据调用 `ai-production-prompt-development`，读 `ai-production-prompt-development/references/prompt-assembly-and-review.md#N2D-P14-M04`。发现上游问题交真实责任方，不在终稿另建事实源。

## 5. 问题交接

沿用原任务记录。每个问题引用第 2 节对象和第 3 节证据，写出可观察差异、判据及所属专业、主责任源与协作方、严重度与验证状态、已知影响与未知依赖、授权状态、拟写回对象及允许范围、复验要求和未决项。记录原任务与实例、源文件和版本、原位置、已完成边界及恢复条件。多源修改分开核权。接收者按自身判据复核，不能沿用移交方的推断。

## 6. 结论与退出

严重度说明影响大小，仅在适用时引用已有 Q0/Q1/Q2 定义。验证状态说明证据是否充分，未验证不等于轻微。区分已确认缺陷、待核疑点、优化建议、用户裁定和不适用。建议不能升级为硬性缺陷。

只读诊断与审查交付上述证据、结论和范围，注明未验证项，核对未改被审稿，按实例返回。无需提供尚未发生的修订结果。不得把局部结论当作整场放行。

## 7. 授权、写回与影响

1. 只有明确授权后才由责任专业按完整方法修改指定源及范围。已验收对象先核重开权限。诊断时即使认为角色应受伤，也不得写入伤损。发现越权写入先停止发布并按权限恢复。
2. 剧本事件、关系、对白、行动因果、胜负、能力、伤亡、冻结项或授权有歧义，提交证据、选项与影响给用户。必要时等获准新版剧本。只暂停相关部分。
3. 更新实际责任源、revision 与登记引用，运行 `project affected`。剧本变更按分镜入口以 script-input、实际 revision 和 SHA-256 构造 CHANGE.json。沿已核实依赖和对象映射定位仍用旧版的镜、相位、事件、生成段及交付稿。未知覆盖单列补核，不得宣称无影响。仅复核或修订后更新相应消费引用。

## 8. 原任务恢复与复验

恢复原实例、对象及定位，由判据所属专业按原方法重查同一问题。核对影响查询、相邻状态、资产与风格、镜间和下游映射，重跑原检查及受影响阶段全套检查。记录新源版本、复验版本、判据、证据、结果与未解决项，保留历史。通过后用有效版本重新装配，回原位置及未完成边界继续。仍缺证据或权限则注明责任方、阻塞原因和解除条件，不恢复依赖任务。

例如机位可达但人物路径穿墙，先查同版固定墙体与通道。调度核路径，摄影独立核机位与可见性，动作专业只查依赖路径的机制。不得平均放行。若确认调度有误，获准后由调度改路径，查影响并复验通道和相邻状态，再由摄影复核能否看见动作结果，最后续接原镜。

## N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE｜独立专业审查证据登记

只读 `diagnosis`、`review` 按工作线、场、实例追加 professional_review（phase_anchor=N2D-P11）。写 `reviews/<SC>.md` 和配对 JSON，启用 scene_unit_map 时归所属 UNIT。`revision` 按第 7–8 节复验，不作诊断登记。跨专业、核权或恢复必读全文。

- 外层 id、kind、locator（审查章节）、uses（空数组）、data。
- `data.target_locator` 取当前实例 locator（被审位置）。另填 instance_id、task_id、definition_version、mode、range、script_revision、script_sha256、source_refs（artifact_id/revision/sha256）、conclusion、findings。
- findings 可为空数组，每项含 locator（问题位置）、criterion、evidence、finding、responsibility。

用 `project query --kind professional_review` 核对实例和源稿。同一实例不得重复登记。缺目标、错位或旧版证据不能放行。提交证据版本与哈希后按 origin_locator 和完成边界续接。保留历史，不改被审稿、不建生产依赖、不阻塞生产索引、不代替阶段验收。
