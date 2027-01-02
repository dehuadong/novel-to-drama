# 编剧写到第几集，下一步做什么

**编剧成果落盘、阶段版本管理、上下游交接与跨会话恢复专项研究 · [工单 #1291](https://github.com/dehuadong/novel-to-drama/issues/1291)**

> 若新会话只知道项目位置和“继续”，现有工具能复核已经选用的剧本，却不能单靠选稿结果判断应续写、送审、等待还是返修。百集样本中，第 3 集写到一半和首批已出 A 级等待决定，恢复结果逐项相同。把第 4 集当成默认任务，会越过至少一种真实停点。

[研究结论](#findings) · [六阶段取稿](#versions) · [百集实测](#experiment) · [原版逐件对照](#inventory) · [交付边界](#export) · [下一步判断](#options) · [复现实验](#replay)

### 研究依据和限制

- 本仓基线 [7afd84eb](https://github.com/dehuadong/novel-to-drama/tree/7afd84eb119d15c0f81acc453c891a39c615934e)，[仓库规范](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/AGENTS.md#L65-L89)、[七维框架](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/docs/standards/skill-system-comprehensive-audit-framework.md)、[原迁移研究](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/docs/research/screenplay-engine-replacement-audit.md#outputs)、[正式设计](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/docs/implementation/screenplay-engine-replacement-design.md#L872-L896)。[上一批 #1290](https://github.com/dehuadong/novel-to-drama/pull/1290) 已合并，[#1289](https://github.com/dehuadong/novel-to-drama/issues/1289) 已关闭。两个市场比较章节及专属输出不再纳入迁移缺口，保留禁止预测播放表现的边界。
- 取 [老李漫剧固定镜像 9dcdc528](https://github.com/dehuadong/manju-laoli-skill/tree/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine) 的 sd-script-engine，沿用迁移时的基准。[原作者发布线](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/tree/f31e76a5995bb90893a93c06766ae005ce433a0c) 仅供溯源。本次逐件对照原版定义，未运行原版创作流程，不把文档中的“应有”当作实机结果。
- 研究一条完整创作链和外稿分支。用户要求识别阶段输入、版本及续作任务。本仓此前决定保留独立编剧入口和制作入口，按实物恢复，不恢复旧 P0—P9。100 集、前三集一批和下列剧情均为实验条件。本文没有更改运行约定或指定新文件名。
- 证据分为原版条款、本仓条款、脚本读写、隔离实测、专业推演。表内“合入”只证明有承载位置。对未跑过的真实长篇创作、独立五席、语义等价、正式制作、真实用户签收不作通过结论。没有查改作品正本。

<a id="findings"></a>

## 一、八项判断

| 项目 | 已有依据 | 最早出现的缺口与影响 | 研究判断 |
|---|---|---|---|
| F1 项目状态 | 七态、未答问题和阶段确认已有定义 | 进度变化未必改变选版集合，同一次恢复有多种合法下一步 | 高。先找未完决定、批次和实物，不能从最后文件推任务 |
| F2 工作版本 | 已选版有路径、摘要、决定及撤回，未选稿可独立存在 | 阶段允许采用与正式选版可以发生在不同时间，候选中的版本号无法证明授权 | 高。需要按用途追到具体版本和适用决定 |
| F3 上下游 | 分集绑定、材料范围、直接依赖和接续事实均有规则 | 选版只复制目标主文。旁件未被引用时，正文读取成功仍不足以让下批开写 | 高。复验必须带齐本任务必要的同版依据 |
| F4 百集规划 | 总表、结构化事件分配、逐集方案可分开保存 | 总表也含逐集卡，单集独立选版后两者有分叉可能。远期回收须反查埋点 | 高。先验证 100 个应有对象和对应关系，不能用现有数量证明覆盖 |
| F5 在制与接续 | 连续性已定义剧本集合、批次、计划、已写、锁定及出口 | 多集各自保存集合时，缺统一定位和冲突判定。平铺工具看不到嵌套分集 | 高。恢复时应能区分半场、批中、批末和待决定 |
| F6 审核与返修 | 冻结、评分、风险、一次授权及复核各有实物 | 全剧按批轮合读，但选版恢复未枚举尚未完成的轮次。批次接受和最高质量完成条件有歧义 | 高。保留原评及少数意见，先解决未答问题 |
| F7 专业产物 | 文件合并已有明确章节和模板 | 目录映射未证明后续使用者拿到足额信息。尤其是称呼时点、长线义务、每席独立证据 | 高。按下文每行回源，缺证据保留为待验 |
| F8 最终交付 | 分集、合集和可选依据可独立导出 | 内部全剧完成核对与对外内容清单的覆盖范围不同，缺少可直接查阅的整体核对结果 | 中。保留内外隔离，禁止把私有决定塞入外包 |

严重度按误写、误选和越权的后果评估。F1—F3 是后续判断共同前提，F4—F6 可用同一对象和批次交叉验证，F7 贯穿各层，F8 依赖有效选稿。这里没有拆实施工单。

<a id="versions"></a>

## 二、一个阶段应读哪一版

先看[六阶段工作门](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/references/six-stage-pipeline.md#L17-L46)、[逐步与完整执行](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/references/six-stage-pipeline.md#L57-L94)、[选稿和恢复](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/references/delivery.md#L3-L48)。下文路径从项目根下的 **剧本创作/** 起算。

**取稿的第一步是确认用途。** 改稿读指定候选，进入下游读获准锁定的工作依据，审稿读本轮冻结正文，正式使用读有效选择，回看历史交付读该次快照。五者允许指向同一份内容，权限不能相互推出。

| 环节 | 取什么，怎样定位 | 进入条件、版本冲突和退回 |
|---|---|---|
| 受理与① | 用户指定范围、来源/材料说明.md、材料索引.json，回到只读原件、原文片段或已选原创前提 | 同名异稿按范围、修订和内容核实。材料部分覆盖只报告实际边界。模式未定不产正式人物 |
| ② | 从①人物、对手、关系证据回到已提供的原文，结合受众和视觉硬约束 | 覆盖不足只出部分草稿。冲突保留两说，不锁定缺证据的终局。人物正文与索引身份不符退② |
| ③ | ①已核来源、②同版人物设定及人物索引，带角色 ID、成长和关系边界 | IP 版本进入故事因果与弧线。人物能否识字影响证据取得方式，不能靠后续台词静默补设定 |
| ④ | ①范围有效，直接读取锁定②③的人物、圣经、因果、改编和容量，核定集数方式 | 逐步模式等待选择，自定义只有“2”缺数时只问总数。超容量先核损失与授权。总表、事件主归属、详卡和兑现集不一致退④ |
| ⑤ | ①—④同版，首批建立写作策略。读本批原文与邻段、详卡、相邻承诺、远期关联卡、前批末集全文与交接 | 批内已写部分可继续加工，不能冒充上批已接受出口。写前 D1—D5、十道工序、25 项、口语及可拍性复核。仅达到可送审，不授予下一批 |
| ⑥ | 评审/批次/B0001/R001/送审清单.json 绑定候选，完整连号，审读后按本轮正文和上游回源 | 同版隔离首读，分歧与硬门保留。任何等级停在 AWAITING_USER_DECISION。模拟例外仅同版获准后适用 |
| 返修与复审 | 绑定本轮选择、旧组合、许可区间。先读原文、人物、故事、规划和正文，最后读意见 | 修改另建候选和对照，十二项复核，新轮冷读。旧意见和旧授权不能替代新轮决定 |
| 外稿 | 原件、授权范围、保护项、审读稿、回签差异 | 只评估可止步。只补表演不动台词。原样采用可引用原件，不能虚构前四阶段。局部驳回重查相邻承接 |
| 使用与导出 | 定稿/当前.json 及查阅.md 定位有效选择，选择依据.json 支持恢复，交付/F0001 固定范围 | 选择与导出分别核验。撤回后没有替代即无有效稿，不能用旧包回填 |

### 为什么“都读定稿”会失效

逐步模式逐阶段等同版确认。完整委托在授权范围内可凭实物、自检确定①—④工作依据，无须虚构四次确认。阶段锁定不自动改变选稿索引。若 v001 已选，v002 经阶段授权锁作本次写作依据，v003 仍在改，写作取有证据的 v002，查旧交付仍取包内版本。若只有文件名或自述“已锁”，不能认定 v002 生效。已有选择与新工作决定范围冲突时先查替代关系，不得自行覆盖。

### 换会话时找第 4 集的实际次序

1. 确认项目、创作模式、委托集域、最近未答原话及其版本。检查 B0001 是 1—3 还是 1—5。前者可能要审稿，后者可能只是批中停笔。不能把“继续”解释为接受。
2. 先查定稿/查阅.md 与当前.json 的“角色、故事、分集规划、写作、EP0003、EP0004/方案”等已选对象。方案和正文是不同键。确认条目没有 pending，沿 file、basis、uses、决定回查。未被选入的工作依据继续从对应阶段实物和授权定位。
3. 全剧/分集规划/版本/分集总表.md 查计划总数、锁定交接和禁改。事件分配.json 查主事件归属及兑现。分集/EP0004/方案/版本/分集方案.md 查目标、反制、换策、兑现、情绪、时序和角色呈现。路径前缀按实际选定对象取草稿或定稿。核第 3、5 集及远期回收，不默认三份同号版本相同。
4. 第 3 集若已获准承接，回读完整剧本、同版审读依据和连续性，核 script_sha256、出口与第 4 集入口。对照人物知情、称呼、伤势、衣物、位置、道具、时间、未偿承诺和下一动作。不能用摘要代替全文。
5. 第 3 集若未结束，查对应候选、最后完整场、缺口、自检、送审轮、评分及决定。缺前提先沿同版实物补查，互斥且无法判明才列最少待决项。未授权第 4 集则止于恢复说明。

这是一条人工核对路线。脚本的 [resume](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/scripts/screenplay.py#L278-L302) 要调用者提供定位与修订，[previous](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/scripts/screenplay.py#L443-L482) 要给前集和摘要，[resolve / recover](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/scripts/screenplay.py#L966-L998) 分别取指定键或已选集合。不能把三个操作描述成自动发现当前任务的命令。

<a id="experiment"></a>

## 三、百集实验与反例

本次以 32 份本地文件对照固定 main 的 GitHub blob，覆盖入口、全部编剧资源和脚本、编剧测试、规范及设计，摘要一致。单独复制技能包到临时项目，项目调用走 Python 隔离进程，测试工具只生成合成输入。[试验程序](#replay)可复跑。未向受测脚本提供会话历史。进程重启能验证读盘边界，不能证明不同模型会给出相同专业意见。

样本有 100 份方案、一份总表、一份人物对象，百张方案在草稿区尚未选用时恢复为 0 项，连同总表、人物选用后初始有效项为 **102**。第 3 集埋旧印，第 20 集验印。合成正文仅几行，模拟证据用 [reviewed](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/tests/test_screenplay_revision.py#L25-L36) 生成。测试选择、意见、分数全为夹具，未执行真实创作和质量签收。状态标签是实验条件，缺少完整创作要件的样本刻意用来检查脚本能否分辨，不能当作一个合格剧本包。

| 编号与风险 | 输入和对照 | 实际观察 | 业务解释及正确停点 |
|---|---|---|---|
| E01 F1、F5 | 头两集完整，第 3 集截断在首行附近 | recover 与未写作时的整个返回对象相等 | 先看最后完整场和未覆盖内容。不能报已写三集 |
| E02 F2、F4 | 第 4 集 v001 已选，v002 候选。总表 v001 已选，另存自述已锁 v002 和待答 v003 | resolve 取 v001 总表及第 4 集 v001，未晋升候选 | 正式选稿正确。此例没有真实 v002 锁定证明，仅测未选实物不会改当前稿。若另有工作决定，需在该决定范围回查 |
| E03 F1、F5 | 补齐三集，写可送审标志与部分连续性，无冻结清单 | recover 仍为初始结果，指定选稿读取 EP0003 被拒 | 必须复验自检和批次范围。逐步模式等待同版送审确认，完整模式满足条件才交⑥ |
| E04 F6 | 冻结 B0001/R001，尚无评分 | 已生成清单，recover 未变 | 已送审和已出结论应能区分，不能重建空白轮或取更新草稿 |
| E05 F6 | 添加本轮合成原评及评分，按轮 check | A、AWAITING_USER_DECISION。recover 与 E01—04 仍完全相同 | 按轮有答案，全局选稿结果不含待答。高分不许可第 4 集 |
| E06 F5、F6 | 从待决定快照分支。三集获模拟精修许可，仅产一集候选 | recover 未变。revise 拒绝“授权与批次不符”，未落正式返修记录 | 保护整批有效。拒绝提交没有给出已修行及剩余场次，续修须回原轮、范围、差异与现有候选 |
| E07 F2、F3 | 回到未分叉快照，另走合成接受三集，取第 3 集和 EP0004/方案 | 105 项，取到第 3 集全文和第 4 集已选方案。显式指定第 4 集并给前集路径和正确摘要，装配返回完整第 3 集，换错摘要被拒。单独装配写作任务有 write、dialogue、shootability | 证明按键检索和方法装配。独立写作调用不能证明自动装配第 4 集全部上游 |
| E08 F3、F7 | 第 3 集有同目录连续性文件但未列为 basis。选用后移走该文件再恢复 | 定稿该版本目录仅剧本.md。旁件缺失仍能取同一正文 | 正文阅读可成立，下批连续性尚未证明。已绑定 basis 则逐件验摘要，不能把缺件视为普遍放行 |
| E09 F4、F5 | 第 20 集改验信，第 3 集通过 uses 引用第 20 集方案。再试同时去掉该边，另试要求未提供的“灯亮”入口 | 前者待核 EP0003，去边后 pending 为空，显式 requires 缺提供值返回 FAIL | 分析依赖声明，无法据此证明没有暗含伏笔。去边为预演，没有发布变更。换验信须回读旧印的延续与替代回收 |
| E10 F3、F4 | 选至 30 集，角色“不识字”改“识字”。1、30 直接引用角色，2 引用 1 | 待核 1、2、30，父项分别为角色、1、角色 | 传播有效。其他 27 集仅在已登记关系上未命中，仍需查读信、代读和隐瞒等剧情依据 |
| E11 F8 | 11 批覆盖 1—100，先少选末集复用全量许可，再完整合稿，再试同号覆盖 | 少选被拒，完整导出 103 件，覆盖被拒。100 份和合集经制作端 read_script 读回，逐集与源摘要相符 | 证明授权集合、快照及函数级只读互通。未初始化制作项目、未启动 P12，未检验导演对剧情的专业理解 |
| E12 F1、F5 | 对定稿/分集和交付平铺目录执行 find_episodes，再删当前索引 | 分别发现 0 和 100 集。凭选择依据恢复 202 项，再取齐 100 集 | 选择恢复有效，滚动脚本受输入布局限制。不能为了续写强迫导出或把快照当现行稿 |

**不能由实验推出的结论。** E01—06 期间磁盘文件发生变化，相同的是 recover 返回。Agent 仍能按已知路径检查草稿和评审。E09 去边同时更新被测项，未验证直接删边后发布。E11 在合成数据中没有完整故事圣经、正式写作策略和全剧专业复读，说明操作成功不能替代全剧验收。E12 删除的是可重建索引，未删除选择证据。

### 同一场景还需要哪些判断

| 变体 | 人工对照依据和允许动作 | 现有可复验点 |
|---|---|---|
| 写到三集，原批是 1—5 | 先查批号、原委托和交接，若确为批中且自检条件具备，可继续第 4 集；同样三份稿若为 1—3 则核本批审核 | [前集、后卡与状态测试](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/tests/test_screenplay_continuity.py#L157-L215)。本次没有实写第 4 集 |
| 第 3 集最后一场灯灭，下一集直接看清封印 | 同夜无光时，触到凸印与看清字是两种知情。补灯、换时空或仅凭触觉辨形各需正文证据。不能因出现同一道具判定连续 | E09 可核登记的值。是否能辨字由场面、行动、知识共同决定 |
| 第 20 集支付挪至 21，先前第 3 集只承诺“日后揭开” | 若只改变回收集次，重查规划和等待区间。若原句指定某日且 21 已越期，回第 3 集。无须默认重写所有中间集 | [事实与选稿两种影响算法](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/scripts/screenplay.py#L321-L335)及[按选版关系核对](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/scripts/screenplay.py#L742-L779)。语义例为推演 |
| 只剩“2”，前一次有两个不同菜单 | 查原话位置、版本与问项。集数选项的 2 等总数；审后选择的 2 绑定本轮返修。无法消歧时停在该决定 | [待答复原测试](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/tests/test_screenplay_independent_runtime.py#L80-L106)检查指定原件，不证明能发现未知菜单 |
| 复核通过后新候选再被改过 | 复核关联旧摘要，不能沿用。回查原句、改动范围、复核和新冻结轮。拒绝建议仍保留理由 | [一次许可及回归](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/tests/test_screenplay_revision.py#L55-L151)、[同版复审](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/scripts/screenplay.py#L661-L729) |
| 已选稿撤回或依据丢失 | 只重建证据仍成立的选择，缺决定不复活旧包，其他集的独立证据继续保留 | [恢复反例](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/tests/test_screenplay_recovery.py#L66-L158) |

### 原有规范内部需要澄清的三处

1. [剧本集合记录](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/references/script-writing.md#L255-L259)已经列 planned_episode_ids、drafted_episode_ids、locked_episode_ids、batches、episodes 和 input_versions。下游还要按集回读连续性。**问题在于多个版本各自覆盖一段时，由谁定位当前那组记录。** [定稿索引写入](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/scripts/screenplay.py#L730-L740)把同一选择状态写到当前和选择依据两份文件，查阅仅列已选键、版本、回查或路径，不汇总未选进度。
2. [主笔质量门](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/references/script-writing.md#L290-L350)有全剧 COMPLETE 和全批 S/A 条件，[圆桌规则](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/references/roundtable.md#L170-L172)又允许 B 或 NOT_READY 由用户明确接受风险。[实际选版](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/scripts/screenplay.py#L794-L808)支持保留低等级接受。必须区分“用户准许继续”和“满足全剧最高质量完成条件”。不能升分或把已接受批次重置为未决定。主笔提及交给资产阶段也不构成制作授权。
3. [主笔长剧复读](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/references/script-writing.md#L513-L524)要求全部分集卡，[总流程](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/references/six-stage-pipeline.md#L126-L136)聚焦本批、相邻和远期相关卡。两者不能静默缩成只读本集。需明确全剧通读的时点、版本变化后的重读责任以及当批取用范围。E07 的单卡解析没有证明全量要求满足。

<a id="inventory"></a>

## 四、固定原版逐件对照

共 71 项文件职责。按生产阶段计同名交接卡，按模板计重复集和批次，包含两个全剧档案引用、可选滚动文件、条件分支及选择后记录。不能按 71 件向每个项目索要文件。逐项查看 [交付归属](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/references/delivery.md#L5-L33) 以及各组专篇。独立文件对应、合入、拆分与分散说明存放形式，最后一列指出核对要点，非逐项实测通过。原版源登记另见[登记条款](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/source-registration.md#L9-L40)，首集策略见[原文](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L169)，净稿见[原版正文模板](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L281)。

### 项目根、00_source 与跨阶段引用

[固定原版](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L144) · [本仓承载](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/references/source-development.md#L54)

| 序 | 原版文件 | 应保留的内容 | 本仓落点及使用者 | 判断和反查办法 |
|---|---|---|---|---|
| 1 | `PROJECT_MANIFEST.md` | 项目身份、目标与范围 | 材料说明.md 加已采用依据，受理时读 | 合入。重名项目不能串用授权 |
| 2 | `SCRIPT_PIPELINE_STATE.json` | 七态、停点及变更影响 | 六阶段流程与决定，当前索引只管选用 | 分散。E01—06 无法据选稿还原，优先查同版待答 |
| 3 | `00_source/SOURCE_MANIFEST.json` | 原件位置、分块、读取、证据及合并 | 来源/材料索引.json，②③回源 | 对应。未覆盖章节不允许锁人物终局 |
| 4 | [`全剧管理/创作档案/创作索引.md`](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L3) | 世界、人物依据、时代地域、必现和禁用 | 来源、圣经、人物及可选创作依据 | 拆分。原版跨包入口，不能强迫本仓制作读取编剧内档 |
| 5 | [`全剧管理/创作档案/因果与称呼.md`](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L24) | 集、关系、前态、触发后果、后态、实称、禁称或认知 | 人物关系、对白称呼台账、连续性和已写场句 | 分散。需按关系变化时点反查，称谓一致不代表知情正确 |

### 01_polished 外稿条件分支

[固定原版](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/external-script-polish.md#L83) · [本仓承载](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/references/external-script.md#L108)

| 序 | 原版文件 | 应保留的内容 | 本仓落点及使用者 | 判断和反查办法 |
|---|---|---|---|---|
| 6 | [`导演审读稿.md`](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L21) | 自然估时、逐场时间、对白差异与保护 | 外稿审读候选及审读依据，回签前待选 | 适配。无指定时长不升为统一硬阈值，未签不覆盖 |
| 7 | `POLISH_FINDINGS.md` | 发现台词、事件、人物问题 | 评审/来稿/范围/版本/来稿评估.md | 对应。只报告，不能越权修故事 |
| 8 | `POLISHED_SCRIPT.md` | 保留原场序和受保护对白，补演法 | 草稿/分集/集号/正文/版本/剧本.md，回签后采用 | 对应。逐字核原句，部分驳回重验邻场 |
| 9 | `POLISH_CONFIRM_CARD.md` | 每项补法、影响及接受或驳回 | 同版审读依据.md 和用户决定 | 合入。改稿许可不等于接受结果 |

### 01_ip 人物

[固定原版](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L401) · [本仓承载](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/references/character-development.md#L384)

| 序 | 原版文件 | 应保留的内容 | 本仓落点及使用者 | 判断和反查办法 |
|---|---|---|---|---|
| 10 | `01_IP_BIBLE.md` | 受众、角色层级、人物灵魂、喜爱路径、关系与成长 | 人物设定.md，③以人物选择推情节 | 合入。换主角仍不影响行动时回人物 |
| 11 | `IP_CANON_MANIFEST.json` | 角色 ID、来源、记忆点、声音、成长、质量与禁漂移 | 人物索引.json，③—⑤按版本继承 | 对应。正文与索引相斥先退② |
| 12 | `VISUAL_IDENTITY_BIBLE.md` | 轮廓、材质、固定符号、长期造型和表情动作 | 人物设定的视觉身份及人物索引 | 合入。区分基础身份和临时换装，不据此直接造资产 |
| 13 | `STYLE_PROFILE.md` | 主备风格、禁选、形态、画幅及成本取舍 | 人物设定的风格选择，给用户及作者 | 合入。真人形态与备选风格分开解释 |
| 14 | `IP_PRESENTATION_PACKAGE.md` | 一句话灵魂、卖点、识别、展示、提示与长线提案 | 人物设定用户审阅段 | 合入。须让读者能评选择，概念描述不代表制作交付 |
| 15 | `HANDOFF_CARD.md` | 角色版本、补足、覆盖、开放项及不可改项 | 人物交接段，③取 character_id 与 ip_version | 合入。缺角色出处不得把推断写成事实 |

### 02_story 全剧

[固定原版](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L658) · [本仓承载](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/references/story-bible.md#L249)

| 序 | 原版文件 | 应保留的内容 | 本仓落点及使用者 | 判断和反查办法 |
|---|---|---|---|---|
| 16 | `02_STORY_BIBLE.md` | 十三部分总纲，从来源、受众到弧线、承诺与边界 | 全剧圣经.md，④查大弧 | 对应。不能只有梗概，须能指出转折代价 |
| 17 | `ORIGINAL_CREATIVE_DNA.md` | 前提、机制、欲望、情绪及长线动力 | 圣经原创核心与因果依据 | 合入。改机制后要复核后续冲突为何成立 |
| 18 | `CHARACTER_STORY_BIOS.md` | 核心与功能小传、人物经历 | 圣经小传引用已锁人物 | 合入。故事弧变动检查人物版本 |
| 19 | `WORLDVIEW_VALUE_BIBLE.md` | 世界秩序、阵营资源、价值对立和规则代价 | 圣经世界价值与因果依据 | 合入。例外必须交代来源或代价 |
| 20 | `ADAPTATION_BLUEPRINT.md` | 保留、压缩、合并、可视化、候选重排、延后、禁改 | 改编与容量.md 加因果依据，④据此分派 | 合入。候选重排不等于授权改因果 |
| 21 | `SERIES_CAPACITY_REPORT.md` | 容量区间、建议、依据及压缩损失 | 改编与容量.md 与 capacity_diagnosis | 拆分。自定 100 集越界须核二次决定 |
| 22 | `EVENT_LEDGER.json` | 事件、前因、后果和来源定位 | 因果依据.json，事件分配引用 | 合入。少了前因不能由顺序替代 |
| 23 | `CHARACTER_FACT_LEDGER.json` | 身份、经历、事实变化 | 因果依据及人物索引 | 合入。不能把后来才知的事实提前赋予人物 |
| 24 | `WORLD_RULE_LEDGER.json` | 生效条件、限制、代价及例外 | 因果依据，④⑤核可行行动 | 合入。相同动作换身份可能不可行 |
| 25 | `INFORMATION_MATRIX.md` | 谁、何时、因何知道，观众与人物差异 | 圣经知情章节与因果依据 | 合入。场外人未获信息不能据此行动 |
| 26 | `SETUP_PAYOFF_LEDGER.md` | 铺设、提醒、偿还与未决义务 | 圣经伏笔与因果，交④定集 | 合入。移支付须反查埋设和中途提醒 |
| 27 | `HOOK_CANDIDATE_LEDGER.md` | 来源支持的候选等待问题 | 圣经候选与因果依据 | 合入。③不钉死兑现集，④再分配 |
| 28 | `STORY_CANON_MANIFEST.json` | 文件、角色版本、合同、容量、因果、开放项 | 因果依据.json，④引用版本 | 对应。检查 capacity_reference 和 IP_ARC_BINDINGS |
| 29 | `HANDOFF_CARD.md` | 必保、压缩、重排、兑现事件、容量、禁改 | 圣经交接段，④先核来源覆盖 | 合入。开放争议不能当作已裁定 |

### 03_episodes 分集规划

[固定原版](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L794) · [本仓承载](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/references/episode-planning.md#L786)

| 序 | 原版文件 | 应保留的内容 | 本仓落点及使用者 | 判断和反查办法 |
|---|---|---|---|---|
| 30 | `03_EPISODE_PLAN.md` | 范围、容量、开篇、大弧、全体逐集卡 | 分集总表.md 与逐集分集方案.md | 拆分。总表与分卡互斥时停受影响集 |
| 31 | `EPISODE_PLAN_MANIFEST.json` | 精确集数、上游版、覆盖和逐集绑定 | 事件分配.json，⑤读取结构化依据 | 对应。索引选中单张卡不证明整体覆盖 |
| 32 | `VIEWER_RETENTION_MAP.md` | 一句话复述、观众所得、等待理由和兑现 | 总表留存内容、详卡理解与追看契约 | 合入。能复述但没有追看理由仍需改 |
| 33 | `EVENT_COVERAGE.md` | 主事件归属、回看、压缩、合并和延后 | 事件分配与总表覆盖 | 合入。一次主用和一次回声须可区分 |
| 34 | `HOOK_PAYOFF_LEDGER.md` | 主钩、在意理由、支付方式、承诺集及状态 | 总表、分卡和结构化事件分配 | 分散。检查 OPEN、PARTIAL、PAID、CLOSED、BROKEN 与 E09 |
| 35 | `HANDOFF_CARD.md` | 锁定版、计划集数、逐集承诺和禁改 | 分集总表交接段，⑤逐集复核 | 合入。改主钩、兑现集或人物选择退④ |

### 04_scripts 正式剧本

[固定原版](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L351) · [本仓承载](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/references/script-writing.md#L236)

| 序 | 原版文件 | 应保留的内容 | 本仓落点及使用者 | 判断和反查办法 |
|---|---|---|---|---|
| 36 | `SERIES_SCRIPT_STRATEGY.md` | 视角、压力、声音、信息、升级、关键句和长线承诺 | 全剧/写作/版本/写作策略.md，首集前建立 | 对应。续批重查策略变更对旧承诺的影响 |
| 37 | `EP###_SCRIPT.md` | 逐集可独立阅读的完整正文 | 分集/EP0001/正文/版本/剧本.md，电影 SEQ0001 | 对应。场号独立，净稿去除意见和机器字段 |
| 38 | `SOURCE_ADAPTATION_MAP.md` | 原文与圣经、详卡、正文间的映射和删改损益 | 审读依据.md 与连续性中的改编绑定 | 合入。删一句若改变动机需回查来源 |
| 39 | `SOURCE_DIALOGUE_LEDGER.md` | 原句、人物、主用场、作用、口语化及授权 | 审读依据和对白合同，跨批反查 | 合入。同句回声要改变意义，授权省略保留依据 |
| 40 | `CONTINUITY_LEDGER.json` | 人物、关系、道具、时间、知识、伏笔及批次入口出口 | 逐集连续性.json，按正文摘要读 | 拆分。时间跳跃仍需说明状态转移，E08 |
| 41 | `EDITORIAL_REVIEW.md` | 主笔自检、修复及证据 | 审读依据.md，D1—D5 和质量核销 | 合入。主笔自检不替代五席 |
| 42 | `SCRIPT_SET_MANIFEST.json` | 计划集、已写集、已锁集、输入版、批次、质量及未决 | 连续性.json 的剧本集合记录，当前索引只查采用 | 分散。多份集合覆盖重叠需判同版，E01—07 |
| 43 | `HANDOFF_CARD.md` | 本批入口、变化、出口、下一动作、禁改和未决 | 审读依据与连续性，送审按轮冻结 | 拆分。READY_FOR_REVIEW 不代表用户已接受 |
| 44 | [`rolling-state.md`](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/shootability-and-pacing-v51.md#L25) | 滚动摘要、最近集及未偿事项 | 可选 rolling_checkpoint.py 或选稿 rolling 结果 | 辅助。E12 平铺可见，不能替代前批全文 |

### 04_roundtable 全剧及每批

[固定原版](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L292) · [本仓承载](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/references/roundtable.md#L260)

| 序 | 原版文件 | 应保留的内容 | 本仓落点及使用者 | 判断和反查办法 |
|---|---|---|---|---|
| 45 | `SERIES_REVIEW_LEDGER.json` | 全剧各批轮次、等级、决定、下一入口 | 按轮合读审稿意见、评分和决定 | 分散。新轮不抹旧轮，当前选择未汇总未决轮 |
| 46 | `PANEL_INPUT_SNAPSHOT.json` | 本轮送审核心输入、版本和范围 | 送审清单.json 加对应上游，冻结同一批净稿 | 部分。清单按正文生成，需另查专业旁件 |
| 47 | `EDITOR_01_REVIEW.md` | 故事主编，25%，因果、人物和来源 | 审稿意见中故事主编原评及评分席位 | 合入。独立回源，不据合议反写 |
| 48 | `EDITOR_02_REVIEW.md` | 商业主编，25%，节奏、兑现和追看 | 商业主编原评及评分席位 | 合入。不得恢复已删除的平台同赛道比较 |
| 49 | `VIEWER_01_REVIEW.md` | 题材核心观众，17%，期待与题材兑现 | 对应独立原评、证据和继续意愿 | 合入。须能指出承诺落在哪一句 |
| 50 | `VIEWER_02_REVIEW.md` | 信息流新观众，17%，处境和首看可懂 | 对应独立原评及评分 | 合入。不能靠先看圣经解释首场 |
| 51 | `VIEWER_03_REVIEW.md` | 连看观众，16%，承接与重复 | 对应独立原评及评分 | 合入。分开核单集可懂与相邻连读 |
| 52 | `ROUND_TABLE_DISCUSSION.md` | 共识、异议、双方证据、裁决及少数意见 | 审稿意见合议段 | 合入。主持人不得添加第六票 |
| 53 | `BATCH_REVIEW_REPORT.md` | 本批等级、危险问题、证据、建议 | 审稿意见报告和评分.json | 拆分。通过硬门仍要等用户 |
| 54 | `REVISION_BRIEF.md` | 位置、现象、根因、优先级、保留项及验收 | 审稿意见返修任务，获准后交复核 | 合入。建议不能充当修改许可 |
| 55 | `BATCH_REVIEW_MANIFEST.json` | 评分、硬门、等级、范围与状态 | 评分.json、送审清单、主持核对表 | 拆分。核对表样例不可直接当评分输入 |
| 56 | `USER_DECISION_PROMPT.md` | 接受或一次修改的明确原问题 | 审稿意见的用户决策提示 | 合入。原题须与轮次同版 |
| 57 | `HANDOFF_CARD.md` | 本轮风险、动作选项与继续意愿 | 审稿意见交接卡 | 合入。未选不得宣告下一批获准 |
| 58 | [`USER_QUALITY_DECISION.json`](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L415) | 原评外的真实选择、风险、对象及轮次 | 单独决定，选版或返修凭据引用 | 拆分。评分中的等待状态不能被改成接受，E05—06 |

### 04_refinement 按批次及修改周期

[固定原版](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L536) · [本仓承载](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/references/revision.md#L79)

| 序 | 原版文件 | 应保留的内容 | 本仓落点及使用者 | 判断和反查办法 |
|---|---|---|---|---|
| 59 | `REFINEMENT_INPUT_SNAPSHOT.json` | 旧稿、审稿、原文与已锁上游版本组合 | 原轮清单、决定与复核 verified_inputs | 分散。换旧版须阻断该授权 |
| 60 | `SOURCE_READING_MAP.md` | 实际回读段、位置和来源 | 复核.md 的来源回读及阅读顺序 | 合入。只引用评语不能证明回读 |
| 61 | `UPSTREAM_COMPREHENSION_BRIEF.md` | 原文、人物、因果、分集与剧本理解 | 复核中的理解简报 | 合入。先读作品再看意见，保留反证 |
| 62 | `REVIEW_TASK_TRIAGE.md` | 逐条核意见，接受、改写或拒绝及理由 | 复核的意见裁决 | 合入。不能为提分破坏来源 |
| 63 | `REFINEMENT_MODE_DECISION.md` | 局部、单集或整批选择及理由 | 复核的模式和用户许可 | 合入。影响扩至邻集先核授权 |
| 64 | `REVISION_EXECUTION_PLAN.md` | 场句、根因、效果、保护项及验收 | 复核的修改计划 | 合入。两个离散许可不含中间禁改段 |
| 65 | `REVISED_SCRIPTS/EP###_SCRIPT.md` | 新候选，旧稿只读 | 草稿/分集/集号/正文/新版本/剧本.md | 对应。半稿不能充当整批，E06 |
| 66 | `CHANGE_LOG.md` | 原句、新句、修改位置和影响 | 新候选同目录改动对照.md | 对应。无改动不建空表 |
| 67 | `REGRESSION_REPORT.md` | 十二项回归及未改部分保护 | 复核.md 的逐项证据 | 合入。缺一项回证据，不能靠总分 |
| 68 | `REVISED_SCRIPT_SET_MANIFEST.json` | 新旧对象、版本、文件及摘要 | 候选组合、返修记录与新轮送审清单 | 拆分。复审必须绑定实际新版 |
| 69 | `REFINEMENT_MANIFEST.json` | 同轮一次许可、改动组合、复核与复审状态 | 评审/返修/B0001/R001.json、决定与复核 | 拆分。正式记录不等于未完工作区，E06 |
| 70 | `HANDOFF_CARD.md` | 新轮入口、保留项与风险 | 复核交回、新轮清单与隔离首读 | 分散。不得泄露旧分数给新轮 |

### 全剧完成

[固定原版](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L208) · [本仓承载](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/references/delivery.md#L3)

| 序 | 原版文件 | 应保留的内容 | 本仓落点及使用者 | 判断和反查办法 |
|---|---|---|---|---|
| 71 | `FINAL_SCRIPT_PACKAGE_MANIFEST.json` | 来源、上游、全剧选版、批轮、决定、风险和禁改 | 内部有效依据与按需输出的内容清单.json | 部分。公开清单不含完整内部核对，见 F8 |


### 合并文件以后，哪些职责容易消失

- **来源到人物。** [原版来源](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/source-registration.md#L9-L40)与[本仓来源](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/references/source-development.md#L14-L60)均要求按范围核对。人物材料若只覆盖开头，能提出假设，不能锁定终局。原版“风格、展示”含面向创作的视觉描述，[本仓人物章节](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/references/character-development.md#L384-L403)仍提生成提示词。与入口只交编剧成果并读，应保留人物识别及选择依据，不以此取得制作资产的权限。
- **专业表格与文件名分开计。** 外稿六项分别是神态、动作相位、状态栏、重音、场次因果和相邻过渡，见[本仓外稿](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/references/external-script.md#L68-L118)。它们在行、场和相邻场上验证，不等于另有六个项目文件。原版对白的 ADDRESS_LEDGER 与过站卡在[本仓对白](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/references/dialogue.md#L138-L153)仍有要求。逐句称呼必须关联说者、对象、关系和知情时点，检查表存在不证明后半集已改口。
- **来源到正文四级复读。** 小说对圣经查动机和条件，圣经对详卡查主归属，详卡对剧本查事件、支付、钩子，最后去掉说明独读剧本。主笔[逐集及全剧核对](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/references/script-writing.md#L166-L174)仍要求保留判断依据。审读依据合并后要能由失败场句回溯原文，不能靠交接段自己证明完整。
- **独立原评和主持核对。** [本仓评分模板](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/references/roundtable.md#L298-L391)区分五席原评、评分输入和主持核对。可以合卷保存，但独立阅读时不得先看他席或总分。旧轮不覆盖，用户决定另存。模拟分数通过加权仅能验格式和计算。
- **修改后的十二项。** 原文、人物、故事、分集、关键台词、场次因果、单集独读、相邻连读、钩子、时间与状态、未改场、原评问题各自要有复核定位。[返修交接](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/references/revision.md#L79-L118)将原版 READY_FOR_04R 适配为新轮 READY_FOR_REVIEW。不能由一次授权生成两套互斥正式新版。
- **原版也有适配风险。** [原版滚动工具](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/rolling_checkpoint.py)的平铺正则可识别 EP001.md，未包含正式模板 EP001_SCRIPT.md 的后缀。[本仓](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/scripts/rolling_checkpoint.py#L12-L30)已兼容后缀，但仍只遍历一级目录。原版[单集检查器](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/validate_episode.py)和[本仓检查器](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/scripts/validate_episode.py)的诊断供复读，不计为额外正式稿。BLOCKED_REPORT、源文回读记录、创作笔记、戏核思考单、单集契约和过站卡按触发与归属核实，未规定固定文件的条目不虚构路径。

<a id="export"></a>

## 五、F8 全剧内部核对和对外交付分别看什么

[原版最终交付](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L208-L219)把全批接受作为生成总清单的条件。[本仓入口](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/SKILL.md#L166-L177)保留这些核对内容并改为按用户要求导出。[执行脚本](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/screenplay-engine/scripts/screenplay.py#L821-L858)可以只导获准子集。以下按两个读者核对，避免把有意隔离的内部数据误判为导出故障。

| 要回答的问题 | 项目内部应能回查 | 实际独立导出 |
|---|---|---|
| 根据哪份原作 | 材料索引、原件范围、版本、原文摘要与许可 | items 和 files 的摘要用于剧本及包内文件，不能替代原著摘要 |
| 人物、故事、分集采用什么 | 各阶段同版依据、当前选择和正文输入绑定 | 不默认带全剧开发文件。另获准 creative_basis 才附世界时代与禁区、关系称呼、人物驱动与表演，需引句和场次 |
| 哪些集已经完成 | 计划全集、已写、已锁、批次、轮次、当前选版和待核 | 剧本目录.md 链接各集，内容清单.json 记本次选择和摘要。许可合稿才有合集.md |
| 评过没有，谁决定 | 原评、原等级、硬门、接受或返修、风险、撤回依据 | 不带内部评审、决定凭证或机器路径，公开风险仅限许可中给出的 risks |
| 遗留和禁改是什么 | 未解来源问题、受影响对象、禁止改写的事实 | restrictions 和 risks 需确认与交付范围对应，不能从空列表推定全剧无争议 |

**证据边界。** [制作读取](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/.agents/skills/storyboard-director/scripts/production_state.py#L478-L499)接收指定路径及修订，返回非空正文和文件摘要。E11 用临时包根逐件读取，101 次只读函数调用共用 F0001 作为修订标签。它不解析编剧当前索引，不负责从合集推断制作范围或确认跨集改版。正式制作仍须另有明确范围与授权。E11 未检验外部根路径、资产、镜头、声音或下游签收。旧包不应随选稿变动，参见[交付隔离测试](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/tests/test_screenplay_publication.py#L171-L246)。

<a id="options"></a>

## 六、供后续裁决的取舍

### 三种恢复方式用同一组条件比较

| 途径 | 未完稿与待答 | 版本冲突、失效与恢复 | 维护成本与适用性 |
|---|---|---|---|
| 只查当前定稿 | E01—06 不可分 | 正式选择、撤回和恢复有证据 | 保留作选版入口，无法独立承担创作恢复 |
| 按原版另设可手写的总状态 | 能显式表示停点 | 若与正文、评分和决定矛盾，需要再裁定权威 | 不宜直接复制，单独一行“完成”不能证明实物齐全 |
| 以工作决定和实际成果为准，按需汇总可重建的导航 | 可展示本批进行到哪、未完位置、原问题和可做动作 | 选择由选稿依据核，工作锁定由采用条件核，候选只指实物。冲突显示受影响部分 | 优先研究。查不到的事实不能靠生成导航补造，须先明确保存位置和最小责任 |

建议先验证第三种路径能否用现有材料完成，再决定是否需要新的项目文件。**首次会话结束后仍须知道且无法从正文反推的事实**包括本次委托范围、连续批次边界、何版作为工作依据、未答的原题及对象、用户选择和授权是否仍有效。可从这些事实重算的集数、进度、路径导航不宜重复手填。不要记录模型打卡、工具轨迹或聊天流水。

### 一个续作入口应能给出的答案

以 E05 为例，用户说“继续”后，应能报告“计划 100 集，本批第 1—3 集已送审，B0001/R001 得 A，当前等您选接受或修改。第 4 集计划可查，尚未获准开写”。同时给本轮原评、评分、送审正文和对应分集依据。若改为 E07，先报第 1—3 集已选及第 4 集依据，再核下一批范围和同版交接，无权把实验夹具当真实接受。

| 待裁决 | 后续验证的正例 | 反例、例外与恢复要求 |
|---|---|---|
| F1 哪些信息必须落盘 | 删除会话后仍能定位未答原题、批次和下一项 | 只留同样三份剧本，分别构造批中与批末。缺事实应列缺口，不能猜 |
| F2 如何表示已锁未选 | 同时保留旧选、当前采用和新候选，三个用途各得正确版 | 撤回工作授权、同号异文、互斥决定，复原后不复活已拒版 |
| F3 如何绑定旁件 | 同一正文的连续性、审读依据与来源可被对应使用者直接取到 | 换成上轮同名文件，正文仍可查阅，但相应续写须回源。原稿直接使用按委托免无关旁件 |
| F4 全表、详卡、事件分配怎样一致 | 100 个集号从计划推导，主事件、回看、延后和支付可反查 | 重复一集同时漏一集、同一主钩两种支付、换文不换号。修复后检查相邻和远期 |
| F5 哪份集合说明当前批次 | 换会话能回到第 3 集未完场或当前批次下一集 | 状态表落后于稿件、批次重叠、跳写无前置。允许明确指定且前置成立的独立范围 |
| F6 如何展示各轮结论 | 先前原评分歧、风险接受、一次返修、复审待答可同时追溯 | 改变许可范围、旧决定套新稿、只补半批。风险接受与全剧质量标志分别验证 |
| F7 哪些成果应拆或合 | 给新读者一个具体任务，可由场句找依据、例外和退回位置 | 移除一个必要判断却保留所有标题；更换角色和道具再试。独立评审与专业复读仍待做 |
| F8 全剧完成和对外快照是否分别展示 | 内部列所有批次及开放项，外包只含获准范围。下游只读指定版本 | 用部分交付宣称全剧完成、外泄私有决定、换稿改写旧包，均须识别 |

### 七维与四层证据边界

D1 入口承诺查第一、二节。D2 纵向按①—⑥、返修、外稿及交付逐段追踪。D3 横向区分“继续写”“只评审”“按原稿使用”“导出给制作”。D4 入口、章节、脚本、隔离装配和嵌套路径见 E07、E12。D5 质量门、风险接受和重读范围冲突见第三节。D6 权威、版本和制作职责见第二、五节。D7 正反例、去边对照、修复恢复和限制见 E01—12。研究覆盖上述问题，不作全仓技能认证。

方法与模板按第四节核职责。脚本验证见第三节及附录。专业判断只做了有事实变化的对照推演，独立席位的取证与长剧质量尚缺真实样本。用户决定只使用测试夹具。本次未形成实施方案、未增设项目状态文件、未将建议变成门禁。

<a id="replay"></a>

## 附录　可复现实验

基线使用 Python 3.12。仓库根运行 `python -B -m unittest discover -s tests -p 'test_screenplay*.py'`，163 项通过。以下为本报告专用临时样本，进入仓库 **tests/** 后以 `python -B` 运行。只依赖该版本仓库和标准库。程序复用 [Project](https://github.com/dehuadong/novel-to-drama/blob/7afd84eb119d15c0f81acc453c891a39c615934e/tests/test_screenplay_publication.py#L19-L67) 及评审夹具，临时目录随运行结束清理。每次 p.call 都从新进程读取磁盘，切换分支使用临时目录复制，未切换仓库。

预期观察为未选 0 → 102 → 105 → 202 项。恢复过程 5 次全量相等断言，返修半批被拒，影响预演分别得到第 3 集、空集、接续失败、角色直接与间接三集。交付目录 103 件，滚动查找 0 与 100，重建后重新读取 100 集。非零预期退出码用于反例，不能删掉这些检查。

```python
from test_screenplay_publication import Project, api, A, B, C, json, runpy, Path
from test_screenplay_revision import reviewed, draft
import shutil
p = Project()
p.setUp()
try:
    pkg = Path("../.agents/skills").resolve()
    installed = Path(shutil.copytree(pkg/"screenplay-engine", p.project/"引擎"))
    p.cli = installed/"scripts/screenplay.py"
    def ep(i):
        return f"EP{i:04d}"
    def up(k, t, v="v001", **kw):
        f = p.put("草稿/"+api["location"](k, v), t)
        return dict(f, route="上游", version=v, basis=[src], **kw)
    src = p.put("来源/材料说明.md", "假设100集，3埋旧印、20验印")
    role = up("角色", "甲不识字")
    k = ep(20)+"/方案"
    plans = {ep(i)+"/方案": up(ep(i)+"/方案", f"第{i}集方案"+
             {3:"埋旧印",20:"验印"}.get(i,"")) for i in range(1,101)}
    virgin = p.call("recover")
    assert not virgin["items"]
    print("百卡未选",len(virgin["items"]))
    p.publish(dict(plans, 分集规划=up("分集规划","百集表 v001"), 角色=role))
    up("分集规划","百集表 v002 已锁工作依据","v002")
    p.put("草稿/全剧/分集规划/v002/事件分配.json", {"锁定":True})
    up("分集规划","百集表 v003 待答","v003")
    up("EP0004/方案","第4集候选","v002")
    print("选中", p.current("分集规划","EP0004/方案"))
    def snap(label):
        r = p.call("recover")
        print(label,len(r["items"]),len(r["pending"]))
        return r
    r0 = snap("初始")
    docs = {ep(i):f"第{i}集\n甲索簿，乙吹灯。\n甲触印。" for i in (1,2,3)}
    for key, t in docs.items():
        draft(p, key, t if key!=C else t[:5])
    assert snap("半集")==r0
    items = {key:draft(p,key,t) for key,t in docs.items()}
    p.put("草稿/分集/EP0003/正文/v001/审读依据.md","B0001 第1—3集 READY_FOR_REVIEW")
    side = "草稿/分集/EP0003/正文/v001/连续性.json"
    p.put(side,dict(drafted_episode_ids=list(docs),locked_episode_ids=[],
          batch_status="IN_PROGRESS",script_sha256=items[C]["sha256"]))
    assert snap("可送审")==r0
    p.call("resolve",2,select=[C])
    rr = "B0001/R001"
    p.call("freeze", task="review", items=items, select=list(items), round=rr, apply=True)
    assert snap("已冻")==r0
    folder = "评审/批次/"+rr+"/"
    _, ref = reviewed(p,docs)
    report = json.loads((p.root/folder/"评分.json").read_text())
    result = p.call("check",task="review",select=list(items),round=rr,report=report)
    print("决定", result.get("decision"),result.get("grade"))
    assert snap("待决定")==r0
    fork = p.project/"分支"
    shutil.copytree(p.root,fork)
    auth = p.proof("试修",items,"精修","返修",review=ref,
                   ranges={key:[[2,2]] for key in items},protect={key:[] for key in items})
    part = {A:draft(p,A,docs[A].replace("索簿","讨簿"),"v002")}
    assert snap("返修中")==r0
    failure = p.call("revise",2,before=items,decision=auth,items=part,apply=True)
    print(failure["diagnostics"][0])
    assert not (p.root/"评审/返修/B0001/R001.json").exists()
    # 返回同一待决定快照，另测接受路线
    p.root.rename(p.project/"半修分支")
    fork.rename(p.root)
    def batch(docs, index):
        r = f"B{index:04d}/R001"
        if index != 1:
            reviewed(p,docs,r)
        def link(n):
            f = f"评审/批次/{r}/{n}.json"
            return dict(file=f,sha256=api["digest"]((p.root/f).read_text()))
        mf = link("送审清单")
        scores = link("评分")
        rows = json.loads((p.root/mf["file"]).read_text())
        return {u:dict(v,route="送审",review=scores,manifest=mf,basis=[src],
                       exportable=True) for u,v in rows.items()}
    more = batch(docs,1)
    more[A]["uses"]={"角色":role["sha256"]}
    more[B]["uses"]={A:more[A]["sha256"]}
    more[C]["uses"]={k:plans[k]["sha256"]}
    p.publish(dict(list(more.items())[:3]),"接受三集")
    snap("选三集")
    print("续写读取",p.current(C,"EP0004/方案"))
    prev = more[C]
    copied = p.root/"定稿"/api["location"](C,"v001")
    before = dict(sources=[dict(file=str(copied),unit="3")],sha256=prev["sha256"])
    assembled = p.call("assemble",task="write",episode=4,previous=before,idea="承接第三集")
    assert assembled["previous"]["text"]==docs[C]
    p.call("assemble",2,task="write",episode=4,previous=dict(before,sha256="0"*64),idea="承接第三集")
    print("定稿三集旁件",[x.name for x in (p.root/"定稿/分集/EP0003/正文/v001").iterdir()])
    old = (p.root/side).read_bytes()
    (p.root/side).unlink()
    assert p.current(C)==[docs[C]]
    (p.root/side).write_bytes(old)
    change = up(k,"第20集改为验信","v002")
    standalone = p.call("assemble",task="write",episode="standalone",idea="逐集回收")
    print("装配",sorted(standalone["methods"]))
    print("20影响",p.call("impact",items={k:change})["pending"])
    no_edge = dict(more[C],uses={})
    print("去边对照",p.call("impact",items={k:change,C:no_edge})["pending"])
    print("错接",p.call("impact",1,items={C:dict(more[C],requires={B:{"灯":"亮"}})})["mechanical"])
    def add(i,j,n):
        rows = batch({ep(t):f"第{t}集\n甲索簿，乙吹灯。\n甲触印。" for t in range(i,j+1)},n)
        if j==30:
            rows[ep(30)]["uses"]={"角色":role["sha256"]}
        p.publish(rows,f"接受至{j}")
        more.update(rows)
    add(4,10,2)
    add(11,20,3)
    add(21,30,4)
    print("角色影响",p.call("impact",items={"角色":up("角色","甲识字","v002")})["pending"])
    for n in range(5,12):
        add(n*10-19,n*10-10,n)
    snap("全选")
    sel = list(more)
    rev = p.call("resolve",select=sel)["export_revision"]
    proof = p.proof("交接",sel,"允许","导出",rev,combine=True)
    q = dict(select=sel,decision=proof,combine=True,bundle="F0001",apply=True)
    p.call("export",2,**dict(q,select=sel[:-1]))
    p.call("export",**q)
    p.call("export",2,**q)
    out = p.root/"交付/F0001"
    read = runpy.run_path(str(pkg/"storyboard-director/scripts/production_state.py"))["read_script"]
    for key in sel+["合集"]:
        f = key+".md"
        inp = dict(path=f, revision="F0001")
        x = read(out,{"script_input":inp})
        assert x["content"] == (out/f).read_text()
        if key in more:
            assert x["sha256"] == more[key]["sha256"]
    print("导出",len(list(out.iterdir())), sorted(json.loads((out/"内容清单.json").read_text())))
    find = runpy.run_path(str(installed/"scripts/rolling_checkpoint.py"))["find_episodes"]
    print("滚动发现",len(find(p.root/"定稿/分集")),len(find(out)))
    (p.root/"定稿/当前.json").unlink()
    snap("删索引")
    p.call("recover",apply=True)
    assert len(p.current(*sel))==100
finally:
    p.doCleanups()
```
