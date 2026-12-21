# 分镜、世界状态与故事板模板

## N2D-P11-M07｜分镜与世界状态

### 从节拍到逐镜主稿

以完整逐镜文字分镜为主产物。核对获准剧本定位、工作线、版本、场次及授权。人读稿写观众能看见、听见的结果，配对 JSON 登记引用、状态和正文位置，不另建台账。

- 场限定时空与入口。节拍从原文和导演意图取得叙事任务。镜头在同一场连续观察一个或多个节拍，先定观众何时知道什么，再按 N2D-P11-TPL-SHOT 写逐镜。从 `director-narrative-design` 的同版交付引用导演叙事专业依据（读本、视角/聚焦、观众信息/悬念、行动节拍、张力、时空、修辞、类型媒介、VO/OS），按适用范围落实。整场导演目标、节拍组织、跨专业协调与获准切点取自 N2D-P11-M01，不重做专业分析。
- 动作可跨节拍和镜头。相位标出可观察时刻，可跨镜或重叠。面板按实际范围引用镜、相位或节拍，允许一镜多格和多对多映射。获准切点或连续运动意图决定镜间关系，面板和生成段都不能决定镜数、创建切点或重置状态。
- 静态身份、造型、材质、固定拓扑取 `visual-asset-prompt-design` 的资产与版本。同款道具分别定位实例。表演、调度、动作、摄影和剪辑方案提供依据，提议不自动成为事件。由分镜责任方核实后写回原记录。静态源错回资产责任方，剧情或结果未决交用户。
- 空间按 N2D-P11-TPL-SPACE 建立。凡涉及实例、持物、在场、持续效果或前后态，先完整读 `world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT`、本模块及 N2D-P11-TPL-STATE，再查同版源稿。中途发现依赖立即补读。跨专业复核按 `professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT` 执行。
- 视频生成只消费批准的镜、相位与状态引用。后期声音取声源及动作关系。交付验收查连续性证据和未决项。三者不写回动态事实。

### 从场入口推到镜头与场出口

1. 只取本场会影响行动或连续性的事实。对照前场出口、时空省略依据与本场剧本，按事件模板建立入口快照。重新定位新空间，不从上场画面左右推断方位。
2. 定位本镜所属节拍及故事时刻。按实例从入口应用此前生效事件，核对持有、姿态、位置、伤损和持续效果。动作开始、接触、完成可在不同镜头。按实际完成点认定结果，共同因果中的任一前提不成立，整项不应用。
3. 对照机位、观察方向、视线、画框及遮挡，区分主体移动和可见范围变化。投影冲突先查空间与事件时序，不能迎合构图改写世界坐标。
4. 核对前镜出口与后镜入口。跨镜、跨段保持同一动作和实例，剪辑省略须注明已知边界，不得从下一镜倒造事件。按故事顺序推导场出口，仅在交接需要时保留必要快照。

|判定|处理|
|---|---|
|确认变化|核对前态、原因、后态和顺序，引用生效事件。|
|确认不变|有连续依据才沿用，不建空事件。|
|未知|保留末次确认事实、未知区间和待查来源。补证前不发布依赖结论。|
|中间态|写已发生的接触或进行中的动作，继续追踪到完成点。|
|解除|找出连接、效果或约束终止的实际原因和时刻。|
|跨场继承|保留仍有效事实，重建位置、朝向、轴线及局部关系。|

发现冲突先定位首个分歧。按授权修本镜表达或依世界状态契约回源；复算相邻镜与出口，复验后回原镜继续。

### 登记分镜与独立结构校验

正式分镜按场登记。`ordered_shots` 逐镜填写 shot_id、duration_budget_ms（正整数，毫秒）、phase_ids、locator、professional_refs、camera、sound_refs。核对相位归属、事件前提与出入口。禁止用独立校验的 planned_duration 替代正式预算。

以下八类集合仅用于独立结构校验。除动作可用字符串外，按各集合的唯一 id 查引用。

