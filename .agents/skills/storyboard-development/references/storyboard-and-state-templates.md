# 分镜、世界状态与故事板模板

## N2D-P11-M07｜分镜与世界状态

受限调度稿的配对记录仅在 blocking_draft 下给 entry_methods。按完整专业任务 ID，取 contributions 对应的 mapping（实例、条件、任务与方法版本、来源、结论、正文定位和依赖），补 shot 实际镜号、phase 镜内相位和 event 在 state_events 的零基序号。field 须能在该镜实际栏目定位，事件归属该镜或该相位。交接前不得预造镜号，禁止在稿中自评或写自身摘要。道具明确无人承托时 holder_ref 可显式为空，拾起须从该已知空值转到实际持有人。缺字段仍待核。

已发布受限稿重定位时，按 storyboard-director/references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT 交回提议。仅将获准项的 shot、phase、event、event_id、column、field 同步入 entry_methods。按唯一镜题找十栏中的 column 原名，field 摘该栏仅出现一次的具体动作或决定，禁用栏目名、裸专业标签和标题。旧稿未记栏目须先查出唯一原栏。event 取零基序号，event_id 取该事件实际 id，核对归属镜或相位，重排后重新指认。其余身份、专业结论及剧本原句照原契约复核。

按单元和 SEG 逐次核对同版场稿与段计划，段首镜所在场保存唯一制作板，跨场后续镜仍引原场。启用时每场在 storyboard 的 story_deduction 登记 trigger 与 reason。重场、多人互动、点名逐场交剧情格，纯过渡、空镜、无人转场或非触发写具体依据。先列应交再逐段逐场核实交与豁免，漏段回原段，身份与接触变化回原镜，禁止用局部观察抵扣整段。

### 从实际镜序定段

每个实际入口按 N2D-P11-WORLD-STATE-CONTRACT 复核。场稿在相应镜调度栏列段号与段内序、起点、地标、人物和道具状态、复用或增补依据、固定图号及版次，未确认写待补和责任。机器按 segment_plan 的 spans 逐次定位，多个同状态目标须用该次 span.entry_ref 明确唯一完整 Ref。复核结果见 compile storyboard 的 entries。

先核本版获准场序、逐镜十栏、声音和动作并行窗，再读当前模型上限及开工策略。按信息变化、接触结果、呼吸与可交接状态选断点，不凑秒数。将五项意图写在场稿段头，段末列对应镜号与实际栏位。视角交代跟谁看及第一条信息，轴线说明优势与退路，核心动机解释最关键一至两镜为何推近或留白，声画节奏指出哪里稳读、何时声音先入，段缝说明余势如何接下段。逐项反读镜行，不能用标签代替可见结果。

