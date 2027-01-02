# 阶段⑤ 正式剧本

以本次获准的原文或原创前提为准。单场委托只核适用条件。

## 第一部分 · 正式剧本创作与交回

### 1.1 核心结果

把小说内容「剧本化升级」，不是脱离小说重新编故事。正式剧本必须同时满足：

1. 原作主线、人物动机、关键关系、世界规则、关键因果、趣味看点和关键台词功能不丢。
2. 每集是能连续复述的完整故事单元，不是梗概、节拍清单、名场面拼贴或一场戏的上下半段。
3. IP 灵魂选择、缺点后果、专属行为、人物声音和关系信号进入正文行动，不靠设定说明代替。
4. 冲突由目标、策略、反制、换策和代价推进；先兑现本集所得，再落下有兑现位置的主钩子。
5. 长剧可分批、分集交付，但批次边界不能改变全剧方向、人物状态、时间线、伏笔或钩子债务。
6. 每集同时满足连续观看与单集观看：快节奏短剧首场前 10 秒有来源支持的爆点、最小处境、行动问题和 `WHY_NOW`，上一集最后变化直接触发下一集第一动作。

### 1.2 门禁与输入

先按项目状态和④交接卡定位本次锁定版。正式采用的主文查定稿索引，内部连写可以读取已锁定的草稿。由事件分配的 `files` 打开本集及相关集的 `分集方案.md`，核对集号与版本。首批先写 `草稿/全剧/写作/版本/写作策略.md`，后续批次回读采用版。

完整主线读取阶段①—④的同版成果：已选创意或本批原文及邻段、`材料说明.md`、`人物设定.md`、`人物索引.json`、`IP_ARC_BINDINGS`、`全剧圣经.md`、`因果依据.json`、`分集总表.md`、`事件分配.json`。

若上游版本、人物 ID、事件 ID、集数或钩子账本不一致，先回读对应实物，不能解决则列出冲突位置并暂停受影响部分。不得凭记忆补齐冲突版本。

每集必须完整消费 `episode_thesis`、`one_sentence_recall`、`story_unit`、`comprehension_contract`、`retention_contract`、`emotion_curve`、`timeline`、`ip_dramatization`、`primary_events`、`callbacks` 和 `source_trace`，不能只读取集标题或一句摘要。

`STEPWISE` 只写用户确认的集数或批次。`FULL_SCRIPT_PIPELINE` 同样一次只完成一个连续批次。主笔只交 READY_FOR_REVIEW，按六阶段流程决定何时送审。任何模式都不得绕过审核后的用户质量选择继续写下一批。

### 1.3 来源权威链与退回规则

事实权威从高到低：`用户提供的小说事实或获准的来源事实、原创设定 > 锁定IP > 锁定故事圣经 > 锁定分集规划 > 当前剧本 > 圆桌意见`。

阶段⑤每写一集都必须重新读取该集 `source_trace` 对应的小说原文、关键台词原文和必要前后文，不能只看摘要继续扩写。

若要改变以下任一内容，退回阶段④修订并重新锁定，不得在剧本里静默修改：

- `primary_events`
- `episode_thesis` 或 `one_sentence_recall`
- `local_payoff`
- `primary_hook_id`、`payoff_episode` 或 `next_episode_first_action`
- 核心角色及 IP 版本
- 事件事实生效顺序、人物知识边界或来源压力条件

允许的改编动作（每项来源内容只能标记一种）：

- `KEEP`：保留事实、功能和发生条件。
- `COMPRESS`：压缩重复叙述或过程，但保留因果、动机、代价和结果。
- `MERGE`：合并同功能过程、场次或次要人物功能，不改变责任与关系位置。
- `VISUALIZE`：把心理和叙述转成可见行动、反应、空间、道具或策略对白。
- `REORDER_AUTHORIZED`：只执行上游已授权的重排，并保护知识边界和事实生效顺序。
- `DELETE_REDUNDANT`：删除无独立功能的重复内容，并完成删减影响审计。
- `CONNECTIVE_INFERENCE`：补充不改变主线事实的入场、移动、反应、职业流程和连接对白。

禁止新增或替换原作的关键身份、能力、秘密、证据、规则、关系、责任、胜负、谜底和结局；禁止用流行套路覆盖原作人物；禁止把「可能、以后、条件成立」擅自写成「已经、现在、必然」。`MUST_KEEP` 与本集 `primary_events` 不得标记 `DELETE_REDUNDANT`。任何删减都要证明因果链、人物动机、伏笔回收、关系变化和后续理解没有断裂。四级比对、删减影响审计与关键台词保护的完整规范见 [source-development.md](source-development.md) 第三、四节。

### 1.4 主笔标准（head-writer-standard）

短剧主编对「项目能否持续兑现受众承诺并被生产执行」负责，不只是修改几句台词。

**立项与受众承诺**：把题材标签改写成可检验的受众承诺；判断一句话卖点是否包含人物、异常处境、行动目标和失败代价；明确创新点改变的是冲突机制还是人物选择；设定开篇证明、阶段兑现和最终情感回收，保证前期卖点与结局不是两部作品。

**编剧室与长剧分批管理**：主编向编剧室提供已锁定的 IP、故事圣经、事件覆盖、分集卡、人物声音和版本号；每位编剧只在获分配集数内创作。交稿时必须附：本集承诺、来源事件、状态变化、钩子兑现、疑问项和改动影响。主编统一：人物称呼、语气、秘密和知识边界；道具归属、伤势、服装、地点和时间连续性；同一伏笔的种下、提醒和回收措辞；大弧节奏、商业节点与情感主线；场次格式、时长估算和版本命名。发生上游改动时先标记受影响剧本为 `STALE`，列出受影响集数，不允许口头改完后继续沿用旧清单。

**七轮审稿**（逐集锁定前依次执行，任一轮 `REVISE`/`REWRITE` 先改正文再复审）：

1. **来源、故事与因果**：核对四级来源、改编动作和删减审计，再检查目标、阻力、策略、反制、转折、局部兑现和钩子。主角必须主动做事；反转必须有来源或已建立证据；爽点必须有准备、见证和结果。
2. **人物与关系**：行动是否来自角色欲望、恐惧和当前信息；对手是否有有效目标；关系场是否改变下一步选择。人物突然变蠢、突然全知或突然变心时退回重写。
3. **台词与表演**：逐句标注功能，检查角色声音、潜台词、抢话、停顿和可见反应；抽取主语、对象、条件与后果确认可复述；删除重复解释和可被动作替代的说明；关键情感台词前后要有行为支撑。
4. **连续性与格式**：核对集号、场号、内外景、日夜、出场人物、入场/退出状态、人物知识、伤势、道具、界面/文件首次出现和承接动作。执行 `STANDALONE_EPISODE_TEST`、`LAST_FRAME_FIRST_ACTION_TEST` 和 `FLASHBACK_ANCHOR_TEST`。
5. **桌读、时长与制作成本**：对白按角色语速朗读，动作加入准备、反应和停顿。超时先去重复，再合并同功能场次。预算问题用场面调度和信息载体解决，不擅自删主线。
6. **合规与风险**：审查自伤、极端暴力、未成年人、歧视羞辱、性暗示、违法模仿、真实人物肖像和声音等风险；记录问题、功能、替代呈现和上下游影响，再按项目尺度修订。
7. **去元数据通读与观众复审**：隐藏所有工作字段，只朗读正文；以编剧、导演和第一次观看的观众回答故事能否连续复述、冲突是否由行动推进、关系转变是否有行为依据、代价是否真的发生。技术字段全部通过但正文像会议纪要时，仍应 `REWRITE`。