|集合|查错依据|
|---|---|
|scenes、instances|场与实例可定位，内部快照未经此检查验证。|
|actions|非空字符串或含非空字符串 id 的对象，只取动作标识。|
|beats|scene_ref 有效，script_refs 与 narrative_function 非空，action_refs 可解析。|
|shots|scene_ref 有效，beat_refs 映射同场节拍，camera 为非空对象。planned_duration 可缺，提供时为非负数。|
|phases|shot_refs 须映射镜头。action_ref 如有须有效，interval 如有须为对象，允许重叠。|
|state_events|instance_ref 有效，changes、source_locator 为非空对象，story_order 为非负整数。shot_or_phase_ref 与所属镜或相位的 state_event_refs 双向一致。|
|panels|source_refs 逐项定位镜、相位或节拍，projection_ref 如有须定位镜或相位。selection_kind 限五类，creates_cut 不得为 true。|

结构通过后仍须对照原稿核验实例与资产版本、跨场继承、变化类型与单位、动作时序、摄影几何与投影。不得据此确认事件、批准生成段映射或切点。

### N2D-P11-TPL-SHOT｜逐镜主模板

每场人读稿依次写场号与剧情标题、导演意图与节拍、资产固定图号与中文名、空间与初始站位及白模结论、光影基准与声线来源、连续编号逐镜、场出口与衔接。图号沿用资产登记，不增编或重排。按 `visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#N2D-P10-WHITE-CHECK` 的 WB01—WB07 复查入口、相位、出口和道具状态，命中须引用匹配的 WHITE-EMPTY/WHITE-BLOCK 固定图号。缺目标调用 `visual-asset-prompt-design`（`visual-asset-prompt-design/SKILL.md#N2D-P10-T04`）补齐验收后回原镜。

按场、节拍和剪辑顺序定位每镜。照下列顺序保留全部栏位，适用性只影响栏内内容。把提示换成可见行为、可听结果，不写“同上”、岗位安排或下游指代。

```text
## SC000001-SH0001｜镜头 01
时间预算：预计秒数（估算）
叙事任务：观众在本镜获得的信息与保留的悬念
摄影：景别｜等效焦段｜机位与角度｜运镜及其用途
构图：起幅至终幅的主体、背景层次、景深和遮挡
调度：入口位置、朝向、视线、姿态、占手、路径与落点
表演与动作：神态、起势、方向、接触、承重、释放、惯性与反馈
光影：场基准在主体上的表现与实际变化
声音：环境、动作声、画外声及叙事作用
台词：说话者、对象、原文、演法（语气、语速、语言、口音、停顿）、实际发声区间与相应动作相位
剪辑：承接上镜、本镜出口、切点或连续运动与下镜关系
```

摄影补足观察方向、高度、运动目标、路径与速度。固定镜写固定，静止写原位，空镜写环境主体与无人，无光变写继承光源和可见影调。确认无台词或无事件才写“无”。未知保留末次确认事实、未知区间及待查来源，不得猜测。专业依据与正文位置在 JSON 配对，只引用已确认的状态事件。缺少必要事实时先补证，不交付受影响的镜头。

逐字保留获准台词，沿用说话者固定声线，区分画内外与旁白身份。缺声线按 N2D-P11-T01 补齐并回原场。逐句记发音字数、语速、气口与发声窗。标点不计，也不作动作时间戳。普通中文主对白按 4.5 字/秒初估，仅普通短促且无指定演法的次要对白可按 6 字/秒。换气、停顿、拖音依演法另留时间，重叠动作不重复计时。镜内不足回分镜调预算，段内不足交 `shot-prompt-design` 调整生成段划分，不改台词。未经测量不称实测。

九字普通主对白初估两秒。若另停半秒，发声窗至少留两秒半。同步抬手不另加，听完才转身则为转身另留时间。标明听者反应与后续动作何时发生，缺导演依据先回源。

#### 声音意图的按需表达

声音影响理解、反应或跨镜连续时，在声音栏写明有依据的声源、可见性、相对地标、远近、遮挡与运动。听者能否听见、何时反应须有依据。接触声按材质、重量与力度写可听结果，不编造距离或混音参数。

- 门外脚步由远及近，停在门前。画面可留在听者身上，不添加敲门声。
- 雨声从室内延续到门外空镜，因遮挡变化改变听感，切镜不重置雨声。按实际延续、变化或中断决定声桥。

