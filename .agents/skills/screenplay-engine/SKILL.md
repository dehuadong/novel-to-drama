---
name: screenplay-engine
description: 从创作目标、小说、现有剧本、分集稿、访谈或图文音视频等材料提炼故事提案，核实来源和改编边界，评估剧本可演性，按用户许可润色外稿、核对对白保护及具体版本回签。开发人物与关系、全剧圣经、改编容量、分集或电影序列，追查事件因果与跨场连续性。写正式剧本，处理对白拟人化、可拍性、跨集承接和桌读估时。组织独立审稿和获准返修，按用户决定选定剧本、撤回、恢复与导出。支持只读诊断和局部修订。
---

# 剧本创作与外稿审读

先复述用户要得到的结果、指定材料和已明确的取舍。只问影响本次工作且无法从材料解决的问题。用户只要诊断就交诊断，不建项目、不生成另一版。所有原件只读。无原著也可创作，不要求运行其他技能或提交内部阶段文件。

## N2D-ENTRY-SCREENPLAY-SOURCE

创意、原文整理、素材判断、续作定位或混合来源，读 [来源与创意开发](references/source-development.md)。先按自然段、事件或场次判断哪部分已成稿，哪部分只是素材。用人物此刻能做的选择检验创意。交回可写的提案、来源范围、可核事实、创作取舍和会影响后文的未决项。遇成稿部分单独转下项。已经确认的前文只回读相关证据。

## N2D-ENTRY-SCREENPLAY-EXTERNAL

已有场景中的行动、角色对话或连续可演的无声动作，读 [外稿评估](references/external-script.md)。先诊断并和用户确认处理范围。涉及对白保护、时长、改词或核对回签，再读 [对白权限与原句对照](references/dialogue.md)。即使建议照用也要明确选版。缺少原文时先定位，不凭梗概还原原句。输出按请求止于诊断、审读稿或版本核对。没有回签的修订不替换当前依据，不能自行启动后续制作。

## N2D-ENTRY-SCREENPLAY-CHARACTER

要确定谁在做决定、如何区分人物或关系为何改变，读 [人物开发](references/character-development.md)。从选定创意、原句或已有角色入手，交回人物设定、身份依据与关系转折。

## N2D-ENTRY-SCREENPLAY-STORY

要把前提发展成完整故事、处理原作取舍或判断能撑多长，读 [全剧圣经与容量](references/story-bible.md)。取认可的前提、人物和必要来源，交回全剧因果、知识边界与容量选择。新作人物未定时可先试写冲突，涉及人物重建再调人物方法。

## N2D-ENTRY-SCREENPLAY-PLAN

要分集、拆场、调整相邻转场或审查跨集兑现，读 [分集与序列](references/episode-planning.md)。从已选故事与真实约束形成总表、事件归属和可直接写作的方案。已有大纲足够就直接用，不要求重建其他文件。

## N2D-ENTRY-SCREENPLAY-WRITE

要把故事、分集方案或获准材料写成可演的场次，读 [主笔与正文审读](references/script-writing.md)、[人物对白](references/dialogue.md) 和 [可拍性与节奏](references/shootability.md)。已有成稿先按外稿入口确认处理范围。只审台词直接读对白，单查可拍性或试时直接读可拍性。局部诊断保留原稿，指出场句、依据、影响和修法。连续创作逐集带入前集全文与相邻承诺，交正文和同版审读依据供后续审核，不自行定稿。

逐步委托在指定节点交回。连续委托只推进已授权内容，遇未决改编、越权或每批圆桌决定先停在相关选择，说明影响并等待用户。稿件按草稿交回，保留上游版本、原文位置、禁改与未偿义务。用户指示优先，已确认内容与新要求相冲突时列出差异，不能静默覆盖。改动后沿引用重读受影响部分，无关部分沿用。

## N2D-ENTRY-SCREENPLAY-REVIEW

委托评审或复审时读 [五席审读](references/roundtable.md)，核用户指定范围和冻结全文，交独立意见、分歧裁决、原分、风险和待选方案。无独立条件只交降级诊断。用户已授权一次修改才读 [返修与复核](references/revision.md)，连同主笔、对白和可拍性方法核对原稿和上游，在授权范围内交一个新候选。复审首读不携旧评。局部外稿润色沿用外稿入口。