1. 在首镜场 storyboard 的 segment_plan 列表按单元顺序登记 id（SEG 加六位数）、order（从一开始）、revision（同场稿）、strategy、cut、entry、exit。相邻段以同一交接状态定位出口和入口，handoff 说明变化。核出入场、手位、持物、视线、相位、光向和机位。硬切核轴线与动作，稳停核实际可截窗口，转场核叙事理由。截图另核来源及时间，不强制首尾帧。
2. spans 顺列 shot_ref、start_ms、end_ms（镜内左闭右开）、phase_refs，镜内拆分补 handoff。跨场只在首场登记，续场用 board_ref 完整引用，只有续镜时本场列表为空。每次出现按段号和段内序定位，逐镜覆盖起点至预算末端，不跳镜、断句或撕开接触因果。重复区间须引用用户批准的 segment_overlap 决定 decision_id 和用途 purpose，按该段与修订核起止，叙事时长去重。证据不足留未评。
3. intents 按视角、轴线、核心动机、声画节奏、段缝分别填 reason、shot_ref、field、excerpt。分别定位叙事任务或构图、调度或构图、摄影或剪辑、声音或表演与动作、剪辑原文。沿用逐镜横向回传。不得预填下游镜行。首镜标题前以“段意图 SEG000001”起行，依次追加“｜视角：具体决定”等五项 reason。末镜剪辑之后以“段落镜 SEG000001”起行，同序追加“｜视角：SC000001-SH0001·叙事任务”等五个镜号与栏位。跨场在末镜所在场收尾，镜内拆段分段号逐行写。
4. 每镜按次登记 speech，无发声用空列表。每次发言独占一行，按原句 quote 选一个主重音 stress，在台词栏写“主重音”及该字词，列 start_ms、end_ms 和表演与动作栏的 reaction 摘句。标点只提示语气。先确定听者在哪个词获得信息，再写停手、视线、气息、重心与余味，按语义选切点。画外延续不另造发言。独白据实写说话人反应。present 列实际在场人物。段内独立台词镜至少六个，核过肩反打或双人同框，在对应镜的构图、调度或摄影写出关系类型并记 relation。多人缺关系镜报 WARN，复核轴线、遮挡及听者反应，不自动加镜。对镜独白、远程通话、对方离场用 exception 与 basis 标情境及源镜的调度、叙事任务或表演与动作原句，缺事实保留未评。
5. 段界变更须换版，重算受影响段及两侧衔接，复核意图与发声窗，旧板、状态与接线停止沿用。保留不相关单元与历史。超出策略回开工，获准后重核原段再交制作板。未生成视频提示词也必须能独立核销。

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
|shots|scene_ref 有效，beat_refs 映射同场节拍，camera 为非空对象。planned_duration 可缺，提供时为有限非负秒数。|
|phases|shot_refs 须映射镜头。action_ref 如有须有效，interval 如有须为对象，允许重叠。毫秒窗须为整数且 0 ≤ start_ms < end_ms。单镜无域或明确归属 shot:<镜号> 时核对该镜正时长上界。跨镜未分配的区间不逐镜套用。|
|state_events|instance_ref 有效，changes、source_locator 为非空对象，story_order 为非负整数。shot_or_phase_ref 与所属镜或相位的 state_event_refs 双向一致。|
|panels|source_refs 逐项定位镜、相位或节拍，projection_ref 如有须定位镜或相位。selection_kind 限五类，creates_cut 不得为 true。|

结构通过后仍须对照原稿核验实例与资产版本、跨场继承、变化类型与单位、动作时序、摄影几何与投影。不得据此确认事件、批准生成段映射或切点。

### N2D-P11-TPL-SHOT｜逐镜主模板

每场人读稿依次写场号与剧情标题、导演意图与节拍、资产固定图号与中文名、空间与初始站位及白模结论、光影基准与声线来源、连续编号逐镜、场出口与衔接。场头注明工作线、获准剧本版本与范围、用户确认的成片画幅与表现形式，指明风格和资产版本、对应正文位置。横版人物板不决定成片构图。图号沿用资产登记，不增编或重排。按 `visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#N2D-P10-WHITE-CHECK` 的 WB01—WB07 复查入口、相位、出口和道具状态，命中须引用匹配的 WHITE-EMPTY/WHITE-BLOCK 固定图号。缺目标调用 `visual-asset-prompt-design`（`visual-asset-prompt-design/SKILL.md#N2D-P10-T04`）补齐验收后回原镜。

场记录的 locator 指向“场号｜剧情标题”，每镜 locator 指向该镜完整标题，均用 block=0。镜标题可与场标题同级。逐项以中文栏名和冒号起行，场头依次写导演意图、节拍、资产、空间与初始站位、白模、光影基准、声线来源。资产写固定图号与中文主体，白模写触发依据及适用图号。最后一镜剪辑之后另起一行写“场出口与衔接”，交代谁留在哪里、持物及下一场接点。