生成段内声画同步交 `shot-prompt-design`，后期配音、音效、音乐与混音交 `audio-editing-design`。分镜只写观察事实与归属。

### N2D-P11-TPL-STATE｜状态事件模板

场入口快照只列本场适用的身份与造型版本、伤损、位置、朝向、姿态、事务、道具实例与持有者、手位、承托或落点、穿戴与连接、可变环境及持续效果。

事件：镜/相位ID｜实体ID｜前态｜可见动作/原因｜后态｜生效顺序｜后续继承范围。

1. 用资产版本核身份，用实例区分同款物件。前态取场入口和此前已生效事件，须与该实例最后有效后态相符。
2. 据可见行为、剧本明确事件或已确认机制判断原因。投影、剪辑、面板和生成段边界不能改变事实。
3. 按故事顺序定位实际生效点。交接时接稳未松手仍属中间态，原持有者松手且接收者接稳才转为独立持有。放置须接触承托面，离手须有可推导落点，解除须有终止证据。
4. 同一事件各变化须有共同因果，前提不全不得部分应用。重叠动作须证明可并存，不能按文件顺序覆盖冲突。无变化不建事件。未知保留末次确认事实、未知区间与待查来源，未验证结果不作出口事实。
5. 由分镜责任方核实后写回原记录。从入口依生效顺序推导场末和必要边界。跨镜、跨场只继承仍有效事实，新空间重新定位。补证后复算相邻镜再回原镜。

### N2D-P11-TPL-SPACE｜空间与群像模板

场ID/资产版本｜固定方位与垂直层级｜门窗、通道、障碍、固定物、真实光源｜人物双地标、朝向、视线、姿态、手位与事务｜群体区域、人数与密度｜道具实例与承托｜主轴与可用机位｜逐拍路径、阻挡、接触、落点｜场末变化。

- 依资产基准定位。距离未知用相对地标，不猜地理北或测绘值。按 `visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#N2D-P10-WHITE-CHECK` 的 WB01—WB07 筛查白模，暂无实图可用文字或平面表达，不能免除已触发的目标登记。
- 先按路径或剧本确认进出与实际在场，再按机位判断入画。画外或遮挡不等于离场。人物能否感知画外对象须查距离、阻隔、注意力与信息来源。
- 人数与密度区分实数、有据估算与未知，不能以入画人数替代在场总数。

### 原创正反判例：状态边界

|情形|按证据判断|避免误写|
|---|---|---|
|道具交接|按实际承托与松手分相位|递出即转手或虚构共同承托|
|跨镜、跨生成段推门|触把、开启中、全开连续追踪|段界重置为关闭|
|画外人物|近景未拍到的在场者沿用原实例|另建实例或写离场|
|摄影投影改变|机位移动让静止者入画|写成人物走入|
|未知、解除、不变|遮挡只影响观察，熄灭须有证据|无记录即判不变|
|跨场继承|保留有效伤损与持物，新场重新定位|复制上场画面左右|
|合法省略|依据足够可确认收纳结果，否则留未知|补造未发生的伸手或落地|

附件范围由 N2D-P11-T04 确认，选定后读 `storyboard-and-previs.md#N2D-P11-M08`。

### 七态动作相位库

按可见变化选起始、过程、接触、顶点、结果、反应、出口。静止可无相位，长镜可含多个相位，不设动作步骤或镜数配额。

## N2D-P11-M09｜内容审查与局部返工

### 1. 职责、入口与必读规则

`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M09`负责`storyboard-development`整场审查的范围组织、九项审查域分配、专业结论汇总、跨专业冲突协调及局部返工编排。它不拥有各专业判据，不代替专业包执行诊断/审查，不是统一评分器、第二套问题数据库、状态机或事实台账。专业结论必须由对应责任包按自己的完整方法作出。

所有`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M09`整场审查、跨专业协调和局部返工任务必须完整读取本节、`storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT` 及本次实际被审对象和版本。按实际审查域读取下表指定的专业方法与事实源；不适用的审查域说明不触发依据，不无差别装配全部专业包。