## N2D-ENTRY-SCREENPLAY-PUBLISH

选版、局部接受、撤回、续写恢复或导出，读 [定稿与恢复](references/delivery.md)。先按对象核对实际内容、依据和用户决定。只查阅或试算不切换。只有用户明确要求交付才导出，不自动转入制作。

## 工具与读取

下述工具默认只读。送审 freeze、返修绑定 revise、选版 publish、重建 recover、导出 export 仅在核实相应授权后用 apply 为 true 落盘。assemble 的 task 还可取 review、revision、publish。各任务参数、文件归属、证据和纠错见相应方法。

按实际安装位置找到本技能根。用 Python 3 运行 `python "<技能根>/scripts/screenplay.py" resolve 请求.json`。把 resolve 换成 assemble 可同时取得当前方法正文；换成 check 可对照一个范围的原稿和候选。请求可由标准输入传入，此时文件参数用 `-`。相对路径按请求文件所在目录解析，标准输入按调用目录解析。临时请求不是作品前置文件。

- resolve 和 assemble 接受 idea（创作目标）或 sources（每项给 file 或 text，可附 revision、unit 和从 1 起含首尾的 lines 行区间），复杂分片见来源方法。assemble 的 task 取 source、external 或 dialogue，亦可取 character、story、plan 单独装配对应方法。source、external 只装配对应方法，dialogue 同时装配外稿和对白方法。write 装配主笔三份方法及前集依据，单查可拍性用 shootability。写作 check 与 assemble 的参数见主笔方法。直接读资源与工具装配二选一，避免重复加载。访问失败时核位置和授权，不从开发仓库补读。
- 人物、故事和分集的 check 指定 task 为 character、story 或 plan，按需用 impact 比较变更。只读传入的实际依据，不要求另存请求。其他外稿 check 的输入见对白方法。只对可识别句式和提交的决定做对照，未审读正文、未验证发言真实性。确认归属、上下文、语义及实际覆盖由执行者复核。部分不可读时先处理不受影响的范围。
- 输出 JSON。退出码 0 表示机械项通过或有提醒，1 表示有可定位违反，2 表示依据不足或冲突。逐条看 diagnostics 的范围、要求、原始证据与返回方式。机械结果不能证明用户已授权、作品合格或可交付。先回原件修正定位与版本，能在权限内自修的就地修复，涉及剧情或决定的列明选项，修复后用相同范围复核。

### 核对引用与影响

把人物索引、因果依据、事件分配中相关条目合为请求的 facts 对象。键为稳定标识，每项给 kind（source、character、event、scene 或 promise）、revision、loc（可找回的原文位置）及 file 或 text，行范围用 lines。按事实粒度取片段。uses 由使用方指向直接依据，键为标识、值为采用的版本。下列各类引用也须在 uses 中绑定版本。来源、已选原创前提和既有决定可作 source。无结构化依据时直接审读正文，不为了检查补填猜测。

- character 可用 actors 指向相关人物。event 的 actors 为行动人，after 列必须先发生的事件，informs 列确实获知的角色，knows 按人物列行动所需的获知事件。time 为同一时间线的实际先后整数。plan 核对时每个 event 默认需要一次主落点，仅未选用或只作背景的事件给 selected 为 false。
- scene 用 primary、echo 两组事件标识区分主落点和回响，actors 指人物，show 为放映顺序整数。物件连续时在后场 carry 中按物件标识给前场标识，在前场 outgoing 和后场 incoming 中按同一物件给交出和接入状态的稳定代号。只连已确定直接相接的状态，省略转手另审。场的 time 同样按实际时序。promise 给 seed 和 payoff 两个场标识，跨场按放映顺序核，同场先后回读动作。局部请求用 partial 为 true，范围外缺口待查。
- 例如 {"task":"character","facts":{"意":{"kind":"source","revision":"1","loc":"用户消息第2段","text":"守门人怕水"},"守":{"kind":"character","revision":"2","loc":"小传第1段","text":"听到水响就后退","uses":{"意":"1"}}}}。impact 另给 before，结构同 facts，传相同覆盖范围的新旧实物。查看 changed、affected 和未找到使用方的 unlinked 和未命中引用链的 outside。依据片段或引用不全就回源补查。机器不证明摘录真实、关系充分、角色可信或钩子有效。