每拍核行动目的、阻力、转折与观众信息。把这些变化写进相应镜的叙事任务。听者目光、呼吸、手上动作有变化时，把起因、可见反应和切镜时机对齐。空镜用具体环境变化或静止关系承载信息。时间预算先写秒数或毫秒数，存在相位时末尾写“相位”并按记录用顿号列出各相位。台词栏以说话者和原话开头，多句逐行写，内心声注明身份，演法与发声窗写在引号外。

横向设计与获准修订沿用分集任务复验的 objects。每个实际场稿对象在 id、kind、basis 之外写 instance_id、definition_version、场稿 revision 和 returns。每项回传写 shot_id、field（十栏之一）、excerpt（该栏原文摘句），review 说明解决了什么、如何取舍。把该镜采用的 task_id、instance_id、field、excerpt 对应写入 ordered_shots 的 professional_refs。相同条件下的不同实例分别核。未采用的建议在原复核说明理由，不把独立诊断或审查当写入。无调用时不编造实例。缺回传或版本不符先查原调用，修正后回原镜和邻镜重验。

按场、节拍和剪辑顺序定位每镜。照下列顺序保留全部栏位，适用性只影响栏内内容。把提示换成可见行为、可听结果，不写“同上”、岗位安排或下游指代。

```text
## SC000001-SH0001｜镜头 01
时间预算：3秒（估算），相位PH1、PH2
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

逐字保留获准台词，沿用说话者固定声线，区分画内外与旁白身份。缺声线按 N2D-P11-T01 补齐并回原场。逐句记发音字数、语速、气口与发声窗。标点不计，也不作动作时间戳。普通中文主对白按 4.5 字/秒初估，仅普通短促且无指定演法的次要对白可按 6 字/秒。换气、停顿、拖音依演法另留时间，重叠动作不重复计时。镜内不足回分镜调预算，段内不足交 `shot-prompt-design` 复核模型容量，需改段仅由 N2D-P11-T04 重划，不改台词。未经测量不称实测。

九字普通主对白初估两秒。若另停半秒，发声窗至少留两秒半。同步抬手不另加，听完才转身则为转身另留时间。标明听者反应与后续动作何时发生，缺导演依据先回源。

慢说按指定演法重估，不套快读值。每镜从零排起，按毫秒记左闭右开区间。同步取并集，串行顺延，静默反应、前后留白及中间空隙均占时间。以最后落点含尾留白为下限，不足一毫秒向上取整。例：上例两秒半内同步抬手，随后静默反应 500 毫秒，本镜至少 3000 毫秒。跨镜动作按切点拆出各镜实际占用，下镜从零接续，不重复整段。

在时间预算栏核对同版 ordered_shots 的 shot_id、phase_ids 与 duration_budget_ms。场尾按剪辑顺序逐镜累加一次，不按相位、分格或生成段加总。按 inventory 的 scene_unit_map 归集各场，单单元无映射时归该单元。分集作品在集末汇总，均标“估算，未实测”。缺场、重号或版本不符只报已核范围与缺口。局部变更复核邻镜并重算所属场、集。

交 `shot-prompt-design` 时，按本线同版分镜定位原镜与相位，核 ordered_spans 的 shot_ref、phase_refs、source_domain（shot:<镜号>）及 source_interval 在本镜预算内。长镜跨单次生成上限时保留镜号和剧情预算，由生成段规划按注册能力分段，核相位衔接与源区间覆盖，不用段长反切镜头。

#### 声音意图的按需表达

声音影响理解、反应或跨镜连续时，在声音栏写明有依据的声源、可见性、相对地标、远近、遮挡与运动。听者能否听见、何时反应须有依据。接触声按材质、重量与力度写可听结果，不编造距离或混音参数。

- 门外脚步由远及近，停在门前。画面可留在听者身上，不添加敲门声。
- 雨声从室内延续到门外空镜，因遮挡变化改变听感，切镜不重置雨声。按实际延续、变化或中断决定声桥。

生成段内声画同步交 `shot-prompt-design`，后期配音、音效、音乐与混音交 `audio-editing-design`。分镜只写观察事实与归属。

### N2D-P11-TPL-STATE｜状态事件模板

按 world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT 核人物资产、变体和实用图。逐事件列原镜相位、人物或道具实例、前后持有人、占手变化与出口，人物事件使用身份记录号。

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

## N2D-P11-M09｜整场审查与局部返工

### 先定对象和覆盖范围

整场审查、跨专业协调或局部返工，必读本节与 `professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT`。未随任务返回时先取 `resource n2d-p11-professional-review-contract`。单专业任务即使附带本节，也只查委托范围。

1. 核实项目、工作线、集场、被审源稿及实际 revision，标出节拍、镜、相位、事件、面板或生成段的具体位置。直接消费获准剧本时按入口取得 revision、SHA-256 并在配对 records JSON 的 uses 登记。旧版结论不能放行新版。
2. 对照九域逐项标明本次对象、需判断的问题与证据。区分明确不适用、范围外未评估、已触发但证据不足。只审一域就只报告该域，不能宣称整场通过。
3. 按九域表将同版定位、证据和待判问题交对应专业。凡涉及导演叙事，director_narrative_review 填 true；确定无关才填 false，省略仍未知。收到专业入口后还须执行独立审查，取回判据、版本和原始结论。整场负责比较可行方案、协调冲突及返工顺序，不覆盖专业判断。

### 专业调用与方法

下列各行由九域中的相应问题触发。调用后逐项判断该任务的全部条件，完整读取审查模块及所有命中的方法。下列定位用于核实重点依据，其他触发方法同样必读。若只载入入口，继续按专业任务装配。缺失时标未验证，不能据摘要裁定。

- 导演叙事调用 `director-narrative-design`（`director-narrative-design/SKILL.md#N2D-P11-DIR-T03`），读 `director-narrative-design/references/narrative-review-and-cases.md#N2D-P11-DIR-M10`。按读本逐项核视角与聚焦、观众信息、行动节拍、张力、叙事时空、视觉修辞、类型媒介、旁白与画外信息。提前揭示须追到观众首次获得信息的镜或声音。若观众只能认出信封标记，比较调整取景和延后切换能否保留反应且不泄露内文。
- 人物表演调用 `acting-performance-design`（`acting-performance-design/SKILL.md#N2D-P11-ACT-T03`），读 `acting-performance-design/references/templates-and-review.md#N2D-P11-ACT-M06`、`acting-performance-design/references/core.md#N2D-P11-ACT-M01`。按人物档案、身体事务、情绪与程式化表演取对应方法，涉及对白、听戏或反应读 `acting-performance-design/references/dialogue-and-reaction.md#N2D-P11-ACT-M03`，精细微表情读 `acting-performance-design/references/facs-and-micro-expression.md#N2D-P11-ACT-M05`。
- 摄影与镜头语言调用 `cinematography-design`（`cinematography-design/SKILL.md#N2D-P11-CAM-T03`），读 `cinematography-design/references/templates-and-review.md#N2D-P11-CAM-M07`、`cinematography-design/references/camera-core.md#N2D-P11-CAM-M01`。按问题分别取摄影几何、光学焦点、运镜和构图方法，光色材质读 `cinematography-design/references/lighting-color-and-texture.md#N2D-P11-CAM-M06`。
- 场面调度与空间站位调用 `scene-blocking-design`（`scene-blocking-design/SKILL.md#N2D-P11-BLOCK-T03`），读 `scene-blocking-design/references/blocking-templates-and-review.md#N2D-P11-BLOCK-M07`、`scene-blocking-design/references/core.md#N2D-P11-BLOCK-M01` 和 `scene-blocking-design/references/spatial-continuity-and-review.md#N2D-P11-BLOCK-M06`。按需核布局、路径、人物关系及群像，交接与承托读 `scene-blocking-design/references/prop-interaction-and-state.md#N2D-P11-BLOCK-M05`。
- 剪辑与连续性调用 `editing-and-transition-design`（`editing-and-transition-design/SKILL.md#N2D-P11-EDIT-T03`），读 `editing-and-transition-design/references/editing-templates-and-review.md#N2D-P11-EDIT-M06`、`editing-and-transition-design/references/core.md#N2D-P11-EDIT-M01`。组接与节奏读 `editing-and-transition-design/references/shot-assembly-and-rhythm.md#N2D-P11-EDIT-M02`，转场读 `editing-and-transition-design/references/transition-library.md#N2D-P11-EDIT-M03`，跨镜、跨场或跨段读 `editing-and-transition-design/references/continuity-and-boundaries.md#N2D-P11-EDIT-M04`，声桥、静默与声画剪辑读 `editing-and-transition-design/references/audiovisual-editing.md#N2D-P11-EDIT-M05`。
- 写实动作调用 `realistic-combat-design`（`realistic-combat-design/SKILL.md#N2D-P11-REAL-T03`），读 `realistic-combat-design/references/templates-and-review.md#N2D-P11-REAL-M06`、`realistic-combat-design/references/core.md#N2D-P11-REAL-M01`。按身体运动、动作摄影和视觉风格取方法，多人交锋读 `realistic-combat-design/references/multi-person-scene-design.md#N2D-P11-REAL-M05`。
- 武侠动作调用 `martial-combat-design`（`martial-combat-design/SKILL.md#N2D-P11-MARTIAL-T03`），读 `martial-combat-design/references/templates-and-review.md#N2D-P11-MARTIAL-M06`、`martial-combat-design/references/core.md#N2D-P11-MARTIAL-M01`。按身法兵器、动作摄影与招式风格取方法，群战读 `martial-combat-design/references/group-action.md#N2D-P11-MARTIAL-M05`。
- 玄幻与超自然调用 `fantasy-combat-design`（`fantasy-combat-design/SKILL.md#N2D-P11-FANTASY-T03`），读 `fantasy-combat-design/references/templates-and-review.md#N2D-P11-FANTASY-M07`、`fantasy-combat-design/references/core.md#N2D-P11-FANTASY-M01`。按能量机制、摄影、尺度、群战与形态变化取方法，法宝兵器与超自然招式读 `fantasy-combat-design/references/arsenal.md#N2D-P11-FANTASY-M06`。