- 涉及导演叙事判断时，调用 ``director-narrative-design/SKILL.md#N2D-P11-DIR-T03``；涉及整场导演目标、节拍组织或切点授权时读取 `storyboard-development/references/director-decision-and-beats.md#N2D-P11-M01`。
- 涉及逐镜、动作相位、动态状态或实例时读取本文件 ``storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07``、``storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-SHOT``、``storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-STATE``及 `storyboard-development/references/world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT`。
- 涉及面板、线稿或预演时读取 `storyboard-and-previs.md#N2D-P11-M08` 及 `storyboard-and-previs.md#N2D-P11-TPL-PANEL`。
- 涉及ACT/CAM/BLOCK/EDIT/REAL/MARTIAL/FANTASY判据时，调用对应专业T03或诊断任务，并读取 ``acting-performance-design/references/templates-and-review.md#N2D-P11-ACT-M06``、``cinematography-design/references/templates-and-review.md#N2D-P11-CAM-M07``、``scene-blocking-design/references/blocking-templates-and-review.md#N2D-P11-BLOCK-M07``、``editing-and-transition-design/references/editing-templates-and-review.md#N2D-P11-EDIT-M06``、``realistic-combat-design/references/templates-and-review.md#N2D-P11-REAL-M06``、``martial-combat-design/references/templates-and-review.md#N2D-P11-MARTIAL-M06``、``fantasy-combat-design/references/templates-and-review.md#N2D-P11-FANTASY-M07``、``director-narrative-design/references/narrative-review-and-cases.md#N2D-P11-DIR-M10`` 中本次适用的方法；不得用 ``storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M09`` 摘要替代。
- 涉及生成段、模型契约或提示词质量时，交`shot-prompt-design`对应任务及 ``shot-prompt-design/references/prompt-quality-review.md#N2D-P12-M08``；涉及配音、音效、音乐或混音时，读取 ``audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M01``—``audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M04``。``storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M09`` 只核对 `storyboard-development` 交接事实，不代替`shot-prompt-design`/`audio-editing-design`审查。
- 直接消费剧本正文时，按`storyboard-development`入口取得真实revision/SHA-256，并沿既有独立 records JSON uses登记；不得从会话摘要或文件名猜测版本。

### 2. N2D-P11-M09整场审查与协调流程

1. **固定范围与基线。** 确认项目/工作线、剧本和源稿版本、当前被审 artifact revision、实际覆盖的集/场/节拍/镜/相位/状态事件/面板/生成段，以及未覆盖范围。审查结论必须指向当前版本；旧 v1 的审查不能给当前 v2 放行。
2. **判定审查域。** 按下表逐项判断适用性，明确哪些需要专业包独立判断；不适用项写明理由，不把未执行的检查默认为通过。
3. **调用专业责任方。** 为实际触发的对象装配对应T02/T03和专业方法，传递稳定对象ID、版本、证据定位及待判断问题。读取资源不等于执行任务；``storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M09`` 不代替专业包得出结论。
4. **汇总与协调。** 区分已确认事实、专业判断、推断和待裁定；明确判据责任方、问题责任源、主责与协作方。专业冲突由各自责任方按专业判据复核，`N2D-P11-M09` 只协调证据、处理顺序和导演/用户裁定点。
5. **交付与回退。** 汇总覆盖范围、专业结论及其源版本、未验证项、责任分配和下一步。纯诊断/审查只读；获准修订、影响分析、原任务恢复及复验统一遵循共享专业审查契约第7—8节，不在 `N2D-P11-M09` 复制第二套流程。

### 3. 九项整场审查域与专业责任路由

每项都必须依据实际交付检查。表中“必读”是触发后必须完整读取的资源；它不是把所有专业包无差别装配到每一场戏的要求。某域不适用时明确说明原因。审查面板交付前，逐类核对已确认 `scope_refs` 与当前文件 `panel_coverage` 一致、逐格 `source_refs` 覆盖全部 scope、MD来源声明与JSON一致；不因某类型未覆盖全场而先验判错，也不因只交了一张代表性面板而放行“逐镜核对型”范围。