**判定标准**：`PASS`（七轮全过，可锁定）/ `REVISE`（列出精确修改项后复审）/ `REWRITE`（核心目标不清、因果断裂、人物失真、主事件被删、钩子无兑现或新增无来源重大设定；不能靠润色通过）。

**主编不可做的事**：不能用流行套路覆盖原作人物，不能把更高权力或更多财富当作唯一升级，不能把重复羞辱当冲突，不能为制造卡点拖延已经承诺的答案，也不能在剧本锁定后不登记版本就要求下游继续生产。

### 1.5 全剧先行：SERIES_SCRIPT_STRATEGY

第一集开写前先创建 `写作策略.md`（写作宪法），锁定：

- 原始创意、题材机制、受众承诺和全剧一句话行动线。
- 主线、情感线、成长线、关系线、谜团或任务线的优先级。
- 各大弧进入压力、阶段兑现、情绪回报和不可擅改事实。
- 核心人物欲望、恐惧、错误策略、灵魂选择、缺点后果、声音与关系动力。
- 题材专属节奏：爽点/笑点/悬念/情感/动作如何建立、升级、见证和兑现。
- 关键台词保护策略、来源压力、伏笔回收、禁用套路和合规边界。
- 默认单集时长、批次大小、相邻集连读方式和全剧终审条件。

策略文件只统一本剧写法，不能创造小说中不存在的故事答案。

**八层全剧分析**：

1. **原始创意**：一句话说清最不可替代的想象，不写题材标签。
2. **受众承诺**：分别定义情节回报（胜负、破解、成长、逆转、关系变化）、情绪回报（爽、笑、甜、痛、燃、怕、好奇、治愈）、人物回报（为何想继续看这个 IP 选择、犯错、付出和改变）。
3. **全剧行动线**：`谁为了什么长期目标 → 持续面对什么机制性阻力 → 采用什么独特办法 → 失去或改变什么 → 最终必须做什么选择`。
4. **多线优先级**：锁定各线优先级和交汇点；只提供热闹但不产生后果的副线压缩。
5. **人物发动机**：想要什么、害怕什么、习惯用什么错误策略自保、压力下暴露什么缺点、哪类选择最能证明灵魂核、与谁在一起时出现专属关系动作和语气。
6. **大弧兑现**：每个大弧必须有进入压力、阶段目标、升级方式、关系/情绪兑现、不可逆结果和进入下一弧的新问题。
7. **题材节奏**：节奏来自信息、选择和结果的密度，不是镜头数量。速查表：

| 题材 | 核心推进 | 必须避免 |
|---|---|---|
| 逆袭/爽剧 | 能力或策略被建立、受阻、公开见证、兑现并产生新代价 | 无准备打脸、对手轮流降智 |
| 悬疑 | 公平线索、错误解释、调查行动、证据改变判断、答案分层支付 | 只靠藏信息、凭空证据 |
| 爱情/关系 | 需求冲突、边界试探、具体付出、误解有事实基础、关系选择改变行动 | 只靠误会拖延、突然心动 |
| 喜剧 | 人物认真目标与错误策略碰撞、升级、回扣，笑点改变局面 | 与人物无关的段子拼贴 |
| 动作/战斗 | 目标、空间规则、能力限制、战术变化、损伤和胜负后果 | 只有招式名和无代价碾压 |
| 生存/末日 | 资源规则、团队分工、道德选择、环境反馈和长期后果 | 随时刷出资源、规则临时变化 |
| 玄幻/系统 | 规则建立、使用条件、反噬/代价、策略组合和成长门槛 | 临场新增能力解决问题 |
| 家庭/年代 | 现实约束、关系责任、具体生活行动、尊严与利益选择 | 现代价值口号替代时代行动 |
| 职场/商战 | 职权边界、流程、利益、证据、谈判和结果落地 | 一句话让专业系统失效 |

混合题材先确定主引擎，其他题材元素服务主引擎，不平均分配戏份。

8. **禁用捷径**：登记本项目不可使用的写法，如主角突然掌握未知信息、反派为送爽点公开自毁、关键人物靠旁观直到最后一句才参与、每集重复同一羞辱—反击公式、口头禅和标志动作机械签到。

**批次策略**：推荐每批 3–8 集；单集特别长时缩小批次。每批必须明确入口状态、本批共同推进的弧目标、每集不同的行动问题和冲突机制、本批至少一次真实兑现、出口状态和下一批第一动作、本批承担的伏笔与钩子债务。不得为了「看起来有结尾」提前发明大答案，也不得把本批应支付的局部兑现全部推到下一批。