### 九项审查域与责任回退

整场目标、节拍组织与获准切点查 `director-decision-and-beats.md#N2D-P11-M01`。涉及逐镜、相位、状态或实例须读 `storyboard-and-state-templates.md#N2D-P11-M07`、`storyboard-and-state-templates.md#N2D-P11-TPL-SHOT`、`storyboard-and-state-templates.md#N2D-P11-TPL-STATE` 和 `world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT`。下表指明各域的判断依据与回源对象，不要求无关专业参加。

| 审查域 | 对照实际交付判断 | 触发与回源 |
|---|---|---|
| **1. 剧本忠实** | 逐段对照事件次序、身份关系、原对白和说话者、行动因果与结果。 | 叙事解读交导演叙事，台词表达交人物表演。擅改或源义未决须标明原文与差异交用户裁定，不能补写剧本。 |
| **2. 节拍与镜头功能** | 每镜给观众什么新信息，或为何保留停顿与持续观察？区分不同主体反应与无效重复，不设镜数和反应切配额。 | 信息控制交导演叙事，听戏交表演，视点交摄影，冗余、组接、切点、转场、跨镜边界与声桥交剪辑。整场比较删留代价，冻结切点须另获授权。 |
| **3. 空间与摄影** | 用同版固定拓扑核站位、朝向、通道、轴线与路径，再验机位可达性、观察方向、画框左右、遮挡、视线、焦点和光源连续。 | 固定结构回视觉资产，人物路径与群像回调度，机位及投影回摄影。两者独立复核，不能因机位可达放过穿墙路径。 |
| **4. 表演与动作** | 从目标、事务、对白和听戏核情绪及可见反应。沿前态、过程、接触或作用、承重、反馈追到结果，核群体是否能感知。 | 个体回表演，路径回调度。逐相位按真实机制分别交写实、武侠或超自然专业，可同时触发，不能按题材互斥。 |
| **5. 状态与资产** | 以场入口和生效事件推到出口，核同一实例的手位、持有、接稳、松手、落点、伤损及持续效果。遮挡不等于离场。 | 动态状态回分镜主稿。身份、造型、拓扑、材质与风格版本有误，查原件并调用 `visual-asset-prompt-design`，不将动态事实写回母版。 |
| **6. 术法与特效** | 对照获准能力、施术者、媒介、触发与对象，核形态、尺度、位置、遮挡、环境反馈、持续与终止及风格兼容。 | 静态法阵回资产，动态作用回超自然专业，空间和投影分别回调度与摄影。新增能力、目标或破坏结果交用户。 |
| **7. 台词、声音与预算** | 核原词、顺序、对象、画内外、演法、气口、发声窗、声源方位、接触反馈与跨镜延续。预算不可写成实测时间码。 | 听戏回表演，镜内时间回逐镜模板，声桥回剪辑。段内同步查 `shot-prompt-design/references/audio-and-dialogue-sync.md#N2D-P12-M07`。后期调用 `audio-editing-design`，声线查 `audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M01`，逐句配音查 `audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M02`，音效音乐查 `audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M03`，声画剪辑与混音查 `audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M04`。 |
| **8. 面板与映射** | 读 `storyboard-and-previs.md#N2D-P11-M08` 和 `storyboard-and-previs.md#N2D-P11-TPL-PANEL`。按 N2D-P11-T04 的有效决定逐类查 selection_kind 分文件、每文件一条 panel_coverage、每格一条 panel。每格查标识、顺序、source_refs 指向的真实镜、相位或节拍及适用的 projection_ref。 | 人读声明与 JSON 一致，生产板 scope_refs 对齐实际段计划，专项对齐确认范围，文件内来源并集覆盖该范围，每格按自身来源核对，不得越界，不要求单格覆盖全范围。局部诊断线稿部分选镜不要求全场，单格不能代替缺失范围。一镜多格不等于多镜。错映射回附件，投影回摄影，源镜回分镜。面板不产生切点，无素材不称已验图。 |
| **9. 视频交接** | 查已批准的镜、相位、状态、素材、风格与资产版本、未决项。生成段已规划时核实际覆盖和时间区间，段界不重置状态或改变切点。 | 调用 `shot-prompt-design`，拆段与段间衔接读 `shot-prompt-design/references/generation-segment-planning.md#N2D-P12-M02`、`shot-prompt-design/references/segment-continuity-and-editing.md#N2D-P12-M06`，模型契约、提示词质量及声音表达读 `shot-prompt-design/references/prompt-quality-review.md#N2D-P12-M08` 和当前模型约束。派生错误留在视频任务，源事实错才回相应责任方。 |

### 汇总、返修与退出

逐域交付实际覆盖范围、结论、专业任务及版本、独立证据定位和未验证项。分别说明文本结构、专业语义、真实媒体及用户验收进度。没有媒体保留验证缺口。未执行、来源失效或证据不足均不能计通过。

争议分列事实、判断、推断和待裁定事项。每项指定主责任源、协作方、处理次序与候选方案代价，保留各方原结论。不得综合打分抵消缺陷。仅在适用项均有有效结论、阻断问题已解决且必要决定齐备时放行对应范围。

诊断和审查只读。按协作契约第 5、7、8 节交接授权、已知影响、未知依赖和恢复条件。获准后调用各责任专业的局部诊改任务，修后按原证据复验同一实例与受影响引用，再回原位置继续。