| 审查域 | 必须核对的对象与证据 | 触发后必须读取的专业方法/事实源 | 常见问题与责任回退 |
|---|---|---|---|
| **1. 剧本忠实** | 获准剧本revision/SHA、集/场/段落定位；事件顺序、人物身份与关系、对白原文/说话人、行动、因果及结果；与`storyboard-development`节拍/镜头实际表达逐项对照 | 获准剧本；DIR-T03（涉及叙事解读/专业判据时）；N2D-P11-M01（整场导演整合决定）；涉及状态时N2D-P11-M07/N2D-P11-TPL-STATE；涉及对白表演时N2D-P11-ACT-M03/N2D-P11-ACT-M06 | 擅改事件、关系、台词或结果，回剧本责任方并提交用户裁定；N2D-P11-M09不得补写剧本缺口 |
| **2. 节拍与镜头功能** | 场/节拍目标、信息变化、镜头叙事任务、重复信息、留白/静止、不同主体反应、镜头经济和获准切点 | DIR-T03（叙事节拍、信息控制及观众体验专业判断）；`storyboard-development/references/director-decision-and-beats.md#N2D-P11-M01`（整场节拍组织与导演取舍）；`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`/`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-SHOT`；涉及表演反应读`acting-performance-design/references/dialogue-and-reaction.md#N2D-P11-ACT-M03`/`acting-performance-design/references/templates-and-review.md#N2D-P11-ACT-M06`；涉及镜头冗余、组接或切点读`editing-and-transition-design/references/editing-templates-and-review.md#N2D-P11-EDIT-M06`及触发的`editing-and-transition-design/references/core.md#N2D-P11-EDIT-M01`/`editing-and-transition-design/references/shot-assembly-and-rhythm.md#N2D-P11-EDIT-M02`；涉及转场读`editing-and-transition-design/references/transition-library.md#N2D-P11-EDIT-M03`，跨镜/跨场/跨段边界读`editing-and-transition-design/references/continuity-and-boundaries.md#N2D-P11-EDIT-M04`，声画剪辑/声桥/静默读`editing-and-transition-design/references/audiovisual-editing.md#N2D-P11-EDIT-M05`；摄影功能问题读`cinematography-design/references/templates-and-review.md#N2D-P11-CAM-M07` | 节拍无叙事任务、镜头无增量、反应重复或错误删减；导演目标/切点回`storyboard-development/references/director-decision-and-beats.md#N2D-P11-M01`，表演回ACT，剪辑回EDIT，摄影回CAM。不得强制镜数、反应切或固定节奏配额 |
| **3. 空间与摄影** | `visual-asset-prompt-design`固定拓扑/场景版本、人物位置/朝向/路径/可达性、轴线、机位、观察方向、画框左右、遮挡、视线、焦点和光源连续 | 涉及空间/路径/群像读`scene-blocking-design/references/blocking-templates-and-review.md#N2D-P11-BLOCK-M07`、`scene-blocking-design/references/spatial-continuity-and-review.md#N2D-P11-BLOCK-M06`及触发的`scene-blocking-design/references/core.md#N2D-P11-BLOCK-M01`—`scene-blocking-design/references/prop-interaction-and-state.md#N2D-P11-BLOCK-M05`；涉及机位/摄影几何/光学/运镜/构图/光影读`cinematography-design/references/templates-and-review.md#N2D-P11-CAM-M07`及触发的`cinematography-design/references/camera-core.md#N2D-P11-CAM-M01`—`cinematography-design/references/lighting-color-and-texture.md#N2D-P11-CAM-M06`；固定结构回查`visual-asset-prompt-design` | 穿越固定结构、路径不可达、机位不可达、反打投影错误、把画外误判离场；空间/路径回BLOCK，摄影投影回CAM，固定资产回`visual-asset-prompt-design`，动态状态由`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`维护 |
| **4. 表演与动作** | 角色意图的可见行为、身体事务、对白/听戏/反应、情绪/精细表情触发、动作前态—过程—接触/作用—反馈—结果、接触承重及群体信息可达性 | 表演读`acting-performance-design/references/templates-and-review.md#N2D-P11-ACT-M06`及触发的`acting-performance-design/references/core.md#N2D-P11-ACT-M01`—`acting-performance-design/references/facs-and-micro-expression.md#N2D-P11-ACT-M05`；写实动作读`realistic-combat-design/references/templates-and-review.md#N2D-P11-REAL-M06`及触发的`realistic-combat-design/references/core.md#N2D-P11-REAL-M01`—`realistic-combat-design/references/multi-person-scene-design.md#N2D-P11-REAL-M05`；武侠动作读`martial-combat-design/references/templates-and-review.md#N2D-P11-MARTIAL-M06`及触发的`martial-combat-design/references/core.md#N2D-P11-MARTIAL-M01`—`martial-combat-design/references/group-action.md#N2D-P11-MARTIAL-M05`；超常机制读`fantasy-combat-design/references/templates-and-review.md#N2D-P11-FANTASY-M07`及触发的`fantasy-combat-design/references/core.md#N2D-P11-FANTASY-M01`—`fantasy-combat-design/references/arsenal.md#N2D-P11-FANTASY-M06`；空间/状态另读BLOCK/`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07` | 心理未转为可观察行为、动作因果/反馈不成立、机制混淆、群体反应无信息来源；分别回ACT、REAL、MARTIAL、FANTASY或BLOCK，不由`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M09`代写专业方案 |
| **5. 状态与资产** | 人物/道具实例身份、持有者与手位、位置/姿态/伤损、交接/承托/落点、持续效果、场入口与出口推导、`visual-asset-prompt-design`资产身份/外观/固定拓扑/材质/风格版本 | 必须读取`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`、`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-STATE`及`storyboard-development/references/world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT`；静态资产问题读取`visual-asset-prompt-design`对应资产源与任务 | 实例复制、状态无因跳变、接稳/松手顺序错误、镜外等于离场、动态状态写回静态资产；动态事实回`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`，静态身份/拓扑/材质回`visual-asset-prompt-design` |
| **6. 术法与特效** | 已确认机制、施术者/媒介/触发、作用对象、形态/尺度/空间位置、遮挡、环境反馈、持续/终止状态及媒介/风格兼容；区分静态资产与动态事件 | 动态术法/VFX读`fantasy-combat-design/references/templates-and-review.md#N2D-P11-FANTASY-M07`及触发的`fantasy-combat-design/references/core.md#N2D-P11-FANTASY-M01`—`fantasy-combat-design/references/arsenal.md#N2D-P11-FANTASY-M06`；静态符咒/法阵/特效资产读取`visual-asset-prompt-design`对应资产源；涉及状态时`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`/`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-STATE` | 未授权新增能力/目标/破坏、机制与结果不符、静态/动态混淆、空间尺度或遮挡不成立；动态机制回FANTASY，静态资产回`visual-asset-prompt-design`，空间回BLOCK，摄影回CAM，状态回`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07` |
| **7. 台词、声音与预算** | 原对白、说话人、顺序、画内外属性、语义气口/发声时点；声音意图的声源/空间/物理反馈/跨镜延续；时长预算依据及计划/实测区别 | 原文回获准剧本；对白/听戏读`acting-performance-design/references/dialogue-and-reaction.md#N2D-P11-ACT-M03`/`acting-performance-design/references/templates-and-review.md#N2D-P11-ACT-M06`；镜头预算与声音意图核对`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`/`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-SHOT`；段内同步读`shot-prompt-design/references/audio-and-dialogue-sync.md#N2D-P12-M07`；提示词中声音质量读`shot-prompt-design/references/prompt-quality-review.md#N2D-P12-M08`；后期配音/音效/音乐/混音读`audio-editing-design`对应`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M01`—`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M04` | 台词被改写、声音来源不明、声画时间冲突、虚构Cue/音轨或把预算当实测；台词回剧本/ACT，段内生成同步回`shot-prompt-design`，后期声音回`audio-editing-design`，时长无实测不写实际时间码 |
| **8. 面板与映射** | 五类是否按 selection_kind 分文件且只含本类；每格一条 panel 记录、panel ID、逐格 source_refs/projection_ref、面板与shot/phase/beat映射、面板顺序；每文件一条 panel_coverage，scope_refs 与T04确认一致且被本文件 panel.source_refs 并集覆盖（不预设全镜/全部节拍）；预演素材真实状态及镜头/相位/剪辑点边界 | 必须读取`storyboard-development/references/storyboard-and-previs.md#N2D-P11-M08`及`storyboard-development/references/storyboard-and-previs.md#N2D-P11-TPL-PANEL`；逐镜/相位/状态依据读`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`/`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-SHOT`/`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-STATE`；摄影投影问题读CAM | 面板ID失效/猜测映射、一镜多相位误判多镜、面板边界被当切点、无素材却声称看图；映射/面板回`storyboard-development/references/storyboard-and-previs.md#N2D-P11-M08`，镜头/状态回`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`，摄影回CAM，剪辑授权回`storyboard-development/references/director-decision-and-beats.md#N2D-P11-M01`/EDIT |
| **9. 交接`shot-prompt-design`** | `storyboard-development` 已批准的镜头/相位/状态引用、生成段实际覆盖与时间区间、素材引用状态、未决问题、风格/资产版本和交接边界；核对`shot-prompt-design`未反向改写剧情/镜头事实 | 必须读取 `storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`及对应镜/状态源；涉及段界读`shot-prompt-design/references/generation-segment-planning.md#N2D-P12-M02`/`shot-prompt-design/references/segment-continuity-and-editing.md#N2D-P12-M06`；涉及提示词审查、模型契约或生成质量读`shot-prompt-design/references/prompt-quality-review.md#N2D-P12-M08`及当前模型契约 | 镜/相位映射缺失、生成段与镜头/切点混淆、未批准事实进入提示词、`shot-prompt-design`派生文本错误回写 `storyboard-development`；上游事实回对应责任方，生成段/编译/模型问题留`shot-prompt-design`。`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M09`不替代`shot-prompt-design`质量审查 |

