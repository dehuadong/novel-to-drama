# screenplay-engine 各阶段专业成果、版本选择与上下游采用实施规划

[实施父单 #1297](https://github.com/dehuadong/novel-to-drama/issues/1297) · [原规划工单 #1295](https://github.com/dehuadong/novel-to-drama/issues/1295) · [专项研究 #1292](../research/screenplay-artifacts-and-session-recovery.md#inventory) · [正式设计与验收标准 #1312](screenplay-artifacts-and-session-recovery-design.md) · [仓库规范](../../AGENTS.md)

**目标**　每个受托阶段交出完整、可读、可追溯的专业实物。接收者找到适用版本，指出哪一段依据如何改变了下一阶段的选择、场面、对白、评审或交付。重开项目仍能找回该组材料和下一动作。只读、局部委托、原件直用和旧项目只承担本次用途的要求。

[实物交接](#use) · [任务总表](#order) · [逐批边界和白名单](#batches) · [71 项交接](#products) · [40 组场景](#scenarios) · [验收示例](#hundred) · [执行与收口](#close)

基线为 [b4880646](https://github.com/dehuadong/novel-to-drama/tree/b4880646494ffe3ccb100f54aa5538d2376bd242)。研究确定问题和反例，正式设计决定语义及通过条件，本规划分配实施和验收责任。[参考原版](https://github.com/dehuadong/manju-laoli-skill/tree/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine)只用于开发侧逐项追溯。具体取舍沿用正式设计，尤其保留 #1290 的删除决定。规划合并不授权实施、改动作品或进入制作。

<a id="order"></a>

## 一、顺序与唯一主责

<a id="use"></a>

### 先从接收方确定要验的成果

按[设计第四节](screenplay-artifacts-and-session-recovery-design.md#handoff)从委托、阶段和允许的例外确定应交集合，再查实际文件、同版引用与使用结果。以下标号指开发批次。逐项生产责任见第三节。完整委托保留每项方法、模板、示例、判断条件、反例与例外，合卷后仍要能独立定位和复验。

| 交接 | 实施与取用 | 验收时从哪里反查 |
|---|---|---|
| ① 及外稿 | 03 → 04、06、09、10 | 从获准改句、拒签后邻场或引用的事件回查原件片段、创意前提、材料覆盖与授权范围 |
| ②③ | 04 → 05、06、07 | 从人物行动、声音、知情时点和容量取舍回到人物设定、索引、圣经、改编与容量及因果依据 |
| ④ | 05 → 06、07 | 从实际开场和远期回收回查详卡、事件分配与分集总表，能从总表回到同一张卡 |
| ⑤ | 06 → 后续主笔、07、08 | 从下一场的第一动作回读前批末集全文、同版连续性及审读依据，再核写作策略与①—④。送审按冻结范围隔离净稿 |
| ⑥ 与返修 | 08 → 09 → 08、10 | 从复审净稿、改动对照及未改场回查独立原评、授权和原轮复核，隔离首读不泄露旧评 |
| 恢复与交付 | 01、02 服务各阶段，10 → 11 | 只给项目位置恢复原题与可执行动作。按许可从外部正文回核内部各阶段版本，全剧核对与公开交付分开 |

**版本取用示例。** 已选 v001、本次锁定 v002、在改 v003 并存。修改打开 v003，主笔取 v002 实际绑定的各卡，正式查阅取 v001，评审回本轮冻结件，交付回获准快照。撤掉锁定依据后只按仍有效的明确授权办理。不同单元可各用不同版号。不得用最新文件、同号、存在或 PASS 自述替代核对。

### 开发依赖和分工

沿用 01—11 和原工单。01、02 在已合并能力上分别按本规划限定范围复验和返修，先 01 后 02，再衔接 03—11。每批只承接已合并且复核过的前置交件，纯验收无差异时以实证交接。授权前保持原工单状态，历史通过只覆盖当时实测范围。后置阶段才有的专业实物，按第一次可取用的批次回放，不给前批增加虚构的生产任务。①—⑥ 是作品阶段，故事创作批次另按委托确定。

| 范围 | 统筹批 | 必须协同的交件 | 收口所查设计项 |
|---|---|---|---|
| F1 项目和停点 | 01 | 只保存不可反推的工作事实，按项目、受托范围恢复七态和具体下一动作。02 保证切换，03、05 给原话和菜单，06、08、09 给在办事实，10 汇总视图 | E01、E03—E06、E12、A01—A04 |
| F2 版本 | 02 | 分清候选、工作采用、冻结、选择和历史交付。授权与对象绑定，撤回按用途生效。01 区分用途，03 原件，05 工作组合，08 冻结，09 替代，10 历史快照 | E02、E04、E07、A02、A05—A07 |
| F3 交接 | 07 | 消费方从任务推导必需依据，既查主文也查实际引用和同版旁件。02 管旁件，03—06 各管本层证据，07 统一反查依赖与复用范围 | E07—E10、A08—A10 |
| F4 分集规划与逐集交接 | 05 | 逐集方案保存详卡，事件分配保存结构化绑定，总表提供全局阅读和导航。04 给容量与因果，06 取卡，07 反查变更与兑现 | E02、E09、E10、A11—A13 |
| F5 在制与续写 | 06 | 实际已写、可送审、已接受、已选和待复验分别计算。批中按场续写，批末读完整出口。01 恢复，05 计划，07 接续，08 授权，09 返修，10 重建 | E01、E03、E07—E10、E12、A14—A16 |
| F6 圆桌和返修 | 08 | 冻结范围、五席原评、用户决定、修改许可及复核分属不同证据。全剧按批轮汇读。06 可送审，08 独立原评与决定，09 一次返修与复审，10 质量分列 | E04—E06、A17—A21 |
| F7 专业完整性 | 11 | 各阶段按第七节逐件交出实物，消费方反查实际结果，合卷仍逐项验收。01—10 逐项回交原件、适配、专业判断、实际消费与破坏复验 | P01—P71、A08—A10、A22—A24 |
| F8 完成和交付 | 10 | 内部形成全剧核对结果，授权后才导出指定范围，制作端只读已指定正文。02 选择与撤回，03 权限，08—09 结论，11 脱离编剧包读回 | E11、E12、A25—A28 |

末列按 P、E、A 的唯一主责计算。F7 由各生产批逐件负责，11 复核总覆盖。01、02 的返修和设计第八节补充验法复用原编号。

| 批 | 工单及任务 | 串行前序 | 白名单文件数 | 主责行数 |
|---|---|---:|---:|---:|
| [01](#batch01) | [#1298](https://github.com/dehuadong/novel-to-drama/issues/1298) 工作依据与按需恢复 | 规划合并、复核旧证、另获授权 | 6 | 4 |
| [02](#batch02) | [#1299](https://github.com/dehuadong/novel-to-drama/issues/1299) 选版、应交依据及中断恢复 | 01 | 4 | 4 |
| [03](#batch03) | [#1300](https://github.com/dehuadong/novel-to-drama/issues/1300) 来源登记与外稿保护 | 02 | 5 | 8 |
| [04](#batch04) | [#1301](https://github.com/dehuadong/novel-to-drama/issues/1301) 人物、故事和全剧依据交接 | 03 | 5 | 22 |
| [05](#batch05) | [#1302](https://github.com/dehuadong/novel-to-drama/issues/1302) 分集规划、逐集详卡与写作取用 | 04 | 6 | 10 |
| [06](#batch06) | [#1303](https://github.com/dehuadong/novel-to-drama/issues/1303) 主笔、批次停点和跨集连续性 | 05 | 10 | 16 |
| [07](#batch07) | [#1304](https://github.com/dehuadong/novel-to-drama/issues/1304) 变更影响与撤销后的复验 | 06 | 7 | 2 |
| [08](#batch08) | [#1305](https://github.com/dehuadong/novel-to-drama/issues/1305) 冻结、独立五席与用户决定 | 07 | 7 | 20 |
| [09](#batch09) | [#1306](https://github.com/dehuadong/novel-to-drama/issues/1306) 一次返修、半稿恢复和隔离复审 | 08 | 7 | 16 |
| [10](#batch10) | [#1307](https://github.com/dehuadong/novel-to-drama/issues/1307) 全剧核对、独立导出和只读交接 | 09 | 5 | 7 |
| [11](#batch11) | [#1308](https://github.com/dehuadong/novel-to-drama/issues/1308) 隔离安装、专业成果与跨会话总验 | 10 | 2 | 2 |

统筹批负责核对整组契约，第三、四节每行只有一个主责批。主责批在本批提交正反例、范围内修复与证据。联验批核对自己一端，责任不转移。后置消费者尚未落地时，先用隔离实物完成可执行部分并列明待联验项，禁止让前批依赖未来产物。消费者首次可用时须回放前批留项，11 检查完整链。当前批自己的必交项缺失不能推给总验。

<a id="batches"></a>

## 二、逐批边界、交件及文件白名单

每批复用原工单。每批列出完整仓库相对路径，均为已有文件。白名单给出最大可编辑范围，实际只改有必要的文件和本批责任段。允许只读其余依据及执行相关回归。不增加生产脚本、第二入口、流程日志、独立状态库、归档或网页工程。作品文件名只约束技能如何处理用户项目，不能把示例项目加入仓库。测试临时样本在仓库外按需生成。

共享文件以职责为边界。脚本中的函数名用于定位基线，允许同文件内为当前操作做必要的局部组织。不得借共享路径重写无关逻辑。前批已落地的权威读写、判断及模板应直接复用。入口负责组织，专业资源负责规则，脚本只承担确定性工作，测试从实际装配与产物取证。不得在技能文件植入规划编号、测试路径、研究链接或为测试硬编码剧情。

**收减的判据。** 先用已有成果、章节和引用完成任务。可推导的进度、导航和汇读按需生成。同一事实只维护一处。只有能指明实际错误、适用与排除条件、接收者及复验方法时才考虑新增检查。禁止新增常驻缓存、通用调度、逐句依赖表、独立读过证明、重复签字和按集复制的全剧台账。开发侧比较删减前后的可读内容、权限、错误定位、创作选择及无关范围。不能用减少文件或增加测试代替专业等效。

<a id="batch01"></a>

### 01　工作依据与按需恢复

**前置交件**　以 [PR #1309](https://github.com/dehuadong/novel-to-drama/pull/1309) 合入的工作读取、旧项目及正式设计第二至四节为起点。涉及 F1、F2。

**保留**　区分委托、工作采用、在办目标、未答原题、替代与撤回。复用已有决定引用。沿用 resolve 的 view=work，返回按范围区分的七态、候选与正式选择、证据位置、缺口、可做和禁止动作。保留创作进度.md 的同源投影与不足时的停点。

**收减**　同一次查询中，共用的委托、公共上游与同版规划只核一次。每个目标只展开本次用途所需差异和缺口。沿用有效原引用，不另存七态、用户决定副本或逐项读取回执。不同项目、权限、范围和内容不得混用结果。

**返修**　work_view 在目标循环中调用 grant 和 work_inputs，逐目标附带 scope、adopted 与 selected_inputs。将共用核对移到同一查询可复用的位置，保留每项可追溯的授权、变更、停点和原题。work_ref、work_inputs、work_point 对已登记依据、摘要和 PASS 的核对只证明相应记录。先区分受托用途，必要实物缺失或无可靠专业依据时不得显示为可用的 LOCKED。只读旧稿仍按原权利开放。02 衔接选版，03—06 依阶段补足真实应交及专业判据。脚本不按字数、标题或关键词裁定质量。

**可改责任段**　本批只做入口、工作依据读写边界、引用核实、旧项目发现、只读查询及进度生成。限定 assembly、project_operation、execute 与同文件内必要的工作查询逻辑。不替各阶段创建决定或发布。读取没有新文件的项目不补写事实。已存在但未能辨认的轮次必须显式待核。

**白名单（6 份）**

- `.agents/skills/screenplay-engine/SKILL.md`
- `.agents/skills/screenplay-engine/references/six-stage-pipeline.md`
- `.agents/skills/screenplay-engine/references/delivery.md`
- `.agents/skills/screenplay-engine/scripts/screenplay.py`
- `tests/test_screenplay_recovery.py`
- `tests/test_screenplay_independent_runtime.py`

**主责**　P02、A01、A02、A04。

**联验**　P01、P30、P31、P32、P33、P34、P35、P42、P56、P57、E01、E02、E03、E05、E06、E12、A03、A05、A06、A07、A13、A14、A22、A23。

**退出条件**　两同名项目、并列委托、同一目录中的候选和撤回稿均能按范围判别。删除日志与视图后结果一致。向 02 交工作组合、预期旧修订和视图失效条件，向 03—10 交各自应提供的证据定位。

**复验**　P02、A01、A02、A04 以单目标、共享多目标、异委托及错版分别比对读取次数、输出和隔离。换范围重新核实权限。再用只有标题却有匹配摘要和 PASS 的材料、合法旧稿及实质完整的等义稿对照。05 复验 E02、06 复验 P42，11 汇入 A22。只读前后原件相同，不缩减专业通读。

<a id="batch02"></a>

### 02　选版、应交依据及中断恢复

**前置交件**　以 [PR #1310](https://github.com/dehuadong/novel-to-drama/pull/1310) 合入的选稿能力、01 复核的范围和工作采用关系为起点。涉及 F2、F3。

**保留**　用项目、逻辑键、范围、版本和用途区分候选、采用、冻结、正式选择与历史交付。处理原件修订、分集方案与正文独立编号、整组依赖、可分拆接受及无替代撤回。主文连同本版必要旁件暂存，跨对象引用固定位置和摘要。保留 analyze 对新旧共同义务的检查、verify_group 双向回查及旧位置读取。

**收减**　普通存稿不走选版事务。只有同一决定明确同步采用才核 adopt 和 expected_work。对同一次核验中相同决定、同版原件和公共依赖复用结果。避免重复装载或强制复制合法旧旁件。写前重验、切换读回、独立评审及不同权限各自核实。

**返修**　verify_item 检查 basis 非空和所列引用仍不足以发现漏报。选版前按对象、用途和已批准例外反查应交的主文、同版旁件、上游绑定与实际覆盖，分别定位缺失、存在未绑和错版。完整新规划缺事件分配或应交卡不得切换。正式正文缺适用的审读或连续性不能作为齐备交件。区分原件直用、合法旧合卷、净稿查阅及局部委托。与 01 共用同一取用规则，05、06 提供实际绑定和专业判断。共同义务从任一侧核实并同时指出双方，不要求作者双填关系。已有检查能满足的部分只复验。

**可改责任段**　只涉及 location、actual、grant、verify_item、verify_group、commit_selection、writer、publication、write_index 与切换恢复。明确提交边界、旧修订冲突、幂等、损坏回查和视图重建。工作采用与选择只有经同一决定要求同时生效才共同提交。旧 resolve、recover 的选稿含义保持。不得通过扫描最高版本补缺。

**白名单（4 份）**

- `.agents/skills/screenplay-engine/references/delivery.md`
- `.agents/skills/screenplay-engine/scripts/screenplay.py`
- `tests/test_screenplay_publication.py`
- `tests/test_screenplay_recovery.py`

**主责**　A05、A06、A07、A09。

**联验**　P02、P06、P07、P08、P09、P31、P40、P42、P43、P58、P71、E02、E04、E07、E08、E11、E12、A01、A04、A08、A10、A11、A12、A18、A20、A22、A25、A28。

**退出条件**　以工作新、选择旧、候选更新和独立旧包交叉取用；在三个中断点复跑。证明旧组合或完整新组合可读。向 03—10 交带摘要的读写和撤回规则，06 再以真实正文旁件复验。

**复验**　复跑 A05—A07、A09。对单向登记的共同义务分别从两侧尝试单切、解绑、撤回、共同替换，对照真正独立的一集。确认失败保持旧组合、无关选择与既有交付不动。05 回放 E02、A08、A11、A12，06 回放 E08、P40、P43，07、09 复核真实共同义务，10 验旧包。

<a id="batch03"></a>

### 03　来源登记与外稿保护

**前置交件**　01、02 的恢复和按授权选用。涉及 F1、F2、F3、F7。

衔接材料说明、索引、消息与文件片段、原创前提、来稿范围、外稿评估、差异与回签。从来源范围核实际覆盖和授权边界。原件不搬移。原样采用、只评估、只补表演和获准改词分别定位，候选不替换未接受部分。

**实物与取用**　材料说明.md 和材料索引.json 分别保留人读限制及可核验片段。对照原创前提、小说缺段、混合来源冲突、只读原稿和局部授权。仅评估交来稿评估.md，允许润色时才交候选、差异、同版依据与逐项回签。04 从改编事件回到原段，06 从拒签原句验证邻场，10 核公开边界。复验 A02、A04，不为外稿强造人物和圣经。

**可改责任段**　限定 materials、read_part、choose、external 和对应来源与回签装配。只修来源取用、外稿保护、回签恢复和工作引用。六类补充仍在对应行、场与接缝复核。不得强制建立虚构的六阶段上游，不改对白质量阈值。

**白名单（5 份）**

- `.agents/skills/screenplay-engine/references/source-development.md`
- `.agents/skills/screenplay-engine/references/external-script.md`
- `.agents/skills/screenplay-engine/scripts/screenplay.py`
- `tests/test_screenplay_source.py`
- `tests/test_screenplay_external.py`

**主责**　P01、P03、P06、P07、P08、P09、A10、A24。

**联验**　P04、P38、P39、P59、P60、A02、A04、A08、A19、A22、A23、A25、A27。

**退出条件**　以原创、完整小说、节选及混合材料交叉验证。部分拒签后复核邻接，身份或台词越权须退。向 04 交出处、可用范围和开放项，向 06、10 交原件直用及禁改依据。

<a id="batch04"></a>

### 04　人物、故事和全剧依据交接

**前置交件**　02、03 的同版来源、材料及采用权限。涉及 F3、F7。

将人物设定和人物索引绑定，打通角色版本、选择、声音、成长、禁漂移与故事弧线。将圣经、改编与容量、因果依据绑定。把原版分册的专业信息落实到对应章节，交出事件、规则、知情、伏笔、钩子候选、容量和禁改。

**实物与取用**　人物设定.md 与人物索引.json 交出选择代价、声音、关系及未定项。全剧圣经.md、改编与容量.md、因果依据.json 承接同版人物，区分事件、规则例外、知情先后和压缩代价。保留合卷内全部专业章节，P15、P28 只引用已存事实。仅改变主角是否看见调包，05 查揭示顺序，06 用具体试探或对白证实。换道具保持关系仍成立。

**可改责任段**　仅调整 assembly、inspect_facts 和 verify_item 中人物、故事依据的定位、证据与同版核对。保留十二项人物门、八项试验、三遍通读、十三部分、十五项故事门。人物概念描述不触发制作，也不复制开发档案。

**白名单（5 份）**

- `.agents/skills/screenplay-engine/references/character-development.md`
- `.agents/skills/screenplay-engine/references/story-bible.md`
- `.agents/skills/screenplay-engine/scripts/screenplay.py`
- `tests/test_screenplay_story.py`
- `tests/test_screenplay_source.py`

**主责**　P04、P10、P11、P12、P13、P14、P15、P16、P17、P18、P19、P20、P21、P22、P23、P24、P25、P26、P27、P28、P29、A08。

**联验**　P01、P03、P05、P36、P61、E10、A11、A13、A16、A22、A24、A26。

**退出条件**　错人物、旧故事附件、未覆盖来源均须回到最早责任层，合法同义与原文未定内容单列。向 05 交可追溯的大弧、人物和容量，向 06、07 交知识、人物和规则的回查依据。

<a id="batch05"></a>

### 05　分集规划、逐集详卡与写作取用

**前置交件**　01—04，直接消费 04 的容量、人物和因果依据。涉及 F1、F2、F4、F7。

从授权计划推导全集。分集方案为可编辑详卡，事件分配绑定实际组合，总表保留总约并生成全体详卡阅读区及回链。覆盖逐集理解、情绪、追看、主用与回声、兑现、相邻及远期承诺。保留完整旧表内嵌卡的可读性。

**实物与取用**　分集总表.md、事件分配.json 和分集方案.md 分别承担全剧通读、实际绑定和逐卡创作。总表阅读区可重建，详卡不双写。保留九遍策划、十二问与全部逐集、全剧检查。完整新规划分别移除事件分配、保留但不绑定、缺卡、重复补数、仅剩标题且自报 PASS，在锁定和相应选版前定位到受损卡。只读大纲与唯一可证旧合卷另验。结合 01、02 核恢复、选版与 06 写作三端的一致性。

**可改责任段**　限定 choose、inspect_facts、assembly、location 与规划对象解析、组合锁定和总表生成。处理集数菜单、容量外确认、跨版本单卡引用、电影序列。只核规划本身和到下游的引用，跨版本影响传播交 07。

**白名单（6 份）**

- `.agents/skills/screenplay-engine/references/six-stage-pipeline.md`
- `.agents/skills/screenplay-engine/references/episode-planning.md`
- `.agents/skills/screenplay-engine/references/delivery.md`
- `.agents/skills/screenplay-engine/scripts/screenplay.py`
- `tests/test_screenplay_planning.py`
- `tests/test_screenplay_recovery.py`

**主责**　P30、P31、P32、P33、P34、P35、E02、A11、A12、A13。

**联验**　P02、P10、P11、P15、P16、P17、P18、P19、P20、P21、P22、P24、P25、P26、P27、P28、P29、E01、E07、E09、A02、A03、A08、A15、A16、A22、A24。

**退出条件**　按受托范围逐卡从总表读入并回查。错漏和假覆盖须退，合法回声保留。旧选、已锁及在改版各取其用。向 06 交目标卡、邻卡、回收卡和禁改项，向 07 交旧新关系。

<a id="batch06"></a>

### 06　主笔、批次停点和跨集连续性

**前置交件**　02—05 交付的组合、原文、人物、策略前提和规划。涉及 F1、F3、F5、F7。

首批建立写作策略。提取①—④、前批末集完整正文、相邻及回收卡、同版审读和连续性。落实 D1—D5、十道工序、二十五项检查、口语化、称呼时点、对白保护、四级复读、桌读和跨批出口。区分半场、批中、自检、可送审。逐集保存事实，汇算集合。

**实物与取用**　先开写作策略.md。按获准工作组合回到来源、人物、圣经、总表及绑定的实际卡。逐集交剧本.md、审读依据.md、连续性.json。用前集末句和道具出口检验下一场第一动作，用知情变化检验人物对白。分别删审读、删连续性、移到已合法绑定的旧位置，分开报告净稿可读、正式依据齐备及可接写。P42 从单元汇算，P44 仅按需导航。批中回到未完场，批末区分待送审、待答、获准承接。

**可改责任段**　限定 previous、assembly、check_page、inspect_facts 与按单元恢复和进度聚合。沿用滚动工具的选稿提取，不扩为递归猜稿。首次全卡阅读、后续同版复用、变化部分重读按设计第五节处理。无时长委托不新增限制。统一主笔只交 READY_FOR_REVIEW，正式评审归 08。

**白名单（10 份）**

- `.agents/skills/screenplay-engine/SKILL.md`
- `.agents/skills/screenplay-engine/references/six-stage-pipeline.md`
- `.agents/skills/screenplay-engine/references/script-writing.md`
- `.agents/skills/screenplay-engine/references/dialogue.md`
- `.agents/skills/screenplay-engine/references/shootability.md`
- `.agents/skills/screenplay-engine/references/delivery.md`
- `.agents/skills/screenplay-engine/scripts/screenplay.py`
- `tests/test_screenplay_writing.py`
- `tests/test_screenplay_continuity.py`
- `tests/test_screenplay_dialogue.py`

**主责**　P05、P36、P37、P38、P39、P40、P41、P42、P43、P44、E01、E03、E08、A14、A15、A16。

**联验**　P02、P03、P06、P07、P08、P09、P10、P12、P13、P14、P15、P16、P17、P18、P19、P20、P23、P24、P25、P30、P31、P32、P33、P34、P35、P46、P61、P64、P65、P66、E02、E04、E07、E09、E10、E12、A04、A08、A09、A10、A11、A12、A17、A19、A21、A22、A23、A24、A26。

**退出条件**　只给项目与继续，能从断点取到同版材料；缺连续性时区分阅读与续写。同一组稿件对照批中、批末和未明批界。向 07 交承诺及接续事实，向 08 交可送审同版集合。

<a id="batch07"></a>

### 07　变更影响与撤销后的复验

**前置交件**　02、04—06 的选用、角色、计划和实际剧本关系。涉及 F2、F3、F4、F5。

候选仅预演；生效后沿变更前后实际关系的并集反查主用、角色、知识、道具、对白、相邻和远期义务。去边必须复核旧义务的解除。显式冲突、缺证据待查和专业判断分开。处理循环叙事引用、共同义务、无关部分保留及原门恢复。

**实物与取用**　从真实人物、详卡、场句和连续性复查。改支付方式回到原埋点，改识字能力核哪些人何时能知情。与 02 复验单向可查的共同义务、部分接受、解除及撤回。用改前改后场句和无关集证明影响范围。不得增设逐句登记或让草稿预演改动选择。

**可改责任段**　限 inspect_facts 的 impact 分支、analyze、publication 中影响与 pending、工作查询中的关联回查。不能把所有叙事回指都当文件循环，不能由关键词断言角色必然受影响。不得改 02 的授权规则或 05 的集数规则。

**白名单（7 份）**

- `.agents/skills/screenplay-engine/references/delivery.md`
- `.agents/skills/screenplay-engine/references/episode-planning.md`
- `.agents/skills/screenplay-engine/references/script-writing.md`
- `.agents/skills/screenplay-engine/scripts/screenplay.py`
- `tests/test_screenplay_planning.py`
- `tests/test_screenplay_continuity.py`
- `tests/test_screenplay_recovery.py`

**主责**　E09、E10。

**联验**　P05、P11、P22、P23、P25、P26、P27、P30、P31、P33、P34、P36、P38、P40、P41、P67、E08、A09、A12、A16、A22。

**退出条件**　远期支付与人物能力变更两组均跑正反例。列直接、间接、待查、无关及理由，对照解绑前后的证据。向 08—10 交待复验对象、准许复用范围和解除依据。

<a id="batch08"></a>

### 08　冻结、独立五席与用户决定

**前置交件**　01、02、05—07，取可用的完整批次及同版上游。涉及 F1、F2、F5、F6、F7。

冻结本轮正文及对应工作引用，隔离首读，保留各席原评、证据、分歧、硬门、推荐、待答和真实决定。跨批轮按引用合读。分别核实可继续、接受、选用、风险和质量 COMPLETE。处理未完成首读和菜单消歧。

**实物与取用**　送审清单.json、审稿意见.md、评分.json 和用户原决定各守其责。跨批按引用合读，P45、P55、P57 不重复抄写结论与交接。去一席原证不能由主持汇总补足。区分已评未答、接受未选、获准续写、带风险接受与全剧质量通过。回放相同数字在集数菜单与审后选项下的不同语义。

**可改责任段**　限 snapshot、reviewer、review_batch、review_score、freeze、verify_item 的送审路径和恢复待答。保持权重、级别和例外授权；不得恢复 #1290 删除的比较。明确同版接受而尚未选版时按授权承接的边界。修改选择只交 09，不自动执行。

**白名单（7 份）**

- `.agents/skills/screenplay-engine/SKILL.md`
- `.agents/skills/screenplay-engine/references/six-stage-pipeline.md`
- `.agents/skills/screenplay-engine/references/roundtable.md`
- `.agents/skills/screenplay-engine/scripts/screenplay.py`
- `tests/test_screenplay_review.py`
- `tests/test_screenplay_recovery.py`
- `tests/test_screenplay_independent_runtime.py`

**主责**　P45、P46、P47、P48、P49、P50、P51、P52、P53、P54、P55、P56、P57、P58、E04、E05、E07、A03、A17、A18。

**联验**　P02、P32、P37、P41、P42、P43、P59、P60、P62、P63、P65、P66、P67、P68、P69、P70、P71、E03、E06、E11、A14、A20、A21、A22、A23、A27。

**退出条件**　冻结后换正文须退回。A 级仍待答，低等级接受保留原级，模拟另证。用真实本轮决定联验下一批输入，向 09 交一次性修改依据，向 10 交所有轮次的有效结论和风险。

<a id="batch09"></a>

### 09　一次返修、半稿恢复和隔离复审

**前置交件**　06、07、08 的冻结、决定、保护范围与变更证据。涉及 F1、F2、F5、F6、F7。

按原作、人物、故事、规划、现稿、原评顺序回读。定位未完成候选、差异、剩余任务及保护区。复核原轮证据，限制一次正式组合，下一轮只交新净稿及获准首读内容，旧轮不覆盖。

**实物与取用**　原轮复核.md 保留理解、意见取舍、保护区、逐项复验与交接，新候选剧本.md 配改动对照.md。P59、P68、P70 复用授权组合、复核和新轮引用。删除一处未改场复核须退。换稿后原复核不能复用。不连续许可区间分别保护。新轮首读不得接收旧评和目标等级。

**可改责任段**　限定 for_revision、revise、prior_revision、复审冻结衔接及工作恢复。逐项核十二项回归与未改场。半批不产生完成凭据，重复同组幂等，旧授权不重用。不得用复核通过代替新轮用户选择。

**白名单（7 份）**

- `.agents/skills/screenplay-engine/references/six-stage-pipeline.md`
- `.agents/skills/screenplay-engine/references/revision.md`
- `.agents/skills/screenplay-engine/references/roundtable.md`
- `.agents/skills/screenplay-engine/scripts/screenplay.py`
- `tests/test_screenplay_revision.py`
- `tests/test_screenplay_review.py`
- `tests/test_screenplay_recovery.py`

**主责**　P59、P60、P61、P62、P63、P64、P65、P66、P67、P68、P69、P70、E06、A19、A20、A21。

**联验**　P02、P38、P39、P40、P45、P46、P47、P48、P49、P50、P51、P52、P54、P55、P56、P57、P58、E04、E05、E07、A05、A09、A22、A23。

**退出条件**　从同一待决定快照分出修改与接受两路，分别恢复，证明权限不串用。交 10 旧新版本关系、当前有效轮、未决和复核结果。

<a id="batch10"></a>

### 10　全剧核对、独立导出和只读交接

**前置交件**　02—09 的有效版本、完整批轮、授权及失效范围。涉及 F1、F2、F7、F8。

生成内部全剧核对.md，按实物列来源、人物、故事、计划、写作、逐集版本、批轮、决定和开放项。保持内部信息与获准公开范围分离。按指定单元导出分集、合集及获准附页，校验清单和实际文件。历史快照保持不变。

**实物与取用**　从用户所见结论追到每批最终有效原评和同版正文，查风险及未决限制。移走一项用户限制、混入内部原评、错引依据场句分别退回。内部核对可重建，导出只按明确许可取正文、合集和附页。脱离编剧包验证只读接收，不强制随包复制开发成果。

**可改责任段**　限 publication、export_bundle、write_index 和查询中的内部核对与视图恢复。制作端 production_state.py 只供测试调用，不改制作包，不触发制作。禁止将导出作为续写前提，授权不足或写入失败不能影响有效选择。

**白名单（5 份）**

- `.agents/skills/screenplay-engine/SKILL.md`
- `.agents/skills/screenplay-engine/references/delivery.md`
- `.agents/skills/screenplay-engine/scripts/screenplay.py`
- `tests/test_screenplay_publication.py`
- `tests/test_screenplay_recovery.py`

**主责**　P71、E11、E12、A25、A26、A27、A28。

**联验**　P04、P06、P07、P08、P09、P12、P13、P14、P37、P42、P44、P45、P53、P55、P58、P67、P68、P69、P70、A01、A06、A07、A18、A22。

**退出条件**　按受托范围核对全部有效批轮。核对四种输出件数和正文摘要、局部声明、撤回及只读换稿。向 11 交内部证据、外部快照、无关文件对照和未决专业事项。

<a id="batch11"></a>

### 11　隔离安装、专业成果与跨会话总验

**前置交件**　01—10 的已合并成果或无差异复验结论及各项证据全部可查。涉及 F1—F8 汇验，F7 总责。

以已合并版本从干净环境重放 P、E、A 三表，复用各批专项测试，补齐只给项目与继续的端到端对照。独立读者从消费端反查实际成果和授权。对早期使用的模拟输入逐一换为后续实际产物。

**实物与取用**　先选可完整复读的小样本，从下游场句、评审和交付逐件找回实际依据。覆盖局部委托、电影序列、旧项目和完整路线，再依第五节复验规模示例。分别核 40 项保留、20 项纠偏、11 项收减前后实质、采用与例外。重点反查 01 共同读取、02 应交集合和 03—10 实物落地。任何一项只见标题、模板、自报结论或模拟结果均不能代替相应实证。

**可改责任段**　仅允许补跨批集成断言和隔离夹具，不能修改运行文件或放宽已有断言。已有测试足够时直接记录证据，不制造空 PR。缺陷回原责任批，在获得相应授权后修复，重跑原门及受影响下游。

**白名单（2 份）**

- `tests/test_screenplay_independent_runtime.py`
- `tests/test_screenplay_recovery.py`

**主责**　A22、A23。

**联验**　P47、P48、P49、P50、P51、P71、E11、A17、A28。另逐行汇验全表，原主责不转移。

**退出条件**　按第六节汇总工程、专业和决定证据。缺真实条件单列待证。逐项标明实测范围，不能把研究夹具、脚本通过或规划合并称作真实作品通过。

<a id="products"></a>

## 三、71 项原版产物职责逐项分工

每个编号链接到固定版本的正式设计原行。每组链接给原版主章节，跨文件条目另看文件名链接。原版重复交接卡按生产职责独立编号，条件产物和滚动快照按实际触发。文件名不是新建文件指令。本仓落点及适配取舍遵循[正式设计第二至七节](screenplay-artifacts-and-session-recovery-design.md#authority)。关联场景标示重点联测，全部行另受 A22 和第六节约束。

按 #1312 裁决保留 40 项、纠偏 20 项、收减 11 项。保留项先查已有实现，缺失才补。纠偏项按本行修正版本、落点和使用关系。收减项只去重复维护和无用途操作，专业职责全部保留。

### 项目根、00_source 与跨阶段引用

[固定原版章节](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L144)

| 设计项 | 文件与交件 | 主责 | 联验 | 实际消费和破坏核对 | 裁决与落实 | 关联场景 |
|---|---|---|---|---|---|---|
| [P01](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L282) | `PROJECT_MANIFEST.md`<br>项目身份、目标与范围。材料说明.md 统一项目说明，工作依据引用项目及范围 | 03 | 01、04 | 受理核目标、规格、保护和来源。交换同名项目，不能继承另一作品许可 | **保留**　受理人给出本次范围，②③按该范围追到原件 | A02、A24 |
| [P02](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L283) | `SCRIPT_PIPELINE_STATE.json`<br>七态、停点及变更影响。工作依据.json 存最少事实，七态和进度由 resolve 派生 | 01 | 02、05、06、08、09 | 新会话区分同一组稿件的不同停点。删视图重算，改视图不能改任务 | **收减**　保留委托、采用、在办和未答等不可反推事实，删除重复进度和逐项读取回执 | A01、A04、E05、E06 |
| [P03](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L284) | [`00_source/SOURCE_MANIFEST.json`](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/source-registration.md#L11)<br>原件位置、分块、读取、证据及合并。材料索引.json 独立保存分块与覆盖 | 03 | 04、06 | ②③按来源、版本、原段回查。删中段不许称完成全源覆盖 | **保留**　以实际片段校验覆盖，跨块事实必须能回到两端 | A08、A24 |
| [P04](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L285) | [`全剧管理/创作档案/创作索引.md`](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L3)<br>世界、人物依据、时代地域、必现和禁用。材料说明、人物设定和全剧圣经保存引用，内核对生成导航 | 04 | 03、10 | 查时代地域、世界人物依据、必现及禁用。换错人物链接应定位原档，制作不依赖档案 | **纠偏**　从内部核对页直达世界、角色与原始限制，正文只维护一处 | A08、A26 |
| [P05](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L286) | [`全剧管理/创作档案/因果与称呼.md`](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L24)<br>集、关系、前态、触发后果、后态、实称、禁称或认知。人物索引、审读依据的称呼台账与连续性按关系关联 | 06 | 04、07 | 核集、关系、前态、触发后果、后态、实称、禁称或认知边界。提前改口须回场句 | **纠偏**　从一句称呼反查双方关系变化和触发场，未获知前沿用旧称 | A16、E10 |

### 01_polished 外稿条件分支

[固定原版章节](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/external-script-polish.md#L83)

| 设计项 | 文件与交件 | 主责 | 联验 | 实际消费和破坏核对 | 裁决与落实 | 关联场景 |
|---|---|---|---|---|---|---|
| [P06](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L294) | [`导演审读稿.md`](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L21)<br>自然估时、逐场时间、对白差异与保护。外稿候选旁的审读依据.md 合入导演审读内容 | 03 | 02、06、10 | 用户回签前对照逐场估时、对白差异和保护理由。未委托时长不强加统一秒数 | **纠偏**　审阅者按场对比演法、对白和估时理由，不给无时长委托增加硬限 | A10、A25 |
| [P07](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L295) | `POLISH_FINDINGS.md`<br>发现台词、事件、人物问题。来稿评估.md 独立，修订中新发现关联该版 | 03 | 02、06、10 | 只评估也能查硬伤。发现动机矛盾不得借补表演改剧情 | **保留**　仅评估时交问题和依据，不额外生成改稿 | A10、A25 |
| [P08](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L296) | `POLISHED_SCRIPT.md`<br>保留原场序和受保护对白，补演法。草稿正文独立，回签后按相应范围选择 | 03 | 02、06、10 | 按原句及场序核神态、动作相位、状态、重音、因果和过渡。只补表演却改说话人应退回 | **保留**　以原稿和许可范围逐句比对说话人、事件和台词 | A10、A25 |
| [P09](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L297) | `POLISH_CONFIRM_CARD.md`<br>每项补法、影响及接受或驳回。审读依据合入逐项确认卡，引用实际决定 | 03 | 02、06、10 | 用户部分拒绝后保留旧有效部分。删去被拒过渡仍须复核相邻动作 | **纠偏**　在原差异旁显示采纳、驳回及相邻影响，同次明确答复可覆盖多项 | A10、A25 |

### 01_ip 人物

[固定原版章节](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L401)

| 设计项 | 文件与交件 | 主责 | 联验 | 实际消费和破坏核对 | 裁决与落实 | 关联场景 |
|---|---|---|---|---|---|---|
| [P10](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L305) | `01_IP_BIBLE.md`<br>受众、角色层级、人物灵魂、喜爱路径、关系与成长。人物设定.md 主文承载角色层级与创作逻辑 | 04 | 05、06 | ③据主角欲望和代价推选择。交换两人仍能原样成立时检查区分度 | **保留**　故事作者用角色欲望与代价决定关键行动 | A08、A22 |
| [P11](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L306) | `IP_CANON_MANIFEST.json`<br>角色 ID、来源、记忆点、声音、成长、质量与禁漂移。人物索引.json 独立绑定角色、版本、证据和禁漂移 | 04 | 05、07 | ③—⑤回查五类记忆点、成长、声音和关系。人物 ID 对但版本错仍退回 | **保留**　跨阶段复用同一身份，区分同名角色及其声音 | A08、E10 |
| [P12](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L307) | `VISUAL_IDENTITY_BIBLE.md`<br>轮廓、材质、固定符号、长期造型和表情动作。人物设定的视觉身份段与索引关联 | 04 | 06、10 | 作者核轮廓、体态、材质、固定符号及长期变化。临时换装不可改基础身份 | **纠偏**　让作者能写出可识别的出场及动作，编剧概念不触发资产生成 | A22、A24 |
| [P13](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L308) | `STYLE_PROFILE.md`<br>主备风格、禁选、形态、画幅及成本取舍。人物设定的风格选择段保存主备、拒选理由及代价 | 04 | 06、10 | 读者核画幅、形态、材质、成本。真人设定不能误用动漫化方案 | **保留**　把主备选项、代价与排除条件交给用户 | A22、A24 |
| [P14](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L309) | `IP_PRESENTATION_PACKAGE.md`<br>一句话灵魂、卖点、识别、展示、提示与长线提案。人物设定的用户审阅段保留卖点、识别钩、视觉概念、提示描述及长线潜力 | 04 | 06、10 | 用户应能比较喜爱路径和关系看点。仅给编号不通过，概念提示不生成资产 | **纠偏**　提供可独立阅读的角色提案，展示识别点和长线吸引力 | A22、A24 |
| [P15](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L310) | `HANDOFF_CARD.md`<br>角色版本、补足、覆盖、开放项及不可改项。人物设定交接段引用人物索引 | 04 | 05、06 | ③须得到角色、来源覆盖、创作补足和开放项。未定伤口不得成为既定事实 | **收减**　交接段引用同版角色和未决点，不重抄索引 | A08、A22 |

### 02_story 全剧

[固定原版章节](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L658)

| 设计项 | 文件与交件 | 主责 | 联验 | 实际消费和破坏核对 | 裁决与落实 | 关联场景 |
|---|---|---|---|---|---|---|
| [P16](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L318) | `02_STORY_BIBLE.md`<br>十三部分总纲，从来源、受众到弧线、承诺与边界。全剧圣经.md 保留十三部分、四层梗概和弧线 | 04 | 05、06 | ④查转折和角色代价。仅有梗概无法支撑主线时退回 | **保留**　分集策划以大弧核开篇、转折和终局承诺 | A08、A24 |
| [P17](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L319) | `ORIGINAL_CREATIVE_DNA.md`<br>前提、机制、欲望、情绪及长线动力。圣经原创核心段绑定原始创意与机制 | 04 | 05、06 | 改核心机制后重判欲望投射、情绪承诺、新鲜点与长线动力 | **保留**　用核心机制检验后续情节能否持续推动欲望 | A08、A24 |
| [P18](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L320) | `CHARACTER_STORY_BIOS.md`<br>核心与功能小传、人物经历。圣经人物小传引用角色版本 | 04 | 05、06 | 分层读取主角和功能人物。配角背景误当主角经历应定位身份来源 | **纠偏**　小传写经历如何影响当下选择，共用②身份与声音 | A08、A24 |
| [P19](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L321) | `WORLDVIEW_VALUE_BIBLE.md`<br>世界秩序、阵营资源、价值对立和规则代价。圣经世界价值段与因果依据关联 | 04 | 05、06 | ④核阵营资源、限制、对立价值及事件证明。无代价例外须有授权或回源 | **保留**　让规则及代价限制可行行动 | A08、A24 |
| [P20](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L322) | `ADAPTATION_BLUEPRINT.md`<br>保留、压缩、合并、可视化、候选重排、延后、禁改。改编与容量.md 解释七类取舍，因果依据固定对象 | 04 | 05、06 | 核必保、压缩、合并、可视化、候选重排、延后和禁改。候选重排不授予改结局 | **保留**　逐条追溯原段如何改编，保留未获准的重排边界 | A12、A22 |
| [P21](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L323) | `SERIES_CAPACITY_REPORT.md`<br>容量区间、建议、依据及压缩损失。改编与容量.md 保存损益，因果依据固定区间与推荐 | 04 | 05 | ④反查容量依据。目标超容量且未确认损失时不得展开详卡 | **保留**　以可承载事件和损益解释容量，给④实际取舍 | A13 |
| [P22](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L324) | `EVENT_LEDGER.json`<br>事件、前因、后果和来源定位。因果依据.json 内设事件账本 | 04 | 05、07 | ④按事件号回到来源和前后因果。换顺序不能自动补足前因 | **保留**　从结果反查成立的前因与原文 | A11、E09 |
| [P23](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L325) | `CHARACTER_FACT_LEDGER.json`<br>身份、经历、事实变化。因果依据的人物事实关联人物索引 | 04 | 06、07 | 核经历、状态及事实成立时间。把传闻升为确认事实应退回 | **纠偏**　仅记故事中新发生或改变的事实，回指人物原设 | A16、E10 |
| [P24](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L326) | `WORLD_RULE_LEDGER.json`<br>生效条件、限制、代价及例外。因果依据的世界规则绑定条件和例外 | 04 | 05、06 | ⑤核身份、代价和生效条件。相同行动换身份必须重新判断 | **保留**　追查规则首次生效、例外和付出代价的位置 | A08、A22 |
| [P25](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L327) | `INFORMATION_MATRIX.md`<br>谁、何时、因何知道，观众与人物差异。圣经知情矩阵与因果依据共用事件定位 | 04 | 05、06、07 | ④⑤分开查观众、在场人和缺席者。无消息传递却提前知情应退回 | **纠偏**　在圣经中按事件并列观众、各人物所知及依据，供写作核对信息差 | A16、E10 |
| [P26](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L328) | `SETUP_PAYOFF_LEDGER.md`<br>铺设、提醒、偿还与未决义务。圣经伏笔段与因果依据固定铺设、提醒与回收义务 | 04 | 05、07 | ④移动支付事件反查旧铺垫。合法延后须保留兑现路径 | **保留**　将未偿义务交④安排提醒与支付 | E09、A12 |
| [P27](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L329) | `HOOK_CANDIDATE_LEDGER.md`<br>来源支持的候选等待问题。圣经候选钩子与因果依据关联来源事件 | 04 | 05、07 | ④按来源支持选择钩子。③不得提前锁兑现集号 | **保留**　候选须有来源和等待理由，不自动成为已许诺事件 | E09、A12 |
| [P28](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L330) | `STORY_CANON_MANIFEST.json`<br>文件、角色版本、合同、容量、因果、开放项。因果依据.json 统一故事版本、IP 绑定、容量、事件、合同与开放项 | 04 | 05 | ④核 IP_ARC_BINDINGS 和容量参照。旧版关系不得接到新版人物 | **收减**　复用因果依据中已有版本和事实，取消重复清单 | A08、A13 |
| [P29](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L331) | `HANDOFF_CARD.md`<br>必保、压缩、重排、兑现事件、容量、禁改。圣经交接段给覆盖、必保、压缩、重排、禁改及未决 | 04 | 05 | 分集策划能定位禁止分拆的因果链。删去限制须回查蓝图 | **纠偏**　策划能据交接确定必须保留、可压缩及须兑现的具体事件 | A08、A13 |

### 03_episodes 分集规划

[固定原版章节](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L794)

| 设计项 | 文件与交件 | 主责 | 联验 | 实际消费和破坏核对 | 裁决与落实 | 关联场景 |
|---|---|---|---|---|---|---|
| [P30](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L339) | `03_EPISODE_PLAN.md`<br>范围、容量、开篇、大弧、全体逐集卡。分集总表保留总约、开篇和大弧，逐集详卡按单元独立，阅读区派生 | 05 | 01、06、07 | 主笔从总表到指定详卡再返查原表。单卡变化必须能识别旧派生区 | **纠偏**　作者从总表定位唯一可编辑详卡，更新后重建受影响的阅读区 | E02、A11、A12 |
| [P31](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L340) | `EPISODE_PLAN_MANIFEST.json`<br>精确集数、上游版、覆盖和逐集绑定。事件分配.json 统一计划全集、上游、逐卡绑定与容量 | 05 | 01、02、06、07 | 按获准范围核每个唯一单元。重复一项并漏掉另一项， 即使文件总数正确也不通过 | **保留**　按获准范围逐卡回查版本和事件，不能仅数文件 | E02、A11、A12 |
| [P32](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L341) | `VIEWER_RETENTION_MAP.md`<br>一句话复述、观众所得、等待理由和兑现。详卡存理解与留存契约，总表派生逐集追看图 | 05 | 01、06、08 | ⑤核一句话复述、观众所得、情绪、悬念理由和兑现处。只留疑问不够 | **纠偏**　从详卡合读整剧追看曲线，⑤须落实观众所得与下一期待 | A12、A22 |
| [P33](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L342) | `EVENT_COVERAGE.md`<br>主事件归属、回看、压缩、合并和延后。事件分配内区分主归属、回看、压缩、合并与延后 | 05 | 01、06、07 | 主事件两次主用须退④，具有新作用的回看允许保留 | **保留**　将每个必保事件落实到主归属，回看另列目的 | A11、A12 |
| [P34](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L343) | `HOOK_PAYOFF_LEDGER.md`<br>主钩、在意理由、支付方式、承诺集及状态。事件分配绑定种下与支付，详卡解释方式，总表合读 | 05 | 01、06、07 | 改支付须回到对应埋点。未到期与已断裂须作不同判断 | **保留**　用支付场反查种下场与原承诺，区分延期和断裂 | E09、A12 |
| [P35](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L344) | `HANDOFF_CARD.md`<br>锁定版、计划集数、逐集承诺和禁改。总表交接段绑定计划集数、版本、逐集承诺及禁改 | 05 | 01、06 | ⑤核下一动作、局部兑现与主钩。改写主事件必须回④ | **纠偏**　交给主笔可直接动笔的一组卡、相邻和远期义务及禁改边界 | E07、A15 |

### 04_scripts 正式剧本

[固定原版章节](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L351)

| 设计项 | 文件与交件 | 主责 | 联验 | 实际消费和破坏核对 | 裁决与落实 | 关联场景 |
|---|---|---|---|---|---|---|
| [P36](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L352) | [`SERIES_SCRIPT_STRATEGY.md`](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L169)<br>视角、压力、声音、信息、升级、关键句和长线承诺。写作策略.md 独立，在首批正文前建立 | 06 | 04、07 | 续批核视角、原作压力、声音、信息释放、开篇升级与关键句。换策略查旧承诺 | **保留**　首集前确定视角、压力、节奏和关键句策略，后续核是否沿用 | A15、E10 |
| [P37](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L353) | [`EP###_SCRIPT.md`](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L281)<br>逐集可独立阅读的完整正文。按单元保存干净剧本.md，集号和场号独立适配 | 06 | 08、10 | 用户独读及⑥冷读。净稿混旧评分或创作笔记须隔离后重验 | **保留**　移除内附说明仍可独读、排演和送审 | E01、E04、E11 |
| [P38](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L354) | `SOURCE_ADAPTATION_MAP.md`<br>原文与圣经、详卡、正文间的映射和删改损益。审读依据合入来源改编地图，连续性关联具体绑定 | 06 | 03、07、09 | 核小说到圣经、圣经到卡、卡到正文、净稿独读。删改动机须查损益 | **纠偏**　从实际场句逆查详卡、圣经和原段，说明改编收益及损失 | A21、A24 |
| [P39](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L355) | `SOURCE_DIALOGUE_LEDGER.md`<br>原句、人物、主用场、作用、口语化及授权。审读依据保存关键台词主用与回声，逐次定位 | 06 | 03、09 | 相邻批整句重复充高潮须复核；变体回声能证明新义可保留 | **保留**　核关键句说者、主用时机、后续回声和许可 | A10、A21 |
| [P40](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L356) | `CONTINUITY_LEDGER.json`<br>人物、关系、道具、时间、知识、伏笔及批次入口出口。连续性.json 按集独立，批次入口出口按版本拼接 | 06 | 02、07、09 | 承接集核前集全文摘要、道具、时间、知识和承诺。隔集错接不得借时间跳跃放行 | **纠偏**　读者能从前一出口还原下一入口，变化须在场句或明确过渡中成立 | E08、A16 |
| [P41](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L357) | `EDITORIAL_REVIEW.md`<br>主笔自检、修复及证据。审读依据保存主笔专业审读、创作笔记、戏核和修复 | 06 | 07、08 | 五视角复读并核 D1—D5 落点。自检通过不代表圆桌通过 | **保留**　保留戏核、桌读发现及修复后的可辨差异 | E03、A22 |
| [P42](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L358) | `SCRIPT_SET_MANIFEST.json`<br>计划集、已写集、已锁集、输入版、批次、质量及未决。逐集连续性保留集合所需事实，创作进度派生计划、在制、锁定与批次集合 | 06 | 01、02、08、10 | 同一集两版只按相应用途计一次。重叠集域互斥不得求并集掩盖 | **收减**　从规划与逐集实物分列各类覆盖，取消逐集填写全剧总数 | E01、E12、A14 |
| [P43](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L359) | `HANDOFF_CARD.md`<br>本批入口、变化、出口、下一动作、禁改和未决。审读依据交接段和连续性分别保存专业取舍与状态 | 06 | 02、08 | ⑥查入口、变化、出口、禁改、未决、下一动作。可送审不能写为已接受 | **纠偏**　下一位作者能定位出口与未完场，审核人能区分可送审和待补 | E03、E07 |
| [P44](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L360) | [`rolling-state.md`](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/shootability-and-pacing-v51.md#L25)<br>滚动摘要、最近集及未偿事项。仅按需从同版选择生成滚动摘要，平铺工具保留原用法 | 06 | 10 | 跨批接写须回读前集全文。无平铺导出仍能续写，不强建滚动文件 | **收减**　仅作辅助导航，不要求平铺导出，不替代全文 | E07、E12 |

### 04_roundtable 全剧及每批

[固定原版章节](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L292)

| 设计项 | 文件与交件 | 主责 | 联验 | 实际消费和破坏核对 | 裁决与落实 | 关联场景 |
|---|---|---|---|---|---|---|
| [P45](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L368) | `SERIES_REVIEW_LEDGER.json`<br>全剧各批轮次、等级、决定、下一入口。按批轮、决定及返修关系生成创作进度和全剧核对的审核区 | 08 | 09、10 | 可从未决批次定位原评和最后有效选择。复审后仍可查旧轮 | **收减**　同一轮次只保存一份原始结论，跨批按需汇算 | E05、A18、A20 |
| [P46](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L369) | `PANEL_INPUT_SNAPSHOT.json`<br>本轮送审核心输入、版本和范围。送审清单.json 固定逐集路径、版本、摘要及可追溯上游组合 | 08 | 06、09 | 同轮更换正文或漏一集须拒绝，首读不得暴露旧评 | **保留**　从清单还原该轮净稿与对应依据，首读隔离无关信息 | E04、A17 |
| [P47](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L370) | `EDITOR_01_REVIEW.md`<br>故事主编，25%，因果、人物和来源。审稿意见保留故事主编独立原评，评分保留该席计算输入 | 08 | 09、11 | 核来源、动机及因果证据。删故事席不能借商业席补票 | **保留**　以具体场句验证人物与因果并保留异议 | A17、A22 |
| [P48](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L371) | `EDITOR_02_REVIEW.md`<br>商业主编，25%，节奏、兑现和追看。审稿意见保留商业主编原评，评分保留该席输入 | 08 | 09、11 | 核节奏及兑现，删除同赛道比较后仍有专业依据。不得恢复市场基准 | **保留**　从节奏与兑现给出继续观看的依据 | A17、A22 |
| [P49](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L372) | `VIEWER_01_REVIEW.md`<br>题材核心观众，17%，期待与题材兑现。审稿意见保留核心观众独立意见与意愿 | 08 | 09、11 | 核题材期待和实际兑现处，空泛赞赏不能替代场句 | **保留**　从题材期待指出满足或落空的时刻 | A17、A22 |
| [P50](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L373) | `VIEWER_02_REVIEW.md`<br>信息流新观众，17%，处境和首看可懂。审稿意见保留信息流新观众独立意见与意愿 | 08 | 09、11 | 核第一次观看能否读懂处境，不能拿圣经解释正文缺失 | **保留**　首次观看能否辨明处境、行动与代价 | A17、A22 |
| [P51](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L374) | `VIEWER_03_REVIEW.md`<br>连看观众，16%，承接与重复。审稿意见保留连看观众独立意见与意愿 | 08 | 09、11 | 核前集尾到本集头、重复及升级。单集完整不能证明跨集承接 | **保留**　连看核前后兑现、重复和状态重置 | A17、A22 |
| [P52](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L375) | `ROUND_TABLE_DISCUSSION.md`<br>共识、异议、双方证据、裁决及少数意见。审稿意见合议段记录共识、双方证据、裁决和少数意见 | 08 | 09 | 有分歧须能复原少数理由。主持人不得增加第六票 | **保留**　合议逐条保留双方证据、少数意见与裁决 | A17、A18 |
| [P53](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L376) | `BATCH_REVIEW_REPORT.md`<br>本批等级、危险问题、证据、建议。审稿意见报告段面向用户，评分.json 供复算 | 08 | 10 | 核危险问题和优点的实际证据。硬门失败不能由高均分抵消 | **纠偏**　用户可直接读懂本轮等级、风险和建议，复算可回到各席输入 | E05、A18 |
| [P54](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L377) | `REVISION_BRIEF.md`<br>位置、现象、根因、优先级、保留项及验收。审稿意见返修任务段列位置、现象、根因、优先级、保留与验收 | 08 | 09 | 复核人先判根因。仅建议修改不得开写 | **保留**　返修人据问题位置和根因提出可验证的修改 | E06、A19 |
| [P55](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L378) | `BATCH_REVIEW_MANIFEST.json`<br>评分、硬门、等级、范围与状态。评分.json、送审清单及主持核对表分工 | 08 | 09、10 | 复算分数、等级、六门、范围。主持表不能替换评分输入 | **收减**　清单、计算输入和主持核对各管本项，取消重复状态 | E04、A18 |
| [P56](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L379) | `USER_DECISION_PROMPT.md`<br>接受或一次修改的明确原问题。审稿意见保存本轮原题，待答引用同版问题 | 08 | 01、09 | 恢复接受或一次修改的真实选项。答复不得移给另一轮 | **保留**　回复只能落在同版同轮原题上 | E05、A03 |
| [P57](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L380) | `HANDOFF_CARD.md`<br>本轮风险、动作选项与继续意愿。审稿意见交接卡保留等级、继续意愿、风险及允许动作 | 08 | 01、09 | 未选择不得显示下一批已获准。交接不能隐藏退回理由 | **收减**　直接引用报告结论和原选项，不新增一份平行交接稿 | E05、A03 |
| [P58](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L381) | [`USER_QUALITY_DECISION.json`](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L415)<br>原评外的真实选择、风险、对象及轮次。独立真实决定引用原轮，选择依据或返修记录按用途绑定 | 08 | 02、09、10 | B 级需明确风险接受且仍为 B。原评分文件不改成已接受 | **保留**　真实决定与原评级分开，风险接受保留原等级 | A18、A20 |

### 04_refinement 按批次及修改周期

[固定原版章节](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L536)

| 设计项 | 文件与交件 | 主责 | 联验 | 实际消费和破坏核对 | 裁决与落实 | 关联场景 |
|---|---|---|---|---|---|---|
| [P59](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L389) | `REFINEMENT_INPUT_SNAPSHOT.json`<br>旧稿、审稿、原文与已锁上游版本组合。原轮冻结、许可与复核.md 中的输入绑定共同固定修改范围 | 09 | 03、08 | 先核六类材料与版本。替换旧稿后不得继承原许可 | **收减**　复用原轮送审组合、决定和复核引用，不复制旧正文 | E06、A19 |
| [P60](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L390) | `SOURCE_READING_MAP.md`<br>实际回读段、位置和来源。复核的来源回读段按原文范围和问题定位 | 09 | 03、08 | 改动涉及远期伏笔时回查前后原文，不能仅引评语 | **纠偏**　按问题定位实际读到的原段及理解，不逐次登记读取行为 | E06、A19 |
| [P61](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L391) | `UPSTREAM_COMPREHENSION_BRIEF.md`<br>原文、人物、因果、分集与剧本理解。复核的理解简报归纳角色选择、因果、承诺和禁改 | 09 | 04、06 | 删去前置条件后即使建议合理也要重新判断修改依据 | **保留**　先说明原意和不可改处，再解释审稿意见 | A21、A22 |
| [P62](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L392) | `REVIEW_TASK_TRIAGE.md`<br>逐条核意见，接受、改写或拒绝及理由。复核的意见分流逐条保存采纳、调整和拒绝理由 | 09 | 08 | 原评与来源相悖时保留拒绝理由，不按分数机械改写 | **保留**　保留不采纳的证据和替代方案 | E06、A21 |
| [P63](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L393) | `REFINEMENT_MODE_DECISION.md`<br>局部、单集或整批选择及理由。复核的模式决定关联用户许可 | 09 | 08 | 局部、单集、整批分别核范围。影响扩至未授权邻集暂停该改动 | **保留**　按许可确定局部、单集或整批边界 | E06、A21 |
| [P64](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L394) | `REVISION_EXECUTION_PLAN.md`<br>场句、根因、效果、保护项及验收。复核的计划段列场句、预期作用、保护与验收 | 09 | 06 | 两段许可之间的空隙不得被改，计划须回到具体文本 | **保留**　以受众效果和保护项约束改动，允许区间外不动 | A19 |
| [P65](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L395) | `REVISED_SCRIPTS/EP###_SCRIPT.md`<br>新候选，旧稿只读。新版本剧本.md 独立保存，旧稿只读 | 09 | 06、08 | 半批只恢复修改中，不能提交复审。完成后只交一个组合 | **保留**　新旧稿可分别打开，复审只取获准的新稿 | E06、A19 |
| [P66](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L396) | `CHANGE_LOG.md`<br>原句、新句、修改位置和影响。新稿旁改动对照.md 绑定旧句、新句及影响 | 09 | 06、08 | 逐处核实未改场，不能只改说明。无改写任务不设空差异 | **保留**　定位改动前后原句及连带变化 | E06、A19 |
| [P67](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L397) | `REGRESSION_REPORT.md`<br>十二项回归及未改部分保护。原轮复核.md 保存十二项结果及证据定位 | 09 | 07、08、10 | 逐项抽掉一个必要证据重验。无关章节不能顶替 | **保留**　每项对应证据，未改部分也须核对 | A21 |
| [P68](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L398) | `REVISED_SCRIPT_SET_MANIFEST.json`<br>新旧对象、版本、文件及摘要。返修记录的旧新组合与新轮送审清单相互校验 | 09 | 08、10 | 替换候选一字后，已完成的原复核不能供新轮使用 | **收减**　引用唯一新旧组合与下轮清单，不重复保存文件目录 | A20、A21 |
| [P69](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L399) | `REFINEMENT_MANIFEST.json`<br>同轮一次许可、改动组合、复核与复审状态。原轮返修记录固定授权、before、items、recheck、comparisons 与证明 | 09 | 08、10 | 重复同一请求幂等。另交第二正式组合必须被拒 | **纠偏**　半稿恢复到唯一在办版本，全部核实后才有一次正式交回 | A20、A21 |
| [P70](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L400) | `HANDOFF_CARD.md`<br>新轮入口、保留项与风险。复核交接段列已处理与拒绝项、保留事实、结果及下一轮 | 09 | 08、10 | 映射到 READY_FOR_REVIEW，不带旧分和目标等级进入新轮 | **收减**　复用复核交接段和新轮清单，禁止把旧意见交给首读者 | A20、A21 |

### 全剧完成

[固定原版章节](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L208)

| 设计项 | 文件与交件 | 主责 | 联验 | 实际消费和破坏核对 | 裁决与落实 | 关联场景 |
|---|---|---|---|---|---|---|
| [P71](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L408) | `FINAL_SCRIPT_PACKAGE_MANIFEST.json`<br>来源、上游、全剧选版、批轮、决定、风险和禁改。内部全剧核对.md 派生全量依据，对外内容清单.json 只列获准信息 | 10 | 02、08、11 | 内部逐批回查来源、上游、路径、开放项和禁改。部分交付或带风险接受不得宣称全剧质量通过 | **纠偏**　用户按权查全剧开发成果，接收者仅得指定版本和许可公开内容 | E11、A25、A26、A27、A28 |


<a id="scenarios"></a>

## 四、40 组场景逐项验收责任

以下 40 组逐项沿用设计第八节原条件与预期。所有集数、批长、道具和件数只用于验收示例。不得用于默认范围、生产分支或新增许可。

复验定位对应白名单中的既有测试。恢复、选版、来源、外稿、故事、规划、写作、连续性、对白、审核、返修、隔离分别使用 tests 目录下以 test_screenplay_ 为前缀的文件，后缀依次为 recovery、publication、source、external、story、planning、writing、continuity、dialogue、review、revision、independent_runtime，扩展名为 .py。专业指人工或独立模型复读。可以运行白名单以外的测试，修改仅由相应有权批次承担。联验列中的早期批提供实物，后期批复验输入，以实际消费批为准。

### 研究场景 E01—E12

| 设计项 | 主责 | 联验 | 输入及预期 | 复验定位与证据 |
|---|---|---|---|---|
| [E01](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L436) | 06 | 01、05 | 1、2 完整，3 停在半场。另存只有标题的第 4 集<br>定位第 3 集在办版本、未完场及所需材料。完整数 2，不起第 4 集，不因目录已存在跳场 | 写作、恢复。半场前后正文与恢复定位，区分两集完整和三份文件 |
| [E02](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L437) | 05 | 01、02、06 | 总表 v001 已选、v002 有本次锁定依据、v003 待答。第 4 集另有新版候选。再撤掉 v002 依据<br>写作组合取 v002 所绑卡，正式查阅仍取 v001；v003 不越权。无证据时原 v002 不得自认生效，按原明确授权或列冲突 | 规划、恢复。三版并存时工作、正式与历史三个实际读取结果及撤证对照 |
| [E03](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L438) | 06 | 01、08 | 写完前三集但未自检，再补全自检；分别以逐步和完整委托恢复<br>先补自检。逐步模式恢复送审问题，完整模式进入⑥。仅写就绪文字但缺旁件不得送审 | 写作、审核。缺自检、逐步待答、完整委托送审三条路径 |
| [E04](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L439) | 08 | 02、06、09 | 冻结首轮未评分，换掉一个同名正文再恢复<br>恢复原批原轮及缺失评审。错版阻断，恢复原版后继续，不擅创下一轮 | 审核。同轮清单、替换前后摘要、还原后继续原轮 |
| [E05](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L440) | 08 | 01、09 | 同一轮给 A 级，尚未决定，回复“继续看看”<br>显示 A、原建议和两个选项。不能自动选稿、修改或开第 4 集 | 审核、隔离。原题、原分、回复及下一动作，证明未开新稿 |
| [E06](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L441) | 09 | 01、08 | 用户授权三集一次精修，只修一集后换会话<br>列出原轮、许可、在办候选、已修及剩余范围。不得落完整返修记录。补齐十二项后仅一次交回 R002 | 返修、恢复。半批在办位置、剩余许可区间、完整提交与新轮 |
| [E07](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L442) | 08 | 02、05、06、09 | 从 E05 的独立分支接受并选择前三集，允许下一批。换错前批末集摘要<br>先取第 3 集全文和第 4 集正确卡、相邻及远期承诺。错摘要拒绝续写，复原可装配。撤掉下一批授权只报告就绪 | 审核、连续性。接受与选用分开验证，实际装配前集全文、下一卡和远期绑定 |
| [E08](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L443) | 06 | 02、07 | 移走第 3 集必要连续性，换入同名旧版，再试原保存位置已绑定的旧项目<br>净稿查阅与接写分别判定。续写不能借未列 basis 放行。正确旁件复原后原门通过，合法旧引用不用复制 | 连续性、选版。正文阅读与续写结论、缺件位置、恢复同版和合法旧路径 |
| [E09](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L444) | 07 | 05、06 | 第 20 集验印改验信，分别保留和删除指向第 3 集的对应关系，另试缺“灯亮”的提供值<br>预演不改选择。沿新旧关系回查第 3 集，删边不能消除责任。无证据列待查；缺显式提供值阻断。修复后关联合格方可继续 | 规划、连续性。新旧边并集、主动删边、显式错接与修复后的最小影响集合 |
| [E10](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L445) | 07 | 04、06 | 写至 30 集后改变角色识字能力，1 和 30 直接依赖，2 依赖 1<br>定位直接和间接三集，另查正文隐含关系。无关 27 集未证实前不得一律宣称安全，证实无关的文件不改 | 故事、恢复。角色引用及隐含知情链，受影响集与无关文件摘要 |
| [E11](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L446) | 10 | 02、08、11 | 完成 11 批，获准百集合稿。缺第 100 集重放全量许可、完整导出、重复写同一包<br>缺集拒绝。正常为 100 单集、目录、清单和合集共 103 件。按许可用制作只读函数回读 101 份正文，核范围、次序、内容与摘要；旧包不可覆盖 | 选版、隔离。11个创作批次的选用证据、包清单、101份正文读回及覆盖拒绝 |
| [E12](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L447) | 10 | 01、02、06 | 嵌套目录与平铺快照对照，删除进度、当前索引后再删一项真实选择证据<br>不导出也能恢复工作。完整依据可重建选稿和导航。缺决定不得从平铺文件复活旧稿；未关联范围应可独立核验 | 恢复、选版。嵌套与平铺结果、授权完整和缺证两次重建差异 |

### 补充场景 A01—A28

| 设计项 | 主责 | 联验 | 输入及预期 | 复验定位与证据 |
|---|---|---|---|---|
| [A01](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L455) | 01 | 02、10 | 移除会话、运行日志和全部派生视图，打乱无关文件时间<br>任务、有效组合和未决一致。伪造进度“完成”不能改变选择 | 恢复。视图删除和篡改前后查询相等，后续接入核对视图再测 |
| [A02](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L456) | 01 | 03、05 | 两个同名项目、两个不相交委托，再制造重叠授权<br>指定范围只读对应项目，独立任务并列；互斥处恢复原问题，未受影响工作继续 | 恢复。项目标识、范围过滤与互斥处的最少问题 |
| [A03](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L457) | 08 | 01、05 | 分集方式、审后菜单分别只回复 2，再换错原题版本<br>前者只补总数，后者按同轮修改选择办理。失效问题不接收旧回复 | 隔离、审核。集数和审后两份原题及错版答复对照 |
| [A04](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L458) | 01 | 02、03、06 | 老项目没有工作依据，保留唯一有效决定，再移走必要依据<br>可证部分正常读取，缺口只列待补事实，不重置、不迁移、不伪造 | 恢复。旧项目读盘前后清单和唯一可证关系 |
| [A05](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L459) | 02 | 01、09 | 两次提交同一决定、并发旧修订写不同稿<br>重复幂等，旧修订冲突。重新读取差异后才能重试 | 选版。旧修订竞争、重复决定及重试后的版本数量 |
| [A06](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L460) | 02 | 01、10 | 分别在暂存后、切换时、更新导航前中断<br>恢复后只见完整旧组或完整新组，未引用文件不生效。只删除导航可重建 | 选版、恢复。三处故障注入、两套完整集合及派生视图重建 |
| [A07](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L461) | 02 | 01、10 | 撤回前一版授权，无替代；之后只授权另一个范围<br>不回退历史稿，不跨范围激活。仍可按权查看旧交付事实 | 选版、恢复。撤回对象、独立范围及历史快照各自可见性 |
| [A08](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L462) | 04 | 02、03、05、06 | 换人物 ID、同名故事附件、错版方案或错误来源片段<br>分别在实际消费者暴露第一处冲突，不由关键词代替核对。复原单点后同版复验 | 故事、规划。四种错配逐个注入，记录首个错误位置及恢复后消费者取值 |
| [A09](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L463) | 02 | 06、07、09 | 批量改稿只接受独立一集，再对具有共同义务的两集做同样操作<br>可拆则只切一集；共同义务未解决保留旧组合，列缺失对象 | 选版。独立单元可拆、共同义务不可拆的两组实际组合 |
| [A10](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L464) | 03 | 02、06 | 入口仅委托读原稿、补表演、授权改词三种变体<br>第一次不生成改稿，第二次逐字保留，第三次限许可并核实回签。拒绝部分不污染邻场 | 外稿、对白。原句、局部许可、回签与驳回后的接缝 |
| [A11](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L465) | 05 | 02、04、06 | 100 卡中缺一补一重复，另设主事件重复与合法有新义回声<br>拒绝假覆盖与重复主归属，允许有证据的回声；修复重算全部计划键 | 规划。应有百卡与实际集合差异，主用及回声分类 |
| [A12](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L466) | 05 | 02、06、07 | 总表展示与详卡不同，结构化支付与正文不一致<br>纯展示过期由组合重建，实质冲突回④，不在⑤擅改。未到期、合法延后、断裂分别判 | 规划。展示重建和实质冲突两条处理路径及远期回查 |
| [A13](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L467) | 05 | 01、04 | 用户明确 100 集，分别在容量内、超区间、已确认超限损失；另试电影<br>无须重复选数。区间外无确认先说明代价。电影按 SEQ，不套排集问题 | 规划、隔离。来源容量、用户总数、例外和序列模式 |
| [A14](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L468) | 06 | 01、08 | 实物同为前三集，分别给 1—3、1—5、未明批界<br>分别为批末处理、批内第 4 集及核实范围。第 4 集只有在实际前提成立时开写 | 写作、恢复。三种批界，同样三份正文得到不同动作 |
| [A15](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L469) | 06 | 05 | 末集无下一卡，首批无上批；中间批移除前集或后卡<br>首尾合理缺省不报错，中间批不能只读滚动摘要。越集委托须有明确依据 | 连续性。首批、末批、中段和获准跳写的实际装配清单 |
| [A16](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L470) | 06 | 04、05、07 | 暗处摸印与暗处读信、跨日换装与无故换装分别对照<br>脚本核已声明的接续，专业复读核光源、行动、知识和时点。不按相同词语判同义 | 连续性、对白。灯光、识字、换装与时间转移的正文判断和显式接续值 |
| [A17](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L471) | 08 | 06、11 | 五席少一席，重复他席证据，首读泄露旧分，另测获准模拟<br>不伪造独立。引用同一场可合法，须区分各席依据。模拟单独标注且不冒充真实五席 | 审核、隔离。每席独立依据、揭盲前后可见内容与模拟许可 |
| [A18](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L472) | 08 | 02、10 | 分别测试 S、A、B、NOT_READY，含硬门失败、高均分及无风险确认<br>均先停。缺风险许可不得接受低级稿；有许可保留原级，不能改质量完成结论 | 审核、选版。分数复算、硬门、真实选择适用性和质量分列 |
| [A19](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L473) | 09 | 03、06 | 允许改两段，中间禁改，另试改动未涉及的场句<br>越界拒绝。逐句恢复并对照非目标范围，不能只核起止行 | 返修、外稿。允许区间与原句差异，未改段保持证明 |
| [A20](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L474) | 09 | 02、08 | 同许可再次交同一稿、换第二稿、旧决定用于新轮<br>幂等仅限同组合，后二者拒绝。复审重新隔离，旧分与用户选择可追 | 返修。同组重试、第二组合拒绝和旧轮不变证明 |
| [A21](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L475) | 09 | 06、08 | 逐一删除十二项复核的证据，保留通过字样<br>每次定位缺项，修复后原门重验。未适用须有范围依据，不能裸填通过 | 返修。十二项分别抽掉证据，逐项退回与原门复验 |
| [A22](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L476) | 11 | 01—10 | 逐一检查 P01—P71，保留标题抽掉专业内容，再换用等义表达<br>专业缺失可指出具体受损判断，合理变体仍可用。不得把原版文件名当成本仓门槛 | 隔离、专业。P01—P71每项均有正例、去除实质内容对照、等义变体及消费结论 |
| [A23](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L477) | 11 | 01、03、06、08、09 | 隔离安装后分别装配创作、外稿、写作、复审，移去一个实际必读章节<br>已装配内容可执行，缺失定位到责任资源。不得回读开发仓库、研究或测试补足 | 隔离。四条装配路径的实文、移除必读资源后的定位和恢复 |
| [A24](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L478) | 03 | 04、05、06 | 原创、真实来源改编、混合节选、只有局部材料对照<br>原创回到选定前提，节选不伪造全源覆盖。复读四级改编、称呼变化和删除后果 | 来源、故事。原创、获准改编、混合、节选的覆盖边界及四级复读 |
| [A25](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L479) | 10 | 02、03 | 只交 1—3，换版后查看旧交付，撤回导出许可再试<br>局部明确范围，历史包保持原样，许可不足不生成包。不得宣称已全剧交付 | 选版。局部交付声明、旧包不变、撤权拒绝 |
| [A26](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L480) | 10 | 04、06 | 全量未合稿、只合稿、只加依据、两项均获准<br>100 集分别为 102、103、103、104 件。核实际文件集合及清单，附页错引场句拒绝 | 选版。四种授权与实际清单、附页引用和合集顺序 |
| [A27](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L481) | 10 | 03、08 | 内部存在未决与风险，外包混入原评、内部路径或决定信息<br>内部逐项列明，对外仅获准风险和禁改。泄露或缺必要公开限制均不得发布 | 选版。内外同源对照，私有字段泄露与遗漏公开限制分别拒绝 |
| [A28](https://github.com/dehuadong/novel-to-drama/blob/b4880646494ffe3ccb100f54aa5538d2376bd242/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L482) | 10 | 02、11 | 制作侧直接指定旧版，编剧另选新版；再明确指定新稿<br>首次只核旧版，不自动切换。再次按指定新范围读回。无编剧安装的制作侧仍能读正文，不自动启动制作 | 选版、隔离。无编剧安装时按指定旧稿及新稿分别读回，禁止静默切换 |


<a id="hundred"></a>

## 五、从专业实物复验到规模示例

### 先做能完整复读的下游对照

以下六项复用原验收编号。由各行主责交出本端原件和反例，接收方第一次可取用时复验，11 汇总。无需另造流程或作品凭证。

| 原项 | 改变条件 | 观察结果 | 开发分工 |
|---|---|---|---|
| P02、P30—P35、A22 | 只留总表标题，令摘要与此稿相符，并提供同版 PASS 自述。另试保留标题、字段和版号却抽走事件归属 | 不得仅凭记录给出可供主笔使用的 LOCKED 结论。能定位缺少的实物或专业依据，指出哪张卡和哪处创作选择受影响。恢复后重做原门，不靠匹配固定词句 | 01 核恢复，02 核选版，05 交规划，06 实写 |
| P31、A08、A11、A12 | 对完整新规划分别移走事件分配、保留文件却不绑定、移走一张应交卡、用重复卡补足数量。再试获准大纲只读和具有唯一有效详卡的旧合卷 | 应交却缺失与存在但未绑定都须在完整规划交回或相应选版前指出，不能留到动笔后才发现。局部阅读不补建无关文件，合法旧位置按原依据核实 | 05 查绑定，02 核切换，04 供上游，06 装配 |
| P15、P25、P35、P38—P41、A16 | 保持文件结构齐全，只改变谁看见调包，另换道具保持原关系 | 能沿原文、人物、圣经、详卡和正文指出受损或仍成立的具体场句。只报告摘要变化不足以验收。修复最早错误后复读下游 | 03 供原段，04 交人物与故事，05 排揭示，06 写场，07 查影响 |
| P02、P42、A01、A04、E02 | 同一委托下多个单元共用规划、不同单元共用上游，分别查单元与全范围，再混入另一委托或错版依据 | 在开发侧核对实际读取和输出。同一查询不随目标数重复整份公用规划、委托与依赖核验。各自限制和缺口仍准确，另一范围不串用，完整专业通读、写前复验和隔离首读不省略 | 01 比较共用读取，02 查选用，05、06 验实际输出 |
| P40、P43、E08、A09 | 完整正文分别缺同版审读和连续性，另试合法旧位置。把可单独接受的一集改成与另一集共同交契 | 分别报告净稿可读性、正式依据有效性和能否接写。两侧都能查到共同义务，缺另一侧不得切换。无关单元与既有交付不变 | 02 验切换，06 验正文，07、09 核义务 |
| P45—P58、P67、P71、A17—A21、A25—A28 | 合卷后去掉一席原证、一个未改处复核或一项用户限制。另试公开包夹带内部原评 | 分别退回该席、复核位置或交付范围。报告有结论不能代偿原证。恢复后可从用户看到的结论反查实际原件，外部包只含获准信息 | 08 看原评，09 看未改场，10 查交付，11 独立回读 |

### 100 集仅作验收示例

运行按委托、容量和适用单元取用。下列样本暴露规模、远期承诺及批界错误，不能反推出固定集数、批次或一次性读取要求。

- **技术对照**沿用[研究附录](../research/screenplay-artifacts-and-session-recovery.md#replay)。0、102、105、202 是该夹具的已选对象数，只核选稿边界。旧 recover 仍可返回相同结果。真正区分在办任务的是工作查询、实际装配、用户能读到的进度和下一动作。不得把旧示例的缺件补成默认通过。
- **创作验收**从独立临时项目开始。按[设计第八节](screenplay-artifacts-and-session-recovery-design.md#cases)准备授权的原文或原创前提、人物和故事、真实可读的场句、容量、100 张详卡、写作策略、专业旁件、批次、冻结及决定。脚本夹具中的模拟许可和意见只用于机械对照。真实专业评读与真实作品授权另列。禁止使用《狐女永儿》或其他已有作品作为可写夹具。

| 开发批 | 准备与消费 | 交回给后续批的证据 |
|---|---|---|
| 01—02 | 在同一项目制造可并存的候选、采用、冻结、已选和旧包定位。遮蔽聊天、时间及导航 | 逐用途返回的版本、范围、待决和恢复前后清单。各自证据不完整时不得拼成“有效” |
| 03—05 | 从材料权利和来源覆盖推到人物、事件与容量，生成 EP0001—EP0100 的应有集合。对照总表 v001 已选、v002 已采用、v003 候选 | 人物身份与关系、事件与钩子、引用集合和同版选择。分卡版本不必与总表同号 |
| 06 | 同样三份文件，分 1—3、1—5、批次未知三种授权。保留半场与完整稿两条分叉 | 续写断点、未具备条件的动作、上批末集全文、下批第一个动作和必读列表 |
| 07 | 熄灯摸印与读字对照。第 20 集验印改验信；写至 30 集改角色能力 | 预演和生效分开，保留变更前后引用、知识时点、待查义务和无关稿件对照 |
| 08—09 | 从相同待决定轮复制隔离快照，各自形成接受与修改两条互斥样本 | 同轮原评不改，决定分别绑定。半修恢复后复核，再进入新轮。不得用一个真实决定演两条路线 |
| 10 | 11 个创作批次依次为 1—3、4—10、11—20、21—30、31—40、41—50、51—60、61—70、71—80、81—90、91—100 | 角色、故事、计划、正文、全部轮次、未决与质量逐层核对。分别只导逐集、加合集、加依据、两项均加。两种 103 件包须按附件类型区分，四组件数依次为 102、103、103、104 |
| 11 | 从干净检出和独立安装重新构造每个分叉。用无编剧包的独立环境读取指定正文 | 从恢复结果反查实际装配、已用材料、允许动作、拒绝原因、修复及原门结果。只读交接不启动真实制作 |

### 同一选择集合下的五种停点

只把项目位置和“继续”交给新会话。不得提供目标集号、候选路径、轮次、上次答案或预期动作。测试执行者掌握基准，独立读者看不到答案。进程重启负责检查磁盘行为；另由独立读者验证可理解性，不能合并成一个断言。

| 场景 | 必须实际做到 | 必须防止 |
|---|---|---|
| E01 | 回到第 3 集未完场和已有候选，展示第 1—2 集完成依据 | 第 4 集占位文件推进进度 |
| E03 | 补完自检，按逐步或完整委托进入对应送审入口 | 用就绪标记跳过必要材料 |
| E04 | 续原轮缺失的独立审读，并能回到对应稿 | 错版继续、重启空白轮、预先泄露意见 |
| E05 | 复现原题、两个选项、等级、风险和用户决策边界 | 自动接受、改稿或续写 |
| E06 | 回到同一许可下的未完修改，列可改与不可改区间 | 半批交回、重复授权、生成第二正式组合 |

五者的任务、输入、证据和禁止行为都应可区分。另以 E07 证明进入下批时取的是正确的第 3 集全文和对应第 4 集计划。第一批尚未正式选版但已有同版工作接受时，按真实委托判断能否续写，不得强迫先导出。单独受托的外稿或独立任务按实际前提复核，不套百集条件。

<a id="close"></a>

## 六、每批执行、复验与收口

### 6.1 工单与变更控制

1. 沿用父单 #1297 和十一张子单。保留既有合并记录与验收依据。修订新增要求独立列待证，原有通过结论只覆盖原测范围。返修先在原单明确差异并另获授权，使用独立分支与 PR。不得凭文档合并重开实施、重复建单或顺带改后批。
2. 每批开工前核最新 main、AGENTS.md、正式设计、原版定位、当批工单及已存在分支和 PR。对照前批计划、实际差异、合并提交、主线 CI、验收证据、遗留与影响，记录差异的处置方式。无明确实施授权不改文件。已有同批 PR 在原 PR 纠偏，不为单条用例另开 PR。
3. 从最新 main 建立独立分支。写入范围仅取第二节对应清单。白名单不包括根规范、工作流、其他技能、历史设计、参考仓库、项目模板或作品正本。若实测证明边界不足，提交具体文件、原因、影响和仅需修改的内容，获准后更新工单范围。其他已授权范围继续。
4. 先分辨夹具错误、专业方法问题、实现缺陷或过严断言。跨批问题交回最早责任批；同一根因只设一个修复责任，受影响批补消费证据。不得用放宽检查、跳过必读、引入重复台账或改写已定事实使测试变绿。
5. 核文件清单、提交、测试及留项后单独取得合并授权。合并后查 main 实物、CI、对应工单和父索引。上一批已合并不代表下一批获准。测试之外的专业待证保持可见。只做验收且没有文件差异时直接交验收记录。

### 6.2 可复跑检查

先用相应测试文件作针对性回归，再按仓库当前工作流核全量。以下为规划基线的仓库根命令，临时报告放在仓库外。使用新会话时核实工作流是否已有变化。

```bash
python -B -m unittest discover -s tests -p 'test_screenplay*.py' -v
python scripts/validate_skill_references.py --repo .
python scripts/audit_parallel_orchestrators.py
python -B -m unittest discover -s tests -v
python scripts/validate_skills.py --repo . --report-dir "$(mktemp -d)"
python .agents/skills/visual-asset-prompt-design/scripts/style_library.py validate
```

完整引用检查和相对基线的增量检查分别报告。若出现既有动态读取待复核，保留原提示，用同版干净基线比对，不能把“无新增”写成“全部已解决”。对隔离装配、并发、中断、恢复、原件保护和跨包只读分别留证，CI 成功不能代替下游读回。

### 6.3 逐项证据与结论

每行由主责批在开发侧交回以下内容，不写入作品或技能正文。

| 层次 | 要交的证据 | 不足时如何处理 |
|---|---|---|
| 方法和产物 | 原版条目、本仓同版路径或章节、适用依据、输入和消费者、实际生成内容 | 缺专业职责退生产批；不以有标题或文件数合格 |
| 确定性检查 | 基线、实际命令、预期与实得、缺件、错版、越权或中断、恢复与旧新差异 | 限制实际受影响操作，修复后重跑原门和关联消费 |
| 专业判断 | 独立读者在场句中找到的依据、例外、反证及换人物或道具后的判断 | 语义不明交专业复读，不能由机器猜测。真实隔离五席与模拟预审分别标识 |
| 用户决定 | 范围、版本、原话及适用性，测试必须明确为夹具 | 缺决定时停对应选择，不得代签、扩大许可或启动作品 |

每个 P 项均跑适用正例、保留标题却破坏实质、合理等义或合法例外、修复后复核，并证明下游能取到并使用。每个 E/A 项都从干净快照恢复，逐一改变条件，保留错误定位、影响、可复用范围及无关文件对照。只读操作不写正本。修复后结果与干净重建在同一授权、范围、有效内容及判断上相同。专业断言不依赖词项、篇幅或固定示例。

总验按 **8 个范围、71 项职责、12 组研究场景、28 组补充场景** 分表列主责、联验、证据与结论。状态为通过、失败、待证或附依据的不适用。各主责批负责纠正本行缺口，11 负责核实最终覆盖、留项和受影响范围；不得把 71 项压成一次 A22，也不得将联验重算成新通过项。缺样本的必测项仍待证。只有适用项全部满足、破坏复验闭环、无未处理的必要冲突和回归通过，才能报告对应范围完成。规模示例的结构验证、真实专业创作、独立五席与用户签收分开陈述。若声称整部作品成稿质量通过，还须有完整正文、逐批评审、全剧复读和实际决定。
