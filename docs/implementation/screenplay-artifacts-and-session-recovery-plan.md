# screenplay-engine 编剧成果落盘与跨会话恢复实施规划

[规划工单 #1295](https://github.com/dehuadong/novel-to-drama/issues/1295) · [专项研究 #1292](../research/screenplay-artifacts-and-session-recovery.md) · [正式设计与验收标准 #1294](screenplay-artifacts-and-session-recovery-design.md) · [仓库规范](../../AGENTS.md)

**目标**　新会话仅拿到项目位置和“继续”，能够在同版实物上区分续写、送审、继续审核、等待选择和继续返修。创作者知道本次使用哪份依据，审稿人能独立核对冻结稿，接收人只取得获准范围。验收必须证明实际取用和未决边界。

[任务总表](#order) · [逐批边界和白名单](#batches) · [71 项交接](#products) · [40 组场景](#scenarios) · [百集总验](#hundred) · [执行与收口](#close)

基线为 [2adf12c3](https://github.com/dehuadong/novel-to-drama/tree/2adf12c3fcbaa0609ccb207d35724458920c1c82)。研究确定问题和反例，正式设计决定语义及通过条件，本规划分配实施和验收责任。[参考原版](https://github.com/dehuadong/manju-laoli-skill/tree/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine)只用于开发侧逐项追溯。具体取舍沿用正式设计，尤其保留 #1290 的删除决定。本文不批准实施、建实施工单、改动作品或进入制作，规划合并不自动获得这些权限。

<a id="order"></a>

## 一、顺序与唯一主责

开发批次 01—11 串行。每批以上一批已合并、主线复验并交回证据为前置。第二节另列实物依赖，必须同时满足。①—⑥ 是作品阶段，B0001 等是故事创作批次。三个序列不可混用。选择按职责拆分的原因是写入与恢复必须先有可检验的版本边界，变更分析依赖实际人物、分卡和剧本引用，选稿与独立交付需要审核及返修结论。

| 范围 | 统筹批 | 必须协同的交件 | 收口所查设计项 |
|---|---|---|---|
| F1 项目和停点 | 01 | 02 保证切换，03、05 给原话和菜单，06、08、09 给在办事实，10 汇总视图 | E01、E03—E06、E12、A01—A04 |
| F2 版本 | 02 | 01 区分用途，03 原件，05 工作组合，08 冻结，09 替代，10 历史快照 | E02、E04、E07、A02、A05—A07 |
| F3 交接 | 07 | 02 管旁件，03—06 各管本层证据，07 统一反查依赖与复用范围 | E07—E10、A08—A10 |
| F4 百集规划 | 05 | 04 给容量与因果，06 取卡，07 反查变更与兑现 | E02、E09、E10、A11—A13 |
| F5 在制与续写 | 06 | 01 恢复，05 计划，07 接续，08 授权，09 返修，10 重建 | E01、E03、E07—E10、E12、A14—A16 |
| F6 圆桌和返修 | 08 | 06 可送审，08 独立原评与决定，09 一次返修与复审，10 质量分列 | E04—E06、A17—A21 |
| F7 专业完整性 | 11 | 01—10 逐项回交原件、适配、专业判断、实际消费与破坏复验 | P01—P71、A08—A10、A22—A24 |
| F8 核对与交付 | 10 | 02 选择与撤回，03 权限，08—09 结论，11 脱离编剧包读回 | E11、E12、A25—A28 |

下表按实际执行顺序导航。末列仅计 P、E、A 的唯一主责行数，不能用来衡量工作量。02 和 07 分别承担跨对象发布和变更分析，原版产物仍由生产该内容的批次签回。

| 批 | 任务 | 串行前序 | 白名单文件数 | 主责行数 |
|---|---|---:|---:|---:|
| [01](#batch01) | 工作依据、在办任务和只读恢复 | 规划合并及首批授权 | 6 | 4 |
| [02](#batch02) | 选版、旁件和中断恢复 | 01 | 4 | 4 |
| [03](#batch03) | 来源登记与外稿保护 | 02 | 5 | 8 |
| [04](#batch04) | 人物、故事和全剧依据交接 | 03 | 5 | 22 |
| [05](#batch05) | 百集规划与逐集导航 | 04 | 6 | 10 |
| [06](#batch06) | 主笔、批次停点和跨集连续性 | 05 | 10 | 16 |
| [07](#batch07) | 变更影响与撤销后的复验 | 06 | 7 | 2 |
| [08](#batch08) | 冻结、独立五席与用户决定 | 07 | 7 | 20 |
| [09](#batch09) | 一次返修、半稿恢复和隔离复审 | 08 | 7 | 16 |
| [10](#batch10) | 全剧核对、独立导出和只读交接 | 09 | 5 | 7 |
| [11](#batch11) | 隔离安装、跨会话与百集总体验收 | 10 | 2 | 2 |

统筹批负责核对整组契约，第三、四节每行只有一个主责批。主责批在本批提交正反例、范围内修复与证据。联验批核对自己一端，责任不转移。后置消费者尚未落地时，先用隔离实物完成可执行部分并列明待联验项，禁止让前批依赖未来产物。消费者首次可用时须回放前批留项，11 检查完整链。当前批自己的必交项缺失不能推给总验。

<a id="batches"></a>

## 二、逐批边界、交件及文件白名单

后续获准建单时，每个开发批次对应一张独立实施单。每批列出完整仓库相对路径，均为已有文件。白名单给出最大可编辑范围，实际只改有必要的文件和本批责任段。允许只读其余依据及执行相关回归。不增加生产脚本、第二入口、流程日志、独立状态库、归档或网页工程。作品文件名只约束技能如何处理用户项目，不能把示例项目加入仓库。测试临时样本在仓库外按需生成。

共享文件以职责为边界。脚本中的函数名用于定位基线，允许同文件内为当前操作做必要的局部组织。不得借共享路径重写无关逻辑。前批已落地的权威读写、判断及模板应直接复用。入口负责组织，专业资源负责规则，脚本只承担确定性工作，测试从实际装配与产物取证。不得在技能文件植入规划编号、测试路径、研究链接或为测试硬编码剧情。

<a id="batch01"></a>

### 01　工作依据、在办任务和只读恢复

**前置交件**　无实施前序。以正式设计第二、三节及旧项目为输入。涉及 F1、F2。

区分委托、工作采用、在办目标、未答原题、替代与撤回。复用已有决定引用。把项目和“继续”接入 resolve 的 view=work，返回按范围区分的七态、候选与正式选择、证据位置、缺口、可做和禁止动作。明确创作进度.md 的同源投影与不足时的停点。

**可改责任段**　本批只做入口、工作依据读写边界、引用核实、旧项目发现、只读查询及进度生成。限定 assembly、project_operation、execute 与同文件内必要的工作查询逻辑。不替各阶段创建决定或发布。读取没有新文件的项目不补写事实。已存在但未能辨认的轮次必须显式待核。

**白名单（6 份）**

- `.agents/skills/screenplay-engine/SKILL.md`
- `.agents/skills/screenplay-engine/references/six-stage-pipeline.md`
- `.agents/skills/screenplay-engine/references/delivery.md`
- `.agents/skills/screenplay-engine/scripts/screenplay.py`
- `tests/test_screenplay_recovery.py`
- `tests/test_screenplay_independent_runtime.py`

**主责**　P02、A01、A02、A04。

**联验**　P01、P42、P56、P57、E01、E02、E03、E05、E06、E12、A03、A05、A06、A07、A13、A14、A23，并交 A22 的本批证据。

**退出条件**　两同名项目、并列委托、同一目录中的候选和撤回稿均能按范围判别。删除日志与视图后结果一致。向 02 交工作组合、预期旧修订和视图失效条件，向 03—10 交各自应提供的证据定位。

<a id="batch02"></a>

### 02　选版、旁件和中断恢复

**前置交件**　01 的范围、采用关系与旧修订核对。涉及 F2、F3。

用项目、逻辑键、范围、版本和用途区分候选、采用、冻结、正式选择与历史交付。处理原件修订、分集方案与正文独立编号、整组依赖、可分拆接受及无替代撤回。主文连同本版必要旁件暂存，跨对象引用固定位置和摘要。

**可改责任段**　只涉及 location、actual、grant、verify_item、writer、publication、write_index 与切换恢复。明确提交边界、旧修订冲突、幂等、损坏回查和视图重建。工作采用与选择只有经同一决定要求同时生效才共同提交。旧 resolve、recover 的选稿含义保持。不得通过扫描最高版本补缺。

**白名单（4 份）**

- `.agents/skills/screenplay-engine/references/delivery.md`
- `.agents/skills/screenplay-engine/scripts/screenplay.py`
- `tests/test_screenplay_publication.py`
- `tests/test_screenplay_recovery.py`

**主责**　A05、A06、A07、A09。

**联验**　P02、P06、P07、P08、P09、P58、P71、E02、E04、E07、E08、E11、E12、A01、A04、A08、A10、A18、A20、A25、A28，并交 A22 的本批证据。

**退出条件**　以工作新、选择旧、候选更新和独立旧包交叉取用；在三个中断点复跑。证明旧组合或完整新组合可读。向 03—10 交带摘要的读写和撤回规则，06 再以真实正文旁件复验。

<a id="batch03"></a>

### 03　来源登记与外稿保护

**前置交件**　01、02 的恢复和按授权选用。涉及 F1、F2、F3、F7。

衔接材料说明、索引、消息与文件片段、原创前提、来稿范围、外稿评估、差异与回签。从来源范围核实际覆盖和授权边界。原件不搬移。原样采用、只评估、只补表演和获准改词分别定位，候选不替换未接受部分。

**可改责任段**　限定 materials、read_part、choose、external 和对应来源与回签装配。只修来源取用、外稿保护、回签恢复和工作引用。六类补充仍在对应行、场与接缝复核。不得强制建立虚构的六阶段上游，不改对白质量阈值。

**白名单（5 份）**

- `.agents/skills/screenplay-engine/references/source-development.md`
- `.agents/skills/screenplay-engine/references/external-script.md`
- `.agents/skills/screenplay-engine/scripts/screenplay.py`
- `tests/test_screenplay_source.py`
- `tests/test_screenplay_external.py`

**主责**　P01、P03、P06、P07、P08、P09、A10、A24。

**联验**　P04、P38、P39、P59、P60、A02、A08、A19、A23、A25、A27，并交 A22 的本批证据。

**退出条件**　以原创、完整小说、节选及混合材料交叉验证。部分拒签后复核邻接，身份或台词越权须退。向 04 交出处、可用范围和开放项，向 06、10 交原件直用及禁改依据。

<a id="batch04"></a>

### 04　人物、故事和全剧依据交接

**前置交件**　02、03 的同版来源、材料及采用权限。涉及 F3、F7。

将人物设定和人物索引绑定，打通角色版本、选择、声音、成长、禁漂移与故事弧线。将圣经、改编与容量、因果依据绑定。把原版分册的专业信息落实到对应章节，交出事件、规则、知情、伏笔、钩子候选、容量和禁改。

**可改责任段**　仅调整 assembly、inspect_facts 和 verify_item 中人物、故事依据的定位、证据与同版核对。保留十二项人物门、八项试验、三遍通读、十三部分、十五项故事门。人物概念描述不触发制作，也不复制开发档案。

**白名单（5 份）**

- `.agents/skills/screenplay-engine/references/character-development.md`
- `.agents/skills/screenplay-engine/references/story-bible.md`
- `.agents/skills/screenplay-engine/scripts/screenplay.py`
- `tests/test_screenplay_story.py`
- `tests/test_screenplay_source.py`

**主责**　P04、P10、P11、P12、P13、P14、P15、P16、P17、P18、P19、P20、P21、P22、P23、P24、P25、P26、P27、P28、P29、A08。

**联验**　P01、P03、P05、P36、P61、E10、A11、A13、A16、A24、A26，并交 A22 的本批证据。

**退出条件**　错人物、旧故事附件、未覆盖来源均须回到最早责任层，合法同义与原文未定内容单列。向 05 交可追溯的大弧、人物和容量，向 06、07 交知识、人物和规则的回查依据。

<a id="batch05"></a>

### 05　百集规划与逐集导航

**前置交件**　01—04，直接消费 04 的容量、人物和因果依据。涉及 F1、F2、F4、F7。

从授权计划推导全集。分集方案为可编辑详卡，事件分配绑定实际组合，总表保留总约并生成全体详卡阅读区及回链。覆盖逐集理解、情绪、追看、主用与回声、兑现、相邻及远期承诺。保留完整旧表内嵌卡的可读性。

**可改责任段**　限定 choose、inspect_facts、assembly、location 与规划对象解析、组合锁定和总表生成。处理集数菜单、容量外确认、跨版本单卡引用、电影序列。只核规划本身和到下游的引用，跨版本影响传播交 07。

**白名单（6 份）**

- `.agents/skills/screenplay-engine/references/six-stage-pipeline.md`
- `.agents/skills/screenplay-engine/references/episode-planning.md`
- `.agents/skills/screenplay-engine/references/delivery.md`
- `.agents/skills/screenplay-engine/scripts/screenplay.py`
- `tests/test_screenplay_planning.py`
- `tests/test_screenplay_recovery.py`

**主责**　P30、P31、P32、P33、P34、P35、E02、A11、A12、A13。

**联验**　P10、P11、P15、P16、P17、P18、P19、P20、P21、P22、P24、P26、P27、P28、P29、E01、E07、E09、A02、A03、A08、A15、A24，并交 A22 的本批证据。

**退出条件**　100 张卡逐件从总表读入再反查，重复一集漏一集不能过。旧选、已锁及候选三版各得其所。向 06 交第 4 集和邻卡、回收卡、禁止改写项，向 07 交旧新关系。

<a id="batch06"></a>

### 06　主笔、批次停点和跨集连续性

**前置交件**　02—05 交付的组合、原文、人物、策略前提和规划。涉及 F1、F3、F5、F7。

首批建立写作策略。提取①—④、前批末集完整正文、相邻及回收卡、同版审读和连续性。落实 D1—D5、十道工序、二十五项检查、口语化、称呼时点、对白保护、四级复读、桌读和跨批出口。区分半场、批中、自检、可送审。逐集保存事实，汇算集合。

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

**联验**　P02、P03、P06、P07、P08、P09、P10、P12、P13、P14、P16、P17、P18、P19、P20、P23、P24、P25、P30、P31、P32、P33、P34、P35、P46、P61、P64、P65、P66、E02、E04、E07、E09、E10、E12、A04、A08、A10、A11、A12、A17、A19、A21、A23、A24、A26，并交 A22 的本批证据。

**退出条件**　只给项目与继续，能从断点取到同版材料；缺连续性时区分阅读与续写。对照 1—3 和 1—5 两种批界。向 07 交承诺及接续事实，向 08 交可送审同版集合。

<a id="batch07"></a>

### 07　变更影响与撤销后的复验

**前置交件**　02、04—06 的选用、角色、计划和实际剧本关系。涉及 F2、F3、F4、F5。

候选仅预演；生效后沿变更前后实际关系的并集反查主用、角色、知识、道具、对白、相邻和远期义务。去边必须复核旧义务的解除。显式冲突、缺证据待查和专业判断分开。处理循环叙事引用、共同义务、无关部分保留及原门恢复。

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

**联验**　P05、P11、P22、P23、P25、P26、P27、P30、P31、P33、P34、P36、P40、P67、E08、A09、A12、A16，并交 A22 的本批证据。

**退出条件**　第 20 集验印改验信和 30 集识字能力变更两组均跑正反例。列直接、间接、待查、无关及理由，对照解绑前后的证据。向 08—10 交待复验对象、准许复用范围和解除依据。

<a id="batch08"></a>

### 08　冻结、独立五席与用户决定

**前置交件**　01、02、05—07，取可用的完整批次及同版上游。涉及 F1、F2、F5、F6、F7。

冻结本轮正文及对应工作引用，隔离首读，保留各席原评、证据、分歧、硬门、推荐、待答和真实决定。跨批轮按引用合读。分别核实可继续、接受、选用、风险和质量 COMPLETE。处理未完成首读和菜单消歧。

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

**联验**　P02、P32、P37、P41、P42、P43、P59、P60、P62、P63、P65、P66、P67、P68、P69、P70、P71、E03、E06、E11、A14、A20、A21、A23、A27，并交 A22 的本批证据。

**退出条件**　冻结后换正文须退回。A 级仍待答，低等级接受保留原级，模拟另证。用真实本轮决定联验下一批输入，向 09 交一次性修改依据，向 10 交所有轮次的有效结论和风险。

<a id="batch09"></a>

### 09　一次返修、半稿恢复和隔离复审

**前置交件**　06、07、08 的冻结、决定、保护范围与变更证据。涉及 F1、F2、F5、F6、F7。

按原作、人物、故事、规划、现稿、原评顺序回读。定位未完成候选、差异、剩余任务及保护区。复核原轮证据，限制一次正式组合，下一轮只交新净稿及获准首读内容，旧轮不覆盖。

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

**联验**　P02、P38、P39、P40、P45、P46、P47、P48、P49、P50、P51、P52、P54、P55、P56、P57、P58、E04、E05、E07、A05、A09、A23，并交 A22 的本批证据。

**退出条件**　从同一待决定快照分出修改与接受两路，分别恢复，证明权限不串用。交 10 旧新版本关系、当前有效轮、未决和复核结果。

<a id="batch10"></a>

### 10　全剧核对、独立导出和只读交接

**前置交件**　02—09 的有效版本、完整批轮、授权及失效范围。涉及 F1、F2、F7、F8。

生成内部全剧核对.md，按实物列来源、人物、故事、计划、写作、逐集版本、批轮、决定和开放项。保持内部信息与获准公开范围分离。按指定单元导出分集、合集及获准附页，校验清单和实际文件。历史快照保持不变。

**可改责任段**　限 publication、export_bundle、write_index 和查询中的内部核对与视图恢复。制作端 production_state.py 只供测试调用，不改制作包，不触发制作。禁止将导出作为续写前提，授权不足或写入失败不能影响有效选择。

**白名单（5 份）**

- `.agents/skills/screenplay-engine/SKILL.md`
- `.agents/skills/screenplay-engine/references/delivery.md`
- `.agents/skills/screenplay-engine/scripts/screenplay.py`
- `tests/test_screenplay_publication.py`
- `tests/test_screenplay_recovery.py`

**主责**　P71、E11、E12、A25、A26、A27、A28。

**联验**　P04、P06、P07、P08、P09、P12、P13、P14、P37、P42、P44、P45、P53、P55、P58、P68、P69、P70、A01、A06、A07、A18，并交 A22 的本批证据。

**退出条件**　完成 11 个创作批次的隔离结构样本。核对四种输出件数和正文摘要、局部声明、撤回及只读换稿。向 11 交内部证据、外部快照、无关文件对照和未决专业事项。

<a id="batch11"></a>

### 11　隔离安装、跨会话与百集总体验收

**前置交件**　01—10 的已合并成果及各项证据全部可查。涉及 F1—F8 汇验，F7 总责。

以已合并版本从干净环境重放 P、E、A 三表，复用各批专项测试，补齐只给项目与继续的端到端对照。独立读者从消费端反查实际成果和授权。对早期使用的模拟输入逐一换为后续实际产物。

**可改责任段**　仅允许补跨批集成断言和隔离夹具，不能修改运行文件或放宽已有断言。已有测试足够时直接记录证据，不制造空 PR。缺陷回原责任批，在获得相应授权后修复，重跑原门及受影响下游。

**白名单（2 份）**

- `tests/test_screenplay_independent_runtime.py`
- `tests/test_screenplay_recovery.py`

**主责**　A22、A23。

**联验**　全表终验，尤其核实尚未由真实下游消费的留项。

**退出条件**　按第六节汇总工程、专业和决定证据。缺真实条件单列待证。逐项标明实测范围，不能把研究夹具、脚本通过或规划合并称作真实作品通过。

<a id="products"></a>

## 三、71 项原版产物职责逐项分工

每个编号链接到固定版本的正式设计原行。每组链接给原版主章节，跨文件条目另看文件名链接。原版重复交接卡按生产职责独立编号，条件产物和滚动快照按实际触发。文件名不是新建文件指令。本仓落点及适配取舍遵循[正式设计第二至七节](screenplay-artifacts-and-session-recovery-design.md#authority)。关联场景标示重点联测，全部行另受 A22 和第六节约束。

### 项目根、00_source 与跨阶段引用

[固定原版章节](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L144)

| 设计项 | 文件与交件 | 主责 | 联验 | 实际消费和破坏核对 | 关联场景 |
|---|---|---|---|---|---|
| [P01](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L224) | `PROJECT_MANIFEST.md`<br>项目身份、目标与范围。材料说明.md 统一项目说明，工作依据引用项目及范围 | 03 | 01、04 | 受理核目标、规格、保护和来源。交换同名项目，不能继承另一作品许可 | A02、A24 |
| [P02](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L225) | `SCRIPT_PIPELINE_STATE.json`<br>七态、停点及变更影响。工作依据.json 存最少事实，七态和进度由 resolve 派生 | 01 | 02、06、08、09 | 新会话区分同一组稿件的不同停点。删视图重算，改视图不能改任务 | A01、A04、E05、E06 |
| [P03](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L226) | [`00_source/SOURCE_MANIFEST.json`](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/source-registration.md#L11)<br>原件位置、分块、读取、证据及合并。材料索引.json 独立保存分块与覆盖 | 03 | 04、06 | ②③按来源、版本、原段回查。删中段不许称完成全源覆盖 | A08、A24 |
| [P04](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L227) | [`全剧管理/创作档案/创作索引.md`](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L3)<br>世界、人物依据、时代地域、必现和禁用。材料说明、人物设定和全剧圣经保存引用，内核对生成导航 | 04 | 03、10 | 查时代地域、世界人物依据、必现及禁用。换错人物链接应定位原档，制作不依赖档案 | A08、A26 |
| [P05](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L228) | [`全剧管理/创作档案/因果与称呼.md`](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L24)<br>集、关系、前态、触发后果、后态、实称、禁称或认知。人物索引、审读依据的称呼台账与连续性按关系关联 | 06 | 04、07 | 核集、关系、前态、触发后果、后态、实称、禁称或认知边界。提前改口须回场句 | A16、E10 |

### 01_polished 外稿条件分支

[固定原版章节](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/external-script-polish.md#L83)

| 设计项 | 文件与交件 | 主责 | 联验 | 实际消费和破坏核对 | 关联场景 |
|---|---|---|---|---|---|
| [P06](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L236) | [`导演审读稿.md`](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L21)<br>自然估时、逐场时间、对白差异与保护。外稿候选旁的审读依据.md 合入导演审读内容 | 03 | 02、06、10 | 用户回签前对照逐场估时、对白差异和保护理由。未委托时长不强加统一秒数 | A10、A25 |
| [P07](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L237) | `POLISH_FINDINGS.md`<br>发现台词、事件、人物问题。来稿评估.md 独立，修订中新发现关联该版 | 03 | 02、06、10 | 只评估也能查硬伤。发现动机矛盾不得借补表演改剧情 | A10、A25 |
| [P08](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L238) | `POLISHED_SCRIPT.md`<br>保留原场序和受保护对白，补演法。草稿正文独立，回签后按相应范围选择 | 03 | 02、06、10 | 按原句及场序核神态、动作相位、状态、重音、因果和过渡。只补表演却改说话人应退回 | A10、A25 |
| [P09](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L239) | `POLISH_CONFIRM_CARD.md`<br>每项补法、影响及接受或驳回。审读依据合入逐项确认卡，引用实际决定 | 03 | 02、06、10 | 用户部分拒绝后保留旧有效部分。删去被拒过渡仍须复核相邻动作 | A10、A25 |

### 01_ip 人物

[固定原版章节](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L401)

| 设计项 | 文件与交件 | 主责 | 联验 | 实际消费和破坏核对 | 关联场景 |
|---|---|---|---|---|---|
| [P10](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L247) | `01_IP_BIBLE.md`<br>受众、角色层级、人物灵魂、喜爱路径、关系与成长。人物设定.md 主文承载角色层级与创作逻辑 | 04 | 05、06 | ③据主角欲望和代价推选择。交换两人仍能原样成立时检查区分度 | A08、A22 |
| [P11](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L248) | `IP_CANON_MANIFEST.json`<br>角色 ID、来源、记忆点、声音、成长、质量与禁漂移。人物索引.json 独立绑定角色、版本、证据和禁漂移 | 04 | 05、07 | ③—⑤回查五类记忆点、成长、声音和关系。人物 ID 对但版本错仍退回 | A08、E10 |
| [P12](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L249) | `VISUAL_IDENTITY_BIBLE.md`<br>轮廓、材质、固定符号、长期造型和表情动作。人物设定的视觉身份段与索引关联 | 04 | 06、10 | 作者核轮廓、体态、材质、固定符号及长期变化。临时换装不可改基础身份 | A22、A24 |
| [P13](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L250) | `STYLE_PROFILE.md`<br>主备风格、禁选、形态、画幅及成本取舍。人物设定的风格选择段保存主备、拒选理由及代价 | 04 | 06、10 | 读者核画幅、形态、材质、成本。真人设定不能误用动漫化方案 | A22、A24 |
| [P14](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L251) | `IP_PRESENTATION_PACKAGE.md`<br>一句话灵魂、卖点、识别、展示、提示与长线提案。人物设定的用户审阅段保留卖点、识别钩、视觉概念、提示描述及长线潜力 | 04 | 06、10 | 用户应能比较喜爱路径和关系看点。仅给编号不通过，概念提示不生成资产 | A22、A24 |
| [P15](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L252) | `HANDOFF_CARD.md`<br>角色版本、补足、覆盖、开放项及不可改项。人物设定交接段引用人物索引 | 04 | 05 | ③须得到角色、来源覆盖、创作补足和开放项。未定伤口不得成为既定事实 | A08、A22 |

### 02_story 全剧

[固定原版章节](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L658)

| 设计项 | 文件与交件 | 主责 | 联验 | 实际消费和破坏核对 | 关联场景 |
|---|---|---|---|---|---|
| [P16](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L260) | `02_STORY_BIBLE.md`<br>十三部分总纲，从来源、受众到弧线、承诺与边界。全剧圣经.md 保留十三部分、四层梗概和弧线 | 04 | 05、06 | ④查转折和角色代价。仅有梗概无法支撑主线时退回 | A08、A24 |
| [P17](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L261) | `ORIGINAL_CREATIVE_DNA.md`<br>前提、机制、欲望、情绪及长线动力。圣经原创核心段绑定原始创意与机制 | 04 | 05、06 | 改核心机制后重判欲望投射、情绪承诺、新鲜点与长线动力 | A08、A24 |
| [P18](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L262) | `CHARACTER_STORY_BIOS.md`<br>核心与功能小传、人物经历。圣经人物小传引用角色版本 | 04 | 05、06 | 分层读取主角和功能人物。配角背景误当主角经历应定位身份来源 | A08、A24 |
| [P19](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L263) | `WORLDVIEW_VALUE_BIBLE.md`<br>世界秩序、阵营资源、价值对立和规则代价。圣经世界价值段与因果依据关联 | 04 | 05、06 | ④核阵营资源、限制、对立价值及事件证明。无代价例外须有授权或回源 | A08、A24 |
| [P20](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L264) | `ADAPTATION_BLUEPRINT.md`<br>保留、压缩、合并、可视化、候选重排、延后、禁改。改编与容量.md 解释七类取舍，因果依据固定对象 | 04 | 05、06 | 核必保、压缩、合并、可视化、候选重排、延后和禁改。候选重排不授予改结局 | A12、A22 |
| [P21](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L265) | `SERIES_CAPACITY_REPORT.md`<br>容量区间、建议、依据及压缩损失。改编与容量.md 保存损益，因果依据固定区间与推荐 | 04 | 05 | ④反查容量依据。100 集超上限无二次决定不得展开详卡 | A13 |
| [P22](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L266) | `EVENT_LEDGER.json`<br>事件、前因、后果和来源定位。因果依据.json 内设事件账本 | 04 | 05、07 | ④按事件号回到来源和前后因果。换顺序不能自动补足前因 | A11、E09 |
| [P23](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L267) | `CHARACTER_FACT_LEDGER.json`<br>身份、经历、事实变化。因果依据的人物事实关联人物索引 | 04 | 06、07 | 核经历、状态及事实成立时间。把传闻升为确认事实应退回 | A16、E10 |
| [P24](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L268) | `WORLD_RULE_LEDGER.json`<br>生效条件、限制、代价及例外。因果依据的世界规则绑定条件和例外 | 04 | 05、06 | ⑤核身份、代价和生效条件。相同行动换身份必须重新判断 | A08、A22 |
| [P25](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L269) | `INFORMATION_MATRIX.md`<br>谁、何时、因何知道，观众与人物差异。圣经知情矩阵与因果依据共用事件定位 | 04 | 06、07 | ④⑤分开查观众、在场人和缺席者。无消息传递却提前知情应退回 | A16、E10 |
| [P26](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L270) | `SETUP_PAYOFF_LEDGER.md`<br>铺设、提醒、偿还与未决义务。圣经伏笔段与因果依据固定铺设、提醒与回收义务 | 04 | 05、07 | ④移动支付事件反查旧铺垫。合法延后须保留兑现路径 | E09、A12 |
| [P27](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L271) | `HOOK_CANDIDATE_LEDGER.md`<br>来源支持的候选等待问题。圣经候选钩子与因果依据关联来源事件 | 04 | 05、07 | ④按来源支持选择钩子。③不得提前锁兑现集号 | E09、A12 |
| [P28](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L272) | `STORY_CANON_MANIFEST.json`<br>文件、角色版本、合同、容量、因果、开放项。因果依据.json 统一故事版本、IP 绑定、容量、事件、合同与开放项 | 04 | 05 | ④核 IP_ARC_BINDINGS 和容量参照。旧版关系不得接到新版人物 | A08、A13 |
| [P29](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L273) | `HANDOFF_CARD.md`<br>必保、压缩、重排、兑现事件、容量、禁改。圣经交接段给覆盖、必保、压缩、重排、禁改及未决 | 04 | 05 | 分集策划能定位禁止分拆的因果链。删去限制须回查蓝图 | A08、A13 |

### 03_episodes 分集规划

[固定原版章节](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L794)

| 设计项 | 文件与交件 | 主责 | 联验 | 实际消费和破坏核对 | 关联场景 |
|---|---|---|---|---|---|
| [P30](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L281) | `03_EPISODE_PLAN.md`<br>范围、容量、开篇、大弧、全体逐集卡。分集总表保留总约、开篇和大弧，逐集详卡按单元独立，阅读区派生 | 05 | 06、07 | 主笔从总表到第 4 集再返查原表。单卡变化必须能识别旧派生区 | E02、A11、A12 |
| [P31](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L282) | `EPISODE_PLAN_MANIFEST.json`<br>精确集数、上游版、覆盖和逐集绑定。事件分配.json 统一计划全集、上游、逐卡绑定与容量 | 05 | 06、07 | 核 100 个唯一单元。重复 4 漏 5 即使文件总数正确也不通过 | E02、A11、A12 |
| [P32](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L283) | `VIEWER_RETENTION_MAP.md`<br>一句话复述、观众所得、等待理由和兑现。详卡存理解与留存契约，总表派生逐集追看图 | 05 | 06、08 | ⑤核一句话复述、观众所得、情绪、悬念理由和兑现处。只留疑问不够 | A12、A22 |
| [P33](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L284) | `EVENT_COVERAGE.md`<br>主事件归属、回看、压缩、合并和延后。事件分配内区分主归属、回看、压缩、合并与延后 | 05 | 06、07 | 主事件两次主用须退④，具有新作用的回看允许保留 | A11、A12 |
| [P34](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L285) | `HOOK_PAYOFF_LEDGER.md`<br>主钩、在意理由、支付方式、承诺集及状态。事件分配绑定种下与支付，详卡解释方式，总表合读 | 05 | 06、07 | 第 20 集改支付须回第 3 集。未到期与已断裂须作不同判断 | E09、A12 |
| [P35](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L286) | `HANDOFF_CARD.md`<br>锁定版、计划集数、逐集承诺和禁改。总表交接段绑定计划集数、版本、逐集承诺及禁改 | 05 | 06 | ⑤核下一动作、局部兑现与主钩。改写主事件必须回④ | E07、A15 |

### 04_scripts 正式剧本

[固定原版章节](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L351)

| 设计项 | 文件与交件 | 主责 | 联验 | 实际消费和破坏核对 | 关联场景 |
|---|---|---|---|---|---|
| [P36](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L294) | [`SERIES_SCRIPT_STRATEGY.md`](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L169)<br>视角、压力、声音、信息、升级、关键句和长线承诺。写作策略.md 独立，在首批正文前建立 | 06 | 04、07 | 续批核视角、原作压力、声音、信息释放、开篇升级与关键句。换策略查旧承诺 | A15、E10 |
| [P37](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L295) | [`EP###_SCRIPT.md`](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L281)<br>逐集可独立阅读的完整正文。按单元保存干净剧本.md，集号和场号独立适配 | 06 | 08、10 | 用户独读及⑥冷读。净稿混旧评分或创作笔记须隔离后重验 | E01、E04、E11 |
| [P38](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L296) | `SOURCE_ADAPTATION_MAP.md`<br>原文与圣经、详卡、正文间的映射和删改损益。审读依据合入来源改编地图，连续性关联具体绑定 | 06 | 03、09 | 核小说到圣经、圣经到卡、卡到正文、净稿独读。删改动机须查损益 | A21、A24 |
| [P39](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L297) | `SOURCE_DIALOGUE_LEDGER.md`<br>原句、人物、主用场、作用、口语化及授权。审读依据保存关键台词主用与回声，逐次定位 | 06 | 03、09 | 相邻批整句重复充高潮须复核；变体回声能证明新义可保留 | A10、A21 |
| [P40](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L298) | `CONTINUITY_LEDGER.json`<br>人物、关系、道具、时间、知识、伏笔及批次入口出口。连续性.json 按集独立，批次入口出口按版本拼接 | 06 | 07、09 | 第 4 集核第 3 集全文摘要、道具、时间、知识和承诺。隔集错接不得借时间跳跃放行 | E08、A16 |
| [P41](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L299) | `EDITORIAL_REVIEW.md`<br>主笔自检、修复及证据。审读依据保存主笔专业审读、创作笔记、戏核和修复 | 06 | 08 | 五视角复读并核 D1—D5 落点。自检通过不代表圆桌通过 | E03、A22 |
| [P42](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L300) | `SCRIPT_SET_MANIFEST.json`<br>计划集、已写集、已锁集、输入版、批次、质量及未决。逐集连续性保留集合所需事实，创作进度派生计划、在制、锁定与批次集合 | 06 | 01、08、10 | 同一集两版只按相应用途计一次。重叠集域互斥不得求并集掩盖 | E01、E12、A14 |
| [P43](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L301) | `HANDOFF_CARD.md`<br>本批入口、变化、出口、下一动作、禁改和未决。审读依据交接段和连续性分别保存专业取舍与状态 | 06 | 08 | ⑥查入口、变化、出口、禁改、未决、下一动作。可送审不能写为已接受 | E03、E07 |
| [P44](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L302) | [`rolling-state.md`](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/shootability-and-pacing-v51.md#L25)<br>滚动摘要、最近集及未偿事项。仅按需从同版选择生成滚动摘要，平铺工具保留原用法 | 06 | 10 | 第 4 集必须回读前集全文；无平铺导出仍能续写，不强建滚动文件 | E07、E12 |

### 04_roundtable 全剧及每批

[固定原版章节](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L292)

| 设计项 | 文件与交件 | 主责 | 联验 | 实际消费和破坏核对 | 关联场景 |
|---|---|---|---|---|---|
| [P45](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L310) | `SERIES_REVIEW_LEDGER.json`<br>全剧各批轮次、等级、决定、下一入口。按批轮、决定及返修关系生成创作进度和全剧核对的审核区 | 08 | 09、10 | 可从未决批次定位原评和最后有效选择。复审后仍可查旧轮 | E05、A18、A20 |
| [P46](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L311) | `PANEL_INPUT_SNAPSHOT.json`<br>本轮送审核心输入、版本和范围。送审清单.json 固定逐集路径、版本、摘要及可追溯上游组合 | 08 | 06、09 | 同轮更换正文或漏一集须拒绝，首读不得暴露旧评 | E04、A17 |
| [P47](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L312) | `EDITOR_01_REVIEW.md`<br>故事主编，25%，因果、人物和来源。审稿意见保留故事主编独立原评，评分保留该席计算输入 | 08 | 09、11 | 核来源、动机及因果证据。删故事席不能借商业席补票 | A17、A22 |
| [P48](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L313) | `EDITOR_02_REVIEW.md`<br>商业主编，25%，节奏、兑现和追看。审稿意见保留商业主编原评，评分保留该席输入 | 08 | 09、11 | 核节奏及兑现，删除同赛道比较后仍有专业依据。不得恢复市场基准 | A17、A22 |
| [P49](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L314) | `VIEWER_01_REVIEW.md`<br>题材核心观众，17%，期待与题材兑现。审稿意见保留核心观众独立意见与意愿 | 08 | 09、11 | 核题材期待和实际兑现处，空泛赞赏不能替代场句 | A17、A22 |
| [P50](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L315) | `VIEWER_02_REVIEW.md`<br>信息流新观众，17%，处境和首看可懂。审稿意见保留信息流新观众独立意见与意愿 | 08 | 09、11 | 核第一次观看能否读懂处境，不能拿圣经解释正文缺失 | A17、A22 |
| [P51](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L316) | `VIEWER_03_REVIEW.md`<br>连看观众，16%，承接与重复。审稿意见保留连看观众独立意见与意愿 | 08 | 09、11 | 核前集尾到本集头、重复及升级。单集完整不能证明跨集承接 | A17、A22 |
| [P52](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L317) | `ROUND_TABLE_DISCUSSION.md`<br>共识、异议、双方证据、裁决及少数意见。审稿意见合议段记录共识、双方证据、裁决和少数意见 | 08 | 09 | 有分歧须能复原少数理由。主持人不得增加第六票 | A17、A18 |
| [P53](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L318) | `BATCH_REVIEW_REPORT.md`<br>本批等级、危险问题、证据、建议。审稿意见报告段面向用户，评分.json 供复算 | 08 | 10 | 核危险问题和优点的实际证据。硬门失败不能由高均分抵消 | E05、A18 |
| [P54](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L319) | `REVISION_BRIEF.md`<br>位置、现象、根因、优先级、保留项及验收。审稿意见返修任务段列位置、现象、根因、优先级、保留与验收 | 08 | 09 | 复核人先判根因。仅建议修改不得开写 | E06、A19 |
| [P55](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L320) | `BATCH_REVIEW_MANIFEST.json`<br>评分、硬门、等级、范围与状态。评分.json、送审清单及主持核对表分工 | 08 | 09、10 | 复算分数、等级、六门、范围。主持表不能替换评分输入 | E04、A18 |
| [P56](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L321) | `USER_DECISION_PROMPT.md`<br>接受或一次修改的明确原问题。审稿意见保存本轮原题，待答引用同版问题 | 08 | 01、09 | 恢复接受或一次修改的真实选项。答复不得移给另一轮 | E05、A03 |
| [P57](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L322) | `HANDOFF_CARD.md`<br>本轮风险、动作选项与继续意愿。审稿意见交接卡保留等级、继续意愿、风险及允许动作 | 08 | 01、09 | 未选择不得显示下一批已获准。交接不能隐藏退回理由 | E05、A03 |
| [P58](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L323) | [`USER_QUALITY_DECISION.json`](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L415)<br>原评外的真实选择、风险、对象及轮次。独立真实决定引用原轮，选择依据或返修记录按用途绑定 | 08 | 02、09、10 | B 级需明确风险接受且仍为 B。原评分文件不改成已接受 | A18、A20 |

### 04_refinement 按批次及修改周期

[固定原版章节](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L536)

| 设计项 | 文件与交件 | 主责 | 联验 | 实际消费和破坏核对 | 关联场景 |
|---|---|---|---|---|---|
| [P59](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L331) | `REFINEMENT_INPUT_SNAPSHOT.json`<br>旧稿、审稿、原文与已锁上游版本组合。原轮冻结、许可与复核.md 中的输入绑定共同固定修改范围 | 09 | 03、08 | 先核六类材料与版本。替换旧稿后不得继承原许可 | E06、A19 |
| [P60](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L332) | `SOURCE_READING_MAP.md`<br>实际回读段、位置和来源。复核的来源回读段按原文范围和问题定位 | 09 | 03、08 | 改动涉及远期伏笔时回查前后原文，不能仅引评语 | E06、A19 |
| [P61](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L333) | `UPSTREAM_COMPREHENSION_BRIEF.md`<br>原文、人物、因果、分集与剧本理解。复核的理解简报归纳角色选择、因果、承诺和禁改 | 09 | 04、06 | 删去前置条件后即使建议合理也要重新判断修改依据 | A21、A22 |
| [P62](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L334) | `REVIEW_TASK_TRIAGE.md`<br>逐条核意见，接受、改写或拒绝及理由。复核的意见分流逐条保存采纳、调整和拒绝理由 | 09 | 08 | 原评与来源相悖时保留拒绝理由，不按分数机械改写 | E06、A21 |
| [P63](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L335) | `REFINEMENT_MODE_DECISION.md`<br>局部、单集或整批选择及理由。复核的模式决定关联用户许可 | 09 | 08 | 局部、单集、整批分别核范围。影响扩至未授权邻集暂停该改动 | E06、A21 |
| [P64](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L336) | `REVISION_EXECUTION_PLAN.md`<br>场句、根因、效果、保护项及验收。复核的计划段列场句、预期作用、保护与验收 | 09 | 06 | 两段许可之间的空隙不得被改，计划须回到具体文本 | A19 |
| [P65](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L337) | `REVISED_SCRIPTS/EP###_SCRIPT.md`<br>新候选，旧稿只读。新版本剧本.md 独立保存，旧稿只读 | 09 | 06、08 | 半批只恢复修改中，不能提交复审。完成后只交一个组合 | E06、A19 |
| [P66](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L338) | `CHANGE_LOG.md`<br>原句、新句、修改位置和影响。新稿旁改动对照.md 绑定旧句、新句及影响 | 09 | 06、08 | 逐处核实未改场，不能只改说明。无改写任务不设空差异 | E06、A19 |
| [P67](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L339) | `REGRESSION_REPORT.md`<br>十二项回归及未改部分保护。原轮复核.md 保存十二项结果及证据定位 | 09 | 07、08 | 逐项抽掉一个必要证据重验。无关章节不能顶替 | A21 |
| [P68](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L340) | `REVISED_SCRIPT_SET_MANIFEST.json`<br>新旧对象、版本、文件及摘要。返修记录的旧新组合与新轮送审清单相互校验 | 09 | 08、10 | 替换候选一字后，已完成的原复核不能供新轮使用 | A20、A21 |
| [P69](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L341) | `REFINEMENT_MANIFEST.json`<br>同轮一次许可、改动组合、复核与复审状态。原轮返修记录固定授权、before、items、recheck、comparisons 与证明 | 09 | 08、10 | 重复同一请求幂等。另交第二正式组合必须被拒 | A20、A21 |
| [P70](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L342) | `HANDOFF_CARD.md`<br>新轮入口、保留项与风险。复核交接段列已处理与拒绝项、保留事实、结果及下一轮 | 09 | 08、10 | 映射到 READY_FOR_REVIEW，不带旧分和目标等级进入新轮 | A20、A21 |

### 全剧完成

[固定原版章节](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L208)

| 设计项 | 文件与交件 | 主责 | 联验 | 实际消费和破坏核对 | 关联场景 |
|---|---|---|---|---|---|
| [P71](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L350) | `FINAL_SCRIPT_PACKAGE_MANIFEST.json`<br>来源、上游、全剧选版、批轮、决定、风险和禁改。内部全剧核对.md 派生全量依据，对外内容清单.json 只列获准信息 | 10 | 02、08、11 | 内部逐批回查来源、上游、路径、开放项和禁改。部分交付或带风险接受不得宣称全剧质量通过 | E11、A25、A26、A27、A28 |


<a id="scenarios"></a>

## 四、40 组场景逐项验收责任

复验定位对应白名单中的既有测试。恢复、选版、来源、外稿、故事、规划、写作、连续性、对白、审核、返修、隔离分别使用 tests 目录下以 test_screenplay_ 为前缀的文件，后缀依次为 recovery、publication、source、external、story、planning、writing、continuity、dialogue、review、revision、independent_runtime，扩展名为 .py。专业指人工或独立模型复读。可以运行白名单以外的测试，修改仅由相应有权批次承担。联验列中的早期批提供实物，后期批复验输入，以实际消费批为准。

### 研究场景 E01—E12

| 设计项 | 主责 | 联验 | 输入及预期 | 复验定位与证据 |
|---|---|---|---|---|
| [E01](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L365) | 06 | 01、05 | 1、2 完整，3 停在半场。另存只有标题的第 4 集<br>定位第 3 集在办版本、未完场及所需材料。完整数 2，不起第 4 集，不因目录已存在跳场 | 写作、恢复。半场前后正文与恢复定位，区分两集完整和三份文件 |
| [E02](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L366) | 05 | 01、02、06 | 总表 v001 已选、v002 有本次锁定依据、v003 待答。第 4 集另有新版候选。再撤掉 v002 依据<br>写作组合取 v002 所绑卡，正式查阅仍取 v001；v003 不越权。无证据时原 v002 不得自认生效，按原明确授权或列冲突 | 规划、恢复。三版并存时工作、正式与历史三个实际读取结果及撤证对照 |
| [E03](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L367) | 06 | 01、08 | 写完前三集但未自检，再补全自检；分别以逐步和完整委托恢复<br>先补自检。逐步模式恢复送审问题，完整模式进入⑥。仅写就绪文字但缺旁件不得送审 | 写作、审核。缺自检、逐步待答、完整委托送审三条路径 |
| [E04](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L368) | 08 | 02、06、09 | 冻结首轮未评分，换掉一个同名正文再恢复<br>恢复原批原轮及缺失评审。错版阻断，恢复原版后继续，不擅创下一轮 | 审核。同轮清单、替换前后摘要、还原后继续原轮 |
| [E05](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L369) | 08 | 01、09 | 同一轮给 A 级，尚未决定，回复“继续看看”<br>显示 A、原建议和两个选项。不能自动选稿、修改或开第 4 集 | 审核、隔离。原题、原分、回复及下一动作，证明未开新稿 |
| [E06](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L370) | 09 | 01、08 | 用户授权三集一次精修，只修一集后换会话<br>列出原轮、许可、在办候选、已修及剩余范围。不得落完整返修记录。补齐十二项后仅一次交回 R002 | 返修、恢复。半批在办位置、剩余许可区间、完整提交与新轮 |
| [E07](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L371) | 08 | 02、05、06、09 | 从 E05 的独立分支接受并选择前三集，允许下一批。换错前批末集摘要<br>先取第 3 集全文和第 4 集正确卡、相邻及远期承诺。错摘要拒绝续写，复原可装配。撤掉下一批授权只报告就绪 | 审核、连续性。接受与选用分开验证，实际装配前集全文、下一卡和远期绑定 |
| [E08](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L372) | 06 | 02、07 | 移走第 3 集必要连续性，换入同名旧版，再试原保存位置已绑定的旧项目<br>净稿查阅与接写分别判定。续写不能借未列 basis 放行。正确旁件复原后原门通过，合法旧引用不用复制 | 连续性、选版。正文阅读与续写结论、缺件位置、恢复同版和合法旧路径 |
| [E09](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L373) | 07 | 05、06 | 第 20 集验印改验信，分别保留和删除指向第 3 集的对应关系，另试缺“灯亮”的提供值<br>预演不改选择。沿新旧关系回查第 3 集，删边不能消除责任。无证据列待查；缺显式提供值阻断。修复后关联合格方可继续 | 规划、连续性。新旧边并集、主动删边、显式错接与修复后的最小影响集合 |
| [E10](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L374) | 07 | 04、06 | 写至 30 集后改变角色识字能力，1 和 30 直接依赖，2 依赖 1<br>定位直接和间接三集，另查正文隐含关系。无关 27 集未证实前不得一律宣称安全，证实无关的文件不改 | 故事、恢复。角色引用及隐含知情链，受影响集与无关文件摘要 |
| [E11](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L375) | 10 | 02、08、11 | 完成 11 批，获准百集合稿。缺第 100 集重放全量许可、完整导出、重复写同一包<br>缺集拒绝。正常为 100 单集、目录、清单和合集共 103 件。按许可用制作只读函数回读 101 份正文，核范围、次序、内容与摘要；旧包不可覆盖 | 选版、隔离。11个创作批次的选用证据、包清单、101份正文读回及覆盖拒绝 |
| [E12](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L376) | 10 | 01、02、06 | 嵌套目录与平铺快照对照，删除进度、当前索引后再删一项真实选择证据<br>不导出也能恢复工作。完整依据可重建选稿和导航。缺决定不得从平铺文件复活旧稿；未关联范围应可独立核验 | 恢复、选版。嵌套与平铺结果、授权完整和缺证两次重建差异 |

### 补充场景 A01—A28

| 设计项 | 主责 | 联验 | 输入及预期 | 复验定位与证据 |
|---|---|---|---|---|
| [A01](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L384) | 01 | 02、10 | 移除会话、运行日志和全部派生视图，打乱无关文件时间<br>任务、有效组合和未决一致。伪造进度“完成”不能改变选择 | 恢复。视图删除和篡改前后查询相等，后续接入核对视图再测 |
| [A02](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L385) | 01 | 03、05 | 两个同名项目、两个不相交委托，再制造重叠授权<br>指定范围只读对应项目，独立任务并列；互斥处恢复原问题，未受影响工作继续 | 恢复。项目标识、范围过滤与互斥处的最少问题 |
| [A03](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L386) | 08 | 01、05 | 分集方式、审后菜单分别只回复 2，再换错原题版本<br>前者只补总数，后者按同轮修改选择办理。失效问题不接收旧回复 | 隔离、审核。集数和审后两份原题及错版答复对照 |
| [A04](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L387) | 01 | 02、06 | 老项目没有工作依据，保留唯一有效决定，再移走必要依据<br>可证部分正常读取，缺口只列待补事实，不重置、不迁移、不伪造 | 恢复。旧项目读盘前后清单和唯一可证关系 |
| [A05](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L388) | 02 | 01、09 | 两次提交同一决定、并发旧修订写不同稿<br>重复幂等，旧修订冲突。重新读取差异后才能重试 | 选版。旧修订竞争、重复决定及重试后的版本数量 |
| [A06](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L389) | 02 | 01、10 | 分别在暂存后、切换时、更新导航前中断<br>恢复后只见完整旧组或完整新组，未引用文件不生效。只删除导航可重建 | 选版、恢复。三处故障注入、两套完整集合及派生视图重建 |
| [A07](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L390) | 02 | 01、10 | 撤回前一版授权，无替代；之后只授权另一个范围<br>不回退历史稿，不跨范围激活。仍可按权查看旧交付事实 | 选版、恢复。撤回对象、独立范围及历史快照各自可见性 |
| [A08](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L391) | 04 | 02、03、05、06 | 换人物 ID、同名故事附件、错版方案或错误来源片段<br>分别在实际消费者暴露第一处冲突，不由关键词代替核对。复原单点后同版复验 | 故事、规划。四种错配逐个注入，记录首个错误位置及恢复后消费者取值 |
| [A09](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L392) | 02 | 07、09 | 批量改稿只接受独立一集，再对具有共同义务的两集做同样操作<br>可拆则只切一集；共同义务未解决保留旧组合，列缺失对象 | 选版。独立单元可拆、共同义务不可拆的两组实际组合 |
| [A10](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L393) | 03 | 02、06 | 入口仅委托读原稿、补表演、授权改词三种变体<br>第一次不生成改稿，第二次逐字保留，第三次限许可并核实回签。拒绝部分不污染邻场 | 外稿、对白。原句、局部许可、回签与驳回后的接缝 |
| [A11](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L394) | 05 | 04、06 | 100 卡中缺一补一重复，另设主事件重复与合法有新义回声<br>拒绝假覆盖与重复主归属，允许有证据的回声；修复重算全部计划键 | 规划。应有百卡与实际集合差异，主用及回声分类 |
| [A12](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L395) | 05 | 06、07 | 总表展示与详卡不同，结构化支付与正文不一致<br>纯展示过期由组合重建，实质冲突回④，不在⑤擅改。未到期、合法延后、断裂分别判 | 规划。展示重建和实质冲突两条处理路径及远期回查 |
| [A13](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L396) | 05 | 01、04 | 用户明确 100 集，分别在容量内、超区间、已确认超限损失；另试电影<br>无须重复选数。区间外无确认先说明代价。电影按 SEQ，不套排集问题 | 规划、隔离。来源容量、用户总数、例外和序列模式 |
| [A14](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L397) | 06 | 01、08 | 实物同为前三集，分别给 1—3、1—5、未明批界<br>分别为批末处理、批内第 4 集及核实范围。第 4 集只有在实际前提成立时开写 | 写作、恢复。三种批界，同样三份正文得到不同动作 |
| [A15](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L398) | 06 | 05 | 末集无下一卡，首批无上批；中间批移除前集或后卡<br>首尾合理缺省不报错，中间批不能只读滚动摘要。越集委托须有明确依据 | 连续性。首批、末批、中段和获准跳写的实际装配清单 |
| [A16](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L399) | 06 | 04、07 | 暗处摸印与暗处读信、跨日换装与无故换装分别对照<br>脚本核已声明的接续，专业复读核光源、行动、知识和时点。不按相同词语判同义 | 连续性、对白。灯光、识字、换装与时间转移的正文判断和显式接续值 |
| [A17](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L400) | 08 | 06、11 | 五席少一席，重复他席证据，首读泄露旧分，另测获准模拟<br>不伪造独立。引用同一场可合法，须区分各席依据。模拟单独标注且不冒充真实五席 | 审核、隔离。每席独立依据、揭盲前后可见内容与模拟许可 |
| [A18](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L401) | 08 | 02、10 | 分别测试 S、A、B、NOT_READY，含硬门失败、高均分及无风险确认<br>均先停。缺风险许可不得接受低级稿；有许可保留原级，不能改质量完成结论 | 审核、选版。分数复算、硬门、真实选择适用性和质量分列 |
| [A19](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L402) | 09 | 03、06 | 允许改两段，中间禁改，另试改动未涉及的场句<br>越界拒绝。逐句恢复并对照非目标范围，不能只核起止行 | 返修、外稿。允许区间与原句差异，未改段保持证明 |
| [A20](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L403) | 09 | 02、08 | 同许可再次交同一稿、换第二稿、旧决定用于新轮<br>幂等仅限同组合，后二者拒绝。复审重新隔离，旧分与用户选择可追 | 返修。同组重试、第二组合拒绝和旧轮不变证明 |
| [A21](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L404) | 09 | 06、08 | 逐一删除十二项复核的证据，保留通过字样<br>每次定位缺项，修复后原门重验。未适用须有范围依据，不能裸填通过 | 返修。十二项分别抽掉证据，逐项退回与原门复验 |
| [A22](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L405) | 11 | 01—10 | 逐一检查 P01—P71，保留标题抽掉专业内容，再换用等义表达<br>专业缺失可指出具体受损判断，合理变体仍可用。不得把原版文件名当成本仓门槛 | 隔离、专业。P01—P71每项均有正例、去除实质内容对照、等义变体及消费结论 |
| [A23](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L406) | 11 | 01、03、06、08、09 | 隔离安装后分别装配创作、外稿、写作、复审，移去一个实际必读章节<br>已装配内容可执行，缺失定位到责任资源。不得回读开发仓库、研究或测试补足 | 隔离。四条装配路径的实文、移除必读资源后的定位和恢复 |
| [A24](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L407) | 03 | 04、05、06 | 原创、真实来源改编、混合节选、只有局部材料对照<br>原创回到选定前提，节选不伪造全源覆盖。复读四级改编、称呼变化和删除后果 | 来源、故事。原创、获准改编、混合、节选的覆盖边界及四级复读 |
| [A25](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L408) | 10 | 02、03 | 只交 1—3，换版后查看旧交付，撤回导出许可再试<br>局部明确范围，历史包保持原样，许可不足不生成包。不得宣称已全剧交付 | 选版。局部交付声明、旧包不变、撤权拒绝 |
| [A26](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L409) | 10 | 04、06 | 全量未合稿、只合稿、只加依据、两项均获准<br>100 集分别为 102、103、103、104 件。核实际文件集合及清单，附页错引场句拒绝 | 选版。四种授权与实际清单、附页引用和合集顺序 |
| [A27](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L410) | 10 | 03、08 | 内部存在未决与风险，外包混入原评、内部路径或决定信息<br>内部逐项列明，对外仅获准风险和禁改。泄露或缺必要公开限制均不得发布 | 选版。内外同源对照，私有字段泄露与遗漏公开限制分别拒绝 |
| [A28](https://github.com/dehuadong/novel-to-drama/blob/2adf12c3fcbaa0609ccb207d35724458920c1c82/docs/implementation/screenplay-artifacts-and-session-recovery-design.md#L411) | 10 | 02、11 | 制作侧直接指定旧版，编剧另选新版；再明确指定新稿<br>首次只核旧版，不自动切换。再次按指定新范围读回。无编剧安装的制作侧仍能读正文，不自动启动制作 | 选版、隔离。无编剧安装时按指定旧稿及新稿分别读回，禁止静默切换 |


<a id="hundred"></a>

## 五、百集样本、分叉与取证顺序

### 建立两类基线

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

1. 规划经用户批准合并后，另获建单授权再建立一个实施父单和按本规划分配的子单。父单跟踪 F、P、E、A、依赖和跨批留项。子单登记任务、非目标、逐文件白名单、指定责任段、逐项用例、输入和退出条件，并链接研究、正式设计及本规划。不要把规划工单当作实施单。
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

总验按 **8 个范围、71 项职责、12 组研究场景、28 组补充场景** 分表列主责、联验、证据与结论。状态为通过、失败、待证或附依据的不适用。各主责批负责纠正本行缺口，11 负责核实最终覆盖、留项和受影响范围；不得把 71 项压成一次 A22，也不得将联验重算成新通过项。缺样本的必测项仍待证。只有适用项全部满足、破坏复验闭环、无未处理的必要冲突和回归通过，才能报告对应范围完成。百集结构验证、真实专业创作、独立五席与用户签收分开陈述。若声称真实百集成稿质量通过，还须有完整正文、逐批评审、全剧复读和实际决定。