**判据分层：** ``storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M09`` 可指出“需要由某专业包判断”的问题，但不能仅凭整场清单宣布该专业通过。ACT/CAM/BLOCK/EDIT/REAL/MARTIAL/FANTASY的完整判据、例外和触发条件始终以对应专业入口和审查模块为准。一个问题可有多个协作方，但必须明确一个主问题责任源；如多个责任源确需修改，逐项确认授权和写回范围。

### 4. 证据、授权与回退的唯一规则来源

审查对象定位、证据层级、严重度/验证状态、问题交接字段、授权写回、`project affected`、原任务恢复及复验规则，统一遵循 `storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT` 第2—8节。`N2D-P11-M09` 不重述字段清单、严重度定义或通用恢复步骤，不创建新的问题ID、报告Schema或依赖台账。

``storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M09`` 仅补充`storyboard-development`整场协调所需的信息：每个适用审查域的结论和覆盖范围、被调用专业任务及其证据/版本引用、主问题责任源与协作方、跨专业冲突及裁定状态、未验证范围和恢复条件。任何专业结论必须能回到责任包的独立证据；``storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M09`` 汇总不能覆盖或改写原结论。

### 5. 审查交付与退出条件

沿用现有分镜产物、任务记录及对应版本的审查证据。交付至少说明：

- 本次审查模式、对象/版本、实际覆盖范围及未覆盖范围；
- 九项审查域逐项结论，或明确标记不适用/未验证及理由；
- 每项专业判断的责任包、任务ID、源版本和证据定位；
- 跨专业冲突、主责任源、协作方、用户/导演裁定事项；
- 已确认影响、未知依赖、修订授权状态和原任务恢复条件；
- 文本/结构、专业语义、真实媒体及用户验收各自实际覆盖到哪里。

退出条件：

- 适用审查域均有可追溯结论，未执行或不适用项未伪装成通过；
- 专业问题已由判据所有者判断，跨专业冲突有明确责任源和处理顺序；
- 纯诊断/审查没有写回；用户保留决定没有被擅自补全；
- 授权修订按共享契约完成影响分析及原任务复验，未知覆盖明确保留；
- 没有真实媒体时明确保留媒体验证缺口，不把CI、PR合并或资源装配当成专业验收。

本模块不规定固定镜头数、秒数、焦段、景别/反应/音乐配额、动作相位数或评分权重；不复制专业包判据、`shot-prompt-design`质量审查规则或`ai-production-prompt-development`跨阶段交付清单。