**长线稳定性抽查**（每批完成后）：主角是否仍由同一核心欲望驱动但策略在变化；**主角能力/认知盲区是否仍成立、认知是否被击穿并改变行为**（`character-development.md` 「能力与认知起点」）；缺点是否造成真实后果；**对手是否根据此前输赢调整策略、是否达到能力基线**（[反派能力基线](story-bible.md#反派能力基线)）；关系变化是否累积、是否无故复位；**同一角色对同一对象的称呼是否与 `ADDRESS_LEDGER` 一致、有无无因漂移**（一致性铁律见 `dialogue.md` §1.3；变化必须有事件触发）；世界规则与能力限制是否稳定；**同一公式族（`pressure_pattern × resolution_pattern`）全剧是否 ≤3 次、每 10 集是否 ≤2 次**；**本批是否证明与「首 10 集冲突签名基线」的差异**（`episode-planning.md` §5.8 四条去重铁律）；每三集的冲突机制、情绪回报和结尾钩子是否过度重复；重要伏笔、承诺和关键台词是否按计划支付；最近一批是否仍能用全剧一句话行动线解释其必要性。任一答案为否，先修复最近受影响的最早一集，再向后重审。

### 1.6 场次因果、观众理解与跨批连续性（scene-causality-and-audience）

**完整剧本的最小单位**：每一场必须有人带着具体目标进入，并因对手、规则、环境或关系对象的反应而改变做法。有效场次至少形成：

`目标 → 首次策略 → 主动反制 → 转折/新信息 → 决定或代价 → 状态变化`

场次结束时至少改变一项：目标、关系、信息、资源或危险。没有变化的场次是说明、重复或气氛，应与行动场合并或删除。

**场次因果图**（每场在审稿层记录）：

```yaml
scene_id: EP0001-SC01
source_event_ids: ["EVT-0001"]
objective: "主角要拿回被扣的报名表"
counter_objective: "老师要逼他公开认错后才归还"
first_strategy: "私下说明证据"
counteraction: "对方当众宣读处分决定"
turn: "主角发现处分日期早于事件发生"
decision_or_cost: "他放弃私下解决，承担公开对抗后果"
result: "报名表仍未取回，但处分程序被迫暂停"
exit_change: "秘密冲突变成公开质疑"
causes_next: "教导主任要求当场调档，进入 SC02"
duration_seconds: 32
```

下一场必须由上一场结果、决定或新压力触发。只有「与此同时」的平行线也要说明它为何此刻切入，以及回到主线时改变什么。

**观众理解合同**（每集写入审稿层）：

```yaml
audience_contract:
  who_wants_what: "谁想完成什么"
  obstacle_and_change: "阻力如何迫使换策"
  local_payoff: "本集已支付的结果"
  emotion_payoff: "观众得到的情绪回报"
  one_sentence_recall: "普通观众可复述的一句话"
  next_click_reason: "为什么必须看下一集"
```

「危机升级」「真相浮现」「两人争吵」不是合格复述；必须包含人物行动和结果。

**反碎片化读法**：隐藏所有来源字段、节拍标签、场次目标、功能标签和审稿结论，只读场头、动作和台词。连续正文应自然形成 `因为前一事实/选择 → 所以人物行动 → 但是遭到反制 → 于是改变策略 → 结果局面发生变化`。每段都像预告片金句、连续「看见、震惊、发誓」而无人改变行动、场景频繁切换只增地点不增状态、重要结果在场间跳过、集尾机械截断——都是碎片化表现。

**节奏控制**：约 90 秒可参考——进入与目标 10–15 秒、首次行动与反制 25–35 秒、换策与升级代价 25–35 秒、局部兑现与主钩子 15–25 秒。不是硬分配；钩子位置和故事节点优先。超时处理顺序：删重复信息 → 压缩同功能对白 → 合并同地点同目标场次 → 把解释嵌入有冲突的行动 → 保留动机、反制、选择、代价、局部兑现和必要反应。

**跨集与跨批连续性**：`连续性.json` 至少维护 `characters`（位置、身体、情绪、目标、已知、误解、秘密和承诺）、`relationships`、`props`、`timeline`、`hooks`、`foreshadowing`、`batches`（每批入口、变化、出口和下一批第一动作）。每批开始先验证 `上一批出口状态 = 本批入口状态`，不一致时标记 `CROSS_BATCH_STATE_DRIFT`；本批所需关键状态只存在于聊天记忆时标记 `BATCH_CONTEXT_GAP`。

**逐集四级审稿**（每集锁定前按顺序问）：小说对故事圣经（是否遗漏动机、条件、代价、关键关系；顺序与知识是否准确）→ 故事圣经对分集卡（主事件分配、局部兑现和钩子是否自然产生）→ 分集卡对正式剧本（主要讲的仍是锁定事件吗；复述、回报、承接是否一致）→ 正式剧本自身（不看元数据是否完整流畅可表演）。任一级失败，先修复最早出错的层级。

**批次和全剧审核**：每批结束连读「上一批末集 + 本批全部集 + 下一批分集卡首集」。全剧完成后按顺序去元数据连读、抽查 `MUST_KEEP` 和主事件唯一落点、检查主钩子支付、检查断裂或复位、检查每三集差异、检查结局兑现开篇承诺。只有逐集、批次、全剧三层均为 `PASS` 才能交给资产阶段。

### 1.7 专业剧本模板：双层交付（professional-script-template）

在 `草稿/分集/集号/正文/版本/` 同版落盘。分集正文写入剧本.md。对照、因果、核销、创作笔记和交接写在审读依据.md。可复算的状态写在连续性.json。批次回读时，batch.continuity 按集号关联同版文件，script_sha256 绑定该集解析后的全文，entry 和 exit 按同一事实键逐项记录进出状态。电影序列的标题和场头分别写 `# SEQ0001｜工作标题`、`## SEQ0001-SC01｜内·旧仓库·夜`，收尾写 `## 本段结束`。

**A. 干净正式剧本**：`剧本.md`

```markdown
# 第0001集｜工作标题

## EP0001-SC01｜内·旧仓库·夜

出场：林遥、周叔

▲ 铁门落锁。林遥把沾水的账本塞进外套，手刚离开，周叔已经挡在门口。

周叔（伸手）：放下。

林遥没有退。她把账本抱得更紧，反而往唯一亮着灯的监控下走。

林遥：你要的是账本，还是没人看见你拿走它？

……

## EP0001-SC02｜外·旧仓库后巷·连续

出场：林遥、阿青

▲ ……

## 本集结束

▲ 林遥撕开账本夹层。一张属于失踪父亲的旧车票露出半角。
▲ 她还没抽出车票，门外响起周叔的声音。
```

正文允许：可见动作、空间关系、人物反应和可表演的停顿；人物台词及简短必要的表演提示；`【音效】`、`【屏显】`、`（O.S.）`、`（VO）` 和极少量无法视觉化的旁白；地点、时间、人物状态发生真实变化时换场。

#### 台词行格式规范

**对白格式**：角色名、必要的简短表演或声道标记、冒号、原句。全角或半角保持一致，锁定原句按来稿保留。

**硬性禁止（会导致解析歧义）**：

| 禁止写法 | 后果 | 正确写法 |
|---|---|---|
| `人物：XXX` / `角色：XXX` / `主角：XXX` | 被解析为**一个名叫"人物/角色/主角"的人**在说话 | 写真名：`林遥：XXX` |
| `XX VO` / `XX OS`（无括号、直接跟在名字后） | **VO/OS 被当成角色名**，产生"一个叫 VO 的人" | 见下"声音通道规范" |
| `旁白：XXX` / `内心：XXX` | 被当成一个叫"旁白/内心"的角色 | 见下"声音通道规范" |

**声音通道规范（关键 · 必须理解）**：

**`（O.S.）`、`（VO）` 是「声音通道标记」，不是角色名，不得计入角色清单。**

- **画内对白**：`角色名：台词文本`（该角色在画面内开口，锁口型）
- 内心独白写“林遥（O.S.·内心）：……”；场外实声写“周叔（门外）：……”。单独的 O.S. 不能确定谁听得见，回读动作和相邻应答再判。
- **画外·旁白（VO）**：`旁白者名（VO）：台词文本`（若旁白者无具名，写 `旁白（VO）：台词文本`）——**解析时不得产生"旁白"这个角色**，VO 是叙述声音通道。
- **判定一句话**：**`（O.S.）`/`（VO）` 等于"这句话怎么传出来的"，不等于"谁在说"**。角色清单只登记真正开口/在场的具名人物。

**自检（不输出）**：通读全剧——(1) 是否有 `人物：`/`角色：`/`主角：`/`旁白：`/`内心：` 这类**非真名**当说话人？(2) VO/OS 是否都写在**括号内**且**未产生新角色**？(3) 同一说话人的格式是否全篇统一？

正文禁止：`SOURCE_TRACE`、`BEAT`、`DIALOGUE_FUNCTION`、`SCENE_OBJECTIVE`；来源说明、删减理由、台词功能、自评结论和质量门；分镜景别、机位、运镜、灯光和剪辑指令；「他很震惊」「气氛紧张」等无法表演的抽象判断；用审稿文字补充正文没有发生的动机、代价、关系或结果。

**正文与审读依据分工**： `EPISODE_PROMISE` 迁至审稿层 `episode_thesis` / `AUDIENCE_CONTRACT` / `local_payoff`；`SCENE_ID`/`INT_EXT`/`ENTRY_STATE`/`EXIT_STATE` 迁为干净场头、`SCENE_CAUSALITY_MAP` 与连续性账本；`HOOK_TYPE` 与下集承接由 `primary_hook_id`、钩子账本、`next_episode_first_action` 管理；`SOURCE_TRACE` 只留在来源改编地图。`BEAT` 与 `DIALOGUE_FUNCTION` 可临时分析，进入正式剧本必须删除。

**B. 主编审稿层**：审读依据.md 收纳来源改编地图、关键台词账本、审稿单和交接段。连续性.json 记录同版可复算事实。

**关键台词账本**（`审读依据.md`）：

```yaml
SOURCE_DIALOGUE_LEDGER:
  - line_id: LINE-0001
    source_trace: "SRC-001:第14段"
    source_text_or_semantic_core: "我不是怕输，我怕按你的办法赢。"
    speaker: "林遥"
    scene_context: "拒绝伪造证据"
    primary_use_episode: EP0001
    primary_use_scene: EP0001-SC02
    action_function: "拒绝交易并承担公开失败"
    adaptation_status: EXACT_ORALIZED
```

`adaptation_status` 可为 `EXACT`、`EXACT_ORALIZED`、`SEMANTIC_PRESERVE` 或 `USER_AUTHORIZED_OMISSION`；后两项必须在审稿文件说明语义主干或授权理由。

**连续性.json 的剧本集合记录**（按本版所覆盖的集或序列填写，采用状态回查定稿/当前.json）——顶层至少包含：`schema_version`、`version`、`ip_version`、`story_version`、`episode_plan_version`、`series_script_contract`、`files`、`planned_episode_ids`、`drafted_episode_ids`、`locked_episode_ids`、`source_dialogue_ledger`、`continuity_ledger`、`batches`、`batch_status`、`episodes`、`quality_gates`、`failure_flags`、`open_items`。

每个 `episodes.EP0001` 至少包含：`status`、`script_version`、`script_path`、`input_versions`、`duration_target_seconds`、`table_read_seconds`、`batch_id`、`episode_plan_binding`、`source_adaptation_packet`、`deletion_impact_audit`、`scene_causality_map`、`story_unit`、`pressure_contract`、`timeline`、`opening_contract`、`transition_contract`、`ip_bindings`、`dialogue_contract`、`audience_contract`、`editorial_review`、`quality_gates`、`fragmentation_flags`、`failure_flags`。

`episode_plan_binding` 必须与阶段④完全一致，至少记录：`primary_events`、`episode_thesis`、`one_sentence_recall`、`local_payoff`、`primary_hook_id`、`payoff_episode`、`next_episode_first_action`、`ip_character_ids`、`ip_version`。每个 `ip_bindings` 条目必须保留 `soul_choice`、`affection_evidence`、`behavior_anchor`、`voice_rule`、`relationship_signature`、`growth_state` 和 `anchor_mode`，并能指向正文证据。

**锁稿质量门**（逐集二十五项，全部 `PASS` 才能锁定；完整字段见本篇第 2.11 节锁稿质量合同）：

```yaml
quality_gates:
  source_event_fidelity: null
  deletion_safety: null
  episode_plan_fidelity: null
  source_bounded_closure: null
  source_pressure_fidelity: null
  timeline_continuity: null
  narrative_continuity: null
  episode_completeness: null
  scene_causality: null
  active_opposition: null
  visible_cost_or_consequence: null
  relationship_turn_evidence: null
  key_dialogue_fidelity: null
  dialogue_naturalness: null
  ip_dramatization: null
  visual_story_progression: null
  audience_comprehension: null
  local_payoff_and_hook: null
  first_10_seconds_hook: null
  standalone_episode_comprehension: null
  adjacent_episode_bridge: null
  flashback_time_anchor: null
  metadata_stripped_read: null
  duration_table_read: null
  cross_batch_continuity: null
```

顶层全剧质量门：`complete_episode_coverage`、`source_mainline_fidelity`、`cross_episode_continuity`、`cross_batch_continuity`、`hook_payoff_integrity`、`source_dialogue_coverage`、`clean_script_separation`、`standalone_episode_coverage`、`opening_transition_integrity`、`full_series_readthrough` 全部 `PASS`。

任一失败标记非空、审稿不是 `PASS`、集数覆盖不完整或批次状态不是 `COMPLETE`，阶段⑤不得锁定。

对白按[台词与人物表达](dialogue.md)核七维、保护和生成方法。

### 1.8 逐集十道主编工序

1. **锁定与原文回读**：复制本集锁定分集承诺，定位全部 `primary_events`、`callbacks`、`source_trace` 和来源关键台词；回读人物进入本集前的状态与下一集兑现要求。
2. **建立四级比对卡**：`小说原文事实 → 故事圣经事件 → 分集卡承诺 → 剧本场次` 逐项比对，记录来源、功能、改编动作、落入场次和保留结果。任何一级意思不一致先修复，不能用「更有戏」解释跑偏。
3. **做删减影响审计**：对每项删减记录原功能、删除理由、替代承载、因果链、动机、伏笔回收和后续集影响。未证明安全的删减撤销。
4. **写单集创作简报与双入口开场**：明确本集谁想得到什么、为什么必须现在做、阻力如何主动反制、主角先用什么策略、为何换策、付出什么、观众得到什么、结尾为什么必须点下一集。同步建立 `OPENING_CONTRACT` 和 `EPISODE_TRANSITION_CONTRACT`（见本篇第 2.8 节与第 3.5 节结构化合同）。
5. **建立场次因果脊柱**：每场写 `目标 → 对手目标 → 首次策略 → 反制 → 转折 → 决定/代价 → 结果 → 退出变化 → 如何导致下一场`。没有状态变化的说明场、重复争吵场或情绪宣言场，合并或删除。

   **第6道前逐集交**下列思考单。

在审读依据中写一份 **≤150 字** 的《导演戏核思考单》，逐条答清：
- **D1｜3 秒视觉钩子**：开场前 3 秒靠什么具体画面/反差留人（不靠台词解释）？
- **D2｜权力与情绪翻转**：开场谁占上风 → 中段谁破局 → 结尾信息差/情绪翻到哪？
- **D3｜去台词视觉点**：本集哪 1~2 处核心冲突不靠说，直接靠动作、道具或眼神演出来？
- **D4｜空间动线与位移**：人物物理位移如何带动情绪升级（拒绝站桩干聊）？
- **D5｜断章留钩**：最后一秒把什么未完动作或关键物件甩给观众？

> D1 封航链刚拉起，船契塞进链环。<br>
> D2 妹妹拦船，哥哥押船换放行，妹妹发现旧印。<br>
> D3 手指压住契角，听见汽笛才松开。<br>
> D4 哥哥从队尾挤到链前，妹妹越过柜台拦住他。<br>
> D5 契纸翻面，露出她自己的旧印。

6. **连续写出干净初稿**：先写完整动作与对白，不插入 `BEAT`、`DIALOGUE_FUNCTION`、质量门、自评解释或镜头术语。
7. **IP 与关系改写**：把 `soul_choice`、`affection_beat`、`flaw_consequence`、行为锚点、关系信号和成长状态落实到可见选择。执行盲听、行为互换和关系互换测试。
8. **台词改写**：登记来源关键台词唯一 `PRIMARY_USE`。台词必须像人物在争取行动结果；禁止重复解释、主题口号、同声同气和无来源爆料。**★ 本道工序开工前必须先过《台词拟人化过站》**（`dialogue.md` §六：读 `ADDRESS_LEDGER` → 认症表扫全篇 → 称呼／词汇／撒碎屑三路重写 → 出过站卡；静场宣判段、官腔人设段、文言体段可豁免，但须在段首显式标注意图）。
9. **开场、节奏、兑现与钩子改写**：先执行 `STANDALONE_EPISODE_TEST`、`LAST_FRAME_FIRST_ACTION_TEST` 和 `FLASHBACK_ANCHOR_TEST`，再核对进入速度、信息释放、冲突升级、策略变化、情绪回报、局部兑现、桌读时长和主钩子。允许 1–3 秒动作或短句重叠帮助独立观看，但不得用完整「上集回顾」代替戏剧开场。快节奏不是切碎内容；删减重复，不删因果、反应和必要表演。
10. **七轮审稿并锁稿**：依次审查来源保真、故事因果、人物关系、台词表演、连续性、时长成本、去元数据观众通读。任何一轮为 `REVISE` 或 `REWRITE`，先改正文再复审。

   【D1~D5 落位核销】每项登记集场、正文行、短引和实际效果。与思考单逐项对读，空缺退回相应场次，改后从第五道重查。
长剧批次交接见[阶段⑤](six-stage-pipeline.md)。

### 1.9 阶段⑤自检

**逐集检查**：四级比对全部成立；本集 `STORY_UNIT` 完整；关键台词落点、IP 表演、人物声音和关系变化有正文证据；场次因果连续；桌读时长适合目标时长；集尾先兑现后钩住；主钩子与 `next_episode_first_action` 形成明确下集承接；快节奏短剧首场前 10 秒同时具备爆点、最小人物处境、行动问题和 `WHY_NOW`；上一集最后变化由本集第一动作直接承接，没有状态重置；闪回有可见进入与返回锚点。

**每批检查**：批内逐集连读连续；上一批出口状态等于本批入口状态；钩子按账本支付；关键台词没有跨批无意义复读；本批四级比对、批次质量门和失败标记均通过。

**全剧终审**：全部计划集数完成且顺序覆盖；主线、人物弧、关系弧、情绪弧、伏笔和结局与上游一致；没有失踪事件、重复功能集、机械冲突公式、未付钩子或角色声音漂移；任取连续三集均能说清每集主要事件、观众所得和下一集追看原因。

只有逐集、逐批和全剧三层都通过，且全部批次圆桌评审达到 `S/A`，`locked_episode_ids` 才能覆盖全部计划集数，`batch_status` 才能写 `COMPLETE`。

### 1.10 阻断性失败标记

出现任一未解决标记不得锁稿：

`SUMMARY_NOT_SCRIPT`、`BEAT_LIST_FRAGMENTATION`、`SCENE_CAUSAL_GAP`、`PASSIVE_PROTAGONIST`、`GENERIC_IP_PERFORMANCE`、`VOICE_HOMOGENIZATION`、`DIALOGUE_AS_EXPOSITION`、`SOURCE_KEY_LINE_LOSS`、`EMOTION_WITHOUT_ACTION`、`LOCAL_PAYOFF_MISSING`、`HOOK_DEBT_BROKEN`、`MECHANICAL_FAST_PACING`、`UNSOURCED_CORE_CHANGE`、`MAINLINE_DRIFT`、`UNAUTHORIZED_PLOT_INVENTION`、`DELETION_CAUSAL_BREAK`、`SOURCE_MOTIVATION_DRIFT`、`TROPE_REPLACEMENT`、`CONNECTIVE_MATERIAL_OVERREACH`、`CROSS_BATCH_STATE_DRIFT`、`BATCH_CONTEXT_GAP`、`STANDALONE_CONTEXT_GAP`、`EPISODE_OPENING_DEPENDENCY`、`ADJACENT_EPISODE_BRIDGE_BREAK`、`FLASHBACK_TIME_ANCHOR_MISSING`。

反碎片化完整标记清单见本篇第 2.5 节反碎片化标记总表；标记只能通过修改正文和账本消除，不能手工清空数组。

### 1.11 交付边界

本批只交 READY_FOR_REVIEW，评审及采用分别核对。

## 第二部分 · 叙事连续性与反碎片化

锁稿前按本章逐集与跨集复读。

### 2.1 完整故事单元

每集不要求解决全剧主线，但必须完成一个可复述的 `STORY_UNIT`：

```yaml
STORY_UNIT:
  entry_pressure: "开场已经作用于人物的压力，不是背景介绍"
  active_goal: "主角本集要完成、阻止、取得或确认什么"
  first_strategy: "主角首先采取的可见行动"
  counteraction: "对手、规则、环境或关系对象如何主动反制"
  strategy_change: "原办法失效后，主角换了什么做法"
  visible_cost: "本集画面中实际支付或确认的代价"
  local_result: "本集完成、失败或部分完成的明确结果"
  new_pressure_or_closure: "交给下一集的新行动压力，或本弧闭合结论"
```

这些字段必须能在正文中指向具体动作、台词和结果。不能把「承担风险」「关系改变」只写在审稿元数据中，正文却没有人失去、拒绝、暴露、负责或改变行动。

### 2.2 CONTINUOUS_SCENE_SPLIT 连续场景拆集

同一地点、同一时间、同一目标的一场戏，默认作为一个完整场次或一集处理。只有同时满足以下条件才允许跨集：

1. 前一集已经完成一次局部兑现，不是把一句话或一个动作拦腰截断。
2. 集尾发生不可逆状态变化，例如证据出现、行动启动、身份暴露、选择落地或关系破裂。
3. 下一集开场立即支付钩子，并建立新的行动目标或策略，不只是继续上一轮解释。
4. 两集分别具有独立的 `STORY_UNIT`，删去集号后不是一场普通谈判被机械切成两半。

若不满足，标记 `CONTINUOUS_SCENE_SPLIT` 并退回分集合并或重排。

### 2.3 单集独立开场与相邻集过桥

每集是独立发布的视频，也是连续剧的一环。快节奏短剧首场前 10 秒必须用正在发生的危险、冲突、证据、行动或反常状态，同时建立行动主体、直接困境、本集目标和 `WHY_NOW`；不能要求观众先看上一集简介才能理解。

相邻集按「上一集最后变化 → 本集第一动作 → 本集新目标/新策略」连读。允许用 1–3 秒动作、声音或短句重叠帮助独立观看，但不能完整复播上一集，也不能先解释几十秒才兑现上集钩子。

每集执行：`STANDALONE_EPISODE_TEST`、`LAST_FRAME_FIRST_ACTION_TEST`、`FLASHBACK_ANCHOR_TEST`（完整定义见第三部分）。

### 2.4 冲突、代价与关系转变

**方案必须经历抵抗**：人物提出方案后，至少出现一次针对该方案的质疑、阻止、失败、条件交换或现实检验。仅在纸上列步骤、说清道理、对方立即同意，标记 `CHECKLIST_SOLUTION`。

**关系转变必须有证据**：从敌对到合作、怀疑到信任、疏离到亲近，都要有触发行动：保护、拒绝利益、公开站队、交出控制权、承担责任或付出资源。只有一句漂亮台词或一次眼神就达成共识，标记 `SUDDEN_CONSENSUS`。

**可见代价必须发生**：代价可以是失去时间、资源、机会、身份安全、关系信任或道德退路。必须在本集发生、被确认或触发后果；只写「可能被问责」「承担风险」但无人采取导致风险的行动，标记 `UNPAID_COST`。

**赌注先建立再调用**：资格、生命、婚姻、项目、秘密或亲人等赌注，在人物拿它施压前必须被观众建立。突然说「你连资格也不要了」，而前文没有资格线，标记 `UNESTABLISHED_STAKE`。

**情感必须改变行动**：创伤、亲情和爱情不能只用摸道具、闪回或一句宣言代表。情感证据必须影响人物选择、迟疑、隐瞒、牺牲或策略；否则标记 `EMOTION_BY_LABEL`。

### 2.5 反碎片化标记总表

出现任一未解决标记时，剧本不得 `LOCKED`：

- `CONTINUOUS_SCENE_SPLIT`：同一场戏因时长机械拆集。
- `CHECKLIST_SOLUTION`：方案靠列清单或解释直接解决，没有抵抗与检验。
- `SUDDEN_CONSENSUS`：关系转变缺少触发行为和代价。
- `UNPAID_COST`：宣称有代价，正文没有支付或后果。
- `UNESTABLISHED_STAKE`：重要赌注第一次出现就被拿来施压。
- `EMOTION_BY_LABEL`：元数据说情绪重要，正文没有改变行动。
- `PROP_ONLY_PROGRESS`：主要进展只靠连续摸、看、放置道具，没有人物策略。
- `EXPOSITION_CHAIN`：连续对白只解释信息，没人改变对话目的或行动。
- `EXPECTED_HOOK_ONLY`：结尾只确认观众已经预料的结果，没有改变下一步行动。
- `UNSOURCED_CORE_PAYOFF`：为让本批显得完整，新增来源未提供的身份、签名、证据、机关、暗号、能力、胜负或谜底。
- `IMPOSSIBLE_TIME_BRIDGE`：相邻集的日期、时段、倒计时或「连续」标记互相冲突，所需经过的时间没有被建立。
- `ALTERED_SOURCE_STAKE`：把原作的期限、触发条件、惩罚强度、资格状态或风险可能性擅自改早、改重、改轻或写成既成事实。
- `SEMANTICALLY_BROKEN_LINE`：台词有气势但主语、对象、条件或并列关系不成立，观众无法准确复述意思。
- `UNESTABLISHED_ACTION_STATE`：用于转折的重要界面、标题、文件、审批或道具状态没有被此前动作建立，突然作为既成事实出现。
- `KEY_LINE_OVERUSE`：来源金句或主题句在相邻集被完整重复，却没有关系位置、行动功能或含义升级。
- `SUMMARY_NOT_SCRIPT`：正文仍是故事概述、场次说明或编剧意图，没有可表演的行动和对白。
- `BEAT_LIST_FRAGMENTATION`：靠节拍标题和短句拼贴代替连续故事。
- `SCENE_CAUSAL_GAP`：上一场结果没有导致下一场，关键过程被场间跳过。
- `PASSIVE_PROTAGONIST`：主角只接收信息和反应，没有主动目标、策略或选择。
- `GENERIC_IP_PERFORMANCE`：角色动作、台词和关系信号可任意换给其他人。
- `VOICE_HOMOGENIZATION`：主要人物句式、攻防方式和语气趋同。
- `DIALOGUE_AS_EXPOSITION`：对白主要承担资料说明，没有争取行动结果。
- `SOURCE_KEY_LINE_LOSS`：关键台词缺失、错置人物或丢失原有行动功能。
- `LOCAL_PAYOFF_MISSING`：只留下下一集钩子，没有支付本集承诺。
- `HOOK_DEBT_BROKEN`：主钩子没有按账本兑现，或下一集没有从承接动作开始支付。
- `MECHANICAL_FAST_PACING`：通过删除动机、反制、反应和代价制造表面快节奏。
- `MAINLINE_DRIFT`：本集主要讲述内容偏离锁定主事件。
- `UNAUTHORIZED_PLOT_INVENTION`：新增来源和上游未授权的重要故事事实。
- `DELETION_CAUSAL_BREAK`：删减导致因果、动机、伏笔或后续理解断裂。
- `SOURCE_MOTIVATION_DRIFT`：人物行动理由偏离原作。
- `TROPE_REPLACEMENT`：用流行套路替换原作冲突机制或人物选择。
- `CONNECTIVE_MATERIAL_OVERREACH`：连接材料实际改变了事实、责任、关系、规则或答案。
- `CROSS_BATCH_STATE_DRIFT`：上一批出口状态与下一批入口状态不一致。
- `BATCH_CONTEXT_GAP`：本批依赖的关键状态未在上游、剧本或连续性账本中建立。
- `STANDALONE_CONTEXT_GAP`：单独观看本集时，前 10 秒无法识别行动主体、直接困境、当前目标或 `WHY_NOW`。
- `EPISODE_OPENING_DEPENDENCY`：本集开场只有看过上一集或读取简介才能理解。
- `ADJACENT_EPISODE_BRIDGE_BREAK`：上一集最后变化没有触发本集第一动作，或人物状态被重置。
- `FLASHBACK_TIME_ANCHOR_MISSING`：闪回、时间经过或返回主时间线缺少正文中的可见时间锚点。

标记必须通过改写正文消除，不能在报告中把标记改为空数组而保留原问题。

### 2.6 SOURCE_BOUNDED_CLOSURE 来源受限的闭合

完整故事单元必须闭合行动问题，不必闭合全剧事实谜团。原文只给出「某物可能与失踪亲人有关」时，可以闭合「人物决定封存、公开验证或与谁合作」，不能新增文件、签名、机关或检测结果证明关联成立。

`INFERENCE 不是` 把新谜底写入正式剧本的授权。允许推定的内容仅限不改变主线事实的表情、移动、职业流程和连接动作；一旦新增内容改变观众对身份、责任、世界规则、关键道具或结局的判断，就属于核心事实。未提供的谜底必须保留为 `OPEN_ITEM`，并用人物行动结果产生追看，而不是用编造答案制造闭合。

锁稿时从每个 `local_result` 和钩子反查来源。无法引用 `EVT` 或明确允许的连接推定时，标记 `UNSOURCED_CORE_PAYOFF` 并退回故事圣经或分集阶段。

### 2.7 SOURCE_PRESSURE_CONTRACT 原作压力保真

来源中的压力不只是一句「有危险」，还包含生效时间、触发条件、对象和后果强度。例如「**三天后的开放日必须展出，否则撤项**」不能改成「**今天停展就立即撤项**」；「资格可能受影响」不能写成「已经取消资格」。为了制造强冲突而缩短期限、升级处分或把风险写成事实，属于篡改主线因果，不属于连接推定。

每集在 `连续性.json` 记录：

```yaml
pressure_contract:
  source_pressure: "来源原意"
  script_pressure: "剧本实际使用的压力"
  onset_and_condition: "何时、在什么条件下触发什么后果"
  source_trace: "SRC-###:范围"
  change_status: "UNCHANGED 或 USER_AUTHORIZED"
```

默认只能写 `UNCHANGED`。只有用户明确授权改变该压力时才能写 `USER_AUTHORIZED`，并在项目 `USER_OVERRIDE` 中留痕。发现剧本把「以后/可能/条件成立才发生」改成「现在/一定/已经发生」，标记 `ALTERED_SOURCE_STAKE`，`source_pressure_fidelity` 不得写 `PASS`。

### 2.8 EPISODE_TRANSITION_CONTRACT 时间线与跨集过桥

相邻两集必须先核对绝对时间、相对时间和倒计时。上一集若明确「开放日在三天后」，下一集不得写成「时间连续」并直接进入开放日；必须用场头、屏显、环境变化、人物状态或一个有效动作建立「三天后」。相反，上一集若以正在下落的杯子作钩子，下一集不得无说明跳到次日。

每集在 `连续性.json` 记录：

```yaml
timeline:
  entry_time: "本集开场所处的明确时间状态"
  exit_time: "本集结束所处的时间状态"
  elapsed_time: "本集正文实际经过多久"
  transition_from_previous: "承接动作，或明确的时间跳转建立"
  transition_to_next: "连续承接，或下集必须建立的时间跳转"
```

检查所有屏显时间、人物说出的期限、日夜、服装伤势和流程耗时。可以省略无戏剧价值的过程，不能省略会让因果看似瞬移的时间证据。发现矛盾时标记 `IMPOSSIBLE_TIME_BRIDGE`；修复正文和跨集桥后，`timeline_continuity` 才能写 `PASS`。

### 2.9 METADATA_STRIPPED_READ 去元数据通读

锁稿前临时隐藏集头字段、`BEAT` 标题、功能标签、审稿结论和解释性项目符号，只朗读场头、动作、台词、声音与场尾。逐集以及相邻两集连读，回答：

1. 不看说明，能否知道人物此刻要什么、为什么现在必须做？
2. 每个动作是否由上一动作、信息或选择触发，而非作者把新材料摆上桌？
3. 对手是否根据主角行动改变策略？
4. 关系变化能否指出触发行为，而非靠审稿表宣称？
5. 本集结束时是否有实际结果，不只是「准备开始下一步」？
6. 同场跨集是否形成两个完整单元，而不是一个场次的上下半段？
7. 台词是否像人物在争取结果，而非编剧总结主题？
8. 相邻集连读时，日期、倒计时和「连续/稍后/次日」等标记是否真的相容？
9. 剧本使用的期限、惩罚和资格风险，是否与来源的生效条件同样准确？
10. 关键台词能否用直白句准确复述；参与转折的界面、文件和道具状态是否有建立动作？
11. 单独抽出本集时，快节奏短剧首场前 10 秒能否识别行动主体、直接困境、本集目标和 `WHY_NOW`？
12. 上一集最后变化是否由本集第一动作直接承接；闪回和时间跳转是否有正文锚点？

任一核心答案为否，`metadata_stripped_read` 不能写 `PASS`。

### 2.10 跨批连续性

长剧分批输出时，批次边界不是叙事边界。每一批都维护人物位置、身体与情绪状态、目标、知识和秘密，关系位置，道具归属，时间与倒计时，伏笔状态和钩子债务。

新批次开始前必须读取全剧策略、全部分集卡、上一批末集完整正文和 `连续性.json`。只读上一批摘要会遗漏台词承诺、动作位置和情绪余波。逐项验证：

1. 上一批出口人物状态等于本批入口状态。
2. 上一批集尾动作由本批第一动作直接支付，或明确建立合法时间跳转。
3. 已公开与未公开信息没有复位或越权泄露。
4. 伤势、服装、道具、地点和流程耗时连续。
5. 关系变化累积，不因换批恢复到早期位置。
6. 关键台词 `PRIMARY_USE`、伏笔和钩子账本跨批唯一。

不一致时分别标记 `CROSS_BATCH_STATE_DRIFT` 或 `BATCH_CONTEXT_GAP`。每批完成后连读「上一批末集 + 本批全部集 + 下一批分集卡首集」；全部批次完成后执行全剧去元数据通读。

### 2.11 锁稿质量合同

#### C01—C25 正文校核

逐项以通过样本和只改一处的失败样本对照，记录场句、结果和修复回查。条件不适用时说明原因。开场十秒仅用于相应节奏目标，不能反推编剧逐秒编排。每行以表内正反例独立试读，另见第 2.12 节合成对照。正例缺少的前后集或口述要在测试输入中给出。不得仅凭节选宣布全套通过。

| 编号及原键 | 要回答的问题 | 成立条件 | 破坏样本 | 修复后再读 |
|---|---|---|---|---|
| C01 `source_event_fidelity` | 事实是否能定位 | 原委托以船担保 | 偷改成卖船 | 对照口述与交接后的所有权 |
| C02 `deletion_safety` | 删去后谁承担原功能 | 删催促仍有汽笛示警 | 删掉唯一封航依据 | 重放删前后并查紧迫感 |
| C03 `episode_plan_fidelity` | 分集承诺有无遗漏 | 计划要看到人过链 | 只写一句可以走 | 核承诺与跳板动作 |
| C04 `source_bounded_closure` | 收束有无越过获准来源 | 只揭旧印 | 编出未授权的幕后人 | 回获准结尾区间重读 |
| C05 `source_pressure_fidelity` | 原来的压力是否仍推动行动 | 末班和拒赊共同逼押船 | 明早随时走也无损 | 移去死线检查选择是否仍必要 |
| C06 `timeline_continuity` | 时间、行程与伤势能否成立 | 同一汽笛贯穿内外 | 末班已走又无故停岸 | 按行动耗时、潮时和倒计时重排 |
| C07 `narrative_continuity` | 上个决定是否仍有效 | 妹妹收契后才放人 | 切场又空手索契 | 查决定是否被无因复位 |
| C08 `episode_completeness` | 本集能否复述成完整事件 | 受阻、换策、失船风险、登船 | 只有被拦和黑屏 | 陌生人复述小结果 |
| C09 `scene_causality` | 后场由前场哪一变化引起 | 风掀纸后翻面 | 未接契直接拿印比 | 逆推最后动作的前置 |
| C10 `active_opposition` | 对手怎样使原计划失效 | 妹妹援引上次欠账堵死赊票 | 对方口头凶却立即放人 | 第一策确实失败再试 |
| C11 `visible_cost_or_consequence` | 损失或后果是否可见 | 船契留在妹妹手中 | 嘴上押船纸还在哥哥兜里 | 跟到下一场谁能处置船 |
| C12 `relationship_turn_evidence` | 何种行为改变了关系 | 松手使妹妹愿意放链 | 无触发就说我相信你 | 消去让步验证关系变化 |
| C13 `key_dialogue_fidelity` | 关键句的归属次数和保护是否满足 | 锁句“收契。”完整留位 | 换人、换标点或移到放行后 | 按保护等级核原字、含义、揭示时点 |
| C14 `dialogue_naturalness` | 遮去姓名能否听出谁在说 | 公事称船主、私下才叫哥 | 人人同腔背规则 | 盲听和互换，保留合理宣告腔 |
| C15 `ip_dramatization` | 核心性格是否落实为选择 | 常年试绳的手这次不敢松 | 角色卡写犹豫正文直接走 | 去掉卡片看选择和代价 |
| C16 `visual_story_progression` | 静音能否看出主要变化 | 印角相合 | 只说她明白了 | 静音重看证据是否可辨 |
| C17 `audience_comprehension` | 观众此刻凭何理解 | 先见无票被拦和担保物 | 只有熟悉设定才懂放行 | 首读者说出利害和因果 |
| C18 `local_payoff_and_hook` | 本集给了什么又留下什么 | 上船已付，印由谁盖待查 | 连人是否获救也不交代且无回收处 | 查本集所得和下集支付动作 |
| C19 `first_10_seconds_hook` | 短剧开场首个有效动作是否引起关注 | 链升夹契，急救无票人 | 先讲多年家史 | 读前十秒估段辨人、困境、行动问题和此刻原因 |
| C20 `standalone_episode_comprehension` | 陌生观众能否辨认眼前目标 | 孤立阅读能知哥哥想送谁 | 全靠上一集才知谁被拦 | 单看首场再顺读，不堆前情 |
| C21 `adjacent_episode_bridge` | 上集末帧如何触发下集首个动作 | 链响接链起 | 再次演完整封航 | 对上集末帧和本集首动作，保留有变化的回响 |
| C22 `flashback_time_anchor` | 闪回进入和返回能否辨时 | 旧印触发往事后回到汽笛 | 过去的放行误作当下 | 核入点、时间、退出和信息增量，无闪回不强造 |
| C23 `metadata_stripped_read` | 去掉解释卡后剧情能否自立 | 删去笔记仍知放人条件 | 只有审稿单说明押船 | 仅交正文给未看说明者复述 |
| C24 `duration_table_read` | 有时长要求时桌读是否包含反应和停顿 | 说话同时伸手，停住后另算松手 | 把伸手重计又漏静默 | 按并行取长、串行相加桌读，无目标不以秒拒稿 |
| C25 `cross_batch_continuity` | 上批未偿承诺是否继续有效 | 前批末集证人在岸、无票 | 下批开头无因已有票 | 回读实际前集和承诺，比入口、变化、出口、下批首动作 |

若本集不包含关系转变，`relationship_turn_evidence: PASS` 表示正文没有伪造关系变化；不能使用 `N/A` 绕过检查。若本集没有闪回，`flashback_time_anchor: PASS` 表示没有伪造或遗漏时间跳转，同样不使用 `N/A` 绕过检查。

### 2.12 合成对照

弱版本：角色写出三条方案，对方听完立即同意，两人宣布共同承担风险；为增强结尾，又从道具里弹出一份原文不存在的身份证明。它同时触发 `CHECKLIST_SOLUTION`、`SUDDEN_CONSENSUS`、`UNPAID_COST` 和 `UNSOURCED_CORE_PAYOFF`。

有效版本：角色先封存证据，对方因必须提交材料而准备发送旧方案；角色提出替代方案但被主管拒绝；对方主动删除能保住自己的噱头标题并签名承担延期责任，才换来一次限时验证。关系变化由行动触发，代价已经进入现实流程。

## 第三部分 · 单集独立开场与相邻集过桥契约

本规则解决两个必须同时成立的观看入口：

1. 连续观看：上一集最后的状态、钩子或动作自然触发下一集第一动作。
2. 单集观看：观众没有看上一集，也能在本集前 10 秒内知道谁正处在什么困境、本集要解决什么、为什么必须现在行动。

不能用「上集回顾」替代戏剧开场，也不能为了单集可懂重复解释整段前情。最小补课信息必须嵌在正在发生的冲突、选择、证据或危险中。

### 3.1 前 10 秒双入口

快节奏短剧首场前 10 秒至少同时提供：

- 一个可见爆点：危险、行动、证据、反常、冲突、身份落差、不可逆选择或关系突变。
- 最小人物处境：行动主体是谁，他正在承受什么直接压力。
- 本集行动问题：他现在要完成、阻止、确认或夺回什么。
- `WHY_NOW`：为什么不能晚一点再做。

爆点不是无来源闪回、喊口号、突然打人或单独展示奇观。它必须来自本集主事件、上集钩子、已授权重排或来源允许的连接动作，并在本集得到推进或结算。

不要在开头塞入世界观、人物小传和全剧前情。若删除某条背景后，观众仍能理解本集行动，就不应放入前 10 秒。

### 3.2 STANDALONE_EPISODE_TEST

把本集干净剧本单独交给一名不知道上集内容的观众，只阅读快节奏短剧首场前 10 秒和本集正文。观众必须能回答：

1. 谁是当前行动主体？
2. 他眼前遇到什么具体麻烦？
3. 本集当前要解决或确认什么？
4. 为什么必须现在处理？
5. 本集结束时实际得到什么？
6. 为什么愿意继续看下一集？

前四题任一无法回答，标记 `STANDALONE_CONTEXT_GAP`；只能依赖集名、简介、审稿字段或上一集才能回答，标记 `EPISODE_OPENING_DEPENDENCY`。

单集可懂不等于单集封闭。观众可以不知道全剧谜底，但不能不知道当前行动因果。

### 3.3 LAST_FRAME_FIRST_ACTION_TEST

逐对连读相邻两集，先只看：上一集局部兑现；上一集最后不可逆变化或主钩子；上游锁定的 `next_episode_first_action`；下一集第一场的首个有效动作。

必须形成：

`上一集最后变化 → 下一集第一动作 → 下一集新目标或新策略`

下一集不能重置人物位置、身体、情绪、知识、关系、道具或危险，也不能先解释几十秒再支付上集钩子。若第一动作不是由上一集产生，标记 `ADJACENT_EPISODE_BRIDGE_BREAK`。

允许用 1–3 秒动作、声音或关键短句重叠帮助单集观众进入，但不得完整复播上一集结尾；重复内容必须同时承担新一集的目标建立或策略变化。

### 3.4 时间跳转与闪回

相邻集或首场发生时间跳转时，观众必须在正文看见或听见时间证据，不能只在清单里写「闪回」：

- `CONTINUOUS`：连续动作、同一声音、未完成动作或明确「连续」状态。
- `FLASHBACK`：可见「数小时前/三日前」等进入锚点；回到主时间线时再给返回锚点。
- `ELAPSED`：用屏显、环境、服装、伤势、流程结果或台词建立经过时间。
前后动作、听者和物件变化必须有正文依据。
- `SERIES_OPENING`：第一集开篇，不消费上集状态。

把「三日前」写成「当日稍早」、把「数日后」写成「连续」、闪回结束后直接切回现在而无提示，标记 `FLASHBACK_TIME_ANCHOR_MISSING` 或 `IMPOSSIBLE_TIME_BRIDGE`。

### 3.5 结构化合同

每集在 `连续性.json` 写入：

```yaml
opening_contract:
  hook_type: DANGER
  visual_or_conflict_hook: "花轿突然侧倾，主角撞向轿壁"
  protagonist_and_situation: "苏棠正在被迫送往陌生婚局"
  immediate_conflict: "轿夫故意加重颠簸"
  active_goal_or_question: "她必须先稳住身体并逼停颠轿"
  why_now: "继续颠簸会令体弱身体失去行动能力"
  first_10_seconds_evidence_text: "轿身猛地向一侧倾斜"
  standalone_test_summary: "盲看可识别主角、颠轿危险、即时目标与时限"
  status: PASS

transition_contract:
  previous_episode_id: EP0003
  previous_local_payoff: "上集锁定的局部兑现原文"
  previous_hook_id: HK-003  # 从上集 primary_hook_id 原样引用
  planned_first_action: "上集锁定的 next_episode_first_action 原文"
  first_action_evidence_text: "轿身再次猛地侧倾"
  causal_bridge: "上一集第一次侧倾未解决，下一集继续升级并迫使苏棠反制"
  opening_time_relation: CONTINUOUS
  source_time_basis: "SRC-001:L95，花轿驶出信王府所在长街后"
  time_consistency_summary: "与上集出口均为替嫁当日送嫁途中，没有提前或重置"
  opening_time_anchor_evidence_text: "连续"
  return_to_main_timeline_evidence_text: NOT_APPLICABLE
  no_reset_proof: "人物仍在轿内，针囊在袖中，危险和身体状态连续"
  status: PASS
```

第一集使用：

```yaml
previous_episode_id: SERIES_OPENING
previous_local_payoff: NOT_APPLICABLE
previous_hook_id: NOT_APPLICABLE
planned_first_action: NOT_APPLICABLE
opening_time_relation: SERIES_OPENING
source_time_basis: "来源开篇时间事实"
time_consistency_summary: "系列开篇，没有上集时间状态"
opening_time_anchor_evidence_text: NOT_APPLICABLE
return_to_main_timeline_evidence_text: NOT_APPLICABLE
```

非第一集的 `previous_local_payoff`、`previous_hook_id` 和 `planned_first_action` 必须逐字绑定上一集锁定分集卡，禁止剧本层同义改写。`source_time_basis` 必须引用小说或事件账本的时间事实，`time_consistency_summary` 必须说明来源、分集与正文是否同日、连续、经过时间、闪回或平行；不能把「三日前」改成「当日稍早」。`first_10_seconds_evidence_text`、`first_action_evidence_text` 和适用的时间锚点必须能在干净剧本正文中找到。

### 3.6 锁稿门

以下质量门全部为 `PASS` 才能锁稿：`first_10_seconds_hook`、`standalone_episode_comprehension`、`adjacent_episode_bridge`、`flashback_time_anchor`。
