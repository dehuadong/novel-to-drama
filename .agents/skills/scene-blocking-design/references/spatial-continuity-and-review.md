# N2D-P11-BLOCK-M06｜空间连续性、跨镜与跨段交接、调度审查

## 从最近可信入口还原边界

调度交付、站位漂移诊改、跨镜场段复核或收到空间反馈时，先按 `core.md#N2D-P11-BLOCK-M01` 锁定获准行为、工作线、版本及问题所在的场、节拍、镜、相位和实例。初建只据已知事实提出候选。已有稿按 `storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07` 和 `storyboard-development/references/world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT` 查同版场稿与配对记录。

1. **定时空。** 找同一故事线中问题发生前最后可证的入口。按 `storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-SPACE` 核场景版本、固定地标、通道、高差、障碍和光源。参照物已移动就换用可靠固定点。涉及站位图先查 `visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#N2D-P10-WHITE-CHECK`，循同版图号、实体和来源定位读实际目标，旧图不能覆盖当前站位。
2. **推事件。** 按 `storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-STATE` 从 entry_state 沿 state_events 查实例、前态、获准原因、后态及生效相位。先开门再通过；并行时检查是否争用同一只手、落脚点或通道。不变项继承，未显示、未知、确认不存在分开处理。
3. **对出口。** 只计边界前已生效的变化，保留未完动作的进度、方向、接触、承重与剩余动作。场末对 exit_state，邻镜对前末与后首。若两版持有人不同，列出各版首次分歧和影响，核实获准源后再推，不拼接两版。

## 区分世界位置、画框与知情

按 `storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-SHOT` 对读切点两侧。先复原世界，再查画面。

- **换位还是转身。** 对照门柱、台阶与落脚点，分别核脚步、躯干、头和眼。转眼不等于转身，转身不必换位。位移查起终点与可达路径，按 `spatial-layout-and-paths.md#N2D-P11-BLOCK-M02` 核净空、时间和机位占用。控制权变化先查 `power-geometry-and-relationships.md#N2D-P11-BLOCK-M03` 的行为依据，不据此补位移。
- **反打还是换手。** 标出轴的两端、运动方向、机位起终点、视线目标和高度。背拍说明背对谁、面向何物。门边甲右手持信、柱边乙未动，画框左右可翻，人物自身左右和地标关系不变。沿 `cinematography-design/references/camera-geometry-and-axis.md#N2D-P11-CAM-M02` 核投影与换轴依据，真实绕行可改变关系，无关特写不能解释换位。
- **出画还是离场。** 分别从人物眼位和摄影机查遮挡、信息面，再核可听范围、消息到达和反应。观众读到不证明角色知情。切手部近景仍保留画外队列与事务；回切追离开和再入路径，离队者不能同时在原位。群体接收查 `crowd-behavior-direction.md#N2D-P11-BLOCK-M04`。

## 按边界判断允许的变化

|边界|两侧怎样接续|
|---|---|
|同镜连续运动或相位切分|逐相位接人物与机位路径、方向和支撑。绕桌须有真实空隙，遮挡后显露的位置须能到达。阻挡无法消除时回报调整建议，不自行插切。|
|切镜但动作连续|以共同动作节点对齐进度、受力、实体、运动意图和视线目标。可换景别和机位，不重复起势或漏掉结果。|
|剪辑省略|核获准意图、起点、结果、路径与足够的故事时间。有楼梯连通才可能省去登楼过程，同镜推近不允许无因跳层。关键因果缺失退分镜核实。|
|插入与回切|分别推演各线，确认插入期间原线是否经过时间。同期异地不互借实体；回忆中衣袖完好，回现实仍继承原有破损。|
|跨场、跨集或蒙太奇|换地重建空间、光源和轴线，延续仍有效的身份、穿戴、持物、伤损与效果。重访旧屋查最后有效的破损、积水及修缮清理依据，经过时间本身不证明恢复。|
|相邻生成段|先按前五类定性。段界不授权切镜、省略或重置。一镜可跨段，一段可含多镜。切在抬脚中途就从悬脚与支撑腿继续，不能归位重起。|

## 按实际映射交接

分清故事时刻、镜内进度、生成段本地时间、计划剪辑顺序。从场稿追到实际段计划的末镜末相位、首镜首相位及两侧区间。有适用面板时按获准范围核每格来源，格间未画的过程仍按原镜判断。面板不产生切点。缺映射就标明缺哪侧、哪镜及受影响范围，保留已证事实，不按编号猜接。

跨段合读 `shot-prompt-design/references/segment-continuity-and-editing.md#N2D-P12-M06` 和 `shot-prompt-design/references/segment-continuity-and-editing.md#N2D-P12-TPL-BOUNDARY`。引用已有状态，交代时间关系、环境变化、可见锚、人物朝向与进退、画外事务及相关声源的位置变化。近景无共同背景时可用手物接触、视线对应或先前全景恢复方位，不虚构地标。

交接按 `prop-interaction-and-state.md#N2D-P11-BLOCK-M05` 核同一实例的实际支点、手位和信息面。切在双方共持时，后段初态仍共持；若获准后续仅为原手撤离，时间轴只续撤手，段末才由接收方独持。源稿只交一次而后段重演，查两侧映射；源中已重复登记则先退源。

## 从首次分歧复验

保留原任务位置、版本与两侧证据，先排除有意遮挡、误导、合法省略和换轴。标明最早偏离相位、应有事实与实际差异。调度提路径、站位和接触建议，正式事件与入口、出口由 `storyboard-development` 确认写回。静态源错退 `visual-asset-prompt-design`，仅投影错退 `cinematography-design`，切点与省略交 `editing-and-transition-design`，仅段首或素材映射错交 `shot-prompt-design` 核权修正。表演、动作受力与声音实现交各自专业。剧情或冻结取舍交用户。

诊断和独审只读，授权修订限指定责任源。沿 `blocking-templates-and-review.md#N2D-P11-BLOCK-M07` 和 `storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT` 用旧引用查影响，追到状态解除、重新一致或有据分线。复核前镜出口、本镜相位、后镜入口、回切、相关面板与派生段。原失败项通过后带证据回父实例原位置。覆盖未知或证据缺失处列待核，未提供的尾帧和参考图不能作证，独立生成的接缝只报计划与风险。
