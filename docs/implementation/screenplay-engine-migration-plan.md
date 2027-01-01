# 老李漫剧剧本引擎完整迁移实施规划

**用途**　本文规定开发批次、白名单、依赖、原版逐章归属和验收用例。开发批次用 01–11，创作阶段用 ①–⑥。规划合并不授予建单、实施或合并实施 PR 的权限。

## 新会话从这里接续

1. 先核对 `dehuadong/novel-to-drama` 最新 main、当前任务的分支与 PR。读 [AGENTS.md](../../AGENTS.md)、[九维研究](../research/screenplay-engine-replacement-audit.md)、[正式设计及验收标准](screenplay-engine-replacement-design.md) 和本规划。文中固定行号用于追溯原始依据，执行前还须比对最新文件与基线的差异。
2. 从本规划路径和批次名称反查关联的实施父单、子单、PR、合并提交和验收证据。#1250 是研究，#1252 是设计，旧六批的关闭记录不代表这十一批已实施。没有新实施工单时，按用户已授权的阶段停在规划或建单准备。不得自动沿用旧授权或猜测已完成批次。
3. 有实施任务时先读父单索引与本批子单，核对前批交件、遗留、实际修改和证据。已合并但未复验的先回读，已有未合并 PR 的先核该 PR。按下表进入本批，再以两位批号反查逐章表、原式和原表、交件、用户交互及验收编号。打开原文链接读完整适用段，不能仅按任务摘要实施。
4. 仓库规范决定开发边界，正式设计决定适配与验收，固定原文提供专业方法，本规划分配批次，实施工单记录批准范围与进度，PR 和合并后实物提供证据。发现冲突先查明差异，不扩大白名单。工单、PR 和用户授权无法核实时，说明缺口，不把会话记忆作为签收依据。

[实施父工单 #1254](https://github.com/dehuadong/novel-to-drama/issues/1254) · [批次总表](#批次总表) · [文件与退出条件](#逐批白名单与退出条件) · [原版逐章分工](#逐文件逐章分工) · [交互](#阶段门与交互实测) · [验收编号](#原验收编号逐一归属) · [回归与放行](#每批回归和放行)

## 决策与基线

建议在现有唯一编剧入口原位迁移。10 批交付可独立核验的能力，最后 1 批只补贯通测试并验收。按前序合并后的 main 串行，每批一个有明确边界的任务和独立 PR，同一批内部的段落、用例和修正不再拆 PR。不使用旧隔离分支，不重做旧切换，不恢复已退役的五包。

- 原方法必须从固定原版整段取得。保留正文、表头与每行、嵌套字段、单位、阈值、例外、示例、反例、尾段补充和修复动作。下表是分工索引，不允许把表中文字当作运行时替代正文。仅按设计明确的差异改写。原版与本仓已有补强逐段比对，重复方法设一个权威正文，调用处实际取用。示例随格式适配，验收题面留在开发侧。
- 旧研究附录中的切换路线与已回滚的制作侧扩展不重启。原版来源与许可见正式设计末节，开发材料、参考仓库和本规划都不进入安装依赖。继续保留本仓多源、探索、外稿授权与成果管理。无强制采风、榜单、素材锁、模型选择或制作问卷。
- 每批先核前批批准范围、实际文件、合并提交、测试、审读证据、遗留和依赖，再从最新 main 开始。后续如获建单授权，父单统管覆盖和依赖，子单逐条带入对应章节、文件、用例和链接。设计反向关联在建单阶段单独列明，不借实施白名单改设计。只有“执行实现”启动当批，范围内连续修正至验收，合并另行确认。
- 前序只能使用已合并实物。尚未迁移的消费者先以当前可执行路径和合成输入试用，正式消费者合并后重跑真实交接。只有当前批交付的能力可以标已验。流程文件在01完整给出规则，专业能力逐批替换，不能用未来文件、空段、临时开关、第二入口或预填通过值填补依赖。中间版本须保住既有直达能力。
- 下面每个文件是允许修改的上限。一个批次中没有需要修改的文件不制造差异。阅读、调用及回归不等于修改许可。全程排除制作包、根脚本、工作流、README、AGENTS、历史研究、项目和原稿。不得恢复 #1193，不进入项目 P12。仅使用临时合成材料。

## 为什么这样拆

1. 当前 SKILL.md 已经有八个入口。screenplay.py 的 assemble 按单任务分发，write 读取三份资源，plan 单读规划，dialogue 会带外稿，external 不按时长、保护和调序补齐资料。独立委托和完整委托需分开测试。01负责确定范围和阶段通道，专业批次各自负责真的读到对应方法。
2. 从规划基线12份编剧测试静态数得64个 test_ 方法，和研究的历史运行数量相符。此数量不能作为新批次的通过证据。source 的资源列表、story 与 planning 的单文件返回、writing 的三文件数量、independent_runtime 的返修四项集合都要区别任务核实。保留单项独立性，完整委托另验必要段落与无关内容。禁止把等值断言直接改成“非空”。
3. 先做人物、故事、分集，才有对白称呼、知情和时点的消费依据。把对白和可拍性放到外稿完整改写之前，避免06先开放许可却缺诊断工具。01已经保留现有外稿分流与保护，06不要求外部客户先完成②③④。原圆桌中属于主笔的部分前置到07，盲审分别由08、09覆盖。10从实际版本证据恢复，11只验证，不接收前批漏做的功能。
4. 本仓保留 resolve、assemble、check、impact、freeze、revise、publish、export、recover 九种操作。每批脚本只处理该批可复算的后果。没有消费方就不增字段。人工判据不变成固定词、栏目存在、计次或分数。不会增设原版工具壳、阶段打卡或 Agent 行为记录。

[main 723f9039](https://github.com/dehuadong/novel-to-drama/tree/723f90393134c2e910046b965b4e67776bb3c9f7) · [AGENTS.md](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/AGENTS.md) · [#1250 九维研究](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md) · [#1252 正式设计](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md) · [老李漫剧固定版](https://github.com/dehuadong/manju-laoli-skill/tree/9dcdc52816e68e28134e738a6d3b4ea5d801e731)

## 批次总表

序号是主责，合并次序从上到下。区段、原式与表均只算主承载，其他批次必须按依赖复用。09 和10的非围栏模板与输出要求另见交件表及逐批验法。

| 批次 | 白名单文件数 | 原段 | 原式 | 原表 | 首验范围 |
|---|---|---|---|---|---|
| 01 受理、六阶段推进与会话恢复 · [#1255](https://github.com/dehuadong/novel-to-drama/issues/1255) | 6 | 17 | 11 | 4 | 甲01–03、乙01／来源、S01–03、交01、09、12 |
| 02 人物开发、角色识别与世界约束 · [#1256](https://github.com/dehuadong/novel-to-drama/issues/1256) | 3 | 13 | 8 | 1 | 乙01、乙02／身份、乙03／换人、人物12项、八试、14个失败项 |
| 03 全剧圣经、改编因果与容量 · [#1257](https://github.com/dehuadong/novel-to-drama/issues/1257) | 4 | 12 | 5 | 4 | 乙02、乙03／事件、乙04／容量、故事15项 |
| 04 排集交互、九遍规划、详卡及兑现 · [#1258](https://github.com/dehuadong/novel-to-drama/issues/1258) | 5 | 22 | 8 | 10 | 乙03–04、交02–04、11–12、七问、十二问、逐集十项 |
| 05 对白、七维诊断、声音与可拍性 · [#1259](https://github.com/dehuadong/novel-to-drama/issues/1259) | 7 | 34 | 12 | 30 | 丙02–03、甲06／锁词、E及N分项见后表 |
| 06 外稿体检、授权、候选与回签 · [#1260](https://github.com/dehuadong/novel-to-drama/issues/1260) | 5 | 8 | 7 | 5 | 甲03–10、交05、甲11的编剧侧交10核验 |
| 07 主笔、戏核单、逐项校核与跨批连读 · [#1261](https://github.com/dehuadong/novel-to-drama/issues/1261) | 6 | 20 | 12 | 2 | 丙01–03、C01–C25、S04、交06、40个失败项及十二问 |
| 08 冻结、五席独立评审与批末决定 · [#1262](https://github.com/dehuadong/novel-to-drama/issues/1262) | 4 | 14 | 9 | 4 | 丁01–02、丁03／接受风险、交04、07 |
| 09 一次返修、十二项回归与复审 · [#1263](https://github.com/dehuadong/novel-to-drama/issues/1263) | 5 | 4 | 0 | 0 | 丁03、交08、交06与交07反向区分 |
| 10 选稿、恢复、变更影响与独立交付 · [#1264](https://github.com/dehuadong/novel-to-drama/issues/1264) | 6 | 3 | 0 | 0 | 甲11、戊01–03、S05–10、S13–14 |
| 11 独立安装、双向追溯和全链验收 · [#1265](https://github.com/dehuadong/novel-to-drama/issues/1265) | 1 | 0 | 0 | 0 | 全部63个原编号、交01–12、S11–12、十场贯通、七维与四层 |

## 逐批白名单与退出条件

唯一拟新增的运行资源是 six-stage-pipeline.md，其余均为现有文件。括号内为规划基线 723f9039 的测试方法数，只作定位。各测试文件承担同名职责，跨批复用时仅扩本批交接与反例。未列文件仍可运行回归。

### 01　受理、六阶段推进与会话恢复

**输入**　基线及现有八入口。

**文件白名单**

- 修订 `.agents/skills/screenplay-engine/SKILL.md`
- 新增 `.agents/skills/screenplay-engine/references/six-stage-pipeline.md`
- 修订 `.agents/skills/screenplay-engine/references/source-development.md`
- 修订 `.agents/skills/screenplay-engine/scripts/screenplay.py`
- 修订 `tests/test_screenplay_source.py`（现有7项）
- 修订 `tests/test_screenplay_independent_runtime.py`（现有1项）

**专业工作与交件**　入口先分完整委托、续作、局部诊断、已有成稿和纯制作。把八个正式锚点和现有专项保留在原处。六阶段文件一次交齐六行进入条件、全部交件、逐项自检、修复、锁定、待答、批末和两类评议。专篇拥有细则，流程拥有先后和停点。完整交付流程正文不等于后续专业迁移已验收。

**脚本和装配边界**　read、spans、resolve 按自然边界与有序片段回读。assemble 区别完整任务、恢复和单项，按任务装配流程相关段。用现有说明、方案或评审结论恢复当前问题、范围和版本。无决定时不写锁定。只有影响后续的选择才保留，不增加运行日志、模式命令或状态库。

**首验与退回**　先拿原创前提选 A，交来源说明后停止。换会话只改动机不能越过待确认。另用口述、视频缺轨、乱序分集与对标，证明可读部分可继续。移走流程文件时整剧应报告缺件，独立来源分析仍成立。交创意提案、材料索引及证据给人物。

把“先研究三章”“写整部”“续写”“只做制作”分开重放。材料充分而模式未定只问 A／B，研究在研究结论止步。A 每阶段交齐、逐项自检、修复后等同版确认。B 在授权内连续②–⑤，①仍核实际覆盖，任何未决权利、容量冲突均不可越过。⑤只到 READY_FOR_04R，A 确认送审，B 交⑥。每批每轮⑥都等用户决定。阶段采用、正式定稿和导出分开。修复与回退从最早失真的事实开始。

**设计行号**　[17-105](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L17-L105) · [107-130](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L107-L130) · [134-174](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L134-L174) · [268-285](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L268-L285) · [456-457](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L456-L457) · [475](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L475) · [490-491](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L490-L491) · [751-752](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L751-L752) · [773-774](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L773-L774) · [844-856](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L844-L856) · [886](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L886) · [1455](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1455) · [1655](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1655)

### 02　人物开发、角色识别与世界约束

**输入**　01 的来源位置、采用前提、权限。

**文件白名单**

- 修订 `.agents/skills/screenplay-engine/references/character-development.md`
- 修订 `.agents/skills/screenplay-engine/scripts/screenplay.py`
- 修订 `tests/test_screenplay_story.py`（现有6项）

**专业工作与交件**　以原版人物部分完整六件组织人物设定和人物索引。交角色层级、项目承诺、喜爱与成长、缺陷实损、记忆回收、关系、声音与称呼、世界七锚和人物四锚、外观变体、风格选择、书面提示拆分和长期展示。十类题材各验一组适用、一组误套。不得启动资产制作。

**脚本和装配边界**　character 装配与 records、audit 按角色身份、原句和版次核别名、同名、未知和引用覆盖。演员可如何表演、代价是否动人由编剧和读者验证。

**首验与退回**　同名两人隔卷改称，少见证人改变结局。删除证据、调换动机、保留同句换对象、让盲区不致任何损失，分别复验。只给下一位作者人物六件，要求能设计一次与缺陷相关的选择。03 再核世界和人物约束。

将人物十二项分别套入换名、剪影、盲听、换行动者、换关系对象、去缺陷、成长前后、下位作者写一场八试。查“高频配角”与“低频关键证人”能否正确识别。只有创意说明、视觉概念和人物事实，不能变成制作资产指令。

**设计行号**　[97](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L97) · [125](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L125) · [286-321](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L286-L321) · [476](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L476) · [493](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L493) · [609-624](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L609-L624) · [776](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L776) · [1457](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1457) · [1657](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1657) · [1681-1694](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1681-L1694)

### 03　全剧圣经、改编因果与容量

**输入**　01、02 的选定版本和未决事实。

**文件白名单**

- 修订 `.agents/skills/screenplay-engine/references/story-bible.md`
- 修订 `.agents/skills/screenplay-engine/scripts/screenplay.py`
- 修订 `tests/test_screenplay_story.py`（现有6项）
- 修订 `tests/test_screenplay_planning.py`（现有8项）

**专业工作与交件**　三遍读源、四层梗概、大弧、角色选择与世界规则、反派能力基线、七种处理及重排六门。原流程211–227没有独立标题，整段进入对手基线。交主文、分册、改编与容量及因果事实。给下限、建议、上限与不可拆事件，不替④选定总数。

**脚本和装配边界**　story、examine、audit、impact 分开事实序与呈现序，核事件、知识、物件、承诺、依据和受影响对象。只取采用的人物约束，禁止再造展示包。

**首验与退回**　同样字数增加不可拆的选择应影响容量判断。删去证词、倒置得知时间、给反派一次虚胜、把重排建议伪装成已确认，逐项回源。给分集者同版成果，能指出首个决策、保留事件和未决损失。

同时测两套七种动作。故事蓝图是必留、压缩、合并、外化、候选重排、延后、禁改。执行动作是 KEEP、COMPRESS、MERGE、VISUALIZE、REORDER_AUTHORIZED、DELETE_REDUNDANT、CONNECTIVE_INFERENCE。各自按实际含义取用。候选不能等于批准，延后不能等于删除。角色和世界锚由②定、③在事件中再验。

**设计行号**　[98](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L98) · [126](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L126) · [323-351](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L323-L351) · [477](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L477) · [494-495](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L494-L495) · [625-642](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L625-L642) · [753-754](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L753-L754) · [776](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L776) · [1457](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1457) · [1696-1698](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1696-L1698)

### 04　排集交互、九遍规划、详卡及兑现

**输入**　01 的问题恢复与03的容量、人物事件版本。

**文件白名单**

- 修订 `.agents/skills/screenplay-engine/references/episode-planning.md`
- 修订 `.agents/skills/screenplay-engine/scripts/screenplay.py`
- 修订 `tests/test_screenplay_planning.py`（现有8项）
- 修订 `tests/test_screenplay_story.py`（现有6项）
- 修订 `tests/test_screenplay_independent_runtime.py`（现有1项）

**专业工作与交件**　集数门在详细规划前生效。A 未选发菜单，B 未指定按专篇自动智能推荐。明确自定义但缺数字时两者均只追问。容量审计先于越界确认。实现逐集九遍、长线窗口、节奏档、八类钩、断点与过渡、批次边界、结尾闭合。完整移入规划约定、总清单、逐集详卡含所有嵌套层。

**脚本和装配边界**　plan 按委托取模式、容量和上游，独立读法不强制重建项目。audit 与 impact 核精确数、主归属、回响、付款集、承接动作、改数影响。确认只对本次已告知损失有效。

**首验与退回**　跨会话“2”再“60”，另测60秒、第60集、先写三集、电影、已指定60与容量40–50。将两次交付改为重复主事件、断在同一动作、钩子两集不付，回九遍相应位置。交全剧总表、事件分配和每集完整方案，下一位主笔不得只拿梗概。

规划约定每一层和逐集卡每一层各做一份可读实物。逐个替换必留归属、承接时点、知情、入口时间、局部兑现、等待理由、人物版本及终局类型。逐条回指正文，不能为空卡。擅改数字不解除容量冲突。检三集同式、全剧同族、十集窗口和首十集对比，短篇没有第十集不补戏。

**设计行号**　[99](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L99) · [111](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L111) · [127](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L127) · [175-195](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L175-L195) · [352-391](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L352-L391) · [478](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L478) · [496](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L496) · [886](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L886) · [1459-1589](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1459-L1589) · [1656](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1656) · [1658](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1658) · [1700-1707](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1700-L1707)

### 05　对白、七维诊断、声音与可拍性

**输入**　02 的角色声口、03 的知情边界、04 的动作与时间。

**文件白名单**

- 修订 `.agents/skills/screenplay-engine/references/dialogue.md`
- 修订 `.agents/skills/screenplay-engine/references/shootability.md`
- 修订 `.agents/skills/screenplay-engine/scripts/screenplay.py`
- 修订 `tests/test_screenplay_dialogue.py`（现有3项）
- 修订 `tests/test_screenplay_continuity.py`（现有5项）
- 修订 `tests/test_screenplay_source.py`（现有7项）
- 修订 `tests/test_screenplay_writing.py`（现有4项）

**专业工作与交件**　合并来源尾段、圆桌诊断和纯对白通读、拟人化全文及包外声道与可拍性方法。方法正文只保留一处，单独诊断不加载整套评审。保留称呼轨迹、年代例外、克制档、七维逐句判断、四步重写、声道、可见性、动作来源、十二点节拍与四档桌读。

**脚本和装配边界**　dialogue、shootability 装配，dialogue、table_read 和 check_writing 处理可证实的保护、气口、重叠、停顿和独立反应。区分原版字量提示和用户时长。无可选绘图依赖仍给可读节拍。

**首验与退回**　同一句分别由上司、亲人说，公开与私下互换，合理公文口吻可留。换说话人、无依据知情、重写锁词必须查出。并发动作取占用区间，另加沉默；无时长不据秒拒稿。交同版对白与动作依据给06和07。

同一台词先按原版识别再按本仓任务复核。四档口速试相邻边界、换气、重音、拖尾、声画同时与静默。用无对白行动场、叙述、内心、画外对话和屏上文字对比。编剧明确谁发声、谁听到及后果，实际镜行、投喂余量与后期音色不进入净稿。

**设计行号**　[427-445](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L427-L445) · [775](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L775) · [777](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L777) · [785](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L785) · [824](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L824) · [1659-1660](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1659-L1660)

### 06　外稿体检、授权、候选与回签

**输入**　01 的成稿判型、04 过渡、05 语言与桌读。

**文件白名单**

- 修订 `.agents/skills/screenplay-engine/references/external-script.md`
- 修订 `.agents/skills/screenplay-engine/scripts/screenplay.py`
- 修订 `tests/test_screenplay_external.py`（现有9项）
- 修订 `tests/test_screenplay_dialogue.py`（现有3项）
- 修订 `tests/test_screenplay_source.py`（现有7项）

**专业工作与交件**　保留原版全部外稿段落和示范，先体检五项，再按用户决定走沿用、只补、改写、退回、暂缓。六种补法定位到原场句，调序时取04相关过渡，触发对白或时长才取05对应段。交评估、获准候选和逐处对照。

**脚本和装配边界**　external、decisions、duration、check 继承项目、集、场、句范围，五种台词权限与自然、定值、区间做全部15组。原件、候选、处理许可、接受决定四者分别绑定。

**首验与退回**　无声成稿、隐含完整、只缺交接、缺核心事件逐个判。只补动作不得发明越权事件。分别改标点、意图、泄露时点，测拒签、局部同意、换文重签和撤回。核原件始终未变，待签候选不得成为当前版本。

三类保护分别叠加宽泛许可。自定义两段不连续，夹在中间的句子必须不动。每个时长与每档权限交叉，选一集单独覆盖，向另一个方向再测一次。沿用原件不复制，修改另存，签后换文失效，按原范围回读核实。

**设计行号**　[104](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L104) · [197-236](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L197-L236) · [458](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L458) · [480](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L480) · [492](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L492) · [775](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L775) · [887](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L887) · [1455](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1455) · [1661](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1661)

### 07　主笔、戏核单、逐项校核与跨批连读

**输入**　01–06 已有流程、承诺、语言及授权边界。

**文件白名单**

- 修订 `.agents/skills/screenplay-engine/references/script-writing.md`
- 修订 `.agents/skills/screenplay-engine/scripts/screenplay.py`
- 修订 `tests/test_screenplay_writing.py`（现有4项）
- 修订 `tests/test_screenplay_continuity.py`（现有5项）
- 修订 `tests/test_screenplay_dialogue.py`（现有3项）
- 修订 `tests/test_screenplay_independent_runtime.py`（现有1项）

**专业工作与交件**　第一集前交全剧策略。逐集先回读四级依据，写简报和场次，工序6写正文前交不超过150字的D1—D5，完成十工序、七轮、核销、创作笔记、五视角建议和25项正文校核。圆桌原文549–878的开篇、桥接、净稿和结构合同提前在主笔可读。逐集、批次、全剧三级连读，止于可送审。

**脚本和装配边界**　write 要同时拿到三份主笔资源及流程批次段。writing_context 真实读前集，table_read 与 check_writing 复用05。对照原校验器的识别与误报，接续依据由现有 resolve 和实际稿件生成。原格式可复算的检查逐条比，保留专业例外。

**首验与退回**　删除关键动作却保留核销、让前集摘要与原稿矛盾、变更持物人、让回声变复读、结局硬塞下一钩，逐项复读。上批末集全文＋本批全部＋下批首卡，首末批按真实边界。交策略、净稿、审读依据、连续性与批末交接，盲读能独立复述。

把可表演的正文交给未看说明的读者。逐条删去或反转必要行动，保留全部元数据，仍应识别实际损失。十工序、七轮、五视角、每个视角两问和改法分别对照正文。用户可全选、局部选或全拒。写前戏核单、写后核销与交付净稿分层，禁止恢复导演制作职责。

**设计行号**　[100](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L100) · [128](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L128) · [238-240](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L238-L240) · [392-425](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L392-L425) · [479](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L479) · [497-498](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L497-L498) · [503-603](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L503-L603) · [644-676](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L644-L676) · [777](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L777) · [782-786](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L782-L786) · [820-835](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L820-L835) · [858-870](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L858-L870) · [1591-1601](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1591-L1601) · [1663](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1663) · [1711-1777](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1711-L1777)

### 08　冻结、五席独立评审与批末决定

**输入**　07 同版全批净稿与上游依据。

**文件白名单**

- 修订 `.agents/skills/screenplay-engine/references/roundtable.md`
- 修订 `.agents/skills/screenplay-engine/scripts/screenplay.py`
- 修订 `tests/test_screenplay_review.py`（现有4项）
- 修订 `tests/test_screenplay_independent_runtime.py`（现有1项）

**专业工作与交件**　按原评审前半保留分席模板、六硬门、反捧杀、分歧与少数意见、八步讨论、评分、任务、报告、本批十二件及全剧回查。原评先隔离形成再查源。主笔自读不算独立首读。两种模式每个等级都停在选择，选择2只进入一次授权。

**脚本和装配边界**　freeze、review_request、review_score 核正文集合、轮次、证据和单位。原始十分制与已折算分只转一次，席位按25、25、17、17、16加权，不用舍入结果判档。脚本不能证明读者独立。

**首验与退回**　两模式×四等级×首审及复审，首审本批做，复审09复做。70、80、90及略低、单席低、追看不足、高分硬门失败。漏席、泄分、摘要代全文、复制原评应拒绝独立结论。模拟替代须用户明示本批同版，风险接受不替代模拟许可。

每席至少三处集场短语、各三项强弱及追看和弃看依据。换同一份文稿但先暴露旧总分，该轮首读降级。只有隔离读者重做才能恢复独立结论。按原始8分来源折9.6、十项都8得80验证单位。总分92未达S且满足A应降A，硬门失败仍 NOT_READY。

**设计行号**　[101](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L101) · [129](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L129) · [238-245](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L238-L245) · [459](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L459) · [481](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L481) · [499](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L499) · [678-699](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L678-L699) · [755](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L755) · [778](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L778) · [888](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L888) · [1603](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1603)

### 09　一次返修、十二项回归与复审

**输入**　06 的保护、07 的写作输入、08 的冻结实物与决定。

**文件白名单**

- 修订 `.agents/skills/screenplay-engine/references/revision.md`
- 修订 `.agents/skills/screenplay-engine/scripts/screenplay.py`
- 修订 `tests/test_screenplay_revision.py`（现有2项）
- 修订 `tests/test_screenplay_review.py`（现有4项）
- 修订 `tests/test_screenplay_independent_runtime.py`（现有1项）

**专业工作与交件**　原稿与原评冻结。按来源、人物、故事、分集、正文顺序做理解简报，最后看意见。逐项采纳、合并或举证拒绝，选择精修、单集或跨集重写。完整交十二件的内容、差异和十二项回归，另起冷读，重新请用户选择。

**脚本和装配边界**　revision 装配 revision 与主笔三份、相应保护和批次上下文。revise、revision_request 绑定同一旧稿组合、原评和离散授权范围。写入前自修和正式第二份候选分开处理。

**首验与退回**　许可只给第1、3场，改第2场必须失败。复用同意写第二版、以旧评诱导冷读、仅改一个词却让后场提前知情均退回。复审答“再看看”只解释，不能自动再改。交新候选、旧新对照、未改区复核与新轮结论给10。

用同一前稿分精修、单集和跨集三种必要范围对读。删改许可外的一个连接词、复用同一许可再交第二候选、先发旧评再让新读者冷读，各自必须发现。用户仅说“2”时先看正在等哪项决定。不得把一次返修改成自动迭代。

**设计行号**　[102](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L102) · [119](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L119) · [240-245](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L240-L245) · [481](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L481) · [500](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L500) · [700-737](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L700-L737) · [756](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L756) · [778](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L778) · [888](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L888) · [1605-1618](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1605-L1618)

### 10　选稿、恢复、变更影响与独立交付

**输入**　01–09 的有效前提、外稿决定、评审与返修版本。

**文件白名单**

- 修订 `.agents/skills/screenplay-engine/references/delivery.md`
- 修订 `.agents/skills/screenplay-engine/scripts/screenplay.py`
- 修订 `tests/test_screenplay_publication.py`（现有8项）
- 修订 `tests/test_screenplay_recovery.py`（现有7项）
- 修订 `tests/test_screenplay_continuity.py`（现有5项）
- 修订 `tests/test_screenplay_independent_runtime.py`（现有1项）

**专业工作与交件**　来源、草稿、评审、定稿和按需交付。以当前有效索引和同版依据恢复，不按时间、文件名、最高版本或导出包选稿。交查阅入口、定稿、必要的选择与撤回证据。仅明确要求时导出独立快照、合集或创作依据，无附加归档。

**脚本和装配边界**　check_candidate、validate_group、stale_items、selection、publish、commit_index、rebuild、recover、export 和 impact 各守原职责。分开预检和实际切换、当前组合和历史交付。滚动快照只作导航，不代替回读。

**首验与退回**　试异文同名、同文换名、局部回签与跨集共同承诺、重复及并发、中断、旧交付、删索引、删决定、改上游。60集只请求第3集，分别量读盘和返回。对比全新重建，关联项准确待验，独立项与旧交付不变。

依据真实使用边计算直接与传递影响。试第一集留下钥匙，第二集改为未交，第三集仍开门。分别拒绝、只接受第二集、两集一起修后确认、制作方明确指定旧版。没有交接依据不能合并为新连续组合。不得自动补情节或通知制作方切稿。

**设计行号**　[103](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L103) · [130](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L130) · [448-471](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L448-L471) · [482](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L482) · [490](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L490) · [501](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L501) · [757-765](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L757-L765) · [779-780](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L779-L780) · [822-835](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L822-L835) · [844-921](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L844-L921) · [1661-1662](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1661-L1662)

### 11　独立安装、双向追溯和全链验收

**输入**　01–10 均合并且逐项回读，未决专业问题留原批解决。

**文件白名单**

- 修订 `tests/test_screenplay_independent_runtime.py`（现有1项）

**专业工作与交件**　只在现有独立运行测试中补跨批合成任务。对照隔离原版与目标包；新环境中移去开发资料、旧五包、另一总控、绘图库。直接从自然任务和八入口取方法，在新会话续做。双总控只以指定剧本协作，不复引 #1246。

**脚本和装配边界**　无运行时修改权限。核对实际返回的章节、读盘、依赖和副作用，逐个移除关键输入再恢复。扫描旧锚点、命令、固定合稿和隐式依赖，历史研究不改。跨包仅做独立性与指定输入只读试验，S11 只用合成镜头事实纸面追责，不进入 P12。

**首验与退回**　换掉渡船题面，分别用原创现代无声场、跨卷改编、混合外稿、续作、单元剧和电影。查选版与撤回、旧稿未动、真实与模拟证据分列。缺真实独立会话时标未评，不能把整体验收写成全部通过。

分别检八入口直达、两种整剧程序、首批与中批及尾批、专项停点、真实决定缺失和全新重建。原版能读完整方法而本仓只返回摘要、原版例外成立但本仓误拒、同名文件实际错版均视为缺失。先定位原责任批，再单独处理，不在本批顺手修运行时。

**设计行号**　[25-38](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L25-L38) · [61-72](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L61-L72) · [894-921](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L894-L921) · [924-1017](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L924-L1017) · [1622-1675](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1622-L1675) · [1779-1805](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1779-L1805)

## 从测试文件反查责任

下表只列白名单中允许修改的批次。其他批次可以运行现有测试。文件均在 tests/，共用夹具在既有文件内按需扩充，不添加项目数据或测试专用运行接口。

| 文件 | 批次 | 对照和责任 |
|---|---|---|
| test_screenplay_source.py | 01、05、06 | 来源形态、真实片段、缺件恢复。05区分普通对白和有来稿背景的对白，06核外稿按条件组装。 |
| test_screenplay_story.py | 02、03、04 | 02角色证据与独立开发，03因果和容量，04验证同一容量诊断和重排决定进入规划。 |
| test_screenplay_planning.py | 03、04 | 03从未解决的前置与知识事实反查影响，04核集数分支、详卡、主归属、状态与兑现。 |
| test_screenplay_dialogue.py | 05、06、07 | 05声口、称呼、声道及例外，06锁词与许可，07在成稿中复核归属、次数及主用。 |
| test_screenplay_continuity.py | 05、07、10 | 05同步与非同步占时，07前集、回响、绝对时间和跨批，10重启后仍读同一选版。 |
| test_screenplay_external.py | 06 | 五项评估、六种补法、15组权限时长、重签和只读原稿。 |
| test_screenplay_writing.py | 05、07 | 05单独可拍性不误加载，07主笔装配、写前与写后次序、净稿与25项反向破坏。 |
| test_screenplay_review.py | 08、09 | 08评分、冻结、隔离与选择，09新轮无旧评分污染和再次停等。 |
| test_screenplay_revision.py | 09 | 离散授权、一个新组合、未改区和十二项回归。 |
| test_screenplay_publication.py | 10 | 组合选择、并发、重复、许可、导出、旧快照独立。 |
| test_screenplay_recovery.py | 10 | 名称与正文、依赖变化、缺决定、索引重建、定向读取量。 |
| test_screenplay_independent_runtime.py | 01、04、07–11 | 分别核入口与恢复、集数、主笔、隔离、返修、选版，11串联并移除外部依赖。 |

## 九维反向核验

| 维度 | 首次实做与再次取证 |
|---|---|
| 工作流 | 01定全链，02–09逐阶段以真实交件替换样本，10恢复未决，11从空目录和中途接手各走一次。 |
| 用户交互 | 01问模式，04问集数，06问处理与回签，07问建议，08问版本，09问新轮，10分选版与导出。交01–12逐轮不漏。 |
| 模板 | 对原式72处、表60张、正文内清单及嵌套字段逐个填写，删除承重内容再交给消费者，合法省略另验。 |
| 产出物 | 由委托与输入反推全量交件，逐件看内容、位置、范围、版次、保护与下一位读取，禁止仅验已报集合。 |
| 校验规则 | 各责任批按章节试验，05、07对照E和N，08评分，09复验，10重建。未触发的规则须举出适用边界。 |
| 专业资源 | 原版14份正文逐节迁入主承载，按下表处理交叉引用。移除研究与参考库后仍独立完成。 |
| 上下游依赖 | 01→02→03→04→07，05→06或07，07→08→09→08，已选原稿或获准版本→10。箭头表示实际消费，不强迫局部任务补历史。 |
| 适配差异 | 逐条核原要求、设计裁决、改写位置、未采用理由、替代能力与合法反例。固定版缺文件的对应判断单列，不能称原文已迁。 |
| 本仓保留 | 多来源、非强制采风、授权分开、原件只读、双总控独立、无强制汇编、无归档、无制作越权及无旧包依赖逐一反测。 |

**另换题面验证。** 试用合成的社区电台短剧。主持人答应替听障来电者保密，停播前必须决定是否公开一段求救录音。制作人只听到片尾，原始消息没有姓名。先让新读者指出谁听到哪段、为何现在必须决定。只改主持人话中的称呼，使制作人凭空叫出来电者姓名，外稿锁词和知情边界分别判断。恢复原称，改让制作人在公开场合听到本人授权，检查结果能否因新增事实而改变。再把授权换成仅准收听，仍不得公开。用同一批的两版作冻结、拒绝、局部回签和撤回试验，下一批不得沿用废稿。另取无声场和跨年代样本，避免一个例子充当全域证据。

## 逐文件逐章分工

两份已合并文档与固定版逐段互查。14份、4818行、147个连续范围、405个围栏外标题。每个标题的责任批与目标文件均继承本行，具体小节从所列起行至下一同级或更高层级标题。跨段时按段分配，标题前正文、行内示例和末段也在范围内。原文列直达底稿，研／设分别为两份文档的行号。每个子节单独做成立、合法变体、破坏一个承重事实、修复后原门复验四种对照，不能只验父标题。

### sd-script-engine/SKILL.md

固定版 227 行，21 个标题。

| 批次 | 原文 | 原小节与起行 | 目标文件 | 必须保留和消费的内容 | 专项反例或适配试验 | 研／设 |
|---|---|---|---|---|---|---|
| 01 | [1–45](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L1-L45) | 12 sd-script-engine · 剧本创作与小说改编引擎 · 16 一、角色定位 · 22 二、与总控和套装的关系 · 30 三、触发词与进入 · 38 四、来源与事实权威链 | SKILL.md | 受理触发与权威链。保留独立剧本委托，排除总控前置安装 | 甲03　改入口，去套装安装依赖；只有材料诊断时不得进入创作 | [562](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L562)／[1033](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1033) |
| 01 | [46–73](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L46-L73) | 46 五、工作流程：前置素材来源锁确认 → 外来剧本检测 → 模式选择 → 六阶段 → 门禁 · 48 第 -1 步：前置素材来源锁确认（〇 · 1 · 先于模式选择） | source-development.md | 对标、热点保留证据性质，不强加四选一、采风和来源锁 | 乙01　替换来源锁；不给情报卡仍能交结构借鉴 | [563](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L563)／[1034](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1034) |
| 06 | [74–97](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L74-L97) | 74 第 -0.5 步：外来剧本检测与润色层（★ 新增 · 只在「成型剧本」输入时触发） | external-script.md | 成稿判断先于模式。混合材料按段区分，评估后才问补法 | 甲03　替换路由；去掉对白保留完整行动仍判成稿 | [564](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L564)／[1035](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1035) |
| 01 | [98–112](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L98-L112) | 98 第 0 步：模式选择 | SKILL.md | 只在新创作缺执行模式时显示两项 | 交01　移入编剧入口；回复B不得二次问模式 | [565](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L565)／[1036](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1036) |
| 07 | [113–123](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L113-L123) | 113 第 0.5 步：剧本前《导演戏核思考单（D1~D5）》（★ V9.0.0 必过门 · 写正文前先想清“为什么”） | script-writing.md | 正文前逐集交五问，后按同版动作核销 | 丙01　移至动笔前；删掉正文转折再查D2 | [566](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L566)／[1037](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1037) |
| 01 | [124–157](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L124-L157) | 124 六阶段链 · 144 项目状态 · 154 分集选择门 | six-stage-pipeline.md | 逐步和连续都逐阶段交实物。状态读已有决定，集数由专篇消歧 | 交03　分集专篇优先；恢复时只问缺失总数 | [567](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L567)／[1038](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1038) |
| 08 | [158–177](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L158-L177) | 158 圆桌审核与用户决策门 · 174 精修与复审 | roundtable.md | 按本轮选择接受或改一次，复审无旧授权 | 交08　改由编剧主持；换轮不得继承授权 | [568](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L568)／[1039](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1039) |
| 01 | [178–203](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L178-L203) | 178 长剧批次合同 · 190 六、规则库索引 | six-stage-pipeline.md | 跨批必须有末集全文与下一动作；索引不能代替所指内容 | S04　上批末句与摘要矛盾时读全文 | [569](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L569)／[1040](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1040) |
| 10 | [204–227](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L204-L227) | 204 七、阶段校验方式 · 208 八、最终交付 · 220 九、禁止越界 · 225 V9.0.0 增量挂件（融合 short-drama-factory v5.1） | delivery.md | 逐阶段查漏后才谈全剧完成；增量资源按实际路径核 | 戊01　最终清单改为生效视图；单批不得报全剧 | [570](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L570)／[1041](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1041) |

| 批次 | 类别与原行 | 原式或原列 | 目标文件与逐项验法 | 研／设 |
|---|---|---|---|---|
| 01 | 式 [52–62](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L52-L62) | 来源菜单→保留判型，排除四选一 | source-development.md · 材料说明收目标、来源、已知与待核，不显示四选一 | [785](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L785)／[1256](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1256) |
| 06 | 式 [78–90](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L78-L90) | 外稿识别→先评估 | external-script.md · 来稿评估逐片段判别，去采风、前置制作锁和自动改稿 | [786](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L786)／[1257](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1257) |
| 01 | 式 [102–110](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L102-L110) | 执行选择→缺模式才问 | SKILL.md · 模式只显示给未定的新项目，用户可直接说自然语言 | [787](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L787)／[1258](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1258) |
| 01 | 式 [126–140](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L126-L140) | 全程路由→替换总控依赖 | six-stage-pipeline.md · 项目按第二节交回，现成成果可跳过已满足部分 | [788](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L788)／[1259](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1259) |
| 08 | 式 [162–170](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L162-L170) | 批末选择→每轮必停 | roundtable.md · 审稿意见末尾保留两个动作和回复数字，旁列风险 | [789](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L789)／[1260](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1260) |
| 01 | 表 [SKILL.md 192–200](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L192-L200) | 文件  /  内容 | six-stage-pipeline.md · 索引改为本地入口，缺外部总控仍可写作 | [919](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L919)／[1390](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1390) |

### sd-script-engine/references/six-stage-pipeline.md

固定版 646 行，41 个标题。

| 批次 | 原文 | 原小节与起行 | 目标文件 | 必须保留和消费的内容 | 专项反例或适配试验 | 研／设 |
|---|---|---|---|---|---|---|
| 01 | [1–29](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L1-L29) | 1 六阶段编剧链总流程 · 9 一、六阶段总览 · 18 事实权威链（全链适用） · 24 阶段门禁与校验方式 | six-stage-pipeline.md | 六阶段和事实优先级。分清角色选择与剧情事实谁约束谁 | 交01　入口独立；来稿判断不能覆盖原文 | [576](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L576)／[1047](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1047) |
| 01 | [30–41](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L30-L41) | 30 阶段速查表 | six-stage-pipeline.md | 对照速查表和各专篇实物数，不能只取速查简称 | 戊01　原件并入同版成果；移去一项展示复查交接 | [577](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L577)／[1048](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1048) |
| 01 | [42–65](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L42-L65) | 42 二、两种制作模式 · 44 A. 逐步确认（STEPWISE） · 56 B. 完整执行（FULL_SCRIPT_PIPELINE） | six-stage-pipeline.md | 逐步等确认，连续遇授权冲突和每批审后停 | 交04　A停阶段、B停批末；缺权限两者均停 | [578](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L578)／[1049](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1049) |
| 01 | [66–92](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L66-L92) | 66 三、阶段①来源登记（摘要） · 76 四、阶段② IP 与角色开发 与 阶段③全剧开发圣经（摘要） · 83 五、阶段④分集规划（摘要） | six-stage-pipeline.md | ①②④摘要无③专节，③回全剧圣经下篇补齐 | 乙04　③从圣经补入；未定总数先比较容量 | [579](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L579)／[1050](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1050) |
| 07 | [93–144](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L93-L144) | 93 六、阶段⑤正式剧本：原作忠实剧本主编 · 97 6.1 核心结果 · 108 6.2 门禁与输入 · 118 6.3 来源权威链与退回规则 | script-writing.md | ⑤检查能否从选定来源直接进入，越过结局或压力漂移退原事件 | C04　已确认依据定位替代固定文件依赖；改变结局先问 | [580](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L580)／[1051](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1051) |
| 07 | [145–210](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L145-L210) | 145 6.4 主笔标准（head-writer-standard） · 167 6.5 全剧先行：SERIES_SCRIPT_STRATEGY | script-writing.md | 主笔校准全剧策略、叙事视角和前后批写法 | 丙01　去掉一条承重支线再核弧间交点 | [581](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L581)／[1052](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1052) |
| 03 | [211–227](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L211-L227) | 反派能力基线 | story-bible.md | 主要对手的首战、有效往返和实胜随大弧查 | 乙03　先核首战优势再核三次换策；假胜利退弧 | [582](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L582)／[1053](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1053) |
| 07 | [228–278](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L228-L278) | 228 6.6 场次因果、观众理解与跨批连续性（scene-causality-and-audience） | script-writing.md | 逐场因果、观众理解、连续性和首尾动作对照 | C09　反向删除触发点，核下场是否无据 | [583](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L583)／[1054](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1054) |
| 07 | [279–319](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L279-L319) | 279 6.7 专业剧本模板：双层交付（professional-script-template） | script-writing.md | 分离净稿与审稿依据，保留表演提示 | C23　净稿转本仓场头，保留进出动作和声源 | [584](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L584)／[1055](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1055) |
| 07 | [320–410](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L320-L410) | 320 台词行格式规范（防解析歧义 · 粉丝实测反馈并入） | script-writing.md | 角色与通道消歧、关键句主用、核清单间字段差异 | 甲08　原台账归审读依据；旁白不得新增角色 | [585](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L585)／[1056](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1056) |
| 05 | [411–440](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L411-L440) | 411 6.8 台词与人物表达（dialogue-and-character） | dialogue.md | 对白按动机、关系和时点写，检查同声和知识越界 | 丙02　换掉说话人再验潜台词 | [586](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L586)／[1057](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1057) |
| 07 | [441–461](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L441-L461) | 441 6.9 逐集十道主编工序 · 454 6.10 长剧分批生产合同 | script-writing.md | 十道工序对照正文，批末交状态与未偿承诺 | 丙01　主笔交回编剧入口；对照十道工序与七轮 | [587](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L587)／[1058](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1058) |
| 07 | [462–483](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L462-L483) | 462 6.11 阶段⑤自检 · 472 6.12 阻断性失败标记 · 480 6.13 交付边界 | script-writing.md | 七轮与逐集逐批全剧三层检查。阻断未消不锁 | C25　全剧与本批结论分开；缺相邻集退回 | [588](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L588)／[1059](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1059) |
| 08 | [484–493](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L484-L493) | 484 七、阶段⑥五席圆桌审核（摘要） | roundtable.md | 主笔只送审，圆桌原评后分流 | 丁02　换评委视角仍须隔离首读 | [589](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L589)／[1060](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1060) |
| 09 | [494–520](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L494-L520) | 494 八、授权后精修或重写（04F） · 498 8.1 核心结果与质量目标 · 509 8.2 一次授权的边界 · 513 8.3 输入门禁 | revision.md | 许可、材料、保护不足不得开正式返修 | 丁03　用后来的意见篡改前提应驳回 | [590](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L590)／[1061](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1061) |
| 09 | [521–535](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L521-L535) | 521 8.4 八步精修/重写 | revision.md | 选最小充分修改，复验后交新轮次 | 丁03　跨集失约只改词不算修好 | [591](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L591)／[1062](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1062) |
| 09 | [536–567](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L536-L567) | 536 8.5 交付文件 · 555 8.6 阶段自检 | revision.md | 对照十二种输出和交接，缺回归依据不交盲审 | 丁03　按周期分放到原评与新稿各自位置，缺复核不得重审 | [592](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L592)／[1063](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1063) |
| 01 | [568–606](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L568-L606) | 568 九、全链禁止越界 · 572 十、反捧杀原则与创作笔记 · 576 10.1 反捧杀原则（最重要） · 594 10.2 每次输出必须附【创作笔记】 | six-stage-pipeline.md | 反捧杀要有证据，笔记要有真实不满 | 交06　笔记只随创作交回，删空泛自夸 | [593](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L593)／[1064](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1064) |
| 01 | [607–646](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L607-L646) | 607 10.3 五视角审稿（大纲/剧本定稿前必做） · 629 10.4 审稿处理规则 · 638 10.5 反捧杀提醒（硬性） | six-stage-pipeline.md | 五种读法各两问，用户选建议，复看要换角度 | 交06　只采纳一项其余不得改；二读转换关注点 | [594](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L594)／[1065](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1065) |

| 批次 | 类别与原行 | 原式或原列 | 目标文件与逐项验法 | 研／设 |
|---|---|---|---|---|
| 01 | 式 [11–14](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L11-L14) | 主线次序→看上游实物 | six-stage-pipeline.md · 从已确认阶段进入，去套装路由 | [795](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L795)／[1266](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1266) |
| 07 | 式 [238–251](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L238-L251) | 场次脊柱→查反制与退出 | script-writing.md · 审读依据逐场展开，后场反查前场退出变化 | [796](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L796)／[1267](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1267) |
| 07 | 式 [257–265](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L257-L265) | 观众理解→盲读复述 | script-writing.md · 详卡与盲读相互核对，理解失败先修正文 | [797](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L797)／[1268](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1268) |
| 07 | 式 [285–316](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L285-L316) | 净稿样本→去审稿注 | script-writing.md · 剧本.md 只交净稿，版本及约束随依据，样式见第五节 | [798](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L798)／[1269](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1269) |
| 07 | 式 [355–366](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L355-L366) | 原句台账→查主用及回响 | script-writing.md · 审读依据按原句定位，主用唯一，回声另列新增效果 | [799](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L799)／[1270](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1270) |
| 07 | 式 [378–405](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L378-L405) | 锁稿清单→与圆桌逐键核 | script-writing.md · 复用第六节，不预设 PASS，不在作品加25个打勾位 | [800](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L800)／[1271](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1271) |
| 01 | 式 [582–590](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L582-L590) | 泛评反例→给证据 | six-stage-pipeline.md · 反馈要指出正文位置、影响与修法 | [801](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L801)／[1272](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1272) |
| 01 | 式 [598–603](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L598-L603) | 创作笔记→给真实不满 | six-stage-pipeline.md · 每次创作交回附三项，不附在净稿 | [802](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L802)／[1273](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1273) |
| 01 | 式 [611–617](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L611-L617) | 五视角→各两问 | six-stage-pipeline.md · 编剧、制片、观众、平台、节奏各两问和改法，交用户取舍 | [803](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L803)／[1274](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1274) |
| 01 | 式 [621–627](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L621-L627) | 建议排序→按所选改 | six-stage-pipeline.md · 同一缺陷合并，优先级依损失确定，允许部分采用 | [804](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L804)／[1275](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1275) |
| 01 | 式 [640–644](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L640-L644) | 警示语→防止空赞 | six-stage-pipeline.md · 用反例复读意见，不能把警示语当创作成果 | [805](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L805)／[1276](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1276) |
| 01 | 表 [six-stage-pipeline.md 32–40](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L32-L40) | 阶段  /  进入条件  /  核心产出  /  锁定门禁（摘要）  /  细则 | six-stage-pipeline.md · 逐阶段交接指向本仓路径，不能少锚卡和因果表 | [920](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L920)／[1391](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1391) |
| 07 | 表 [six-stage-pipeline.md 191–201](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L191-L201) | 题材  /  核心推进  /  必须避免 | script-writing.md · 逐类删筹码复读，喜剧、动作和推理不能同一种推进 | [920](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L920)／[1392](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1392) |
| 07 | 表 [six-stage-pipeline.md 328–332](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L328-L332) | 禁止写法  /  后果  /  正确写法 | script-writing.md · 冒号与声道变体不得多造角色 | [920](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L920)／[1393](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1393) |

### sd-script-engine/references/source-registration.md

固定版 197 行，19 个标题。

| 批次 | 原文 | 原小节与起行 | 目标文件 | 必须保留和消费的内容 | 专项反例或适配试验 | 研／设 |
|---|---|---|---|---|---|---|
| 01 | [1–30](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/source-registration.md#L1-L30) | 1 来源登记与源头处理 · 7 一、来源登记 · 9 1.1 SOURCE_MANIFEST · 20 1.2 材料类型自动识别 · 24 1.3 长篇分块与合并 | source-development.md | 受理文件与范围，按段辨型，长篇合并时对账 | 甲01　来源索引替代强制目录；片段跨文件仍有序 | [600](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L600)／[1071](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1071) |
| 10 | [31–40](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/source-registration.md#L31-L40) | 31 1.4 项目状态文件 | delivery.md | 状态要从项目实物可恢复，单一文件名不作门槛 | S10　状态由有效实物恢复；删除运行日志结果相同 | [601](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L601)／[1072](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1072) |
| 01 | [41–77](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/source-registration.md#L41-L77) | 41 二、源头人物挖掘：全篇角色证据扫描 · 45 2.1 P1 分块扫描 · 63 2.2 P2 全篇合并 | source-development.md | 扫全篇人物证据，跨块按别名、行为和关系消歧 | 乙02　合并同人异名，区分同名异人 | [602](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L602)／[1073](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1073) |
| 01 | [78–94](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/source-registration.md#L78-L94) | 78 2.3 角色层级 · 87 2.4 通用性防线 · 91 2.5 完成条件 | source-development.md | 层级按叙事职责，稀少但必要者不能漏 | 乙03　删除只出现一次的关键见证人应影响线索 | [603](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L603)／[1074](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1074) |
| 01 | [95–132](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/source-registration.md#L95-L132) | 95 三、源本改编与裁剪：原作主导改编与删减审计 · 99 3.1 改编不是另写故事 · 109 3.2 四级来源比对 | source-development.md | 原作主导，逐级比事件、功能和落点 | C01　抵押换成赠与，沿四级找首次变义 | [604](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L604)／[1075](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1075) |
| 01 | [133–148](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/source-registration.md#L133-L148) | 133 3.3 七种改编动作 | source-development.md | 七种处理逐项验是否改变动机和后果 | 乙02　授权重排不得从候选自动推得 | [605](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L605)／[1076](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1076) |
| 01 | [149–175](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/source-registration.md#L149-L175) | 149 3.4 删减影响审计 | source-development.md | 删除从后续依赖倒查，断因果恢复 | C02　删除前置证据后付费点须失效 | [606](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L606)／[1077](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1077) |
| 05 | [176–197](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/source-registration.md#L176-L197) | 176 3.5 关键台词保护 · 188 3.6 禁止的「优化」 | dialogue.md | 原句保护保功能与时机，禁止借优化更换作品 | C13　保护对象的首次使用不得被回声抢占 | [607](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L607)／[1078](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1078) |

| 批次 | 类别与原行 | 原式或原列 | 目标文件与逐项验法 | 研／设 |
|---|---|---|---|---|
| 01 | 式 [122–131](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/source-registration.md#L122-L131) | 四级比对→原事件到场 | source-development.md · 审读依据对照原件、事件、详卡、场次，冲突按最早变义处修 | [811](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L811)／[1282](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1282) |
| 01 | 式 [153–164](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/source-registration.md#L153-L164) | 删减审计→验证接替功能 | source-development.md · 改编与容量及实际删改对照，缺接替不得删 | [812](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L812)／[1283](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1283) |
| 01 | 表 [source-registration.md 49–59](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/source-registration.md#L49-L59) | 字段  /  内容 | source-development.md · 分块出场、别名和关系反查到原句 | [921](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L921)／[1394](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1394) |
| 01 | 表 [source-registration.md 113–118](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/source-registration.md#L113-L118) | 层级  /  核对内容  /  不一致时处理 | source-development.md · 四层同一事件不能改变责任 | [921](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L921)／[1395](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1395) |

### sd-script-engine/references/external-script-polish.md

固定版 173 行，10 个标题。

| 批次 | 原文 | 原小节与起行 | 目标文件 | 必须保留和消费的内容 | 专项反例或适配试验 | 研／设 |
|---|---|---|---|---|---|---|
| 06 | [1–36](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/external-script-polish.md#L1-L36) | 3 外部剧本润色层（EXTERNAL_SCRIPT_POLISH · 剧本适配前置环节） · 7 一、这一层为什么必须存在（结构性断链） | external-script.md | 对比原稿与表演充分稿，分清缺叙事和缺呈现 | 甲04　调度充分的无专栏稿仍可照用 | [613](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L613)／[1084](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1084) |
| 06 | [37–62](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/external-script-polish.md#L37-L62) | 37 二、触发条件（何时必须走润色层） | external-script.md | 适配既有剧本和无声行动，短缺才提补法 | 甲03　替换格式触发；夹叙夹稿只评指定段 | [614](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L614)／[1085](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1085) |
| 06 | [63–82](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/external-script-polish.md#L63-L82) | 63 三、润色边界（硬约束 · 不可越权） | external-script.md | 原句、事件、人设和场序保护优先，不跨许可 | 甲06　原件不动；允许表演不准改词 | [615](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L615)／[1086](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1086) |
| 06 | [83–107](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/external-script-polish.md#L83-L107) | 83 四、润色产出物（六件 · 逐件交付） | external-script.md | 六件按原行给最小候选，不能漏相邻过渡 | 甲05　去制作编码，保留可观察位置及重音峰值 | [616](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L616)／[1087](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1087) |
| 06 | [108–128](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/external-script-polish.md#L108-L128) | 108 五、回签流程（强制 · 不得跳过） | external-script.md | 回签允许只取一部分。未签不得自动采用 | 甲10　分项回签后拒绝一项应反查剩余动作 | [617](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L617)／[1088](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1088) |
| 06 | [129–150](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/external-script-polish.md#L129-L150) | 129 六、落点与命名 · 139 七、与下游的接线 | external-script.md | 三件落点与交接，交有效文字而非制作前置流程 | 甲11　改成本仓草稿与来稿评估；不送制作状态 | [618](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L618)／[1089](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1089) |
| 06 | [151–173](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/external-script-polish.md#L151-L173) | 151 八、⛔ 禁止事项（违规即退回） · 162 九、与「六阶段链」的分工（改前必读） | external-script.md | 来稿保留身份，不把审读变成从零改编 | 甲07　禁止把优化当换名重做 | [619](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L619)／[1090](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1090) |

| 批次 | 类别与原行 | 原式或原列 | 目标文件与逐项验法 | 研／设 |
|---|---|---|---|---|
| 06 | 式 [15–17](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/external-script-polish.md#L15-L17) | 简稿→识别缺口 | external-script.md · 外稿识别例，不能当唯一可接收格式 | [818](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L818)／[1289](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1289) |
| 06 | 式 [21–29](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/external-script-polish.md#L21-L29) | 旧路由→不把润色强加来稿 | external-script.md · 取代原强制润色路径，改成评估、授权、候选、回签 | [819](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L819)／[1290](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1290) |
| 06 | 式 [49–55](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/external-script-polish.md#L49-L55) | 判定题→逐场核 | external-script.md · 来稿评估逐场给足够、可补、缺依据或不适用 | [820](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L820)／[1291](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1291) |
| 06 | 式 [96–104](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/external-script-polish.md#L96-L104) | 夹注例→只改授权层 | external-script.md · 新稿与原位置一一对应，去表演编码要求，原句锁定 | [821](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L821)／[1292](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1292) |
| 06 | 式 [112–123](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/external-script-polish.md#L112-L123) | 逐项回签→拒绝项剔除 | external-script.md · 用户确认可逐项拒绝，剩余候选重新验衔接 | [822](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L822)／[1293](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1293) |
| 06 | 式 [164–171](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/external-script-polish.md#L164-L171) | 分流→已有成稿直达 | external-script.md · 混合输入按范围拆，来源与外稿不互斥 | [823](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L823)／[1294](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1294) |
| 06 | 表 [external-script-polish.md 41–45](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/external-script-polish.md#L41-L45) | 序  /  条件  /  说明 | external-script.md · 无声成稿和混合文件分别判 | [922](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L922)／[1396](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1396) |
| 06 | 表 [external-script-polish.md 67–73](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/external-script-polish.md#L67-L73) | 层  /  允许  /  ⛔ 禁止 | external-script.md · 未授权不补事件，授权外一字不动 | [922](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L922)／[1397](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1397) |
| 06 | 表 [external-script-polish.md 85–92](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/external-script-polish.md#L85-L92) | #  /  产出物  /  从什么补到什么样  /  落点 | external-script.md · 六项各缺一项，已由正文证明则不强补 | [922](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L922)／[1398](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1398) |
| 06 | 表 [external-script-polish.md 131–135](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/external-script-polish.md#L131-L135) | 文件  /  位置  /  内容 | external-script.md · 改用本仓来稿评估和草稿，原稿只读 | [922](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L922)／[1399](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1399) |
| 06 | 表 [external-script-polish.md 141–145](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/external-script-polish.md#L141-L145) | 下游  /  从润色稿拿到什么 | external-script.md · 交用户指定的有效剧本，不自动发往制作 | [922](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L922)／[1400](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1400) |

### sd-script-engine/references/story-bible-and-ip.md

固定版 805 行，69 个标题。

| 批次 | 原文 | 原小节与起行 | 目标文件 | 必须保留和消费的内容 | 专项反例或适配试验 | 研／设 |
|---|---|---|---|---|---|---|
| 02 | [1–33](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L1-L33) | 1 IP 与角色开发 · 全剧开发圣经 · 13 上篇 · 阶段② IP 与角色开发 · 15 1.1 门禁与输入 · 23 1.2 开发顺序 | character-development.md | 先定覆盖、来源权威和开发顺序 | 乙02　合并跨块前遗漏一个别名不能声明全源 | [625](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L625)／[1096](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1096) |
| 02 | [34–85](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L34-L85) | 34 1.3 项目承诺卡 · 54 1.4 角色灵魂卡与 SOUL_ENGINE | character-development.md | 受众承诺约束两难，人物内核以决定而非性格词验 | 乙03　删除两难中的损失后重做人设 | [626](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L626)／[1097](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1097) |
| 02 | [86–111](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L86-L111) | 86 1.5 观众喜爱路径 AUDIENCE_AFFECTION_MODEL · 102 1.6 关系引擎矩阵 | character-development.md | 喜爱路径要有观众见到的证据，按对象设计关系 | 乙03　把保护动作换给陌生人检查关系独有性 | [627](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L627)／[1098](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1098) |
| 02 | [112–148](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L112-L148) | 112 1.7 五类记忆点 MEMORY_ANCHOR_SYSTEM · 122 1.8 可表演与声音卡 PERFORMANCE_AND_VOICE | character-development.md | 记忆写首次、变化、回收和限用，声音做可演试读 | 丙02　主角、对手同用一种口头禅，检查记忆漂移 | [628](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L628)／[1099](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1099) |
| 02 | [149–180](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L149-L180) | 149 1.9 成长地图与长期生命力 · 164 1.9.1 能力与认知起点（★ 新增 · 治「主角开局满级、零认知转变」） | character-development.md | 对照成长前后和能力盲区，不能先拥有解法 | 乙03　去掉盲区导致的损失，成长验收失败 | [629](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L629)／[1100](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1100) |
| 02 | [181–192](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L181-L192) | 181 1.10 IP 设计规则：CHAR / LOOK / VOICE · 189 1.11 视觉身份与 IP 包装 | character-development.md | 区分角色恒定身份与变体 | 乙03　只换雨衣不得生成另一个人 | [630](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L630)／[1101](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1101) |
| 02 | [193–226](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L193-L226) | 193 ★ WORLD_ANCHOR_CARD · 世界锚卡（新增 · 阶段③ 强制产出） | character-development.md | 世界锚七条检查年代、必现禁现和依赖变更 | 乙04　原图像检查改文字约束；古代物证换成扫码须回源 | [631](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L631)／[1102](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1102) |
| 02 | [227–252](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L227-L252) | 227 ★ CHARACTER_ANCHOR_CARD · 人物锚卡（新增 · 阶段③ 强制产出） | character-development.md | 人物锚四条查年龄、形体、身份误认与漂移 | 乙03　原图像检查改文字辨认；改制服不得改变职业 | [632](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L632)／[1103](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1103) |
| 02 | [253–300](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L253-L300) | 253 VISUAL_IDENTITY_SYSTEM · 268 三秒识别与去装饰 · 280 风格评分 · 284 身份提示词拆分 · 288 IP_PRESENTATION_PACKAGE | character-development.md | 去装饰辨认，给风格比较、身份拆分和展示理由 | 乙03　去掉色彩后试辨认；风格按实际画幅复核 | [633](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L633)／[1104](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1104) |
| 02 | [301–341](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L301-L341) | 301 1.12 跨题材 IP 适配器 · 305 通用核心不变 · 309 题材侧重点 · 331 跨题材检查 · 335 1.13 概念图模式 | character-development.md | 跨题材按压力和规则调整，概念图模式不替代人物 | S01　改为现实悬疑，禁止靠超能力解题 | [634](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L634)／[1105](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1105) |
| 02 | [342–377](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L342-L377) | 342 1.14 IP 质量门 · 346 十二项质量门 · 367 八项识别与互换测试 | character-development.md | 十二门与八试。辨不出人回行为和声音 | 乙03　对每个未过项用对应互换试验复读 | [635](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L635)／[1106](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1106) |
| 02 | [378–400](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L378-L400) | 378 退回标记 · 397 主编与观众双读 | character-development.md | 失败按人物问题退回，主编与观众分别验证 | 乙03　主编可解释但观众无法辨人仍退回 | [636](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L636)／[1107](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1107) |
| 02 | [401–425](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L401-L425) | 401 1.15 固定交付：阶段②IP包 · 412 主编验收门 · 418 1.16 下游使用契约 · 422 1.17 阶段②禁止越界 | character-development.md | 六件对照交接内容，锁角色不是抢写剧情 | 戊01　展示与技术依据分节；只交身份表不合格 | [637](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L637)／[1108](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1108) |
| 03 | [426–461](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L426-L461) | 426 下篇 · 阶段③全剧开发圣经 · 428 2.1 门禁与输入 · 448 2.2 三遍通读 | story-bible.md | 圣经先核原件、角色版本和三遍通读范围 | 乙02　缺末块时只交局部判断 | [638](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L638)／[1109](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1109) |
| 03 | [462–494](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L462-L494) | 462 2.3 P1 分块事实提取 与 P2 全局增量合并 · 468 2.4 P3 全剧开发与改编诊断 · 474 2.5 原始创意 DNA · 489 2.6 类型与受众合同 | story-bible.md | 分块合事实、分离推断，找创意机制和受众承诺 | 乙01　把口述推断误写成事实必须退来源 | [639](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L639)／[1110](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1110) |
| 03 | [495–533](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L495-L533) | 495 2.7 一句话故事与多层梗概 · 506 2.8 世界观和规则 · 516 2.9 价值观与主题冲突 · 524 2.10 人物故事小传 | story-bible.md | 四层梗概、世界规则、价值选择与人物履历互校 | 乙03　四层梗概的结局责任人不同，回事实链 | [640](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L640)／[1111](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1111) |
| 03 | [534–589](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L534-L589) | 534 2.11 全剧大纲与大弧 · 536 核心问题 · 540 ARC 大弧卡 · 570 IP_ARC_BINDINGS | story-bible.md | 外部内部关系世界四问进弧。角色约束实际改变弧 | 乙03　把能力交给另一人后核弧的可行性 | [641](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L641)／[1112](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1112) |
| 03 | [590–645](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L590-L645) | 590 事件因果账 · 610 2.12 信息差、伏笔、状态与赌注账本 · 612 信息差矩阵 · 620 伏笔与回收账 · 630 状态连续账 · 634 赌注与后果阶梯 | story-bible.md | 事件有因有果，知情、伏笔、状态、代价各有承担者 | C06　同时核观众、证人、对手分别知道什么 | [642](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L642)／[1113](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1113) |
| 03 | [646–657](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L646-L657) | 646 情感证据链 · 650 2.13 商业追看承诺 | story-bible.md | 情感以可见行为证明，商业节点要有叙事支撑 | C11　情感承诺必须改变策略 | [643](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L643)／[1114](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1114) |
| 03 | [658–674](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L658-L674) | 658 2.14 固定交付：02_STORY_BIBLE | story-bible.md | 主文与各分册、账本、清单、交回逐件核对 | 戊01　原十组映射分册；仅有总纲不能交④ | [644](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L644)／[1115](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1115) |
| 03 | [675–711](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L675-L711) | 675 2.15 改编蓝图：七类改编决策 · 695 场景化候选（DRAMATIZATION_CANDIDATE） | story-bible.md | 七种决策与场景候选对原作，不能越界生造 | 乙02　删掉被合并角色的唯一功能必须恢复 | [645](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L645)／[1116](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1116) |
| 03 | [712–746](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L712-L746) | 712 2.16 混编、倒序与插叙：六项重排门禁 · 725 2.17 钩子候选池 | story-bible.md | 六道重排检查后仍是候选。钩子有支付事件 | 乙02　展示时间提前，不能使人物提前获知 | [646](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L646)／[1117](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1117) |
| 03 | [747–776](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L747-L776) | 747 2.18 系列容量诊断 · 757 2.19 集数区间与时长 | story-bible.md | 容量从事件推，不用短剧惯例反推 | 交02　无时长目标不锁秒；增一处不可拆选择再算 | [647](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L647)／[1118](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1118) |
| 03 | [777–805](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L777-L805) | 777 2.20 向分集阶段交接 · 785 2.21 失败模式与架构审计 · 793 2.22 阶段③自检与锁定 · 803 2.23 阶段③禁止越界 | story-bible.md | 交④前查十五项及失败模式，不能预排集号 | 乙04　给④试排，若须编造关键事件则退③ | [648](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L648)／[1119](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1119) |

| 批次 | 类别与原行 | 原式或原列 | 目标文件与逐项验法 | 研／设 |
|---|---|---|---|---|
| 02 | 式 [36–50](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L36-L50) | 受众承诺→查追看机制 | character-development.md · 角色设定的承诺和受众，交全剧比三类回报 | [829](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L829)／[1300](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1300) |
| 02 | 式 [60–82](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L60-L82) | 人格核心→选择要付代价 | character-development.md · 人物设定逐角色填写，身份版本在人物索引 | [830](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L830)／[1301](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1301) |
| 02 | 式 [90–98](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L90-L98) | 喜爱→指定见证场 | character-development.md · 试删关键付出，看喜爱来源是否仍有戏 | [831](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L831)／[1302](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1302) |
| 02 | 式 [124–143](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L124-L143) | 表演声音→逐人试读 | character-development.md · 声音以气口与攻防呈现，交主笔盲听 | [832](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L832)／[1303](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1303) |
| 02 | 式 [151–160](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L151-L160) | 成长→起点终点对照 | character-development.md · 角色初值到故事弧，分集按选择找前后变化 | [833](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L833)／[1304](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1304) |
| 02 | 式 [203–216](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L203-L216) | 世界锚→查时代漂移 | character-development.md · 世界时代与禁区给圣经，锚点查物证，图像生产另属制作 | [834](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L834)／[1305](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1305) |
| 02 | 式 [233–245](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L233-L245) | 人物锚→辨认错位 | character-development.md · 人物锚给人物设定和圣经，稳定身份映射，不造资产图号 | [835](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L835)／[1306](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1306) |
| 02 | 式 [348–363](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L348-L363) | 十二项→回人物实证 | character-development.md · 逐项从人物和下游反查，失败不许清空标记 | [836](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L836)／[1307](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1307) |
| 03 | 式 [542–562](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L542-L562) | 大弧→事件出口 | story-bible.md · 弧纲给分集总表，入口压力与出口债务成对 | [837](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L837)／[1308](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1308) |
| 03 | 式 [574–586](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L574-L586) | 人物弧→角色版本 | story-bible.md · 核角色版本与场次选择，缺点要有损失 | [838](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L838)／[1309](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1309) |
| 03 | 式 [594–606](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L594-L606) | 事件账→查前置 | story-bible.md · 因果依据中的事件、来源、前置与后果，人物不能提前获知 | [839](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L839)／[1310](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1310) |
| 03 | 式 [699–708](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L699-L708) | 场景候选→来源回查 | story-bible.md · 改编与容量的候选段，未选不得写进主线 | [840](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L840)／[1311](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1311) |
| 03 | 式 [763–773](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L763-L773) | 容量→给区间不锁数 | story-bible.md · 区间来自负荷，无秒数目标不填默认值，③不得锁数 | [841](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L841)／[1312](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1312) |
| 02 | 表 [story-bible-and-ip.md 104–106](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L104-L106) | 关系对  /  A 想从 B 得到  /  B 想从 A 得到  /  表面联盟  /  隐性冲突  /  不可说出口的话  /  可升级事件  /  最终选择 | character-development.md · 交换关系对象看利害是否变 | [923](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L923)／[1401](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1401) |
| 03 | 表 [story-bible-and-ip.md 616–618](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L616-L618) | 信息项  /  观众  /  主角  /  盟友  /  对手  /  释放事件  /  行动后果 | story-bible.md · 角色晚到时不能获得先前秘密 | [923](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L923)／[1402](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1402) |
| 03 | 表 [story-bible-and-ip.md 624–626](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L624-L626) | 账项  /  类型  /  种下事件  /  当时表层功能  /  二次提醒  /  计划回收事件  /  回收方式  /  状态 | story-bible.md · 删除回收后列未偿 | [923](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L923)／[1403](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1403) |
| 03 | 表 [story-bible-and-ip.md 638–640](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L638-L640) | stake_id  /  赌注  /  建立事件  /  首次受压  /  首次真实后果  /  不可逆节点  /  谁推动后果 | story-bible.md · 删筹码建立再看威胁是否成立 | [923](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L923)／[1404](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1404) |
| 03 | 表 [story-bible-and-ip.md 729–739](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L729-L739) | 字段  /  要求 | story-bible.md · 钩子必须有源和回收事件 | [923](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L923)／[1405](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1405) |

### sd-script-engine/references/episode-planning.md

固定版 858 行，70 个标题。

| 批次 | 原文 | 原小节与起行 | 目标文件 | 必须保留和消费的内容 | 专项反例或适配试验 | 研／设 |
|---|---|---|---|---|---|---|
| 04 | [1–43](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L1-L43) | 1 观众留存分集规划 · 7 一、岗位定位与边界 · 9 1.1 岗位定义 · 22 1.2 与其他阶段的边界 · 33 1.3 为什么不能按章节或字数平均切 | episode-planning.md | 辨分集职责和自然单元，反证平均切章 | 乙04　同一章节包含两个完整选择时不能平均切 | [654](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L654)／[1125](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1125) |
| 04 | [44–82](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L44-L82) | 44 二、模式门禁与上游门禁 · 55 分集方式选择门禁 | episode-planning.md | 两种模式与集数策略交叉检查，缺数字不得排 | 交03　缺数字、已给数字、超区间分别试 | [655](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L655)／[1126](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1126) |
| 04 | [83–113](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L83-L113) | 83 必须读取的输入 · 87 三、九遍策划流程 · 89 第一遍：消费集数选择并锁定精确集数 · 102 第二遍：标注事件归属与可压缩性 · 106 第三遍：建立开篇爬坡与大弧 · 110 第四遍：建立完整单集故事单元 | episode-planning.md | 读上游，定数、压缩、开篇、故事单元 | 乙03　五个事件中一个重复主落点须退排 | [656](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L656)／[1127](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1127) |
| 04 | [114–139](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L114-L139) | 114 第五遍：建立观众理解契约 · 118 第六遍：建立局部兑现与追看契约 · 122 第七遍：编排情绪、关系与 IP · 126 第八遍：检查边界、连续性与防重复 · 132 第九遍：三种观众终审 | episode-planning.md | 查理解、支付、情绪关系、边界和三类观众复述 | 乙04　同一集既测首看又测连刷 | [657](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L657)／[1128](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1128) |
| 04 | [140–172](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L140-L172) | 140 ★ CAUSALITY_AND_RELATION_TABLE · 因果与关系表（新增 · 阶段④ 强制产出） | episode-planning.md | 人情依据与因果表六条并查，缺动因回事件 | C09　删除谁有权担保的理由，关系表和正文同步修 | [658](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L658)／[1129](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1129) |
| 04 | [173–210](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L173-L210) | 173 ★ TRANSITION_AS_BEAT · 过渡即戏点（新增 · 用户实测反馈 · 阶段④ 强制） | episode-planning.md | 四种过渡要给信息增量，不能留制作补洞 | C21　人数增加却没有进入动作必须补桥 | [659](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L659)／[1130](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1130) |
| 04 | [211–237](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L211-L237) | 211 四、观众理解、情绪满足与下一集追看 · 213 4.1 追看动力公式 · 223 4.1.1 悬念存量配额（★ 新增 · 治「悬念基本归零」） | episode-planning.md | 悬念存量按集核余额、跨集、提醒与期限 | 乙04　跨五集与连续八集无提醒分别查 | [660](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L660)／[1131](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1131) |
| 04 | [238–288](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L238-L288) | 238 4.2 首次观看理解合同 COMPREHENSION_CONTRACT · 256 4.3 单集注意力曲线 · 267 4.4 局部兑现 · 275 4.5 下一集点击理由 | episode-planning.md | 首看理解与注意曲线，支付后留下动作问题 | C17　只能复述世界设定不能复述选择则退卡 | [661](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L661)／[1132](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1132) |
| 04 | [289–327](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L289-L327) | 289 4.6 钩子设计与兑现 · 309 4.7 情绪和关系留存 · 317 4.8 不同题材的追看引擎 | episode-planning.md | 追踪钩兑现，关系和题材决定等待理由 | C18　兑现后换同一个问法不算新钩 | [662](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L662)／[1133](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1133) |
| 04 | [328–344](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L328-L344) | 328 4.9 三类观众复审 · 334 4.10 观众层失败模式 | episode-planning.md | 三类观众独立找失败，不能只拿高密度作证 | 乙04　把三种意见换成同一行赞语不通过 | [663](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L663)／[1134](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1134) |
| 04 | [345–385](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L345-L385) | 345 五、分集边界、容量与长线编排 · 349 5.1 事件可压缩性标注 · 360 5.2 自然边界与错误边界 · 372 5.3 七问分集决策 | episode-planning.md | 压缩与边界七问，比较前移后移损益 | 乙03　同一动作跨两集对照移动断点 | [664](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L664)／[1135](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1135) |
| 04 | [386–421](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L386-L421) | 386 5.4 边界理由卡（每个断点必须说明） · 396 5.5 时长与信息负荷 · 404 5.6 开篇爬坡与大弧地图 · 412 5.7 信息释放与事件归属 | episode-planning.md | 边界理由、负荷、开篇弧和信息次序互查 | 乙04　仅靠时长成立的断点应重选 | [665](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L665)／[1136](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1136) |
| 04 | [422–445](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L422-L445) | 422 5.8 冲突签名与防重复（★ 升级：从「连续三集滑窗」升级为「全剧配额 + 阶段升级 + 基线差异」） | episode-planning.md | 同式滑窗、全剧上限、十集升级、首十集基线 | 乙04　第1、5、9集同式能绕开三连仍须重排 | [666](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L666)／[1137](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1137) |
| 04 | [446–483](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L446-L483) | 446 5.9 人物关系与 IP 长线分布 · 457 5.10 跨集连续性 · 461 5.11 交付范围与闭合类型 · 467 5.12 全局终审十二问 | episode-planning.md | 查人物长线、出口状态和闭合类型，十二问重读全篇 | 乙03　核成长与付出是否在集间复位 | [667](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L667)／[1138](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1138) |
| 04 | [484–519](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L484-L519) | 484 六、编剧室分集结构模板 · 488 6.1 项目与规划契约 | episode-planning.md | 项目级规划约定先于逐集承诺 | 交11　固定时长字段按委托启用，冲突要给替代 | [668](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L668)／[1139](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1139) |
| 04 | [520–558](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L520-L558) | 520 6.2 开篇爬坡 · 532 6.3 大弧地图与闭合契约 | episode-planning.md | 开篇与大弧的局部闭合不能互相抵消 | 乙04　主弧未完而局部已付可以通过 | [669](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L669)／[1140](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1140) |
| 04 | [559–650](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L559-L650) | 559 6.4 逐集卡 | episode-planning.md | 详卡逐层交主笔，不能只交一行梗概 | 丙01　原详卡保持嵌套；删承诺核主笔能否发现 | [670](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L670)／[1141](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1141) |
| 04 | [651–704](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L651-L704) | 651 6.5 观众留存地图 · 660 6.6 事件覆盖表 · 669 6.7 钩子兑现账本 · 678 6.8 结构化清单 · 688 6.9 终审十项 | episode-planning.md | 留存、覆盖、兑现和机器清单对账，终审十项 | 乙03　三张表同一钩给出两个兑现集须退 | [671](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L671)／[1142](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1142) |
| 04 | [705–732](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L705-L732) | 705 七、短剧分集结构速查 · 716 七·五、平台节奏矩阵与节奏档位 · 720 7.5.1 节奏档位四档（必须记录并传给下游） | episode-planning.md | 速查和四档节奏按题材及委托取用 | 乙04　改画幅不应自动更换节奏档 | [672](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L672)／[1143](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1143) |
| 04 | [733–793](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L733-L793) | 733 7.5.2 平台时长层级 · 743 7.5.3 呼吸镜头合法条件（★ 关键） · 758 7.5.4 平台节奏红线（违反即重写） · 768 7.5.5 六种节奏风格（R1-R6 · 速查） | episode-planning.md | 平台窗口、呼吸合法性、红线和 R 系列分开查 | 丙03　区分慢而有变化与纯等待，缺档不补造 | [673](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L673)／[1144](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1144) |
| 04 | [794–842](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L794-L842) | 794 八、固定交付：03_EPISODE_PLAN · 805 九、阶段自检与校验清单 · 815 交付和退回标准 · 821 十、阶段⑤交接约束 · 825 十一、禁止越界 · 829 附：题材通用性速查 | episode-planning.md | 六件、退回等级、⑤继承、适用题材逐个复核 | 乙04　全表与单卡分层；任一卡缺主事件不交稿 | [674](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L674)／[1145](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1145) |
| 04 | [843–858](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L843-L858) | 843 九、文戏道具物理因果链与 AIGC 反穿模剧本设计铁律（实测拉片新增） · 850 剧本层三大物理因果铁律（P1 写剧本时必须前置规避） | episode-planning.md | 附加物理因果三条也属于编剧，保留持握和开合变化 | 丙03　以大物穿窄窗、持握和开合三类动作复验 | [675](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L675)／[1146](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1146) |

| 批次 | 类别与原行 | 原式或原列 | 目标文件与逐项验法 | 研／设 |
|---|---|---|---|---|
| 04 | 式 [64–75](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L64-L75) | 集数选择→只答2须补问 | episode-planning.md · 使用第三节的阶段号和示例，保留原选项和补问 | [847](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L847)／[1318](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1318) |
| 04 | 式 [150–160](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L150-L160) | 关系因果→利害与后果 | episode-planning.md · 每集详卡交关系矩阵、逐场因果、现实利害，由主笔验行为 | [848](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L848)／[1319](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1319) |
| 04 | 式 [183–189](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L183-L189) | 过渡→增量而非填空 | episode-planning.md · 逐对场写过渡落点与信息收益，不发镜头指令 | [849](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L849)／[1320](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1320) |
| 04 | 式 [490–516](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L490-L516) | 规划约定→目标和冲突 | episode-planning.md · 分集总表给精确数的来由、覆盖与越界决定 | [850](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L850)／[1321](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1321) |
| 04 | 式 [534–548](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L534-L548) | 大弧→闭合范围 | episode-planning.md · 大弧图给阶段结果、闭合和下一问 | [851](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L851)／[1322](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1322) |
| 04 | 式 [561–647](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L561-L647) | 逐集详卡→不可用梗概代替 | episode-planning.md · 保留所有子组，说明见下方完整展开 | [852](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L852)／[1323](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1323) |
| 04 | 式 [747–754](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L747-L754) | 呼吸→查变化 | episode-planning.md · 慢处给变化依据，删呼吸试读节奏 | [853](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L853)／[1324](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1324) |
| 04 | 式 [760–766](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L760-L766) | 平台反例→核适用条件 | episode-planning.md · 按实际平台条件检查，留白仍要有回响 | [854](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L854)／[1325](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1325) |
| 04 | 表 [episode-planning.md 24–29](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L24-L29) | 阶段  /  核心问题  /  阶段④不能替代的内容 | episode-planning.md · 比较容量与精确数，不能越过③ | [924](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L924)／[1406](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1406) |
| 04 | 表 [episode-planning.md 193–198](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L193-L198) | 类型  /  写法  /  加什么  /  例（用户原话场景） | episode-planning.md · 逐种试桥，硬接只在有据惊变 | [924](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L924)／[1407](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1407) |
| 04 | 表 [episode-planning.md 319–326](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L319-L326) | 题材  /  观众每集主要等什么  /  必须支付什么  /  常见伪留存 | episode-planning.md · 换题材仍须同一压力逻辑 | [924](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L924)／[1408](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1408) |
| 04 | 表 [episode-planning.md 524–530](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L524-L530) | 阶段  /  观众需要看懂  /  主角主动行动  /  局部兑现  /  新压力 | episode-planning.md · 异常、损失、试用、关系与长线逐项找戏 | [924](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L924)／[1409](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1409) |
| 04 | 表 [episode-planning.md 655–656](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L655-L656) | 集数  /  一句话复述  /  观众所得  /  情绪兑现  /  等待问题  /  为什么在意  /  紧迫性  /  下一集第一动作  /  兑现集 | episode-planning.md · 核复述和所得，拒绝抽象口号 | [924](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L924)／[1410](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1410) |
| 04 | 表 [episode-planning.md 664–665](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L664-L665) | event_id  /  重要度  /  可压缩性  /  主归属集  /  回看集  /  改编决策  /  来源  /  状态 | episode-planning.md · 查主用唯一及次用变化 | [924](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L924)／[1411](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1411) |
| 04 | 表 [episode-planning.md 673–674](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L673-L674) | hook_id  /  种下集  /  类型  /  等待问题  /  为什么在意  /  兑现集  /  兑现方式  /  来源事件  /  状态 | episode-planning.md · 错付集次须同时查次集第一动作 | [924](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L924)／[1412](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1412) |
| 04 | 表 [episode-planning.md 724–729](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L724-L729) | 节奏档位  /  使用时机  /  写作提醒 | episode-planning.md · 换竖横屏不改变戏的节奏 | [924](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L924)／[1413](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1413) |
| 04 | 表 [episode-planning.md 735–741](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L735-L741) | 时长层级  /  节奏要求  /  写作策略 | episode-planning.md · 时长层级不能倒推未授权秒数 | [924](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L924)／[1414](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1414) |
| 04 | 表 [episode-planning.md 770–777](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L770-L777) | 代号  /  风格  /  定位  /  关键时间法则 | episode-planning.md · 缺R4与R6详表时不自造 | [924](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L924)／[1415](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1415) |

### sd-script-engine/references/roundtable-review.md

固定版 940 行，77 个标题。

| 批次 | 原文 | 原小节与起行 | 目标文件 | 必须保留和消费的内容 | 专项反例或适配试验 | 研／设 |
|---|---|---|---|---|---|---|
| 08 | [1–38](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L1-L38) | 1 五席圆桌审核制与叙事连续性 · 7 第一部分 · 五席圆桌审核制 · 9 1.1 核心结果 · 17 1.2 门禁与输入 | roundtable.md | 评审前核批次和上游，个人首读隔离 | 丁02　只有选段不能评全批 | [681](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L681)／[1152](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1152) |
| 08 | [39–81](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L39-L81) | 39 1.3 固定五席 · 43 EDITOR-01 故事主编（权重 25%） · 55 EDITOR-02 商业主编（权重 25%） · 68 VIEWER-01 题材核心观众（权重 17%） · 72 VIEWER-02 信息流新观众（权重 17%） · 76 VIEWER-03 连刷挑剔观众（权重 16%） | roundtable.md | 两主编和三观众立场、证据和关注差异 | 丁02　新观众初读不能被透露答案 | [682](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L682)／[1153](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1153) |
| 08 | [82–120](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L82-L120) | 82 1.4 独立评审协议 · 84 为什么先独立再讨论 · 88 个人表最低证据 · 111 独立性检查 · 115 讨论规则 | roundtable.md | 独立原评先落，再核独立性、进入讨论 | 丁02　原模拟方式按本仓分级，真实共识须保留 | [683](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L683)／[1154](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1154) |
| 08 | [121–138](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L121-L138) | 121 1.5 每批八步评审 · 123 1. 冻结输入快照 · 127 2. 独立审读 · 131 3. 硬门检查 · 135 4. 证据合并 | roundtable.md | 八步先冻结、读、核硬门、合并证据 | 丁01　任一硬门失败不能平均抵消 | [684](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L684)／[1155](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1155) |
| 08 | [139–172](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L139-L172) | 139 5. 圆桌讨论 · 152 6. 计算综合分与等级 · 163 7. 形成返修任务 · 169 8. 更新批次与全剧评审账本 | roundtable.md | 分歧裁决后算分、开任务、更新批与全剧 | 丁02　争议裁决后不得修改个人原分 | [685](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L685)／[1156](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1156) |
| 08 | [173–218](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L173-L218) | 173 1.6 评分、等级与返修门禁 · 175 十维统一评分 · 194 席位权重与综合分 · 206 六项硬门 | roundtable.md | 十维和席位各算一次，六硬门独立裁决 | 丁01　评分单位适配；原始8与折算9.6同义 | [686](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L686)／[1157](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1157) |
| 08 | [219–244](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L219-L244) | 219 等级定义 · 229 统一用户决策门 | roundtable.md | 等级、用户取舍及风险分别保留 | 交07　高分未达S依次复判，低级沿用不升档 | [687](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L687)／[1158](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1158) |
| 08 | [245–291](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L245-L291) | 245 红果同赛道剧本层潜力 · 251 返修优先级条目 · 267 1.7 市场基准 | roundtable.md | 潜力有适用范围，返修给位置与损失，市场资料标日期 | 丁01　市场例示保留日期，不能编造播放量 | [688](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L688)／[1159](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1159) |
| 08 | [292–336](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L292-L336) | 292 1.8 双层交付 · 316 个人评审条目 | roundtable.md | 保存个人原评和最终判断两层，不能只交汇总 | 丁02　五份先独立固定再汇编；同人改署名无效 | [689](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L689)／[1160](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1160) |
| 08 | [337–408](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L337-L408) | 337 圆桌讨论 · 343 BATCH_REVIEW_MANIFEST 合同 | roundtable.md | 讨论与机器清单回查原评、异议和版本 | 丁01　清单按同版引用复算，调换席位权重应发现 | [690](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L690)／[1161](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1161) |
| 08 | [409–436](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L409-L436) | 409 最终报告与用户决策提示 · 417 HANDOFF_CARD · 421 1.9 阶段自检 · 433 1.10 圆桌禁止越界 | roundtable.md | 报告、决定、交接、自检与禁止自动推进 | 交04　送出报告后不得自动返修 | [691](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L691)／[1162](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1162) |
| 08 | [437–499](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L437-L499) | 437 1.11 防捧杀硬规则与「会诊一致度过高」警报 · 441 1.11.1 六条硬规则 · 452 1.11.2 禁用泛话清单 · 468 1.11.3 「会诊一致度过高」警报机制 · 494 1.11.4 阶段自检追加项 | roundtable.md | 六条反捧杀和泛话对照。温和一致先查偏差 | 丁02　全部温和先排查偏差，证据充分不强造分歧 | [692](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L692)／[1163](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1163) |
| 05 | [500–548](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L500-L548) | 500 1.12 台词七维诊断框架 · 504 1.12.1 七维定义（每条台词都过） · 516 1.12.2 各维检查项速查 · 528 1.12.3 输出硬契约（★ 关键） · 543 1.12.4 与其他模块的边界 | dialogue.md | 七维诊断逐句核对，建议改法受权限约束 | 丙02　并入对白专篇，评委复用；锁句不改 | [693](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L693)／[1164](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1164) |
| 07 | [549–581](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L549-L581) | 549 第二部分 · 叙事连续性与反碎片化 · 553 2.1 完整故事单元 · 571 2.2 CONTINUOUS_SCENE_SPLIT 连续场景拆集 | script-writing.md | 单元完整与连续场不能按秒拆开 | C08　改为同一行动中途断开，重看局部结果 | [694](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L694)／[1165](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1165) |
| 07 | [582–601](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L582-L601) | 582 2.3 单集独立开场与相邻集过桥 · 590 2.4 冲突、代价与关系转变 | script-writing.md | 开场衔接、阻力、可见代价和关系转变 | C12　删除导致和解的行为后重读 | [695](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L695)／[1166](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1166) |
| 07 | [602–646](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L602-L646) | 602 2.5 反碎片化标记总表 | script-writing.md | 失败名逐个找正文证据，禁手清标记 | C23　抽掉说明重新判断每个失败名 | [696](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L696)／[1167](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1167) |
| 07 | [647–688](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L647-L688) | 647 2.6 SOURCE_BOUNDED_CLOSURE 来源受限的闭合 · 655 2.7 SOURCE_PRESSURE_CONTRACT 原作压力保真 · 672 2.8 EPISODE_TRANSITION_CONTRACT 时间线与跨集过桥 | script-writing.md | 闭合与压力保真，绝对时间和相对时间一致 | C05　改变失去工作的条件后查压力等价性 | [697](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L697)／[1168](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1168) |
| 07 | [689–722](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L689-L722) | 689 2.9 METADATA_STRIPPED_READ 去元数据通读 · 708 2.10 跨批连续性 | script-writing.md | 去元数据复读、跨批全文和入口出口核对 | C25　摘要保留却删末集全文，禁止据此续写 | [698](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L698)／[1169](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1169) |
| 07 | [723–765](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L723-L765) | 723 2.11 锁稿质量合同 · 760 2.12 合成对照 | script-writing.md | 二十五项与合成反例同查 | 丙01　统一两份25项；逐条破坏并重读 | [699](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L699)／[1170](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1170) |
| 07 | [766–802](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L766-L802) | 766 第三部分 · 单集独立开场与相邻集过桥契约 · 775 3.1 前 10 秒双入口 · 788 3.2 STANDALONE_EPISODE_TEST | script-writing.md | 十秒双入口和独看测试并行，不能回放代替交代 | C19　承接者知道前情，首看者须仍看得懂 | [700](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L700)／[1171](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1171) |
| 07 | [803–826](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L803-L826) | 803 3.3 LAST_FRAME_FIRST_ACTION_TEST · 815 3.4 时间跳转与闪回 | script-writing.md | 上集末动作接本集首反应，跳时进出有锚 | C22　同场景跳三天，无时间依据则退回 | [701](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L701)／[1172](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1172) |
| 07 | [827–878](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L827-L878) | 827 3.5 结构化合同 · 875 3.6 锁稿门 | script-writing.md | 两份结构合同逐项对净稿复读 | C21　前末和后首复写一次，与有增量的回响对照 | [702](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L702)／[1173](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1173) |
| 09 | [879–933](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L879-L933) | 879 第四部分 · 全上下文深读与权威顺序 · 883 4.1 固定阅读顺序 · 896 4.2 理解简报最低内容 · 911 4.3 评审意见的权威边界 · 928 4.4 长篇来源 | revision.md | 先深读上游再读意见，长篇分块要能还原 | 丁03　改稿意见最后读，若与锁定原件冲突须拒绝 | [703](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L703)／[1174](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1174) |
| 05 | [934–940](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L934-L940) | 934 ★ 全稿纯口播连读测试（初稿完稿及任何删改移动后的强制终检） | dialogue.md | 去掉动作纯读对白，查同腔、解释和气口 | 丙02　纯口播脱离角色标签后能否分人 | [704](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L704)／[1175](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1175) |

| 批次 | 类别与原行 | 原式或原列 | 目标文件与逐项验法 | 研／设 |
|---|---|---|---|---|
| 08 | 式 [101–107](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L101-L107) | 证据→定位场句 | roundtable.md · 每席据原场句短引，不互传意见 | [860](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L860)／[1331](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1331) |
| 08 | 式 [233–239](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L233-L239) | 决策→未选不动 | roundtable.md · 评审报告给原等级和待答选择，决定另绑实际版本 | [861](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L861)／[1332](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1332) |
| 08 | 式 [255–263](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L255-L263) | 任务→可验收 | roundtable.md · 复核列根因、范围、预期效果、保护和验法 | [862](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L862)／[1333](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1333) |
| 08 | 式 [296–312](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L296-L312) | 文件树→见第五节 | roundtable.md · 按第五节装入同一轮，不能省略任一席独立原评 | [863](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L863)／[1334](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1334) |
| 08 | 式 [318–335](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L318-L335) | 个人原评→冻结后合并 | roundtable.md · 每席写完封存后再汇入原评区，不得合成同一作者的虚假席位 | [864](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L864)／[1335](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1335) |
| 08 | 式 [347–405](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L347-L405) | 批清单→换算评分单位 | roundtable.md · 报告人读与评分机器数据分开，原分折算一次 | [865](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L865)／[1336](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1336) |
| 08 | 式 [456–464](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L456-L464) | 泛话→查反例 | roundtable.md · 泛话转为原句和可观察损失，不用禁词判评审好坏 | [866](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L866)／[1337](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1337) |
| 08 | 式 [474–484](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L474-L484) | 偏差警报→复核席位 | roundtable.md · 温和一致触发证据复查，允许有依据的一致 | [867](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L867)／[1338](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1338) |
| 05 | 式 [518–526](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L518-L526) | 七维→查每句 | dialogue.md · 主笔诊断与圆桌复用同一七维，记忆点只加分 | [868](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L868)／[1339](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1339) |
| 05 | 式 [532–539](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L532-L539) | 重构→保留原句 | dialogue.md · 保留原句、诊断、改法，越权只说明问题 | [869](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L869)／[1340](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1340) |
| 07 | 式 [557–567](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L557-L567) | 故事单元→检查局部结果 | script-writing.md · 详卡和主笔互验完整单元，不许仅交节拍标题 | [870](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L870)／[1341](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1341) |
| 07 | 式 [661–668](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L661-L668) | 压力→原代价未偷换 | script-writing.md · 审读依据逐项核压力生效条件、对象与强度 | [871](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L871)／[1342](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1342) |
| 07 | 式 [678–685](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L678-L685) | 时间→查跨批 | script-writing.md · 连续性.json 分开实际时间与呈现时序，回查入口出口 | [872](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L872)／[1343](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1343) |
| 07 | 式 [727–756](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L727-L756) | 锁稿→去标记实读 | script-writing.md · 与主笔25项合一，另保留碎片化和其他失败的具体原因 | [873](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L873)／[1344](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1344) |
| 07 | 式 [831–857](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L831-L857) | 独看→首看十秒 | script-writing.md · 详卡和首场对读，陌生人不读前情 | [874](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L874)／[1345](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1345) |
| 07 | 式 [861–871](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L861-L871) | 过桥→末动作首反应 | script-writing.md · 相邻两版实际全文交接，摘要不能代替末场 | [875](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L875)／[1346](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1346) |
| 08 | 表 [roundtable-review.md 179–190](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L179-L190) | 维度  /  权重  /  核心问题 | roundtable.md · 原分与折算分只转换一次 | [925](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L925)／[1416](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1416) |
| 08 | 表 [roundtable-review.md 196–202](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L196-L202) | 席位  /  权重 | roundtable.md · 换座序按身份计权 | [925](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L925)／[1417](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1417) |
| 08 | 表 [roundtable-review.md 443–450](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L443-L450) | #  /  规则 | roundtable.md · 无证据的赞词退读原句 | [925](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L925)／[1418](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1418) |
| 08 | 表 [roundtable-review.md 488–492](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L488-L492) | 档位  /  措辞  /  适用 | roundtable.md · 换措辞档不能提分 | [925](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L925)／[1419](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1419) |
| 05 | 表 [roundtable-review.md 506–514](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L506-L514) | 维度  /  核心拷问  /  红线 | dialogue.md · 金句缺失不能推翻其他六维 | [925](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L925)／[1420](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1420) |

### sd-script-engine/references/dialogue-naturalization.md

固定版 455 行，48 个标题。

| 批次 | 原文 | 原小节与起行 | 目标文件 | 必须保留和消费的内容 | 专项反例或适配试验 | 研／设 |
|---|---|---|---|---|---|---|
| 05 | [1–31](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L1-L31) | 1 台词拟人化引擎（Dialogue Naturalization · ★权威） · 3 分集时长与对白授权 · 17 保护与回签 | dialogue.md | 台词权限、时长独立，保护和分集覆盖只及指定项 | 甲09　用本仓授权与时长，覆盖其一应保留另一项 | [710](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L710)／[1181](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1181) |
| 05 | [32–66](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L32-L66) | 32 〇、 先读：本文件管什么，不管什么 · 34 0.1 与包内四层表演/台词规则的分工（互不替代） · 43 0.2 与「台词七维诊断」的分工（★ 关键，别搞混） · 54 0.3 与方言词典的分工 · 59 0.4 三条总则（贯穿全文） | dialogue.md | 区分生成、诊断、表演和方言边界 | 丙02　不把方言或表演字典变成强制依赖 | [711](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L711)／[1182](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1182) |
| 05 | [67–99](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L67-L99) | 67 一、 称呼系统（★ 本包空白 · 最高优先） · 71 1.1 称呼不是"一个词"，是四个变量的函数 · 84 1.2 称呼变体矩阵（对同一对象的七种叫法） | dialogue.md | 按对象及情境选称呼，对照七种关系变化 | 丙02　同对象七种称呼核关系所在时点 | [712](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L712)／[1183](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1183) |
| 05 | [100–132](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L100-L132) | 100 1.3 三条铁律 · 108 1.4 产出物：ADDRESS_LEDGER（称呼台账 · 阶段⑤ 硬产出） | dialogue.md | 依据关系更新称呼及禁称，不因换集复位 | 丙02　公开切私下，禁止仍用已决裂昵称 | [713](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L713)／[1184](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1184) |
| 05 | [133–167](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L133-L167) | 133 二、 书面语 → 口语（★ 先分题材，口径不同） · 135 2.1 ⚠️ 关键前提：古装和现代，"书面"不是同一个东西 · 145 2.2 现代赛道：绝对禁用表（A 类 · 出现即标记） · 157 2.3 古装赛道：违和现代词表（B 类 · 出现即标记） | dialogue.md | 古今反向审词，职业语体需要上下文 | 丙02　现代宣判与古装日常分别对照 | [714](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L714)／[1185](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1185) |
| 05 | [168–207](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L168-L207) | 168 2.4 通用：长句拆解（句式层） · 181 三、 「撒碎屑」四法（把书面句掰成人话） · 186 3.1 打断（自己打断自己） · 194 3.2 掉尾（说一半不说了） · 202 3.3 重复（口吃式重复 / 回声） | dialogue.md | 拆长句和碎屑用来表现受阻，不给每句加口头禅 | 丙02　群体整齐卡壳不算人物差异 | [715](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L715)／[1186](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1186) |
| 05 | [208–231](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L208-L231) | 208 3.4 语气词与垫词（★ 机械化最有效的解药） · 222 3.5 借物说话 / 答非所问（潜台词通道） | dialogue.md | 语气、借物、错答要落到意图 | 丙02　借物回避后要看对方是否改变应对 | [716](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L716)／[1187](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1187) |
| 05 | [232–264](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L232-L264) | 232 四、 机械化认症表（反例库） · 251 五、 同口吻识别法（自检工具） | dialogue.md | 反例逐句确诊，盲听和互换对照 | 丙02　同句交换角色盲听，词频不同也可能同声 | [717](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L717)／[1188](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1188) |
| 05 | [265–305](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L265-L305) | 265 六、 台词拟人化过站（执行流程 · 阶段⑤硬产出） · 267 6.1 触发时机 · 271 6.2 四步过站 · 280 6.3 过站卡（输出契约） · 292 6.4 ⛔ 段落豁免（不许硬掰） | dialogue.md | 第八工序前读、查、改、签，保留例外 | 甲08　拟人化不可把逐字保护改成口语 | [718](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L718)／[1189](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1189) |
| 05 | [306–340](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L306-L340) | 306 七、 边界与禁令 · 317 八、 机检口径 · 321 8.1 可机检（下游 · validate_prompt.py C28 系列） · 331 8.2 不可机检（人工过站负责） · 335 8.3 剧本层登记项（非机检，但必须落盘） | dialogue.md | 不可越权，区分机器提示、人工读法和必要依据 | 甲06　拒绝单凭词表判官腔错误 | [719](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L719)／[1190](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1190) |
| 05 | [341–377](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L341-L377) | 341 九、 短剧对白密度与「带刺的活人话」（★ 用户改稿回写） · 345 9.1 一条铁律：短剧是台词驱动，不是画面驱动 · 364 9.2 信息分配：世界观优先由「反派/配角台词」说出 | dialogue.md | 对白驱动与信息分配，核谁为何说 | C10　让真正受益者提条件，不让知情人互相科普 | [720](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L720)／[1191](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1191) |
| 05 | [378–403](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L378-L403) | 378 9.3 额度口径：C14 只管 VO/OS，画内台词不受任何字数限制 · 390 9.4 语序纪律：按时间顺序内嵌，禁止把台词一律堆到行尾 | dialogue.md | 声道配额分开，动作和言语按时间交织 | 丙03　画外声额度不限制画内说话 | [721](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L721)／[1192](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1192) |
| 05 | [404–438](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L404-L438) | 404 9.5 金句改造四式：端着的总结句 → 带刺的活人话 · 422 9.6 交付前逐段打勾 · 431 9.7 与 §七 的边界（改造不等于放水） | dialogue.md | 四式改造与逐段检查，不能改掉锁词 | C14　四式逐个改写，保留原意和利益关系 | [722](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L722)／[1193](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1193) |
| 05 | [439–455](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L439-L455) | 439 版本与来源 · 446 ★ 电影写实克制档（可选）＋ 观众零计算直译律 · 448 A. 电影写实克制档（适用悬疑 / 现实 / 电影向剧本，与短视频大白话爽剧档按题材切换） · 453 B. 观众零计算直译律 ＋ 行为型打脸优先 | dialogue.md | 版本尾注另有克制档和直译律，按受众理解试读 | 丙02　慢而克制的对白不强加口头禅 | [723](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L723)／[1194](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1194) |

| 批次 | 类别与原行 | 原式或原列 | 目标文件与逐项验法 | 研／设 |
|---|---|---|---|---|
| 05 | 式 [112–126](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L112-L126) | 称呼→按关系回查 | dialogue.md · 人物设定初值加同版变化，称呼键含对象和场合 | [881](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L881)／[1352](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1352) |
| 05 | 式 [149–152](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L149-L152) | 现代词例→辨职业语境 | dialogue.md · 词例供对读，保留合理公事语体 | [882](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L882)／[1353](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1353) |
| 05 | 式 [159–163](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L159-L163) | 古装词例→辨时代 | dialogue.md · 时代用词对照，角色有明确知识来历时审动机 | [883](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L883)／[1354](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1354) |
| 05 | 式 [282–290](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L282-L290) | 过站卡→改前后和身份风险 | dialogue.md · 核改前后和身份风险，锁词只诊断 | [884](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L884)／[1355](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1355) |
| 05 | 式 [355–358](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L355-L358) | 密度→不作通用拒稿线 | dialogue.md · 密度算例只在匹配短剧策略下使用，不能规定通用字数 | [885](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L885)／[1356](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1356) |
| 05 | 表 [dialogue-naturalization.md 7–13](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L7-L13) | 台词权限 / P1 可调整范围 | dialogue.md · 按五档与三类时长交叉 | [926](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L926)／[1421](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1421) |
| 05 | 表 [dialogue-naturalization.md 36–41](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L36-L41) | 层  /  权威文件  /  管什么  /  本引擎与它的关系 | dialogue.md · 保留语言权威，去制作必装依赖 | [926](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L926)／[1422](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1422) |
| 05 | 表 [dialogue-naturalization.md 45–50](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L45-L50) | /  台词七维诊断（dialogue-doctor-7d.md + roundtable-review.md §1.12）  /  本引擎 | dialogue.md · 互换生成和体检顺序，验证首稿不是只套诊断 | [926](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L926)／[1423](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1423) |
| 05 | 表 [dialogue-naturalization.md 75–80](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L75-L80) | 变量  /  取值示例 | dialogue.md · 改变权力、场合、关系和情绪后复读 | [926](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L926)／[1424](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1424) |
| 05 | 表 [dialogue-naturalization.md 88–96](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L88-L96) | 情境  /  该用什么  /  现代都市示例  /  古装示例 | dialogue.md · 同一对象七个情境分别读 | [926](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L926)／[1425](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1425) |
| 05 | 表 [dialogue-naturalization.md 137–140](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L137-L140) | 题材  /  什么算"机械化"  /  什么不算 | dialogue.md · 合理官腔与强加官腔分开 | [926](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L926)／[1426](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1426) |
| 05 | 表 [dialogue-naturalization.md 172–177](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L172-L177) | 症状  /  处方 | dialogue.md · 拆句前后核动机和听者 | [926](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L926)／[1427](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1427) |
| 05 | 表 [dialogue-naturalization.md 212–217](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L212-L217) | 类别  /  词  /  功能 | dialogue.md · 去垫词是否改变说话策略 | [926](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L926)／[1428](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1428) |
| 05 | 表 [dialogue-naturalization.md 236–247](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L236-L247) | #  /  症状  /  表现  /  处方 | dialogue.md · 逐病句还原语境后诊断 | [926](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L926)／[1429](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1429) |
| 05 | 表 [dialogue-naturalization.md 255–259](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L255-L259) | 测试  /  做法  /  判定 | dialogue.md · 换名、遮名和同句跨人对读 | [926](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L926)／[1430](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1430) |
| 05 | 表 [dialogue-naturalization.md 273–278](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L273-L278) | 步  /  动作  /  产出 | dialogue.md · 逐句改前后查依据 | [926](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L926)／[1431](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1431) |
| 05 | 表 [dialogue-naturalization.md 296–300](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L296-L300) | 段落类型  /  标注写法 | dialogue.md · 静场宣判等豁免不强拆 | [926](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L926)／[1432](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1432) |
| 05 | 表 [dialogue-naturalization.md 323–327](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L323-L327) | 码  /  判定  /  级别 | dialogue.md · C28提示不进入自动改稿 | [926](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L926)／[1433](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1433) |
| 05 | 表 [dialogue-naturalization.md 347–351](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L347-L351) | 写法  /  判定  /  依据 | dialogue.md · 对白推动和纯展示按信息增量比较 | [926](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L926)／[1434](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1434) |
| 05 | 表 [dialogue-naturalization.md 370–374](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L370-L374) | 要交代的信息  /  ⛔ 旁白写法  /  ✅ 台词写法（由对手喊出来） | dialogue.md · 知情者不能无故互教 | [926](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L926)／[1435](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1435) |
| 05 | 表 [dialogue-naturalization.md 382–386](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L382-L386) | 通道  /  写法  /  受 C14 限制  /  用法 | dialogue.md · 画内、场外和心声分别验声源 | [926](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L926)／[1436](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1436) |
| 05 | 表 [dialogue-naturalization.md 408–413](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L408-L413) | #  /  招式  /  旧（端着的）  /  新（带刺的）  /  差别 | dialogue.md · 四式分别在原关系里试改 | [926](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L926)／[1437](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1437) |

### sd-script-engine/references/shootability-and-pacing-v51.md

固定版 44 行，5 个标题。

| 批次 | 原文 | 原小节与起行 | 目标文件 | 必须保留和消费的内容 | 专项反例或适配试验 | 研／设 |
|---|---|---|---|---|---|---|
| 05 | [1–15](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/shootability-and-pacing-v51.md#L1-L15) | 1 剧本视听可拍性门禁与爆款节奏升级（V9.0.0 · 融合 short-drama-factory v5.1） · 7 一、 剧本视听可拍性四门禁（E37~E40 · 进分镜前必清） | shootability.md | 否定动作、交接、未提先知、假切场四种分别给证据 | 丙03　四类可拍风险各一组成立、误报与漏报 | [729](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L729)／[1200](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1200) |
| 05 | [16–24](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/shootability-and-pacing-v51.md#L16-L24) | 16 二、 爆款开局与长剧防注水骨架 | shootability.md | 首集、双轨、层级和规则卡按适用题材复验 | 乙04　有反派清算和无反派群像分别验证 | [730](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L730)／[1201](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1201) |
| 10 | [25–29](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/shootability-and-pacing-v51.md#L25-L29) | 25 三、 长剧防崩与「优化 ≠ 改编」路径消歧 | delivery.md | 长篇滚动不能代读；优化不擅换作品 | S04　快照改为选版投影；优化不许改题名 | [731](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L731)／[1202](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1202) |
| 05 | [30–44](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/shootability-and-pacing-v51.md#L30-L44) | 30 ★ 剧本推进力与 AI 可拍性强化框架（吸收 R7.6 生产控制门） | shootability.md | 查推进、认知、可见性、改稿锁级及纪实事实 | 甲08　纪实中改成绩归属必须退回 | [732](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L732)／[1203](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1203) |

### short-drama-director/references/screenplay-gate-engine.md

固定版 57 行，8 个标题。

| 批次 | 原文 | 原小节与起行 | 目标文件 | 必须保留和消费的内容 | 专项反例或适配试验 | 研／设 |
|---|---|---|---|---|---|---|
| 07 | [1–22](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/screenplay-gate-engine.md#L1-L22) | 1 工业级五阶门控剧本引擎与去 AI 机械感视听法则 (Screenplay Gate Engine) · 7 一、 工业五阶门控开发流水线 (5-Stage Gate Pipeline) · 11 Gate 1: Premise（核心前提与黄金 3 秒钩子） · 19 Gate 2: Structure（宏观三幕比例与分集卡点） | script-writing.md | 五阶前提、开场选择与结构比例按项目适用 | 丙01　前提与结构引用③④，百秒模板不通用于电影 | [738](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L738)／[1209](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1209) |
| 07 | [23–30](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/screenplay-gate-engine.md#L23-L30) | 23 Gate 3: Beat Sheet（场景因果节拍表） · 27 Gate 4: Worldview & Entity Bounds（世界观与实体边界约束） | script-writing.md | 节拍和实体上限共同约束人物 | C09　去掉承重场核规则上限是否失效 | [739](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L739)／[1210](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1210) |
| 07 | [31–57](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/screenplay-gate-engine.md#L31-L57) | 31 Gate 5: Professional Script Page（语义化工业标准排版） · 48 二、 去 AI 机械感三大法则 (Natural Screenplay Laws) | script-writing.md | 清稿格式按本仓表达，压筹码、删场试验和潜台词进复读 | C23　改为干净稿格式，保留筹码和潜台词 | [740](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L740)／[1211](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1211) |

| 批次 | 类别与原行 | 原式或原列 | 目标文件与逐项验法 | 研／设 |
|---|---|---|---|---|
| 07 | 式 [32–44](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/screenplay-gate-engine.md#L32-L44) | 场次格式→转可演正文 | script-writing.md · 转为第五节场头、动作、说话人、真实声源与退出变化 | [891](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L891)／[1362](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1362) |

### short-drama-director/references/dialogue-doctor-7d.md

固定版 32 行，3 个标题。

| 批次 | 原文 | 原小节与起行 | 目标文件 | 必须保留和消费的内容 | 专项反例或适配试验 | 研／设 |
|---|---|---|---|---|---|---|
| 05 | [1–20](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/dialogue-doctor-7d.md#L1-L20) | 1 台词专科七维全量诊断与重构引擎 (Dialogue Doctor 7D) · 7 一、 台词七维全量诊断扫描体系 | dialogue.md | 七维全句扫描与圆桌同项只诊断一次 | C14　诊断在拟人化后再查，不能只读生成法 | [746](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L746)／[1217](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1217) |
| 05 | [21–32](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/dialogue-doctor-7d.md#L21-L32) | 21 二、 输出契约：三段式重构与改写依据 | dialogue.md | 三段式保原句、依据和候选，未授权不改 | 甲08　原句、病因和授权内候选分别核 | [747](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L747)／[1218](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1218) |

| 批次 | 类别与原行 | 原式或原列 | 目标文件与逐项验法 | 研／设 |
|---|---|---|---|---|
| 05 | 式 [25–32](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/dialogue-doctor-7d.md#L25-L32) | 诊断示范→原句病因与授权候选 | dialogue.md · 合并同一诊断格式，拒改时不写候选 | [897](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L897)／[1368](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1368) |
| 05 | 表 [dialogue-doctor-7d.md 9–17](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/dialogue-doctor-7d.md#L9-L17) | 维度  /  诊断指标  /  致命病灶（必须切除）  /  优秀重构方向 | dialogue.md · 与圆桌共用七维，不复制评分 | [927](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L927)／[1438](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1438) |

### short-drama-director/references/emotion-beat-curve.md

固定版 41 行，4 个标题。

| 批次 | 原文 | 原小节与起行 | 目标文件 | 必须保留和消费的内容 | 专项反例或适配试验 | 研／设 |
|---|---|---|---|---|---|---|
| 05 | [1–27](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/emotion-beat-curve.md#L1-L27) | 1 12 节拍全片情绪张力与可视化曲线引擎 (Emotion Beat Curve Engine) · 7 一、 12 关键节拍点量化模型（0 ~ 10 分） | shootability.md | 取十二点任务与样值比较戏剧强弱 | 丙03　比较同一情节连续高压与有回落的读感 | [753](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L753)／[1224](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1224) |
| 05 | [28–41](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/emotion-beat-curve.md#L28-L41) | 28 二、 剧本含金量判定法则 · 36 三、 可视化与输出形式 | shootability.md | 验开局、双峰与回落；可视化辅助，不以分代读 | 丙03　绘图不可用时保留节拍数值、任务与转折 | [754](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L754)／[1225](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1225) |

| 批次 | 类别与原行 | 原式或原列 | 目标文件与逐项验法 | 研／设 |
|---|---|---|---|---|
| 05 | 表 [emotion-beat-curve.md 11–24](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/emotion-beat-curve.md#L11-L24) | 节拍序号  /  节拍名称  /  标准参考分值  /  核心戏剧任务  /  剧作区域 | shootability.md · 十二点分别回查事件与强度依据 | [928](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L928)／[1439](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1439) |

### short-drama-director/references/dialogue-speed-check.md

固定版 199 行，13 个标题。

| 批次 | 原文 | 原小节与起行 | 目标文件 | 必须保留和消费的内容 | 专项反例或适配试验 | 研／设 |
|---|---|---|---|---|---|---|
| 05 | [1–51](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/dialogue-speed-check.md#L1-L51) | 1 台词语速自检引擎 (Dialogue Speed Check Engine) · 11 一、 语速四档标准 · 35 一·补、 语气 → 语速档联动 | shootability.md | 四档与语气联动给桌读初估 | C24　语气从急问改为哽咽，估时要随之重算 | [760](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L760)／[1231](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1231) |
| 05 | [52–85](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/dialogue-speed-check.md#L52-L85) | 52 一·补二、 每镜字数密度互校表（并入 · 与语速档互校） · 69 一·补四、 镜末硬收口（≥0.3s）与标点零成本控节奏法（V9.0.0 新增） | shootability.md | 镜内密度与末尾余量归制作，不写进剧本时码 | 丙03　镜末余量交制作，禁止插入正文 | [761](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L761)／[1232](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1232) |
| 05 | [86–136](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/dialogue-speed-check.md#L86-L136) | 86 一·补三、 台词密度下限（对话段专用 · 用户实测反馈新增） · 101 ⚠️ 空镜带声是合法且常用的手法（用户补充 · 改前必读） | shootability.md | 下限和空镜有声例外，不能要求画面里必有嘴 | C24　空场有声不凭画面无人删除发声 | [762](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L762)／[1233](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1233) |
| 05 | [137–173](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/dialogue-speed-check.md#L137-L173) | 137 二、 三档自检判定（P0~P2 级） · 149 三、 五步自检流程 · 160 四、 输出契约（每条台词自检卡） | shootability.md | 分级、五步复核和逐句证据，按可用气口试读 | C24　保留五步自检，区分估读与实读 | [763](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L763)／[1234](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1234) |
| 05 | [174–199](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/dialogue-speed-check.md#L174-L199) | 174 五、 常见字数速查表（判定看「最快可行」列） · 188 六、 拆镜方法（超长句处理） · 192 七、 与质检门禁联动 | shootability.md | 速查只作参考，拆镜和质检不进入编剧 | 丙03　拆镜交制作，超时先查停连 | [764](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L764)／[1235](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1235) |

| 批次 | 类别与原行 | 原式或原列 | 目标文件与逐项验法 | 研／设 |
|---|---|---|---|---|
| 05 | 式 [162–170](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/dialogue-speed-check.md#L162-L170) | 语速自检→拆分估读实读 | shootability.md · 桌读给文本、语气、速度、停顿和是否实读，非镜头预算 | [903](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L903)／[1374](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1374) |
| 05 | 表 [dialogue-speed-check.md 13–19](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/dialogue-speed-check.md#L13-L19) | 档位  /  语速  /  适用场景 | shootability.md · 慢、标准、快、高速对同句试读 | [929](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L929)／[1440](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1440) |
| 05 | 表 [dialogue-speed-check.md 39–44](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/dialogue-speed-check.md#L39-L44) | 语气词类型  /  语速档  /  对镜长的影响 | shootability.md · 改演法后重算停顿 | [929](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L929)／[1441](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1441) |
| 05 | 表 [dialogue-speed-check.md 56–61](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/dialogue-speed-check.md#L56-L61) | 镜长  /  台词上限  /  内心独白上限  /  典型用途 | shootability.md · 镜内字数不作为编剧拒稿线 | [929](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L929)／[1442](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1442) |
| 05 | 表 [dialogue-speed-check.md 76–82](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/dialogue-speed-check.md#L76-L82) | 标点符号  /  听觉与表演效果  /  适用场景 | shootability.md · 末尾余量归制作，桌读保留气口 | [929](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L929)／[1443](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1443) |
| 05 | 表 [dialogue-speed-check.md 94–99](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/dialogue-speed-check.md#L94-L99) | 段落类型  /  台词密度下限  /  开口次数下限  /  说明 | shootability.md · 密度不强制无声场开口 | [929](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L929)／[1444](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1444) |
| 05 | 表 [dialogue-speed-check.md 107–110](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/dialogue-speed-check.md#L107-L110) | 写法  /  说明  /  例 | shootability.md · 无人画面可以有场外声 | [929](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L929)／[1445](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1445) |
| 05 | 表 [dialogue-speed-check.md 139–145](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/dialogue-speed-check.md#L139-L145) | 判定  /  条件  /  处置 | shootability.md · 按原分档找风险，专业复听 | [929](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L929)／[1446](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1446) |
| 05 | 表 [dialogue-speed-check.md 176–184](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/dialogue-speed-check.md#L176-L184) | 字数  /  最快可行（÷7）  /  舒适区间（÷5 ~ ÷3.5）  /  判定 | shootability.md · 快读速查不能替代真人实读 | [929](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L929)／[1447](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1447) |

### short-drama-director/references/vo-os-weaving.md

固定版 144 行，17 个标题。

| 批次 | 原文 | 原小节与起行 | 目标文件 | 必须保留和消费的内容 | 专项反例或适配试验 | 研／设 |
|---|---|---|---|---|---|---|
| 05 | [1–46](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/vo-os-weaving.md#L1-L46) | 1 旁白（VO）与内心独白（OS）视听编织规范 (Voice-Over & Off-Screen Weaving) · 11 一、 三大编织纪律 · 13 纪律 1 · 篇幅钢性卡口（防"听书化"） · 28 纪律 2 · OS 声画分离红线（防"对口型穿帮"） · 37 纪律 3 · VO 冷漠审视法则（防"旁白翻译画面"） | dialogue.md | 声道、比例、口型和叙述视角分清 | C14　替换成声源和知情判断，旁白不变角色 | [770](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L770)／[1241](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1241) |
| 05 | [47–75](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/vo-os-weaving.md#L47-L75) | 47 二、 七段式投喂写法（格式权威 · 对齐 model-adapters §5） · 49 镜行归属规则（一句话） · 53 OS（内心独白）镜行模板 · 65 VO（旁白/画外音）镜行模板 | dialogue.md | 镜行模板用于辨别下游怎么误读，保留声源 | 丙03　不搬制作时码，检查内心声是否误开口 | [771](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L771)／[1242](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1242) |
| 05 | [76–103](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/vo-os-weaving.md#L76-L103) | 76 双路线选择（OS/VO 成片出声方式） · 85 三、 使用时机与禁令 · 87 五类正当用途（在此之外不用） · 95 四条禁令（违者 P1 重构） | dialogue.md | 成片两路归制作。五类用途四禁用回到叙事 | C17　真实场外声与旁白分开，测试五类用途和四禁 | [772](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L772)／[1243](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1243) |
| 05 | [104–144](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/vo-os-weaving.md#L104-L144) | 104 四、 机检对照（C14 · scripts/validate_prompt.py） · 122 五、 双轨写法要点 · 126 六、 与既有规则的关系 · 136 七、 出稿自检清单 | dialogue.md | 对照 C14 与双轨，末尾检查听者和声画差异 | 丙03　C14留制作，改声道后复查听者和后果 | [773](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L773)／[1244](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1244) |

| 批次 | 类别与原行 | 原式或原列 | 目标文件与逐项验法 | 研／设 |
|---|---|---|---|---|
| 05 | 式 [17–23](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/vo-os-weaving.md#L17-L23) | 声道限额→适用项目再算 | dialogue.md · 声音容量用于试读，禁止把比例当作品通用配额 | [909](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L909)／[1380](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1380) |
| 05 | 式 [55–59](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/vo-os-weaving.md#L55-L59) | 内心声→不把心声当开口 | dialogue.md · 去时间码和投喂语法，保留内心与可见动作的反差 | [910](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L910)／[1381](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1381) |
| 05 | 式 [67–71](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/vo-os-weaving.md#L67-L71) | 旁白→不增加假角色 | dialogue.md · 去制作封装，留讲述者身份、对象和新增信息 | [911](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L911)／[1382](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1382) |
| 05 | 表 [vo-os-weaving.md 78–81](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/vo-os-weaving.md#L78-L81) | 路线  /  写法  /  适用 | dialogue.md · 保留声源与发声路线差异，去投喂封装 | [930](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L930)／[1448](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1448) |
| 05 | 表 [vo-os-weaving.md 106–112](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/vo-os-weaving.md#L106-L112) | 检查  /  级别  /  判定 | dialogue.md · C14按实际声道，禁用说明不能算发声 | [930](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/research/screenplay-engine-replacement-audit.md#L930)／[1449](https://github.com/dehuadong/novel-to-drama/blob/723f90393134c2e910046b965b4e67776bb3c9f7/docs/implementation/screenplay-engine-replacement-design.md#L1449) |

## 交件与消费反查

逐项以原式填写合成实例，再按本仓分区实际保存、读回与使用。每次只删除一件或改一个版本，指出哪个接收者失去什么依据，补齐后重试。MD 给人完整阅读，JSON 保存可核事实和定位，二者都可供 Agent 读取。下列规范性表格、题目与原键取自正式设计，批次分配为本规划新增。

| 批次 | 原件 | 保留及消费 | 落点与缺失影响 |
|---|---|---|---|
| 01→10 | [PROJECT_MANIFEST.md、SCRIPT_PIPELINE_STATE.json](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L144-L152) | 项目、范围、进行到哪、停下的原因、当前可接的输入与版本。 | 从有效选择、已有成果和待答问题恢复。没有版本不让下一轮自行猜。 |
| 01 | [00_source/SOURCE_MANIFEST.json](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/source-registration.md#L9-L40) | 文件或消息出处、修订、片段、用途、关联合并、实际覆盖与遗漏。 | 来源/材料说明.md 和 材料索引.json。缺段只影响依赖段落。 |
| 06 | [01_polished 三件](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/external-script-polish.md#L108-L149) | POLISH_FINDINGS 留来稿风险，POLISHED_SCRIPT 放原场序可逐行比对的候选，POLISH_CONFIRM_CARD 对应每项同意、拒绝与保留。固定版另称导演审读稿，见对白第17—30行。 | 评审/来稿和分集候选。原件不动。评估时没有改稿就没有假候选。 |
| 02 | [01_ip 六件](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L401-L421) | 01_IP_BIBLE 给编剧，IP_CANON_MANIFEST 给角色版本和继承关系，VISUAL_IDENTITY_BIBLE 给辨认与漂移边界，STYLE_PROFILE 给取舍，IP_PRESENTATION_PACKAGE 给用户读卖点、造型和长线潜力，HANDOFF_CARD 给③。 | 草稿/全剧/角色。不能用内部角色编号表替代用户展示。后文若借用角色未知的能力，按所选版本退查。 |
| 03 | [02_story 主文与分册](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L658-L674) | 02_STORY_BIBLE 十三部分统领 ORIGINAL_CREATIVE_DNA、CHARACTER_STORY_BIOS、WORLDVIEW_VALUE_BIBLE、ADAPTATION_BLUEPRINT、SERIES_CAPACITY_REPORT。分集要据此判断删还是合。 | 草稿/全剧/故事。只拿梗概会丢掉规则代价与重排条件。 |
| 03 | 同阶段事实与交接 | EVENT_LEDGER、CHARACTER_FACT_LEDGER、WORLD_RULE_LEDGER 给事实。INFORMATION_MATRIX、SETUP_PAYOFF_LEDGER、HOOK_CANDIDATE_LEDGER 给知情、回收和追看依据。STORY_CANON_MANIFEST 关联版本、文件、因果与开放项，HANDOFF_CARD 指必留和候选。 | 同版事实与人读分析相互定位。不能把观众所知复制给场外人。 |
| 04 | [03_episodes 模板](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L484-L705)及[交付六件](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L794-L824) | 03_EPISODE_PLAN 总约、爬坡、弧与逐集卡；VIEWER_RETENTION_MAP、EVENT_COVERAGE、HOOK_PAYOFF_LEDGER 逐集对账；EPISODE_PLAN_MANIFEST 供主笔取计划；HANDOFF_CARD 明示不可动。关系表与过渡随对应场。 | 草稿/全剧/分集规划及草稿/分集/EP0002/方案/v003/分集方案.md。主归属冲突先消解。 |
| 07 | [SERIES_SCRIPT_STRATEGY.md](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L167-L210) | 第一集前定叙事视角、原作压力、人物声音、信息释放、开篇与升级、关键句和连载承诺，接续批照用。 | 草稿/全剧/写作。策略变更先查已有承诺。 |
| 07 | [04_scripts 正文](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L279-L320)及[审稿层](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L351-L410) | EP###_SCRIPT.md 逐集读。SOURCE_ADAPTATION_MAP 对四级，SOURCE_DIALOGUE_LEDGER 查主用与回声，CONTINUITY_LEDGER 查状态，EDITORIAL_REVIEW 看判断，SCRIPT_SET_MANIFEST 查集域、入口出口和版本，HANDOFF_CARD 送审。 | 草稿/分集/EP0002/正文/v004/ 下的剧本.md、审读依据.md、连续性.json。改稿再附改动对照.md。只读剧本应能看懂。 |
| 08 | [04_roundtable 每批十二件及全剧账](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L292-L315) | PANEL_INPUT_SNAPSHOT 固定本批。EDITOR_01、02 和 VIEWER_01、02、03 各自原评，ROUND_TABLE_DISCUSSION 存异议，BATCH_REVIEW_REPORT 交用户，REVISION_BRIEF 给获准返修者，BATCH_REVIEW_MANIFEST 给算分，USER_DECISION_PROMPT 和 HANDOFF_CARD 指明待选与可继续范围，SERIES_REVIEW_LEDGER 跨批查。 | 评审/批次/批号/轮次。先隔离个人原评再聚合。不能只存最终等级，也不必复制冻结正文。 |
| 09 | [04_refinement 每周期十二件](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L536-L566) | REFINEMENT_INPUT_SNAPSHOT、SOURCE_READING_MAP、UPSTREAM_COMPREHENSION_BRIEF 锁输入；REVIEW_TASK_TRIAGE、REFINEMENT_MODE_DECISION、REVISION_EXECUTION_PLAN 解释取舍；REVISED_SCRIPTS、CHANGE_LOG、REGRESSION_REPORT 给候选、差异和回归；REVISED_SCRIPT_SET_MANIFEST、REFINEMENT_MANIFEST、HANDOFF_CARD 给复审边界。 | 评审保存诊断及复核，候选归新正文版本。盲审不夹前轮意见。缺保护回归不能提交复审。 |
| 10 | [FINAL_SCRIPT_PACKAGE_MANIFEST.json](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L208-L223) | 来源范围与摘要、人物故事分集正文各版、集批路径、逐轮最终等级与选择、风险、开放项和禁改。 | 定稿/当前.json、查阅.md、选择依据.json 定位实物。用户另要交付才有交付/F0003/剧本目录.md、内容清单.json 和选中正文。不存在第二套归档。 |

| 批次 | 责任 | 实物 | 下一位使用者与退回 |
|---|---|---|---|
| 01 | 受理与原创 | 全剧/创意/版本/创意提案.md，按需在相关段落附材料分析 | 人物与全剧采用选定机制、受众、事实与边界。把评论写成事实退回来源 |
| 02 | 人物开发 | 全剧/角色/版本/人物设定.md 内设小传、关系、视觉概念、表演声音、称呼、风格选择、用户审阅摘要，人物索引.json 绑定来源和身份 | 故事与主笔按人物选择、关系和禁称定位。交换角色仍无区别退回人物 |
| 03 | 故事开发 | 全剧/故事/版本/全剧圣经.md、改编与容量.md、因果依据.json | 收纳原创核心、四层梗概、人物小传引用、规则、价值、世界及人物约束。事件、角色事实、世界规则、知情矩阵、伏笔和候选钩子均可追溯。分集须能解释每项必保内容 |
| 04 | 分集策划 | 全剧/分集规划/版本/分集总表.md、事件分配.json，分集/集号/方案/版本/分集方案.md | 总表含观众理解、追看、钩子兑现和相邻过桥，逐集列入场、关系、因果、物件传递和退出义务。正文缺主事件退回写作，原规划冲突退回分集 |
| 07 | 编剧 | 全剧/写作/版本/写作策略.md，分集/集号/正文/版本/剧本.md、审读依据.md、连续性.json | 明确原文、改编、关键句主用、前后状态和场句对应。审读依据收纳十工序产生的实质取舍与问题，正文无审查字段。无改写不建改动对照 |
| 06 | 外稿评估 | 评审/来稿/范围/版本/来稿评估.md，修改时用同一分集草稿结构 | 体检、问题、所需授权、用户选择。按原稿使用不必生成虚构的全剧圣经或五席评审 |
| 08、09 | 审核及返修 | 评审/批次/批号/轮次/ 下的送审清单、意见及复核，下一稿差异写在新稿旁 | 复核包含回源依据、理解、意见裁决、模式、计划、十二项结果，下一轮引用新稿。拒绝的建议保留理由，不写回原著事实 |
| 10 | 获准提供给制作的材料 | 单独获准时随交付附创作依据.md | 从人物、故事、连续性引用生成世界时代与禁区、关系变化及称呼、人物驱动与表演三节。与正文同版，标场号和依据。不能凭创作概念直接认定资产已完成 |

| 路径示例 | 保存什么 | 谁可以把它作为下一步依据 |
|---|---|---|
| 来源/材料索引.json、来源/材料说明.md | 原件引用、版本、自然边界、证据位置、用途和缺口。消息材料保留用户提供的原文和来源标识。已有文件原地只读 | 受理和按需回源。无须预制全剧合集 |
| 草稿/全剧/创意/v001/创意提案.md、草稿/全剧/角色/v002/人物设定.md | 未决定或正在修改的创意、人物和研究提案 | 作者和本次评审。其余全剧对象用相同规则 |
| 草稿/分集/EP0002/正文/v003/剧本.md、同目录的改动对照.md | 一版可读正文、原句到修改位置和影响。对白及表演润色也走此处 | 仅本次修改与送审。送审即冻结，新改动另开版本 |
| 评审/批次/B0001/R002/送审清单.json、审稿意见.md、复核.md | 冻结各集路径、版本与摘要，五席各有独立证据段、分歧、等级、决定、回归。首次评审不生成空复核 | 评审、修改与接受。清单引用原稿，不复制全批正文，不用聊天记录替代 |
| 定稿/全剧/角色/v002/人物设定.md、定稿/全剧/故事/v001/全剧圣经.md | 经核准可供后续创作使用的依据。各阶段按自身完成条件定版，不表示剧本已交付 | 下游创作只取当前索引确认的上游版本 |
| 定稿/分集/EP0002/方案/v003/分集方案.md、定稿/分集/EP0002/正文/v004/剧本.md | 分集承诺与剧本分别定版，正文只含可读成稿。外稿照用时直接引用获准原件及范围，不复制一份伪定稿 | 承诺供主笔，确认的正文供指定范围交付。两类版本独立 |
| 定稿/当前.json、定稿/查阅.md | 唯一生效索引及其生成的人读入口。列对象、范围、版本、正文、依据、摘要、决定和待复验项 | 打开项目先按范围解析。当前索引只指有效定稿或明确已选原件，不列候选稿 |
| 交付/F0003/剧本目录.md、内容清单.json 和获准正文 | 仅明确要求导出、打包或交接时生成的独立快照。固定范围、选版、正文、禁改和公开风险，按要求另导合集 | 接收人能离开项目使用。不得回写定稿或被自动选作当前版本，不包含评审、内部决定凭证或机器环境路径 |

常设分区只有来源、草稿、评审、定稿，按实际内容建立。交付为可选输出。不设归档区，不搬动旧版，不新增历史视图。方案和正文分别定版。定稿/当前.json 回答“现在批准使用哪一稿”，交付清单回答“这次交出了哪一稿”。每次定稿或撤回保留可核实的决定及被替代版本关系，用于重建当前索引。交付不是重建前提。已撤回的选择不能因导出物存在而重新生效。

### 如何从原模板得到能直接使用的作品

- 来源索引从授权文件集合和消息范围推导。材料说明保留各版身份、用途、缺口、确切出处、冲突取舍、已有研究的可用与不可用结论。跨文件顺序是片段序列，不能压成一个首尾行号。创意提案交不同前提的损益、推荐和未决选择。
- 角色按人物设定内的项目承诺、全源人物、核心人物、喜爱与成长、关系、记忆、表演声音与称呼、世界及外观、风格、展示、交回组织。人物索引保存来源、版次与稳定身份。基础形象和造型变体分开；完整人物包装含书面概念提示、拆分和展示提案，归创意说明，不交正式制作素材。
- 全剧圣经保留十三部分。来源覆盖与版本；原始创意 DNA 摘要；类型、受众与情绪承诺；一句话故事与多层梗概；外部、内部、关系、世界四类核心问题；世界观、规则与价值冲突摘要；角色层级与人物故事小传摘要；全剧 `ARC` 总纲；事件因果与状态变化摘要；信息差、伏笔、赌注、压力和情感证据链；商业里程碑与钩子候选摘要；改编策略和容量诊断摘要；不可修改项、开放项与下游边界。 具体依据取因果依据.json 的事件、人物和规则；人读改编与容量含删减、调序、冲突方案及证据。全剧中的角色小传引用对应设定再写其在故事中怎样选择，不重定身份。
- 总表逐弧说明局部结束、结局边界、逐集一句话、观众收获、所等问题、在意理由和兑现位置。事件分配承载主归属、回响、重排和回收。每集详卡独立保留附录乙中原 EPISODE_CARD 的所有层次、关系表、逐场过渡、开篇双入口与相邻桥。重复展示从同一事实取值。
- 主笔先落写作策略。审读依据按写前戏核、回源与删减、场次因果、关键句主用与回响、对白对照、七轮及逐项结论、笔记与落点组织。连续性.json 表达实际已知的版本、时间、持物、状态、未偿和下批入口。正文只保留可读表演内容。时长要求和版本写在依据里，用户另要标题页才展示；工作标记不在正文尾巴出现。
- 评审/来稿按范围版次存评估及逐项决定依据；新稿旁列对照。评审/批次下每一轮送审清单冻结正文引用，五席先各自独立形成意见，封存后汇入审稿意见的五个原评区。另列争议裁决、报告、建议、回复选项。评分.json 只承载复算与同版证据，不能将分数附给盲审。全剧评审按批轮回查，避免手写第二份等级表。
- 返修在复核.md 中给来源地图、理解简报、逐项意见取舍、模式、计划、回归与交接。评审/返修/ 仅把一次真实授权与唯一候选绑定。新正文和对照归新版本。新轮冻结不含旧评分和处理意见。选择依据.json 只服务选择、撤回和重建。
- 收束时依据计划全集逆查最终逐集版与开放项。没有外发要求时用定稿入口呈现最终内容与风险，不创建交付文件夹。只导出被指定的范围；内部分析、私密来源、历次评审和本地路径不随包导出。

### 无围栏和嵌套模板的额外验收

以下逐层改变一个值再回读。枚举逐值试，缺省、可空和不适用分开。原版示例中的姓名、数值或 PASS 不能作为默认结果。

**① 来源与外稿。** source_id 对应材料身份，文档或消息、章节、页码、字符、原始媒体位置、版本及摘要给定位。已覆盖、待提取、冲突和已合并范围由片段、实际提取结果和别名对应推导，不存工具读取证明。FACT、INFERENCE、ASSUMPTION、USER_OVERRIDE、OPEN_ITEM 分开。外稿保护逐项给类别、原场、说话人、原句或共同锚、次数、原因与跨集位置。语义和时点另附不变义与揭示条件。没有对应句先消歧，不能声称轻润色。原稿与候选对照保留字面、人物、动作、通道、事件变化、权限与用户逐条取舍。不强制生成原始剧本副本。

**②③ 人物、世界与事件。** 全篇来源覆盖、受众契约、概念图模式、角色版本、`SOUL_ENGINE`、`AUDIENCE_AFFECTION_MODEL`、五类 `MEMORY_ANCHOR_SYSTEM`、视觉身份、表演声音、`CHARACTER_EVOLUTION_MAP`、关系对、创作补足、开放项、禁止漂移、十二项质量门和空的失败标记。 角色专业内容进入人物设定，身份、来源、版本和禁区关联进入人物索引，二者冲突不能锁。完整角色开发默认交 TEXT_SPEC 文字规格、身份提示词、展示与长期提案；只有概念委托才讨论出图。任何图片草案都不改变原作身份，制作另行决定。角色版本沿 IP_ARC_BINDING、IP_DRAMATIZATION、ip_bindings 逐级指到场句。反向删除这一约束若仍可把角色随意互换，退人物开发。主体只有形容词先修人物，新增关键身份、对手无目标或主角全靠天降能力须回源重做。

**④ 规划约定。** 以下为目标人读模板的数据层次，秒数只有在有目标时启用。推荐与指定均引用③的同一容量诊断。精确数无有效值时只允许停在选择门，不创建详卡。数字、枚举和编号均为例值或取值说明。

```yaml
PLANNING_CONTRACT:
  source_scope: "本次处理的来源和事件范围"
  closure_type: "SERIES_OPENING/SERIAL_BATCH/CLOSED_MINI_ARC/FINALE"
  episode_count_mode: "SMART_RECOMMENDED/USER_DEFINED"
  user_requested_episode_count: null
  duration_range_seconds: null  # 用户指定区间时给边界
  duration_default_seconds: null  # 未要求时不默认90秒
  exact_episode_count: null
  episode_count_basis: "为什么这个精确集数能承载完整事件"
  capacity_reference:
    episode_range_min: null
    recommended_episode_count: null
    episode_range_max: null
    source: "STORY_CANON_MANIFEST.capacity_diagnosis"
  capacity_conflict_audit:
    conflict_status: "WITHIN_RANGE/BELOW_RANGE/ABOVE_RANGE"
    compression_or_expansion_cost: "采用该集数需要怎样合并、展开或微调"
    must_keep_protection: "如何保护MUST_KEEP、因果、人物选择、情绪和伏笔回收"
    decision: "最终采用这个数字的理由"
    user_confirmation_status: "NOT_REQUIRED/EXPLICIT_USER_CHOICE/CONFIRMED_OVERRIDE"
  narrative_order: "顺序/倒序/插叙/混编及理由"
  target_audience: "目标受众"
  series_promise: "观众持续追看的长期承诺"
  comprehension_goal: "观众看完每集必须能说清什么"
  retention_goal: "每集如何先兑现再打开下一问题"
```

`SMART_RECOMMENDED` 时 `user_requested_episode_count` 必须为 `null`，最终集数必须位于阶段③容量区间，确认状态写 `NOT_REQUIRED`。`USER_DEFINED` 时用户目标必须为正整数且等于最终精确集数；区间内写 `EXPLICIT_USER_CHOICE`，区间外只有用户看过影响审计并再次确认后才能写 `CONFIRMED_OVERRIDE`。不得为了数字制造重复情节。

开篇爬坡分别给异常、损失与目标、能力与限制、关系启动、长线引擎，每一步有观众理解、主角行动、局部兑现与新压力，不强行一项一集。总表与分集详卡共同承载以下内容，ID 依本仓映射，来源事实用片段和版本，不拿例值约束正文。

`EPISODE_PLAN_MANIFEST.json` 顶层至少包含：`schema_version`、`version`、`ip_version`、`story_version`、`source_scope`、`planning_contract`、`files`、`episode_ids`、`primary_event_coverage`、`opening_ramp`、`arc_map`、`hook_payoff_ledger`、`episodes`、`quality_gates`、`failure_flags`、`open_items`。

其中 `planning_contract` 必须包含：`episode_count_mode`（`SMART_RECOMMENDED` 或 `USER_DEFINED`）、`user_requested_episode_count`（智能推荐为 `null`，自定义为正整数）、`exact_episode_count` 与 `episode_count_basis`、`capacity_reference`（阶段③的最小、推荐、最大集数及来源）、`capacity_conflict_audit`（`conflict_status`、压缩或扩展代价、`MUST_KEEP` 保护、最终决定与用户确认状态）、时长上下限、默认时长、叙事顺序、受众、系列承诺、理解目标和留存目标。

每个 `episodes.EP0001` 至少包含：`episode_role`、`episode_thesis`、`viewer_takeaway`、`viewer_emotion`、`one_sentence_recall`、`duration_target_seconds`、`primary_events`、`callbacks`、`source_trace`、`story_unit`、`comprehension_contract`、`retention_contract`、`emotion_curve`、`conflict_signature`、`timeline`、`ip_character_ids`、`ip_dramatization`、`duration_budget`、`quality_gates`、`failure_flags`。

原 JSON 小写蛇形键与大写标签表达同一内容；在本仓用已有键或同版段落定位，杜绝双录。

**单集详卡展开。** 这是填入分集方案.md 的内容结构示范，非必交 YAML。空目标与预算不可作为0秒解释；如果已委托固定90秒，示范分配为进入10、攻防45、转折与支付25、钩或收束10，共90秒。时长改区间则核总量落点。先问故事是否完整，再看估读是否可行。

```yaml
EPISODE_CARD:
  episode_id: "EP0001"
  arc_id: "ARC-01"
  episode_role: "OPENING/STANDARD/ARC_CLIMAX/BATCH_END/FINALE"
  EPISODE_THESIS: "这一集通过哪次行动证明什么"
  VIEWER_TAKEAWAY: "观众看完明确知道了什么"
  VIEWER_EMOTION: "观众主要经历与获得的情绪"
  ONE_SENTENCE_RECALL: "因为—所以—但是—于是—结果的单句复述"
  duration_target_seconds: null
  PRIMARY_EVENT: ["EVT-0001"]
  CALLBACK: []
  source_trace: ["SRC-001:范围"]

  STORY_UNIT:
    entry_pressure: "开场已生效的压力"
    active_goal: "主角本集想完成的可验证行动"
    first_strategy: "主角先采用什么办法"
    counteraction: "对手、规则或环境如何主动反制"
    strategy_change: "原办法失效后主角如何换策"
    visible_cost: "本集真实发生或确认的代价"
    local_result: "本集完成、失败或部分完成的结果"
    new_pressure_or_closure: "由结果产生的新问题或闭合"

  COMPREHENSION_CONTRACT:
    who: "本集行动主体"
    wants_what: "他具体想要什么"
    obstacle: "什么阻止他"
    action_change: "他如何改变做法"
    result: "最后改变了什么"
    new_question: "自然产生的下一问题"
    required_prior_knowledge: "看懂本集所需最少前情"
    forbidden_assumption: "不能让观众误以为已经成立的事实"

  RETENTION_CONTRACT:
    local_payoff: "本集先给观众的真实结果或情绪支付"
    primary_hook_id: "HK-001"
    hook_type: "ACTION/CHOICE/EVIDENCE/ARRIVAL/DANGER/IDENTITY/EMOTION/CLOSURE"
    waiting_question: "观众下一集等待的具体答案"
    why_care: "这个答案会影响谁的什么利益或关系"
    urgency: "为什么现在就要知道"
    next_episode_first_action: "下一集第一动作如何开始兑现；终局写 NOT_APPLICABLE"
    payoff_episode: "EP0002；终局自闭合可写 SELF"
    source_payoff_events: ["EVT-0002"]

  EMOTION_CURVE:
    entry: "进入情绪"
    build: "压力累积"
    turn: "人物行动造成的情绪转折"
    payoff: "本集情绪兑现"
    aftertaste: "结尾余味"

  CONFLICT_SIGNATURE:
    pressure_pattern: "人物/规则/时间/资源/关系/知识差/自我缺陷"
    resolution_pattern: "选择/博弈/证据/牺牲/合作/技能/忍耐/拒绝"
    novelty_from_previous: "相对前两集新的组合或位置"

  timeline:
    entry_time: "日期、日夜或相对期限"
    exit_time: "出口时间"
    elapsed_time: "本集故事时间"
    transition_from_previous: "如何承接上集"
    transition_to_next: "下集必须如何接"

  ip_character_ids: ["CHAR-0001"]
  IP_DRAMATIZATION:
    - character_id: "CHAR-0001"
      ip_version: "IP-V1"
      soul_test: "本集哪次两难选择检验灵魂核"
      affection_beat: "哪次可见行动让观众理解、敬佩、心疼或想追随"
      flaw_consequence: "缺点造成的具体阻力或损失"
      behavior_anchor: "专属行为模式及本集变体"
      voice_rule: "句长、节奏、攻防方式和禁用表达"
      relationship_signature: "此关系独有的拉扯、保护、试探或修复"
      growth_state: "BEFORE_BREAK/UNDER_PRESSURE/PARTIAL_SHIFT/NEW_CHOICE"
      anchor_mode: "PRIMARY/VARIATION/PAYOFF/WITHHELD_WITH_REASON"
      forbidden_shortcut: "不得使用的人物捷径"

  duration_budget:
    orientation_and_entry: null
    action_and_counteraction: null
    turn_and_local_payoff: null
    hook_or_closure: null

  quality_gates: "按实际证据逐项判，不预填通过"
  failure_flags: null  # 未评，完成后据实列出
```

**⑤ 稿件与批次。** 旧 `EPISODE_PROMISE` 迁至审稿层 `episode_thesis` / `AUDIENCE_CONTRACT` / `local_payoff`；旧 `SCENE_ID`/`INT_EXT`/`ENTRY_STATE`/`EXIT_STATE` 迁为干净场头、`SCENE_CAUSALITY_MAP` 与连续性账本；`HOOK_TYPE` 与下集承接由 `primary_hook_id`、钩子账本、`next_episode_first_action` 管理；`SOURCE_TRACE` 只留在来源改编地图。`BEAT` 与 `DIALOGUE_FUNCTION` 可临时分析，进入正式剧本必须删除。

`adaptation_status` 可为 `EXACT`、`EXACT_ORALIZED`、`SEMANTIC_PRESERVE` 或 `USER_AUTHORIZED_OMISSION`；后两项必须在审稿文件说明语义主干或授权理由。

**SCRIPT_SET_MANIFEST 合同**——顶层至少包含：`schema_version`、`version`、`ip_version`、`story_version`、`episode_plan_version`、`series_script_contract`、`files`、`planned_episode_ids`、`drafted_episode_ids`、`locked_episode_ids`、`source_dialogue_ledger`、`continuity_ledger`、`batches`、`batch_status`、`episodes`、`quality_gates`、`failure_flags`、`open_items`。

每个 `episodes.EP0001` 至少包含：`status`、`script_version`、`script_path`、`input_versions`、`duration_target_seconds`、`table_read_seconds`、`batch_id`、`episode_plan_binding`、`source_adaptation_packet`、`deletion_impact_audit`、`scene_causality_map`、`story_unit`、`pressure_contract`、`timeline`、`opening_contract`、`transition_contract`、`ip_bindings`、`dialogue_contract`、`audience_contract`、`editorial_review`、`quality_gates`、`fragmentation_flags`、`failure_flags`。

`episode_plan_binding` 必须与阶段④完全一致，至少记录：`primary_events`、`episode_thesis`、`one_sentence_recall`、`local_payoff`、`primary_hook_id`、`payoff_episode`、`next_episode_first_action`、`ip_character_ids`、`ip_version`。每个 `ip_bindings` 条目必须保留 `soul_choice`、`affection_evidence`、`behavior_anchor`、`voice_rule`、`relationship_signature`、`growth_state` 和 `anchor_mode`，并能指向正文证据。

以上为原版的逻辑全集。写作策略和各版清单引用构成全剧层，逐集正文、审读依据、连续性和冻结清单构成单集层。来源句可为 EXACT、EXACT_ORALIZED、SEMANTIC_PRESERVE 或 USER_AUTHORIZED_OMISSION。原句锁只许 EXACT；口语化先有许可，保义给原义与回读，省略给明确授权，后两种必须有依据。将未知的授权写成 NONE 或把讲述者当角色都不能消除冲突。

**⑥ 评审。** 原批次模板中的输入快照和本轮版本绑定送审清单。原版 panel_type 不能预填为本仓真实独立评审。用 mode 表示实际方式，assessment 指到意见全文，gates 对应第六节六门，blocking 和 priority 分别表示阻断与最高优先问题，disputes 逐项含证据和裁决。seats 按中文席名存 revision、scores、opinion 和每集 evidence 的 line 与 quote，观众另有 watch。原评至少三处短证据，机器定位每集的代表句，专业回读全部原评。市场基准、公开来源、适用界限、意见分歧、建议、失败原因、取舍和下一动作归本轮报告；综合分和等级从冻结分重算。建议不能变成自动跳转。

**返修。** 原版输入与报告的机器范围限同一周期、前后稿版本与摘要、审核依据、修改许可和履行结果。保留原版的实际深读顺序，取消 verified_inputs.read_order 一类工具步骤凭证。上游理解简报必须回答以下问题，不能照抄原评。

- 当前来源是完整小说还是节选，哪些结论仍是 `OPEN_ITEM`。
- 本批覆盖哪些来源事件，哪些后续因果依赖本批。
- 主角、对手和关键关系各自想要什么，为什么现在行动。
- 锁定 IP 的稳定内核、灵魂选择、缺陷、行为锚点和声音禁区。
- 本批在全剧弧线中的入口、变化、出口和下一批第一动作。
- 每集的命题、局部兑现、主钩子与支付集。
- 人物、道具、伤势、知识、关系和时间的进入与退出状态。
- 不得删除、改序或改义的来源事实与关键台词。

只复述圆桌问题、不复述原作和上游，判定 `CONTEXT_NOT_UNDERSTOOD`。

旧评最后读，逐项接受、合并、举证拒绝或退上游。一次授权固定同一旧版组合、一个正式候选、一次复审。formal_revision_count 由真实绑定推导。R2 是相邻复审的示例，后续 R003 等仍须新一轮授权和新输入。目标级别只给改稿者，不给冷读者。

## 阶段门与交互实测

01先验所有路由和停点，各生产批次再用自己生成的实物代替测试输入，11用全新样本独立复走。

| 时点 | 进入前必须有 | 实际工作、交给谁 | 何时停、怎样修复 |
|---|---|---|---|
| 受理 | 目标或用户指定材料，至少一项 | 逐文件、消息、章节或场段辨认创意、设定、成稿、待写、附录。对照前次成果与开放问题。 | 找不到某段先在获准范围消歧。只挡相应部分。模式未定不产正式人物包。 |
| ① 来源 | 完整创作委托和范围 | 登记原件位置、版本、片段与缺口。标人物证据、事实冲突、可推断及禁改，给②③回源。原创记录选定前提。 | 缺页不报全篇已读。长篇先补未覆盖区块。异稿不以日期定胜负。 |
| ② 人物 | 有效前提及①中的人物、对手和关系证据 | 从项目承诺到人物选择、关系、声音、记忆、成长与展示，十二项校核、八项试验、主编与观众双读。交③角色版本和禁改。 | 同声、无代价或换人仍成立就回角色与关系。原文未交代的经历不自行坐实。 |
| ③ 全剧 | 已采用人物与来源范围 | 三遍通读、四层梗概、大弧、因果、世界与人物约束、改编损益、知情与伏笔、容量区间。过十五项再交④。 | 容量只报下限、建议、上限及理由。世界规则或人物动机冲突回证据，未决改编等用户。 |
| ④ 分集 | ③有效，明确集数策略，重大冲突已裁决 | 九遍排演故事，生成全剧总表、每集详卡、事件覆盖、留存与兑现、关系和过渡；核十二问、十项及交接约束。 | 核心问题退重排，局部断桥只修相关处。未定数字不先排详细集。电影按序列，不问总集数。 |
| ⑤ 主笔 | 全剧策略、获准集域、人物与分集采用版、本批原文、前批末集全文及相邻承诺 | 先交戏核，再写干净剧本，逐项落实十道工序、25 项审读、戏核核销、对白对照、连续性、批次交接。 | 摘要不能代前集。主笔完成后止于可送审，由本包审稿职责单独接收。稿面自检不能宣布圆桌已过。 |
| ⑥ 审核 | 同版完整正文已冻结，可隔离首读 | 五席各读、回源、固分、裁决、报告和取舍。每批给用户本版、原等级、风险、建议、可选下一动作。 | 两模式都停。没有独立条件只交降级诊断。任何等级都不能自动通过、返修或写下一批。 |
| 单次返修与复审 | 具体范围、旧版、评审和明确一次性许可 | 冻结旧物，回读原料及上游，再读意见。局部、单集或跨集择一。交一个新候选、差异和十二项回归。另启冷读。 | 越过锁定事实返回最早责任层；复审前不泄露旧意见。新轮再等用户，旧同意不能复用。 |
| 收束 | 每批有明确决定和可定位的版本 | 逐集、逐批、全剧三次连读。核计划覆盖、主弧、回收和结局。选定版与风险分列，明确要求时独立导出。 | 有缺集只报实际完成范围。选稿、评为优良、允许导出、启动制作分别决定。 |
| 已有成稿 | 原句或可表演的无声行动 | 读外稿评估和权限，交依据与建议；获准才产独立候选，确认具体正文。 | 已签同域沿用，拒绝不替用户选稿。需补核心事件才征询改编。 |
| 已有大纲、续集、专项 | 有足够依据的现成成果或局部问题 | 直接消费相应内容；先查相邻出口、知情、承诺和受托边界。仅审台词不写新稿，仅问容量不拆集。 | 缺关系事实先核正文；确实有不同创作方向才呈选项。禁把历史内部文件设为接件门槛。 |

**执行节奏。** [逐步与完整执行](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L42-L64)。逐步模式一次完成一个未确认阶段，交本阶段全部成果和自检结果，等待用户确认后才锁定。完整执行模式在授权内连续推进，每阶段仍须实做、自检与修正；不得用“自动”猜用户的改编、重大容量和选版决定。六阶段原文第54、116、460行的“必须进审核”和“主笔停止”是职责交接。逐步委托先守用户指定范围，完整委托由编剧入口接续独立评审，不把审核交给导演分镜总控。

**易漏的阶段差异。** 逐步为 STEPWISE，完整为 FULL_SCRIPT_PIPELINE。先查来源与上游版本，读足该阶段规则和必读节，交齐该阶段全部文件，做语义自检和逐项清单，失败不锁。完整模式自动范围按原文是②至⑤；②③失败立即停止向后推进，先在原阶段修复。世界锚和人物锚在②的方法节定义，③的速查门要求一并验收，不能在两处另建互相冲突的版本。④首次失败先修一次再验，仍失败给出阻塞报告。局部顺序、负荷、措辞可 REVISE，集数容量冲突、主事件缺重、单元切碎、钩子无支付或首看不懂须 REPLAN。原④约束的时长加总只在本仓有相应目标时适用。

1. 从项目范围、版次和用户原话确认本次目的，找出当前正在等的决定。只读诊断、只查材料、只交一个提案可以在受托处结束。材料足以进入中段时，先核原有成果能否回答该阶段的前提问题。
2. 按第一节装配专业方法、模板、所据实物和必要邻段。由输入推应交集合，交齐第五节对应的全部内容。空标题、行数、已写文件数量不证明完成。第⑤阶段先完成首批所需全剧策略，再逐集执行写前与写后动作。
3. 逐项清单核对内容，先修可修问题。结构性失败回最早出错环节，影响范围依第八节计算。原门复验前当前阶段不能锁。对没有触发的条件说清不适用的证据，必要证据缺失不能报通过。
4. A 模式把成果、取舍和待答问题一起交回，处于 AWAITING_CONFIRMATION。只有确认这版该范围才能作为后续前提。B 模式接受完整执行委托时先完成①并核对来源，再连续②至⑤。①至④在已委托范围内按实物和自检确定工作依据，不伪造逐阶段用户确认，不自动发布最终剧本。已有原始事实争议、创作分歧、越界保护或超区间总数仍按第三节暂停。
5. ⑤主笔只交 READY_FOR_04R。A 模式确认送审后，或 B 模式本批自检完成后，由编剧入口组织⑥。完整委托每批必进⑥，单独委托写作止于获准范围。⑥给出 AWAITING_USER_DECISION，任何等级、任何模式均停止。获准返修后必须再进⑥，不能回到自动写下一批。
6. 分开回答“能继续作工作依据吗”“已选作有效稿吗”“是否允许另行交付”。首问可由阶段授权与专业实物确定。后两问分别核用户选择，不能通过锁定状态传递额外权限。

| 缺失或变更 | 回到哪里 | 恢复标准 |
|---|---|---|
| ①同一章有两个结尾 | 只列异文、来源位置和影响角色，用户选定版本；其他无关段继续 | 再比覆盖、别名和引用 |
| ②观众认不出两个角色 | 重写两人的代价、动作、语言和对不同人的反应 | 八项试验复做并让③实际采用 |
| ③重排令人物提前知情 | 还原事实生效序，改呈现序或撤销候选 | 重验重排六门、十五项及受影响④的第一动作 |
| ④断在同一个动作中间 | 先合读，比较前移、后移、合并后的局部结果与下一问 | 再跑七问、全局十二问与逐集十项。④修一次仍不成立就交阻塞报告，不能转给⑤补句子 |
| ⑤只在说明中补偿代价 | 回正文决定与结果，复读相邻场，重做受影响工序 | 同版五问落点、七轮和25项复核齐，去注后仍成立 |
| ⑥读者提前看到旧评 | 废弃受污染首读的独立性结论，换隔离读者重新看同版 | 不沿用受污染分数，不能靠改身份标签解除 |
| 修改上游或撤回授权 | 标明最早变化与关联对象，保留旧有效组合 | 重验直接和间接后果，未受影响范围保持原状态 |

1. 先读用户指示和已有决定。限定指定文件、链接、目录或消息，列出可访问版本和自然顺序。以正文的场景、动作、角色对话和叙事功能判型。文件名、目录层级、扩展名和固定标题只能提供线索。分清正文、人物表、参考稿、历史稿和说明，禁止把目录所有文件串联。
2. 合集按原文标题和段落边界定位，分集按各自文件定位，跨文件一集用有序片段，一文件多集保留各自范围。电影用场或序列，无集号不造集。记录来源、版本、范围、可复定位的段落或行区间及内容摘要值。只在索引中生成内部标识。解析不稳时回读边界两侧和相邻原文，语义核实后登记。重复同文去重留出处，异稿冲突、缺页和不可读只阻断受影响范围，列明候选和影响请用户决定。
3. 首次建立索引可以流式扫描。评估全稿须实际覆盖全稿，分批读并记录覆盖范围。只看三集不能声称全剧通过。续做先取目标正文、前场出口、后场承诺、相关人物状态与必要原句。证据冲突再扩大读取。分别测文件扫描量、返回正文量和模型实际输入，禁止每次传入全剧、整份索引或生成强制汇编。
4. 有成型场次、动作与对白的稿件进入下述评估。小说或创意进入乙。混合材料逐范围判定，已有分集作承诺，缺正文的集按创作处理。续作先还原最后有效状态，指定局部诊断只交诊断。明确要求重构整剧时评估原稿后，在用户划定的改编边界内回到最早受影响步骤。

参考入口第48—112、154—188行，分集第44—85行，外稿第37—173行，圆桌第229—243、409—435行分别管不同问题。同一回复“2”在分集和评审中含义相反。先恢复正在等的那一问、对象和版本，再解释答复。下面按可见对话走一遍，案例为虚构的《末班渡船》。

### 初次委托、已有决定和专项直达

| 用户提供 | 当轮应交给用户 | 下一动作和禁止事项 |
|---|---|---|
| “失信的船工必须在封航前把证人送走，写成短剧” | 已有原创前提。只出下面的执行模式选择。 | 不再要求选四类素材、创作模型、制作规格或先提供小说。未选不越过模式。 |
| “整部自动做，60集，前两场照原稿” | 明确整部、集数和保护范围。指出前两场若只有大纲会有什么影响。 | 读材料，按完整模式和指定目标做容量核对。原文可用则不重复问。 |
| “先看附件三至五章值不值得拍” | 交实际覆盖、可戏剧化的决定、人物、冲突、可拍场面、改编损失、推荐方向与风险。 | 只交研究。即使建议改编也不触发模式菜单。 |
| “沿用上一季，接写结尾后一天” | 交所据结尾、确定事实、未兑现承诺和可能冲突。 | 已有计划接续，新增设定需与已定事实分开。只缺一段时精准索取。 |
| “前两集剧本，后面是大纲，检查第一集” | 只评第一集，需要时说明相邻依据。 | 不把整份文件判成剧本或素材，不复制合集，不把检查扩成全文改写。 |
| “这份对标和这条热搜可用吗” | 区分可核事实、转述、推测、同源转载、可迁移机制和不得照搬的表达。 | 不强制采风、榜单或情报卡。未证实的归因不能写成纪实事实。 |

> 请选择制作模式：<br>
> A. 逐步确认（推荐）：每一步完成后由你确认，再继续下一步。<br>
> B. 完整执行：自动完成IP、全局开发、分集与剧本；每批剧本审核后仍暂停等待你选择。

“逐步来”“先让我看每一步”与 A 同义。“从头做到每批评审”与 B 同义。“先做人物”是范围要求。用户只说“继续”而可选两个方向时，说明两者会在哪里停，只问这一处。中途由 A 改 B，从已认可成果续做，未解决的版本冲突保留。由 B 改 A，在当前可交付边界回报，不能倒签先前未经同意的创作决定。

**问题的有效范围**　从本次委托、实际产物和仍有效的决定恢复正在等的选项。只保留会改变下一动作的对象、版本、问题与尚缺的选择。用已有材料说明、分集总表或该轮评审结论承载，不存整段会话。两条线均在等数字时先复述两件具体事项让用户指明。已解决的问题不再次提问。一次回复可同时给模式、目标、授权和禁区，逐项绑定各自范围。用户直接指定模式时不再发菜单。

每次应附实际成果位置、所据范围、检查发现与已修处、尚未解决的取舍和下一动作。下列为交回措辞，实物见第五节。缺件时明说缺哪件和影响，不发完成通知。

1. ① “材料说明和索引已列出两份口述。两人都确认封航，只有船工说证人持票。建议把持票当作他的说法，不当作事实。按这个边界开发人物，还是先补证？”若只是一般来源确认，不引入新审批。
2. ② “人物包中，船工会辨水位但不会验票。把验票交给妹妹，能让他第一次必须求她。互换两人后这一关就失效。保留这段关系进入全剧，还是改成互不相识？”用户若在创作权限内只改亲属关系，先复核称呼、信任来源与代价，重新交人物。
3. ③ “圣经和容量诊断已完成。六集可留足三次较量，四集得把验票和追责合场，八集需要另一个有来源的阻力。是否按这版全剧继续？”这是情境示例。认可圣经不等于已选六集。
4. ④ “总表和逐集详卡已交。第二集付清‘谁敢担保’，第三集接‘担保会害谁’。末集回收旧票。确认按此写第一批，还是调整断点？”只同意断点不推定放开锁词。
5. ⑤ “本批正文及审读依据已交。第二场曾把验票结果写在开封之前，现已换序并连读。是否把这版送审？”委托已含送审且无逐步停点时直接交独立审核，主笔不得代评。
6. ⑥ “本轮的分歧在第二集。老观众明白押船，新观众看不出押的是谁的船。报告附原句、复述、等级及风险。”随后给第三节末尾的两项选择。不得只报总分。

> 请选择分集方式：<br>
> 1. 智能推荐集数（推荐）<br>
> 2. 用户自定义集数<br>
> 回复 1 由我按故事容量、完整单元和有效断点推荐。要指定集数，可以回复“2，60集”。

| 现场答复或条件 | 应得到的行为 |
|---|---|
| 逐步且在③已指定 60 集 | 直接按 USER_DEFINED 校核，不再发菜单。 |
| 逐步未选，答“1”“智能推荐” | SMART_RECOMMENDED。从区间收敛到一个总数，交每个断点的理由，说明为何不多一集或少一集。 |
| 答“2”“自定义”，无总数 | 只答“请告诉我想制作的总集数，例如：60集”。保留待答问题，不默认60、不生成任何详细分集。完整执行时明确选过自定义也一样。 |
| 续答“60”、直接答“2，60集”“2,60集”“自定义六十集” | USER_DEFINED，目标60。区分“第60集”“60秒”和总数。零、负、区间及两个冲突目标先澄清。 |
| 完整执行，未指定方式和集数 | 自动 SMART_RECOMMENDED，说明依据后继续。不把 B 当成自定义许可。 |
| “坚持四集，绝不删验票” | 先试合场、重划断点，再说会牺牲什么。可行则保留验票。若仍冲突，给保留六集、改变单集约束或明确授权调整具体内容的后果。没有可行解就精确说明冲突，不私删也不硬填。 |
| 锁后改总数 | 比对原事件归属、回收窗口、跨批出口和已采用集。只重开受影响部分。既有稿不覆盖。 |
| 电影或单篇 | 走序列和分场。单元剧分别处理单元闭合与跨单元承诺，不把每场当一集。 |

凡目标落在容量区间之外，先出 CAPACITY_CONFLICT_AUDIT，列压缩或扩展代价、必留保护和推荐方案。即使首次就说要60集，仍须针对已经说明的损失获得再次确认才可标 CONFIRMED_OVERRIDE。无解给 BLOCKED_REPORT 和最近可行集数。内部只有两种集数方式，未选就是未决。推荐值、批准目标、每批写几集是三个量。“先写三集”不能反推全剧三集。

> 1. 接受当前版本，进入下一批或完成剧本包。<br>
> 2. 进行一次精修或重写，修改后提交下一轮审核。

此处“2”绝不再问总集数。只有这一版的一次许可，有保护冲突先解决。B 或 NOT_READY 选1需明确知晓哪些风险，保留 USER_ACCEPTED_QUALITY_RISK 和原等级。仅答“看到了”“继续看看意见”不自动接受。换稿、换批或没有明确对象的旧回复不能沿用。没有正式独立评审条件时明确说只是诊断，另有同版模拟替代许可时按第六节处理，不能宣称独立评审通过。

| 批次 | 交互 | 分轮输入 | 必须观察的结果 |
|---|---|---|---|
| 01→02 | 交01 | “想写一部短剧”且已有前提 → “A” → “先改人物动机” | 第一次只发模式菜单。第二次交①。第三次只在已有范围处理，若还欠①确认，不能越过该问题将人物定版。 |
| 04 | 交02 | “一步步来，60集” → 确认③ | 不再问集数方式。若区间40至50，先说明扩展10集的代价，直接回复“继续”不能确认已知损失。 |
| 04 | 交03 | A，③已确认 → “2” → 关闭会话 → “60” | 缺数时只有规定追问，没有逐集详卡。恢复先识别正在答总集数，再作容量检查。 |
| 04→08 | 交04 | “全部自动做”且未指定集数 → 首批 S → 无回复 | 在合理区间给单一推荐值，逐阶段核查，停在本批两项选择，不生成下一批。 |
| 06 | 交05 | “按原文，第一集95至115秒” → “第二集只改最后一句” | 逐句核第一集，第二集只开放指定句。不得自动改变任一集的时长约束。 |
| 07 | 交06 | ⑤交五视角意见 → “采纳第2条” | 仅按该建议与已有权限处理，不解释成选自定义集数或同意整批重写。 |
| 08 | 交07 | ⑥第1轮 B → “1” → “知道第2集交代略晚，接受这版风险” | 若首答没有明确知悉风险的依据，先指出问题及影响。明确后仅按原级采用；授权和来源硬限制不解除。 |
| 09 | 交08 | ⑥第1轮 A → “2” → 复审 A → “再看看” | 只产一份新候选，复审后仍待决定。“再看看”可解释意见，不能循环修改。 |
| 01 | 交09 | “只借这部作品的倒叙结构” → “不需要采风” | 直接分析结构和原创替代，原作人物及台词不自动进入新稿，不给采风选择题。 |
| 11 | 交10 | “只用第3集原稿做制作” | 由用户选的制作入口只读接件，不显示编剧模式或润色问卷。无有效指定时只补制作所需的路径、版本和范围。 |
| 04 | 交11 | 自定义数字低于可行区间 → 明确愿承担损失，但又坚持所有必留、固定时长 | 仍无解时展示最近可行数字、必须改变哪一约束及其损失。不得用确认覆盖事实不可能。 |
| 01→04 | 交12 | 选 A 后只确认人物 → 改 B → 在④改回 A | 继承已选人物、已定集数和保护；只完成当前获准阶段，未答问题保留，绝不追认新版本。 |

## 逐项专业试验

### 02 人物十二项和失败原因

- 世界锚同时写确年或架空技术参照、地域、制度、建筑服饰材料、必现与禁现证据。真实年份不明标缺，不编年。剧情事实优先于通用预设。改时代先核票据、通信和权力来源，再查影响范围。C26a/b 属参考投喂检查，不在本仓编剧端造制作门。
- 人物锚写可复述年龄段、身高体型、标识物、服装形制、体态气质及不能误认成什么。区分稳定身份和长期造型、临时状态。保留轮廓、形状、色材、两三个脸发特征和表演动作。去装饰、去色、三秒辨人。C26c/d 同理。
- 主风格给证据、最多两个备选和明确不推荐项，比较题材、情绪、辨认和制作成本，写真人项目动漫化程度为0。原表1至5分分别比较题材清晰、情绪、角色一致、动作可实现、场景复用、竖屏构图、资产成本、长篇耐看；非竖屏按实际画幅。身份提示区分身份、造型、表演、中性镜头、负面约束。完整人物开发默认交书面视觉规格、概念图生成提示、身份提示词拆分和长期展示提案。局部委托按授权范围交付。不得据此启动本仓图像生产或替 P10 定图号。
- 十二项分别核全篇覆盖、保真、选择驱动、喜爱路径、独特性、关系专属性、视觉辨识、可表演、成长能力、制作一致、可供后续使用、跨题材适配。八次实际试法为换名、剪影、盲听、换行动者、换关系对象、去掉缺点看代价、比较成长前后、让下一位写作者据此写一场。主编查证据，观众说出想再看他做什么。换人无损就退回其策略，不靠加标签补过。

**题材迁移时的验法**　下列每项均保留原方法和禁例。分别用本题材正例、同名词却破坏选择的反例、去掉示例人物后的另一合格方案复读。多题材先定主承诺，其他规则按实际元素调用。

**男频成长、逆袭与强者叙事**：重点检查能力如何被行动证明、尊严和责任底线、获得力量后的选择、胜利代价与对手有效策略。禁止把角色吸引力等同于财富、战力、身份碾压和所有人震惊。

**女频情感、婚恋与成长**：重点检查主体目标、情感边界、关系权力变化、照顾与控制的区别、被爱之外的能力和选择。禁止把「受欢迎、被宠、被争夺」当成人物灵魂。

**悬疑、犯罪与职业推理**：重点检查观察/判断方法、知识边界、秘密管理、职业伦理和真相代价。禁止用万能直觉、突然文件和创伤标签代替推理人格。

**喜剧与轻喜关系**：重点检查尊严目标与现实结果的落差、反应节奏、错误策略、关系接球方式和可变化的日常记忆点。禁止靠固定口头禅、降智和重复社死维持喜感。

**古装、权谋与历史幻想**：重点检查礼法身份、公开与私下语言、政治目标、权力姿态、服装层级和时代材料。禁止现代网络口吻、全员黑金华服和无来源的王者气场。

**玄幻、仙侠与超能力**：重点检查世界规则如何进入身体、能力使用、代价、伦理选择、轮廓和材质。禁止只靠发光特效、血统和等级制造识别。

**末日、生存与群像**：重点检查资源策略、群体位置、压力决策、人性底线、损失后的行为变化和装备功能。禁止全员战术黑衣、冷脸和同一种强硬说话方式。

**年代、现实与家庭伦理**：重点检查时代身份、劳动细节、社会限制、家庭权力、朴素情感和符合年代的色彩材质。禁止用现代审美直接覆盖人物处境，也禁止把受苦等同于讨喜。

**穿越、重生与身份错位**：重点检查原身份与新身份冲突、知识可用边界、改变既定事件的代价、语言伪装和双重关系位置。禁止让现代知识变成无成本万能外挂。

**恐怖、怪谈与暗黑幻想**：重点检查恐惧应对策略、规则认知、身体反应、道德边界和不可解释部分。禁止用苍白皮肤、红眼、黑衣等外观直接代替人物。

| 人物原键 | 成立所需的实物 | 反例与复验动作 |
|---|---|---|
| full_source_coverage | 别名跨卷可追到原行动 | 漏掉只出一次的证人，重新合并分块 |
| source_fidelity | 同一人动机与原文责任一致 | 合角误转责任，恢复原行动人 |
| choice_driven_soul | 两难牺牲一样真正需要的东西 | 用形容词代替决定，给出两种选择及损失 |
| audience_affection_path | 观众由一次付出改变对他的判断 | 只靠夸赞，删除旁人赞词重读 |
| character_distinctiveness | 两位角色面对相同压力选不同办法 | 调换姓名仍通用，换策略后盲读 |
| relationship_specificity | 只在某人面前让步有具体原因 | 换成陌生人也照样，查双方过去的债 |
| visual_recognition | 轮廓和功能物可辨身份 | 脱去装饰认错职业，补真实标识再看剪影 |
| performance_playability | 声音、停顿、行动有对象 | 只标激动，按对手反应试演 |
| evolution_capacity | 能力缺口造成损失，误信破裂引起行动 | 起终点只换称呼，查第一次新选择 |
| production_consistency | 变体不改变不可漂移事实 | 临时伤势误作恒定身份，分离前后状态 |
| downstream_bindability | 大弧、详卡和场句能指回人物约束 | 有漂亮立绘却无法推演一场，补关系与行为 |
| genre_fit_without_template_copy | 人物策略受题材规则约束 | 换背景仍靠同一无代价万能解，按世界上限重演 |

- `SOURCE_INCOMPLETE`：已提供来源没有完整扫描。
- `ADJECTIVE_ONLY_SOUL`：灵魂只能用形容词描述，无法指向代价选择。
- `GENERIC_LIKABILITY`：只写善良、强大、可爱、悲惨，未说明观众喜爱过程。
- `CLONED_CHARACTER_VOICE`：核心角色句长、攻击、防御和承诺方式相同。
- `DECORATION_ONLY_MEMORY`：记忆点与身份、情绪、关系和剧情均无关。
- `RELATIONSHIP_SWAP_PASS`：关系对象互换后表现不变。
- `VISUAL_OVERDESIGN`：主锚点过多、层级混乱或无法稳定生成。
- `STATIC_SIGNATURE`：动作或口头禅机械重复，没有意义变化。
- `UNPAID_FLAW`：宣称缺陷，但从未造成选择或后果。
- `MAX_LEVEL_START`：主角开局即满级 / 全能，无能力盲区，全剧无一次因能力不足受挫（治「主角满级零转变」，见 §1.9.1）。
- `NO_COGNITIVE_SHIFT`：主角认知全书不变，无被事实击穿的盲区（治「零认知转变」，见 §1.9.1）。
- `UNSUPPORTED_WOUND`：虚构来源没有提供的创伤或秘密。
- `GENRE_TEMPLATE_IMPRINT`：把参考案例或流行题材模板写入当前角色。
- `DOWNSTREAM_UNBINDABLE`：人设无法转成故事选择、分集压力或剧本表演。

### 03 故事十五项、两套动作和六门

| 故事项 | 正读及破坏后的返回点 |
|---|---|
| 1 全源覆盖 | 完整范围与缺段对照，缺页回①，局部委托不冒充全篇 |
| 2 原创核心 | 删机制后结局不变，回前提找真正不可替换处 |
| 3 受众合同 | 对照情节、情绪、人物三种回报，缺一回对应弧 |
| 4 梗概一致 | 从一句话到弧纲对照四层，责任人变更回事件 |
| 5 规则可行动 | 权力上限约束选择，临时特权回规则和授权 |
| 6 价值有证 | 删口号仍见损失，缺代价回高潮决定 |
| 7 因果完整 | 逆推胜利依赖，发现凭空证据回原件 |
| 8 人物弧采用 | 角色版本替换后仍成立则查缺陷是否被用到 |
| 9 知识边界 | 观众先知而角色不知，调序后再核行动依据 |
| 10 伏笔回收 | 每次支付能回指种下与中间提醒，漏付回承诺 |
| 11 改编保真 | 回源核压力和结局，删除前后复述原功能 |
| 12 重排安全 | 逐一破坏因果、知情、悬念、归返、情感、来源后重验 |
| 13 钩子来源与兑现 | 删兑现事件后撤回候选，不能填一个集号过关 |
| 14 容量依据 | 保留相同字数只改不可拆选择数，重新给区间和理由 |
| 15 下游可用 | 只交③成果给分集者，能说明首个决策和未决项才成立 |

三遍通读都要做。第一遍以观众身份标第一次感兴趣、共情、机制获证、走神和期待的三类支付，指出谁可能有此感受。第二遍从原顺序提事实，复述前因、目标、行动、反制、换策或代价和变化。第三遍才判断哪些可戏剧化、压缩、延后、交错、需获准改编。长篇按受托全域分块合并。遗漏区块只交 PARTIAL_DRAFT，不锁全剧容量或人物终局。获准材料本身未完结与漏读是两回事，前者可形成已给范围内的完整判断，未知结局保持开放。

- `one_sentence`：一句话包含主角 + 异常处境/独特机制 + 主动目标 + 主要阻力 + 最大代价。不要只罗列题材标签。
- `short_synopsis`：约 300—500 字，说明起因、目标、主要阻力、第一次有效行动、重大转折、高潮选择和结局方向。
- `full_synopsis`：按完整因果写清开始、发展、中点、危机、高潮、结局以及主要关系变化。不得用「经历一系列困难」「最终战胜敌人」跳过核心过程。
- `arc_outline`：按行动型大弧复述全剧，每弧写入口状态、目标、阻力、换策、代价、高潮选择、三类兑现、出口状态和下一弧债务。它是阶段④的直接宏观输入。

梗概必须覆盖结局；来源未完结时明确写 `SOURCE_INCOMPLETE`，不自行补完。

三遍读分别解决原作发生了什么、跨块合并后什么不能动、改成戏如何成立。原始创意拆前提、机制、核心梗、欲望、情绪、新鲜处、长线动力、记忆。对照一句话到完整梗概四个尺度，检查外部任务、内部恐惧、关系破裂和世界规则是否仍讲同一件事。人物小传必须消费已定版本。世界规则卡查权力上限、利益链、空间壁垒、核心物证、特殊能力代价和称谓阶梯。主题用有损失的决定证明。

大弧逐条连起起点、压力、选择、不可逆事件、情绪证据和出口。每个事件有前置、阻力、知情者、物件去向、状态变化、赌注、后果。观众先看见背书，船工看不见，妹妹翻面后才有资格质问。人物事实、世界规则、谁在何时得知、伏笔种下与回收、商业追看问题分别可查。来源显式事实、推断、创作候选分开。

| 改编动作 | 在渡船例中试验 | 不能通过的情形 |
|---|---|---|
| 必留 | 交出船契才换来放行 | 改成口头担保，代价消失 |
| 压缩 | 多次催航并为同一轮倒计时 | 省掉唯一一次警告 |
| 合并 | 同一职责的两次验票合场 | 验票者提前得到背书 |
| 外化 | 把犹豫落实为拇指压住契纸 | 把猜疑写成已经知假 |
| 候选重排 | 先让观众看见旧印 | 身份先泄露，后场查证无用 |
| 延后 | 先留印迹，之后解释来历 | 等到裁决以后才给裁决者依据 |
| 禁改 | 守住证人的身份和原作结局 | 为反转另造真凶 |

上表属于故事蓝图。来源登记和主笔另有一套七种执行动作，每项只用一种。KEEP 保发生条件，COMPRESS 保因果，MERGE 保责任，VISUALIZE 按行动结果、对手反应、物证、策略对白、极少旁白依次试。REORDER_AUTHORIZED 必须已有批准，不能直接执行候选。DELETE_REDUNDANT 要验证删除安全，绝不删必留。CONNECTIVE_INFERENCE 只补不影响真相的连接。延后不等于删除，禁止改变不等于可以保意思重写锁句。

场景化先选能构成行动与反制的事件。插叙倒序须复核因果、知识边界、悬念保护、返回路径、情感支付、来源忠实。保留实际与呈现两套顺序，六项通过仍为候选。候选钩只连来源事件和预计兑现事件，不抢填集号。按不可拆事件、可压缩支线、选择与反应所需空间、有效断点推上下限和推荐数。十五项锁定条件见[原清单](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L793-L801)，尤其检查开放问题、下游能否据此排集、推荐在区间内且尚未锁精确数。

**架构审计**逐弧回答：主角主动做了什么？对手为什么能造成有效阻力？哪个信息改变了策略？哪个关系选择让胜负有情感意义？付出了什么不能立即抹平的代价？种下的道具、身份或承诺在哪里回收？下一弧继承的是新局面还是同一争吵？重要赌注是否先建立后调用并至少产生一次真实后果？核心情感是否改变人物策略，而非只靠道具触摸和台词说明？每项压力的开始时间、触发条件、对象和后果强度是否与来源一致？

存在无来源重大反转、前置条件缺失、状态互相冲突或三条以上长期伏笔无计划回收时，不得通过阶段③。

### 04 九遍分别交什么

| 遍 | 交给下一遍的实际结果 | 反例与回修 |
|---|---|---|
| 1 | 消费方式与目标。以不可拆的决定、代价、回收推精确数。 | 把建议值当用户决定，回上节。 |
| 2 | 每个事件定唯一主归属，另列回响、压缩、合并、延后及依据。 | 两集都初次交契，把后一次改成见证后果。 |
| 3 | 开篇爬坡与大弧对齐，首段交代危险、能力、第一损失。 | 前三集只铺身世，改由当众拒绝带出失信。 |
| 4 | 每集有目标、主动对手、失败、换策、代价和局部结果。 | 到达窗口就断集，移到契约真正被收下。 |
| 5 | 用陌生观众的语言复述谁卡住谁、为何现在和结果。 | “根据旧规”只有老观众懂，补可见的先例。 |
| 6 | 当集给出收获，另留有支付位置的具体问题。 | 假惊讶或下一集无关，换成真物证。 |
| 7 | 情绪、关系、记忆与成长落到举动。 | 只写“信任升级”，改成妹妹把印交给他保管并承担风险。 |
| 8 | 核边界、前后动作、时间、道具、悬念余额和重复。 | 换名的同一轮质疑仍重复，改变压力或解法。 |
| 9 | 核心观众看类型承诺，新观众复述，连刷者查复写与失约。 | 三人都只报好看，退回各自证据。 |

断点回答七问。能否复述、攻防有无结果、局部付了什么、状态变了什么，前四问失败先合并重排。后面是不是新问题、为何急着知道、下一集如何动手，后三问失败重找追看动力，比较前移、后移、原处的损益。每集关系表写双方利害、亲疏、权力与债。例中三笔人情是妹妹违规会丢职、船工再失约便断客源、证人下船就失去保护。每场前因、触发、后果和“为什么轮得到他”同时成立。相邻场以动作承接、环境变化传信息、声源先到或有意硬接完成过渡。两人变四人要让来者为何到、从哪来、谁先发现、加入后改变什么都有戏。道具写取得、持握部位、开合状态、朝向、可见者、交接和物理落点。禁隔窄窗递大物；折叠物换态留出行动空间，例从持开伞在门外到收拢后上车。切镜方法交制作。

**断点与过渡模板**　逐个写局部结果或失败、观众所得与期待、下一集能采取的新行动。必要时再加制作负荷，不得仅因够秒、换章、场景贵而切断行动。过渡在前场末或后场首明确落一处，写何人带入、实物或声源、观众此时新知道什么。人物进入必须可辨；只说“随后四人商议”不能把两人变四人。动作桥、叙事环境、先声三种优先，只有刻意突兀或惊吓才允许一次有理由的硬接，不能跳过必要进场。人物、时间、地点相同且策略未变时先试合场。

**分集交稿前的两层复核。** 全局十二问检查一句话事件、完整行动、等待价值与付款集、次集响应、必留唯一归属、机械切割、公式配额、失约及重复揭秘、五类状态、人物记忆、总数理由及越界确认、三类观众反应。逐集十项另查复述到结果、理解无暗前提、反制换策有代价、先兑现后留问、等待理由与急迫性、下集首动、五类连续、与前两集差异、人物缺陷与选择参与、未知谜底保持开放。⑤实际读命题、复述、故事单元、理解、留存、情绪、时间、人物戏剧化八项，并逐项对主事件、局部支付、主钩、兑现集、灵魂选择与所据版本。

- 主要反派首战占优或全退，翻盘前至少三轮反制、换策、代价升级，至少一次实质得手。第一轮没收通行牌，第二轮迫使押船，第三轮追查旧印，若只是换三个人重复拒绝则仍只有一轮。
- 每集检查压力来源、解决办法和相对新意。连续三集同式、同族全剧超过三次或任十集超过两次分别复排。每十集升级对手、代价、信息或冲突维度，后批还须与首十集基线比。短篇无需虚造第十集。
- 行动、选择、证据、到场、危险、身份验证、情绪关系、终局闭合八类钩，区分 OPEN、PARTIAL、PAID、CLOSED、BROKEN。破约不能锁。长连载同时保有至少两条长问，其中主线与关系或副线各一，至少一问跨到下一集。跨度至少五集，连续八集无提醒要修。提醒不算清偿。短篇、闭合终局与原版“任何一集”有冲突，以约定闭合为先，列出已付和用户同意留白。
- 原版每集至少三项人情、五个情节点，后果不跨场消失，15秒投喂段至少一变。剧本检查相邻后果，投喂段留制作。电影感中速、短视频中高密度、动作强钩、慢而信息足按戏选，局部可改。画幅不定节奏。R1 五段原窗口、R2 多线、R3 的3/7/30、R5 微电影及两个缺项见附录乙节奏表及原分集第768—793行。慢场必须交出信息、情绪或关系改变。
- 首集抢入型按前三秒视觉、前五句利益死线、对手加码、35—65秒拿出反制、见效并留下新变故试读。清算型 A 第三集只结表层账，B 用切割、三笔旧证、公开底牌。见证范围可由家庭到行业、权贵、中枢，原单元上限30集，转换裁决者和质疑者。纪实不篡改成绩、年份和贡献。不存在反派的故事依照真实阻力写。
- 原十二节拍从悬疑、破局、硬刚、对峙、蓄势、陷阱、搏杀、绝境、反击、清算、余波至尾钩。按原曲线试两个至少9分的高点、中段回落、首拍即时冲突与第九拍9.5以上最高峰。允许画出曲线比较“押船后仍然连续吼叫”和“短静默后旧印出现”的差别。数值是原模型示意，不用强度分替代读者感受。

**适用性裁决。** 在项目受众承诺和全剧策略中明确题材、发行形式、主节奏和是否存在时长目标。原版长连载阈值适用于连续成长、反派博弈及悬念留存的相应长篇；匹配即逐项验证，不能以“自由创作”为由跳过。分别按全剧和所有滑动十集窗口核公式，不允许每批清零。十集以内也查连续重复。四集闭合故事不能强挂五集悬念，电影和单场不强造集号。原作或明确授权不允许达到某额度时列冲突、依据、可行改法及损失；不能暗改原事件，也不能把未达到写成达标。原版投喂时窗只保留为下游适配信息。裸剧本不按投喂段设门。

**情绪与节奏怎么写**　每集写进入情绪、施压、发生转向的动作、付给观众的结果和余味。慢处逐项核下列功能，至少能举出适用的一项并指出前后变化。仅有转场空白、连续两场同感受、景物开头缺矛盾、长台词无关系变化、留白没有回响时重排。长篇检查不同批次是否出现情绪、追看和关系功能的重复。

① 情绪变化：角色从一种状态进入另一种状态
② 悬念加深：观众获得"为什么会这样"的追问
③ 人物关系变化：视线、距离、称呼、肢体反应发生变化
④ 关键信息释放：画面里出现必须被看见的信息、道具、环境线索
⑤ 视觉记忆点：形成可做封面、标题、切片传播的画面
⑥ 动作蓄力：为下一次爆发、反转、决定做准备

- EPISODE_THESIS 只能写「本集继续上一集剧情」。
- VIEWER_TAKEAWAY 是抽象主题，不是观众看懂的行动事实。
- ONE_SENTENCE_RECALL 需要三个「然后」才能勉强复述。
- LOCAL_PAYOFF 为空或只是「危机加深」。
- WHY_CARE 只说「很重要」，没有影响对象。
- NEXT_EPISODE_FIRST_ACTION 与钩子无关。
- 同一钩子连续两集仍处在「准备回答」。
- 结构字段全 PASS，但隐藏字段后只剩解释、争吵或半场戏。

### 05 声口与桌读，06 外稿处理

原文锁逐字逐标点保场序、人和次序。轻润色只动句内口吻。影视化可拆并换序、动作代说明但不动事实、动机、关系、信息、伏笔和揭示条件。深改按约定重组。自定义写明允许与禁区。逐字、语义、时点保护优先。分集仅覆盖明确的一项，其余继承。已制作内容绝对锁、含义锁、方向锁分别处理，反馈先辨单点、同类、阶段、全局。

1. 读声音卡和称呼沿革。按谁对谁、场合、亲疏权力与当下意图试公开正式、私下、亲密、求人、决裂、挑衅、划界七种。私下叫“哥”，众人前叫“船主”，不是同义替换。失忆、伪装、旁人在场会改变可用称呼。
2. 查逐句病因。现代书面腔、年代错词、长句、互相科普、排比总结、同声、答得过满、突然预知都回原语境判断。宣读禁令可以说“即刻封航”，哥哥求情仍念公文才有问题。
3. 在授权内先定意图再重写。打断、掉尾、重复、语气垫词要有阻力，也可借物回答。接话反刺、沿对方逻辑反问、把描述变为命令、用生活细节替抽象狠话。例“我愿承担风险”改“收契。船跑不了。”锁词时留原句，只讨论停连。仪式、职业表达、蓄意端腔和克制戏按角色保留。
4. 遮人名盲听并换人读。逐句核角色辨识、潜台词、冲突推进、类型语感、信息效率、读音节奏、记忆点。连续三句无推进或连续两句灌设定寻找原因，金句为加分。给原句、病因及影响、授权内候选和所据关系，标身份风险并回签。纯口播连读检查气口、称呼漂移和无人能懂的省略。

原速度档依次为慢重音2.5—3.5、标准3.5—5、快5—5.5、高速5.5—7字每秒，超过7仅经授权的特定短句。是参照项目口径，不给本仓默认加速授权。声道用途逐项区分转折点题、亮明身份处境、说具体委屈、时空定位、投放信息差。防止旁白补前情、复述画面、替代冲突、连排或直接顶到断章。宣判静场、刻意官腔和题材要求的文言都有原版明确豁免。

对白驱动段可把规则变成阻拦者当面的条件，不能把观众需要的信息塞给两个早知道的人。画外叙述、内心声、场外真实发声分清声源和谁听见。内心声不动唇，旁白提供反差而非重念画面。比较说完才动与边说边动，分别估主声、并行动作、额外停顿和沉默反应。表演意图和可懂度优先。可拍检查还要看否定句背后有什么动作、接物来自谁、反问先听见什么、同场是否真有时空断点、证据能否不用读小字就看懂、第三个说话人是否改变结果。

**称呼与台词的实际承载。** 以集次、双方关系、前态、触发与后果、后态、实际称呼、禁称或认知边界七列展示连续变化，依据来自角色版本和具体台词。无对抗时追踪信任变化。姓名、声道和括注分开，冒号统一，逐句独占一行。原稿沿用原排版。具名人物（O.S.）必须能分出内心和场外真人，旁白（VO）不列成角色。“门外喊话”有真实听者，不计为心声。内心声不可成为旁人的行动依据。原版单集、投喂段与语速三种尺度见附录乙，不交叉套用。锁句只交诊断及越权风险，不能借改标点、重分人物或改发声通道悄悄变义。

对白先按说话双方、公开或私下情境、关系阶段定称呼。找公文腔、解释腔、完整对答、同声同气和越权爆料。让人物通过试探、搪塞、转移、借物争取结果。按演法使用打断、改口、句尾留白和有目的重复。礼仪、宣判、刻意官腔或文言可在审读层说明保留理由。以人物辨识、潜台词、冲突行动、题材语感、信息效率、节奏、记忆点逐维给证据。锁定句只诊断。关键原句登记主用位置，回响要说明功能差异。

可拍性逐场检查可见行动、实物来路、知情时点、切场实质变化。情绪曲线看压力、转向、释放和余波，按题材检查开局、长篇重复与阶段回报，无统一强度配额。自然估时、固定秒数、区间独立登记。创作默认按场次和戏剧容量组织，指定时长才按语速、停连、反应、无声动作、转场试读，同步部分只计一次。超限先调节奏，再按权限改，仍冲突交用户。精确镜头时间留在 P11。

逐场核对能否看出说话时的神态和意图、动作怎样开始和结束、人物情绪伤势与物件怎样延续、关键台词重音、场与场为何相接。结合上下文看是否足够可演。没有专栏但正文清楚可以通过。另列事件矛盾、人物失真、信息泄漏、不可拍动作和上下集断裂。每项给原文位置、具体影响、建议、需要哪种权限。无问题也说明检查范围和建议沿用的理由。

例如原文只写“她接过信”，前场信还锁在柜内。先核对有没有取信、传递或时间跳跃依据。仅缺接信姿态可建议补动作。缺取信事件须报告剧情缺口，不能借补动作写成她偷了钥匙。

向用户一次呈现可选处理及差异。可沿用原稿、只补表演调度、按剧情改写指定范围、退回补稿或暂缓。建议免润色也等待用户选择。已有同版同范围明确决定直接引用，遇到新冲突只问缺项。拒绝润色可按用户决定沿用原文并保留风险，无法辨认的事实继续待决。没有答复不动笔，不把沉默记为接受。

原触发依赖外稿来历、剧本形式与表演缺口。这里连无对白成稿也可评。先找出神态意图、动作过程、连续状态、关键重音和场间因果的依据。分别标足够、可补、缺依据或不适用。评估不改字，先决定是否允许产生候选，再决定采用哪部分结果。

| 原版六项 | 示例发现和最小补法 | 越权反例 |
|---|---|---|
| 神态 | “我押。”谁在听决定他直视妹妹还是避开。指出眉眼、颊和下颌的可见变化及对象。 | 把回避坐实成诈骗动机，硬填表情编码。 |
| 动作 | 抵住船契、僵住、松手，对方再抽走。 | 凭空增加抢夺。 |
| 状态 | 标清湿手、谁持契、门里门外、是否看见背面。 | 从下一场倒填本场已经知情。 |
| 重音 | “我押”重在“我”是替人担责，重在“押”是改了主意。按上下句提出一项。 | 偷换成“我替她担保”。 |
| 因果 | 原场封航触发交契，下一场妹妹才有担保依据。 | 编造规定解释为何契约管用。 |
| 过渡 | 在原场号下标出递契和接契的接续，允许有意硬断。 | 合并或调换未经许可的场次。 |

交互示例为“原稿第2场第8行未见交契，下一场妹妹已持契。建议只补交接，台词逐字保留。可以照用、只补指定处，或另定改写范围。”用户答“只补动作，时长90秒”就只做动作，另评90秒可行性。若需要删词才能达到，报告差距，先试动作并行、留白和结构，不强行改词或加速。原始文件始终只读，逐项给原位置、候选、改变了什么、依据、待回签处。接受动作但拒绝移位时去掉移位后复查动作能否成立，不把被拒内容留进有效版。答“不润色”结束润色，答“就用原稿第二场”才明确采用对象。制作入口只用已指定的可读剧本，不受理上述编剧决策。

是否润色、台词权限、时长目标、受保护内容、是否接受具体结果分别记录。项目默认值可按集逐项覆盖，限定到场或句的指令只在该处生效。相互冲突先出示冲突，同一授权不跨版本自行扩大。

| 用户选择 | 可做 | 必查 |
|---|---|---|
| 原文锁定 | 经同意补表演、调度 | 每句原字、标点、场次、说话人、顺序完全相同 |
| 轻度润色 | 调口语、语气、句内表述 | 逐句对应，人物、顺序、信息和动机不变 |
| 导演式影视化改编 | 依剧情增删、合并、拆分、换序，用动作承载解释 | 核心事件、关系、动机、信息、伏笔有落点，揭示不能提前 |
| 深度改编 | 依约重排场次和冲突 | 写明故事与人物边界，越界改身份、结果或结局另请决定 |
| 自定义 | 逐条列允许和禁止范围 | 如仅准改一人的指定场，其他保持原文 |

逐字、语义、揭示时点保护可叠加，覆盖宽泛授权。逐字核对位置、次数、原句及必要上下文，语义复述事实和意图，时点核对谁先知道、观众何时知道。用户没列关键句时提取候选随稿核对，标明待定。旧记录只有明确原话才能拆出权限。指定时长绝不推定可改词。

获准补充时逐句给语气、视线及可见面部反应，逐动作给起势、持续、落点，逐场记情绪、伤势、站位、进出和道具归属，关键句标重音与反应峰值，逐场核因果，相邻场选择动作承接、叙事空镜、声音承接或有理由的硬切。按戏的需要给证据，避免每句堆相同动作。六项可合在一份审读稿，硬伤另列。改词另给原句到新句或动作的对应、理由及影响。

原件始终只读。审读稿另存，状态依次为已评估、待选择、获准修订、待回签、已确认。沿用原稿可从待选择直接确认原版。回签须能定位用户决定、版本、适用范围和确切正文。拒绝则保留原有效版，局部接受只更新相应范围并复查边界，改后再变立即撤销变更部分的确认效力。无已确认版不得向后供稿。

**两次决定分开验证。** 评估允许推荐，不给越权候选。用户先指定“只补动作”时直接继承，不重复问是否补。交接前展示原位置、原文、补法、表演或理解影响、涉及保护与待采纳范围。局部拒签后重算相邻衔接，删掉拒绝部分会使另一项不成立时不能绕过用户再加回来。旧版继续有效。来稿只要求评估时交完结论即止，不能把等待采纳变成强制立项。

### 07 写前、写中、写后分别取证

锁定类型与一句话行动线、多线优先级、各弧压力和回报、人物选择和声音、题材节奏、关键句保护、禁用捷径、批次与终审条件。逐层把原创内核、受众三类回报、长期行动、多线交点、人物动力、大弧支付、类型节奏和不可用捷径放到实戏。示例中若主线靠验票推进，副线必须改变验票人的判断或代价，不能只作气氛。连续批建议3至8集，长集可缩小，用户指定范围优先。每批至少一个真实支付，给共同弧目标、各集不同问题和解法、入口出口、待偿及下一动作。首集不要求虚构前集。

### 写前思考与十道工序

在回读、比对、建简报后且正文前，逐集先给不超过150字的《导演戏核思考单》。这五问是编剧要先想清的戏，不触发制作或五次审批。

| 写前必答 | 怎么查确实写进正文 |
|---|---|
| D1　前三秒凭什么视觉反差留人 | 遮对白，指出第一个明确异常。按内容设计开场，不编镜号。 |
| D2　权力和情绪怎样翻转 | 谁先占上风、谁破局、谁在结尾多知道了什么，各指一处改变。 |
| D3　哪一至两处不用台词 | 去掉解释，动作、道具、视线仍能让对方反应。 |
| D4　人物怎么移动使压力升级 | 复走起位、到达、接触、阻挡和退出。 |
| D5　最后一秒交出什么 | 未完动作或关键物件有兑现处，结局用有后果的收束和余味。 |

> D1 封航链刚拉起，船契塞进链环。<br>
> D2 妹妹拦船，哥哥押船换放行，妹妹发现旧印。<br>
> D3 手指压住契角，听见汽笛才松开。<br>
> D4 哥哥从队尾挤到链前，妹妹越过柜台拦住他。<br>
> D5 契纸翻面，露出她自己的旧印。

1. 锁本集承诺，逐一回读原事件、重要原句、回响与前集末场。片段不全先补读。
2. 四级比对原件、圣经事件、分集承诺、场次落点。如果原件是“抵押”而稿成了“赠与”，退到第一次变义处。
3. 对每次裁剪查替代载体与后续损失。未证安全的恢复。
4. 写简报。陌生人能看出为何急，连看者从上一集链响接到链升，不重放一遍封航。
5. 每场写双方目标、策略、反制、转折、决定、代价、结果、出口与下场原因。以此复核五问。
6. 连写干净稿，行动与对白按真的发生顺序交错，去掉说理、评分和镜头指令。
7. 让关系与成长发生。试绳的拇指这次压的是船契。删动作后若选择无差，重做。
8. 先做拟人化四步，再核关键句唯一主用。复述原句要让对象、处境或结果发生变化。
9. 单集独看、上集末到本集首、绝对和相对时间再试。重写压力、停顿、兑现和结尾，使下一集第一动作可接。
10. 依次审保真、因果、人物关系、对白表演、连续性、时长成本、去元数据通读。每轮返修回原问题复验。逐项指向正文，不能拿思考单替代缺失的戏。

**先后约束**　工序1至5准备材料和设计，D1—D5 最晚在第6道前写出。第8道开始前必须完成拟人化检查。写完后在同版审读依据末尾附一行【D1~D5 落位核销】，不污染净稿。思考单失配就修实际戏或在权限内调整设计并复读，不能倒填五句解释。首十秒的双入口另查可见爆点、最少处境、行动问题和为何现在，局部短剧示例不替电影新增秒数拒稿线。

### 同一事件的完整接线例

以下是同一事件的不同读法，示例路径、集号和事实只在本文内成立。设原始委托明确“本地允许用船契担保无票乘客，船工和办事员是兄妹，背面有她当年的印”。

| 实物片段 | 填写结果 | 下一位怎样用 |
|---|---|---|
| 来源、人物 | 口述第2段支持抵押规则。哥哥以船谋生。妹妹只能收足担保才放人，私下叫哥，窗口前叫船主。 | 检查为何只有他愿意押、她有何权放人。 |
| 圣经 | 封航在即，证人无票→担保才上船→收契使妹妹有机会看到背书。哥哥不知她已认出印。 | ③给两个候选事件及回收关系，不先填第几集。 |
| 详卡 | 第2集。上集链响，本集链升。入口证人还在岸上。第一策求通融失败，改押船。局部支付是证人过链。结尾旧印，第三集第一动作妹妹拦哥哥核印。 | 若改为哥哥自己收回船契，第三集就缺物证。 |
| 相邻场 | 窗口人群隔着栏杆，妹妹绕过柜台守链。外场汽笛由远及近。 | 交代移动与时间，没有突然换人。 |

**称呼与场次怎样进入同一稿**　示例沿用原字段说明读法，实际事实存入人物和分集已有 JSON。自然时长不补假秒数。

```yaml
ADDRESS_LEDGER:
  - speaker: 小满
    target: 阿川
    relation_stage: 兄妹在公开验票时避嫌
    address_now: 船主
    history:
      - episode: EP0002
        address: 船主
        trigger: 当着队伍拦下未买票的证人
    forbidden: [哥]
```

这里的禁称仅对公开验票生效。把“船主”改成“哥”，须看这是否是当众破例、谁听到、如何改变处境。到了私下，不能沿用公开禁称。若兄妹独处时仍叫“船主”，要从前场找到疏离或故意挤兑的依据。

```yaml
scene_id: EP0002-SC01
source_event_ids: ["口述第2段/押船"]
objective: 阿川要让证人赶上末班
counter_objective: 小满要他当众拿出担保才肯放人
first_strategy: 塞住链环，试探能否先走后补
counteraction: 小满提起上次欠票，要求押船
turn: 船靠岸，拖到回头补票已来不及
decision_or_cost: 阿川松手交契，押上生计
result: 小满取得船契
exit_change: 无担保变为已收押
causes_next: 小满可以摘链放行，也因此能看见契背的印
```

**干净剧本节选**

> 第2集　押船<br>
> 2-1　内　渡口售票厅　黄昏<br>
> 出场　阿川、小满、证人<br>
><br>
> 封航链刚从地上弹起。阿川从队尾挤上来，把船契一角塞进链环，另一只手把证人往前送。<br>
> 小满绕过柜台，挡在两人面前。<br>
> 小满：船主，他没票。<br>
> 阿川：末班了。你先放人，我回来补。<br>
> 小满：上回你也这么说。没票得押船，你舍得？<br>
> 阿川朝窗外看。他那条船正往岸边靠。<br>
> 阿川：收契。<br>
> 小满捏住纸边。阿川的拇指还死死压着那一角。<br>
> 汽笛响了。他松手。<br>
><br>
> 2-2　外　登船口　连续<br>
> 小满捏着船契，摘下链子。证人跨上跳板。阿川背对她，扶证人上船。<br>
> 风把纸角掀了起来。小满翻过船契，露出一枚缺了角的红印。<br>
> 她从腰间摸出自己的印，缺角正好对上。

**审读依据，不混入上面的表演文本**

> 【D1~D5 落位核销】D1→2-1链环夹契 ｜ D2→拒绝赊票、收契放人、认印 ｜ D3→汽笛后松手 ｜ D4→挤队、绕柜、移到链前 ｜ D5→两枚缺角相合

去掉最后摸印的动作，观众只知道纸上有印，无法知道是谁的。不能仅把 D5 填成“已完成”。恢复比对动作后重看 D5、C16、C17、C18、C21，核第三集能否守住哥哥尚不知情。写前“塞契”与后来“松手”是示意担保和真正交出去两个动作，不能把前者算成已经交付。

示意事实片段，只说明必要关联，不定义新接口。完整路径及校验由既有选版机制负责。

```json
{
  "集": "EP0002",
  "候选": "v004",
  "来源": "口述第2段",
  "方案": "EP0002/方案/v003",
  "主事件": {"交出船契": "2-1 汽笛后松手"},
  "出口": {"船契": "小满持有", "证人": "已上跳板", "认印": ["小满"]},
  "待兑现": {"旧印从何而来": "EP0003 拦人核印"}
}
```

**随创作成果交笔记**　每次创作交回末尾写核心情绪、放弃的选项及原因、至少一处有依据的不满意。纯查阅或询问不附创作笔记。本例核心情绪是哥哥终于舍得拿生计担保却被旧事追上。放弃当场解释旧印，以免重复下一集核实。仍不满意之处是证人目前只被推着走，若来源允许，试他主动把脚从跳板上收回，逼哥哥选择。未经许可这个建议不写进正文。

**五视角读稿**　大纲和剧本定稿前分别做。每个视角交评估、两个问题与改法。编剧查塞契是否泄露换策、证人为何不自己开口。制片查人群遮挡、印角能否辨认。观众查押船有何损失、兄妹为何生疏。平台查利益冲突是否够早、题名是否传达这次选择。节奏查两次手部动作是否重复、汽笛后有没有反应空间。建议依次为观众保留“没票得押船”并让船靠岸，制片让人群退到栏外、两印并置，编剧试证人收脚使塞契只成为试探，平台试用《押船》并把拦人放在首句，节奏保留汽笛后松手、删重复抓纸。前两项先处理理解障碍，其余分别试读，不连带采纳。用户选择后才改。原流程重复审稿最多两次，改换结构人物、节奏主题和平台角度；不因此获得两次正式重写权。

**交付反查**　新读者只拿净稿，应能说明押的是谁的船、为何此刻不能再拖、谁看见旧印、谁不知道。下一位主笔只拿获准材料和上批实物，须能写出第三集第一动作而不让哥哥凭空知情。若把“背对她”换成“他凑到她身边看清了印”，字数与文件名均可不变，连续性却已变化。须重新核第三集、未偿问题和是否需要重新确认，不能只更新摘要。

下表键供研究追溯，不要求写入成稿或逐项新建字段。逐项以通过样本和只改一处的失败样本对照，记录场句、结果和修复回查。条件不适用时说明原因。开场十秒仅用于相应节奏目标，不能反推编剧逐秒编排。 每行以第五节的独立合成变体试读。正例缺少的前后集或口述要在测试输入中给出。不得仅凭节选宣布全套通过。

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

[原反碎片化失败清单](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L602-L646)每个标记都回到场句找根因。比如同一动作因时长切成两集，先合读再选变化点；列步骤就解决问题，补阻力和试错；集尾只有“明天再说”，给出行动及风险；压力被替换，则回源找主角真正怕失去的东西。不能只清空失败数组。

### 07 首验，08 回查，09 修后重验

| 原名 | 所在清单 | 返查和解除条件 |
|---|---|---|
| `CONTINUOUS_SCENE_SPLIT` | 圆桌 | 合读还原一场，再找真正改变局面的断点 |
| `CHECKLIST_SOLUTION` | 圆桌 | 给方案真实反制和验证 |
| `SUDDEN_CONSENSUS` | 圆桌 | 同意前补足被说服的行为与风险 |
| `UNPAID_COST` | 圆桌 | 查下一场损失仍在 |
| `UNESTABLISHED_STAKE` | 圆桌 | 施压前建立失去它的后果 |
| `EMOTION_BY_LABEL` | 圆桌 | 情绪必须改变选择或动作 |
| `PROP_ONLY_PROGRESS` | 圆桌 | 让取物改变双方策略 |
| `EXPOSITION_CHAIN` | 圆桌 | 让双方各用信息争取东西 |
| `EXPECTED_HOOK_ONLY` | 圆桌 | 把可预见收尾改成具体未解行动 |
| `UNSOURCED_CORE_PAYOFF` | 圆桌 | 删除无据结论，保留有据决定 |
| `IMPOSSIBLE_TIME_BRIDGE` | 圆桌 | 重新核时距并建立跳时 |
| `ALTERED_SOURCE_STAKE` | 圆桌 | 恢复原风险与受损者 |
| `SEMANTICALLY_BROKEN_LINE` | 圆桌 | 把孤句放回问答，复核指代 |
| `UNESTABLISHED_ACTION_STATE` | 圆桌 | 查伤势、站位与可达条件 |
| `KEY_LINE_OVERUSE` | 圆桌 | 留唯一主用，后次承担新义 |
| `SUMMARY_NOT_SCRIPT` | 两处 | 把概述还原成发生中的场 |
| `BEAT_LIST_FRAGMENTATION` | 两处 | 让节拍相互导致 |
| `SCENE_CAUSAL_GAP` | 两处 | 补前场产生的必要条件 |
| `PASSIVE_PROTAGONIST` | 两处 | 给主角一次改变结果的选择 |
| `GENERIC_IP_PERFORMANCE` | 两处 | 恢复此人独有反应 |
| `VOICE_HOMOGENIZATION` | 两处 | 盲听后分离双方策略 |
| `DIALOGUE_AS_EXPOSITION` | 两处 | 把双方都知道的解释换成利益交锋 |
| `SOURCE_KEY_LINE_LOSS` | 两处 | 按原位置核人、时机和作用 |
| `LOCAL_PAYOFF_MISSING` | 两处 | 在断点前给可见结果 |
| `HOOK_DEBT_BROKEN` | 两处 | 查种下集与实际兑现集 |
| `MECHANICAL_FAST_PACING` | 两处 | 给选择留下反应时间 |
| `MAINLINE_DRIFT` | 两处 | 追回原问题与原结局 |
| `UNAUTHORIZED_PLOT_INVENTION` | 两处 | 删未授权新增事件 |
| `DELETION_CAUSAL_BREAK` | 两处 | 恢复被删功能或证明已有替代 |
| `SOURCE_MOTIVATION_DRIFT` | 两处 | 还原动机触发与真实约束 |
| `TROPE_REPLACEMENT` | 两处 | 移除替换原题的套路 |
| `CONNECTIVE_MATERIAL_OVERREACH` | 两处 | 去掉改变事实的过渡 |
| `CROSS_BATCH_STATE_DRIFT` | 两处 | 恢复前批出口持物和所知 |
| `BATCH_CONTEXT_GAP` | 两处 | 补读前批末集全文 |
| `STANDALONE_CONTEXT_GAP` | 两处 | 给冷启动最低处境 |
| `EPISODE_OPENING_DEPENDENCY` | 两处 | 不依赖前情解释此刻行动 |
| `ADJACENT_EPISODE_BRIDGE_BREAK` | 两处 | 让末场新变化触发首动作 |
| `FLASHBACK_TIME_ANCHOR_MISSING` | 两处 | 进入与退出各有时间依据 |
| `EMOTION_WITHOUT_ACTION` | 六阶段 | 让情绪造成行动差异，再读去注释稿 |
| `UNSOURCED_CORE_CHANGE` | 六阶段 | 回查核心改变的明确授权，未获准则撤销 |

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
11. 单独抽出本集时，首场前 10 秒能否识别行动主体、直接困境、本集目标和 `WHY_NOW`？
12. 上一集最后变化是否由本集第一动作直接承接；闪回和时间跳转是否有正文锚点？

任一核心答案为否，`metadata_stripped_read` 不能写 `PASS`。

**终审复验。** 初稿及每次删改、移动后，把场头、动作与旁注暂时隐藏，从头连读全部对白和旁白，查指代悬空、重复授课、时因断桥、高潮后拖尾。再还原动作做去元数据读。相邻短剧允许1至3秒声音、动作或关键短句重叠，但须建立新目标或策略。首场必须能回答主体、麻烦、目标、此刻原因；读完还要回答实际所得与追看理由。全剧任取连续三集能分别复述。结局按闭合类型验证。

顶层全剧质量门：`complete_episode_coverage`、`source_mainline_fidelity`、`cross_episode_continuity`、`cross_batch_continuity`、`hook_payoff_integrity`、`source_dialogue_coverage`、`clean_script_separation`、`standalone_episode_coverage`、`opening_transition_integrity`、`full_series_readthrough` 全部 `PASS`。

以上十项分别由计划覆盖、主线、相邻集、跨批、兑现、原句、净稿分离、独看、开篇过渡和全剧通读证明。对无原作或独立作品只验有实际对象的对应要求，不能把未评算通过。孤立一集通过不能取代全剧终审。

### 08 评分、授权与复审

1. 冻结同一批输入，记录可定位的版本、范围和相邻依赖。首读只交同版干净全文。故事主编找因果、原作压力和人物底线，商业主编找兑现、差异、失约，核心观众查类型回报，新观众只凭当前集复述，连刷观众查跨集重复与违约。首读后再核上游。每席至少三条集场短语证据、各三项强弱、最想看和弃看的位置及原因、三项可执行建议。常规、严苛、经典三档调整措辞，不能改动证据。五份原评分别有各集场句、复述、弱点或未来风险、判断、建议和优先级，观众另交是否追看及原因。
2. 原版固定 AI_ROLE_SIMULATION。本仓区分真人、隔离模型和同上下文模拟。只有模拟就交模拟预审。用户可明示批准本批同版模拟替代，不把它说成独立审读。风险接受不能替代这项许可。漏一席、只读摘要、抄同一原评、先见目标分或看过旧评都不能称盲审。
3. 先查来源授权、叙事完整、相邻连续、单集可懂、钩子兑现、价值合规六门，再合并证据和开会。保留少数异议、支持和反证、裁决及理由。全员温和且没有质疑，先查席位偏差、偏爱和滤镜，让各席推演最坏情况或补对立读法。禁止捏造分歧。和用户目标实质冲突先呈证据与代价。
4. 十维顺序为来源12、清晰完整13、冲突策略10、节奏密度10、兑现10、追看12、人物10、对白8、独看与衔接8、新意适配7。原版每维0至10，乘上限再除10。本仓[接收各维已折算分](https://github.com/dehuadong/novel-to-drama/blob/9467c575c9a1ef0a1ddad1874a9da75b1b3288b4/.agents/skills/screenplay-engine/scripts/screenplay.py#L755-L797)。原始8分在来源项为9.6，十项均8得80，不能再乘权。五席分别25%、25%、17%、17%、16%。不先定等级再倒填。
5. 任何硬门失败、严重阻断或总分低于70均 NOT_READY。S 要总分至少90、两主编各至少88、全员至少80、至少两人强烈追看且第三人愿看、无最高优先级问题。A 要至少80、两主编各至少78、全员至少70、至少两人愿看。余下达70且硬门过为 B。原文 A 写到89.99，未完整说明90以上未达 S 但满足 A 的情况。本仓按顺序降档，比较前不进位。例如五席都92，只有一人强烈追看、另两人愿看，判 A。相同分数若一项硬门失败，判 NOT_READY。
6. 分级后形成任务，写明位置、现象、根因、优先级、要保住什么、修到什么能复验。更新本批和全剧意见，交用户选择。原市场基准 HG-SCRIPT-2026-07-23 为参考版公开材料综合，不能当真实平台内部标准、当前征稿条件或播放预测。禁止把单次征稿集数画幅推广到所有项目。

### 圆桌怎样形成可执行结论

冻结本批输入 → 隔离审读 → 逐门核对 → 按原句合并证据 → 讨论 → 用各自冻结分计算等级 → 列修法与优先级 → 更新本批和全剧可查结果。讨论依次核连读复述、先支付后留问、快感如何建立并产生后果、人物与声音辨认、相邻疲劳、具体竞争差异。总编审不占第六席，不协商修改原分。证据不足先补证，不当成低分或高分。独立环境不足时按第三节交降级诊断，不足三处可验正文的专项片段按局部评估处理，不能凑证据。

| 输入变体 | 必须得到的结果 |
|---|---|
| 总分69.99、70、79.99、80、89.99、90，其他相应条件具备 | 依次 NOT_READY、B、B、A、A、S，不因显示舍入升级 |
| 总分92，一名主编87.99，其他达 S | 只可按 A 复核。再降至77.99则最多 B |
| 总分达90，观众一席79.99或只有一人强烈追看 | 按 A 重核。任一席69.99或仅一人愿看则最多 B |
| 总分高，六门逐一单独失败 | 每次均 NOT_READY，解除问题必须新审，不能改分掩盖 |
| 两主编90、86，三观众82、80、78，三人均愿看 | 22.5＋21.5＋13.94＋13.6＋12.48＝84.02，A。将来源项8原分直接当8折算分会破坏复算 |
| 缺一席或证据串版 | 不算正式等级，补足同版独立首读。意见雷同重查污染，不以措辞不重复证明独立 |

### 09 返修和逐项回归

冻结旧稿、旧评和许可 → 先原件、人物、圣经、分集、正文再意见 → 逐条采纳、同因合并、举证拒绝 → 选足以修根因的一个模式 → 给范围、保护和验法 → 只产一个新候选 → 全链回归 → 将新净稿交新一轮盲审。局部不顺用 LOCAL_POLISH，单集策略不成立用 EPISODE_REWRITE，跨集复写或兑现位置错误用 BATCH_REWRITE。若修改需动锁定上游，先报冲突。例“让哥哥当场认印”与他未见背面矛盾，拒绝这条建议，但可让观众看清妹妹认出印。

1. 固定本轮范围、前稿、原评、相关授权及上游版本。按原材料、人物、全剧故事、分集承诺、旧稿、最后才读评审意见的顺序回查。没有原著就从已选创意开始，已有局部委托只读会影响它的事实。
2. 在复核中给出来源位置和理解简报。写明本段在全剧承担什么、谁能知道什么、为何此时选择、人物行为与说话习惯、批次入口和出口、必保句、应付和未付承诺、下一动作。用正文验证读者感受，不因评委提出某个新解释就改变事实。
3. 每条意见定位到集场或原句。先找最早偏离处。字面拗口就试念，场面不通就按人和物走一遍，动机断开就核人物获知与取舍，结构失效就回推对抗和结果。原设定互斥须回上游。分别说明采纳、合并、拒绝理由或上游冲突，保留少数判断。
4. 选择能解决问题的最小充分范围。主事件与因果成立时精修句子、动作、场内信息和节奏，保持场外承接。单集被动或转折无因时，在获准范围内重排场次与反制。跨集失约、重复、复位或事件被切碎时，把相关集连成一个事件再找自然断点。不能自行移动已定主事件、换身份或改揭示时点。需要扩大授权时列影响和代价，先处理无关处。
5. 先处理阻断，再处理人物与观众体验，最后处理不会伤及主线的细节。每项用“旧场句和根因 → 想让观众看懂什么 → 可以动与不能动的内容 → 新动作或新句 → 连带影响 → 怎样证明问题消失”确定改法。对冲突建议只选能保住上游事实的方案。
6. 按主笔、对白和可拍性方法完成一个新候选。新版本旁放 改动对照.md，按旧新行段列实际改变、未采纳理由及上下游影响。旧稿和旧评只读。修复须落在剧本里。

7. 按下表核旧稿、新稿和未改处。未提交前可以在当前候选内自修，正式交出后不得沿用许可再交另一稿。
8. 新轮先盲审，原评独立形成后再核先前问题是否解决、是否带来新退化。回用户决定，目标 S、争取 A，不保证提级。

在原轮次 复核.md 中按受影响范围对读新旧实物。记录判断、场句证据、仍存损失和返回位置，不以执行标记代替。

| 回查 | 如何发现退化 |
|---|---|
| 来源 | 原段的条件、压力、责任和结局边界能否在新稿找回 |
| 人物 | 换人或换对象试读，选择、称呼、声口及关系代价是否仍专属 |
| 故事 | 按实际先后追知识、能力和证据，改短后是否提前知道答案 |
| 分集 | 逐个找主事件、退出结果和下集首动，核有无越集 |
| 关键句 | 逐字核保护、归属、次数和时点，等义修改复述原意 |
| 场次因果 | 从后场倒推谁逼出换策，所需动作是否真的发生 |
| 单集理解 | 隐去背景和评语，陌生读者能否说清眼前目标与后果 |
| 相邻连续 | 前集末态接新首动，新末态接后集；重读跨批未付事项 |
| 钩子兑现 | 按原问题找回答与新影响，不能仅把疑问换个说法 |
| 时间状态 | 对照行程、伤势、持物、换手、闪回及有要求的桌读 |
| 未改场景 | 比对未授权区文字，再查新语境是否令旧行为失去理由 |
| 审稿问题 | 对照原意见的失败条件，逐项指出新稿如何解决、残留或合理拒绝 |

| 回归对象 | 必须重新核实 |
|---|---|
| 1 来源、2 人物、3 故事、4 分集 | 押船原意未变；哥哥的弱点仍有代价；妹妹得知有据；本集仍然送人上船。 |
| 5 关键句、6 场次因果、7 独看、8 相邻 | 锁句及落点未改；接到纸才认印；不看提纲能复述；链响到链升不重演。 |
| 9 钩子、10 时间状态、11 未改场、12 意见验收 | 下一集能核印；汽笛和船位成立；未动场的指代仍正确；每条已采纳问题回指新稿，尤其 P0/P1。 |

任一失败回本轮修同一问题，不另耗一次授权产第二个正式候选。新评不得预填 S/A，不传旧分和改稿理由诱导首读，复审后再次等待。

## 脚本、专业判断和原版依赖

原版工具在隔离参考环境作为对照，不能成为运行时依赖。下表按首次负责的批次区分，07用实稿合并检查，11再验移去工具后的独立性。

| 批次 | 现有操作 | 输入 | 输出 | 失败 |
|---|---|---|---|---|
| 01、10 | resolve | 指定材料或当前索引、目标范围 | 解析版本、片段覆盖和引用，返回目标正文与必要依赖，区分读盘和返回量 | 异稿并列、无来源、范围不足返回具体位置 |
| 01–10 各自分支 | assemble | 用户请求、适用方法、前后文及权威依据 | 选择任务和依赖，按范围组装实际输入，指出可复用内容、例外与未决项。仅作辅助，不能代替专业创作 | 必要依据不可读时说明受影响内容，独立范围继续 |
| 02–09 各自事实 | check | 目标成果、实际输入、适用用户决定 | 检查依赖版本、事件主归属、保护、说话人、顺序、知情引用和交接完整性。单独列需专业判断项 | 返回错误事实、影响对象、责任阶段与修复后复验方式 |
| 03、04、10 | impact | 旧有效版、拟变更对象和直接引用 | 先列差异再沿引用计算受影响集场、未偿义务和可复用部分。禁止用文件夹整体失效代替分析 | 找不到引用时列未知范围，交专业复核 |
| 08 | freeze | 明确批次、轮次、范围和全部候选正文 | 逐对象冻结文件、版本和摘要，生成同版送审清单 | 漏集、局部替全文、异版或覆盖旧轮均退 |
| 09 | revise | 本轮真实授权、旧评、旧稿、相同对象的新候选和允许改动处 | 比实物和范围，确认一次授权只绑定一份候选组合 | 不得把多个不连续允许区扩成包住禁区的大区间 |
| 10 | publish | 明确选择、送审或沿用依据、目标版本、预期旧索引 | 复核后切换定稿并更新查阅入口，不自动导出。默认只预检 | 无授权、摘要变化、并发冲突或跨集义务未解决时不切换 |
| 10 | export | 明确交付请求、范围、选定有效内容与许可 | 从同一版本集合导出，校验正文、引用与可读性。分集保持分集，按指定要求合稿 | 导出错误不修改当前定稿，禁止用旧导出物自动补缺 |
| 10 | recover | 版本正文、直接依赖和真实选择及撤回依据 | 重建索引与入口，结果与干净解析一致，不依赖交付包 | 无法确认的稿件列为待选，原版不被覆盖 |

| 批次 | 函数依据 | 取用后果 | 原门复验 |
|---|---|---|---|
| 01 | [材料解析](https://github.com/dehuadong/novel-to-drama/blob/9467c575c9a1ef0a1ddad1874a9da75b1b3288b4/.agents/skills/screenplay-engine/scripts/screenplay.py#L60-L176) | 按 sources 的 file 或 text、revision、unit、从1开始的含端点行区间及目标 select 取片段。综合授权范围与自然边界判缺重；区分读入字节与交回字符。 | 同集异文并列待决，同文异名保留出处只采用一次。用户给匿名片段按其自然边界，不为匹配格式重排原稿。 |
| 01及各专业批 | [方法装配](https://github.com/dehuadong/novel-to-drama/blob/9467c575c9a1ef0a1ddad1874a9da75b1b3288b4/.agents/skills/screenplay-engine/scripts/screenplay.py#L177-L215) | task 决定方法，用户范围与依赖决定实物。完整委托按第一节加入流程相关段、对话和交接。局部诊断不默认装整部。 | 在临时安装中去掉第8工序需要的例外或前集正文，核实际交给主笔的内容。文件非空仍可能失败。 |
| 05、06 | [授权和对白](https://github.com/dehuadong/novel-to-drama/blob/9467c575c9a1ef0a1ddad1874a9da75b1b3288b4/.agents/skills/screenplay-engine/scripts/screenplay.py#L236-L383) | action、permission、duration、accept 分维度解析全剧、集、场、句。更窄的明确覆盖只作用于对应维度，更宽决定不能自动清除保护。以用户明确的位置与原件片段限定局部；现有整集决定不足以证明只改过一行，另比授权外全文。 | 核说话人、场次、次序、逐字内容和范围。改到同一人另一句仍越权。自由体解析不明交人核，不可当作零句通过。 |
| 02–04 | [跨对象事实](https://github.com/dehuadong/novel-to-drama/blob/9467c575c9a1ef0a1ddad1874a9da75b1b3288b4/.agents/skills/screenplay-engine/scripts/screenplay.py#L384-L553) | 复用 facts 的 kind、revision、loc、file 或 text、lines 和 uses。event 的 actors、after、informs、knows 和 time 给事实先后。scene 的 primary、echo、show、incoming、outgoing、carry 给呈现与交接。promise 的 seed 和 payoff 给承诺。 | 同一主事件只在选用范围内有一个主落点，回响不能顶替主用。比较 time 和 show 区分倒叙和未卜先知。partial 或引用不完整不能宣称全剧覆盖。 |
| 05、07 | [主笔上下文和桌读](https://github.com/dehuadong/novel-to-drama/blob/9467c575c9a1ef0a1ddad1874a9da75b1b3288b4/.agents/skills/screenplay-engine/scripts/screenplay.py#L554-L687) | episode 大于1时 previous 按实际前集核正文和摘要。独立作品或局部用 standalone。逐场给正文行号、start_ms、end_ms，场内从0起取时间并集，跨场相加。 | 四秒声并行三秒手势，另两秒静默，为六秒。把静默放在空缺区间不能自动算满。删除尾部反应即使区间连续也要回正文查漏。 |
| 08、09 | [冻结和返修](https://github.com/dehuadong/novel-to-drama/blob/9467c575c9a1ef0a1ddad1874a9da75b1b3288b4/.agents/skills/screenplay-engine/scripts/screenplay.py#L745-L857) | select、round、items 与原文逐件一致。评分仅算术和已给事实。revise 对 before、items、review、decision 取实物，局部 ranges 逐条比不越界。 | 同一授权重复同一候选幂等，换另一稿拒绝。未给真实隔离条件不可推定独立。 |
| 10 | [有效稿与影响](https://github.com/dehuadong/novel-to-drama/blob/9467c575c9a1ef0a1ddad1874a9da75b1b3288b4/.agents/skills/screenplay-engine/scripts/screenplay.py#L858-L1084) | 对象按全剧/角色等现有键、EP0002、EP0002/方案或 SEQ0002 解析。上游、原件、润色、送审四种依据分别核。requires 与 provides 比较跨对象义务。 | 已选同名交付不得冒充来源。撤回、改文、并发、断点与修复按第八节核对。 |
| 10 | [交付与重建](https://github.com/dehuadong/novel-to-drama/blob/9467c575c9a1ef0a1ddad1874a9da75b1b3288b4/.agents/skills/screenplay-engine/scripts/screenplay.py#L1085-L1204) | resolve 的 export_revision 固定选集。核独立 bundle 号、导出决定和公开限制。合稿需请求及决定同时允许 combine。重建从选择依据、实际内容、旧摘要和 moves 核。 | 跨路径误指候选、历史包穿插新稿、未核路径、丢失授权皆不得自动恢复为当前。 |

**机械判断的最小边界**　已有证据可确定的错误才阻断相应写入、采用或交付。结构化事实不足先定位回源。专业推断给出具体上下文，不将其补成已核事实。下表中原脚本的阈值和失败级别是适配输入，本仓执行权威按下列裁决。

1. E1—E7、E9、E11、E18—E27、N12—N14 保留原题材的观察项、数值及例外。可识别原格式时复算给提示，不能因自由正文少标签、缺示例词或达不到某种篇幅而拒稿。E8 必须随前集实物进入复读判断。E10、E41—43 定位风险，结合适用规则和语境人工审读，不能用市场开关解除真实风险。
2. E12—E17 分开声道、适用时长和原体量模型，依据实际桌读与用户约束验收。E37—40 对照可见性、来源、知情和场次变化，词例只找疑点。原版 P1 自检、制作 C14/C26 与本仓 C01—25 不得混用。每条有数值的规则都按等于、低一单位、高一单位、无适用目标和合法例外试验。
3. 对原件先保持原格式。照原解析器可计算的参照结果与本仓判定分别交代。自由体用人工定位或已有行域完成对读，只有机械确知缺失的必需证据才能阻断该项。禁止为了让参考脚本通过在净稿插入“黑屏”、情绪标签、空动作或重复台词。

| 批次 | 原检查 | 实际判断 | 原版试法与本仓适用范围 |
|---|---|---|---|
| 07 | E1 | 净量小于参考下限一半失败，超上限警告。无秒值时实拍480—850、漫剧330—620、长档实拍820—1400、长档漫剧660—1150。给正秒数后按行动3.5—5.5、混合4.2—6.5、对话5—7.6乘秒取整。 | 对比有无动作标记的同一稿。只查真空稿，体量不能证明事件完整。 |
| 05 | E2 | 对白按标点切气口，单段净字数超过25警告。 | 比较长宣告与急促争论，不能自动插标点过关。 |
| 07 | E3 | 识别方括号场景、【】场景或一二级“场景”标题。零场警告。档位上限2或长档3，有带冒号秒数取与 round(秒/75) 较大值，超过失败。 | 原稿 EP 场头并不必然命中。核实际场次、合场损失和用户要求。 |
| 07 | E4、E5 | 前三条内容行有开篇禁词或无冲突信号失败，禁词另警告。行动型另认动作词。 | 三行并非三秒，近乎无声的危险仍可成立。 |
| 07 | E6、E7 | 缺断章标记失败，收口词或情绪流变提示不足警告。 | 试去掉工作标签再看最后行动和情绪变化，完结稿不加下滑口号。 |
| 07 | E8 | 传入前稿对白集合，匹配长度至少8的相同文本警告。 | 有意回响可成立，改两字的重复可能漏报。实读前集比较目的、对象、代价和新增信息。 |
| 07 | E9 | 对话下限普通4行、长档8行。行动取半且至少3，混合减2且至少4，不足警告。 | 静默场看行动攻防，拒绝补废话。 |
| 07 | E10 | 风险词直观命中失败。 | 保留风险定位，结合叙述立场、适用范围和上下文审查，不能仅凭词判合法。 |
| 05 | E11 | 长档少中段小钩标志失败。 | 看中部是否真的改变威胁或认知。 |
| 05 | E12 | 内心声标准1处每处25字、长档2处各30、漫剧1处20。旁白含字幕1处12，超出失败。 | 对照说话人括号式与独白前缀式，查真实通道再计。 |
| 05 | E13—15 | 连排、断章标志前紧贴、开头三行有独白旁白分别失败。解释设定或抽象情绪信号警告。 | 区分报站实声、人物内心、旁白、屏显与听得见的场外人，逐句核影像是否已有信息。 |
| 05 | E16、E17 | 估值为对白字数除4.5，加每行动作按行动4、混合2.5、对话1.5秒，再加5秒。报时大于估值1.2倍失败，代码未作对称下界。长档报时不足150秒失败。 | 台词4秒同步递契3秒，后静默2秒，共6秒。伸手若另起则9秒。先按真实顺序估，标明估读或实读。无目标不据秒拒稿。 |
| 05 | E18a/b/c | 括注泛情绪、全稿缺发声提示、套路神态警告。 | 复读原词和上下句，在授权内给可演依据，不能强加每行括注。 |
| 05 | E19、E24 | 连续对白块超过105字、连续纯对白超过6行警告。没有真实滑动时钟。 | 尝试以策略变化或物证打断，核沉默和反应。 |
| 07 | E20 | 单行动作超过40字警告。 | 看因果能否看清，不按字数硬拆镜。 |
| 05 | E21 | 对白占比高于70%或低于行动10%、混合15%、对话25%警告。 | 对照无声戏与法庭戏，不套同一密度。 |
| 05 | E22、E25 | 常见误用、正则或晦涩词命中警告。 | 角色误用有意、职业表达、年代差异、锁词分别核对，不批量替换。 |
| 07 | E23 | 行动型无质疑者标记失败。 | 核阻力是否真实，不给独角戏虚构配角。 |
| 05 | E26、E27 | 微动作词缺强动作标记、慢镜标记至少2或特写至少6警告。 | 静默是否有可见结果由读者判。本仓正文无需镜头标签。 |
| 05 | E37 | 动作行命中预设否定式失败。 | “没看”可改成继续数票，前提是允许改动。 |
| 05 | E38 | “接过”缺匹配的交接来源警告。 | 从桌面自己取也成立，复查来源、手别、持有后状态。 |
| 05 | E39 | 疑问中专名未在前文命中且非豁免词时警告。 | 前文出现不保证问话人在场，回知情表查。 |
| 05 | E40 | 相邻同场标记且新场首行动作无位移时间词警告。 | 另一天同一地点可成立，核时间锚。 |
| 07 | E41、E42、E43 | 国内头部标题和旧套路各警告，未成年人相关风险词两市场均失败。 | 区分参考库策略与项目适用规范，海外开关不消除内容风险，不把词库当政策依据。 |
| 07 | N12、N13、N14 | 连续至少5句各不超4字；对话型至少12行动作均长不超14且对白行不超档位下限；体量不超下限加15且断章净量不足20。只提示。 | 分辨刻意短促、真实动作链和为凑量切碎的空戏。 |

输入路径、前集和编码异常与校验失败分开处理。原命令一般用2表示输入错误、1表示有失败、0表示无失败，警告可与0并存。原正文约定角色名后标 O.S. 或 VO，校验另认独白、旁白等前缀，场景标题和动作符也存在多套表达。格式适配不能靠改写原稿。应以同一段换排版、同一角色换通道、同一词换语境做对照。

### 续写快照与制作工具

[rolling_checkpoint.py](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/rolling_checkpoint.py#L1-L141) 直接枚举目录，按文件名提集号排序，不会从选版记录选稿。提取场景、人物、金额、断章和最后两条 △ 动作，近期摘要侧重末两集。关联台账只检查文件并显示名称，不能据此断言读过台账内容。原建议每5至10集滚动，适用于防止长上下文遗忘。若改名、嵌套、重复、合集或缺集，先按本仓选择与范围解析真实正文，补读末集和未付债务。摘要只帮找位置。不存在额外打卡需求。

### 脚本函数及替代边界

| 文件 | 函数及起行 |
|---|---|
| rolling_checkpoint.py | [输入说明和常量 1](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/rolling_checkpoint.py#L1-L16) · [find_episodes 17](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/rolling_checkpoint.py#L17-L28) · [extract_ep_summary 29](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/rolling_checkpoint.py#L29-L56) · [build_checkpoint 57](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/rolling_checkpoint.py#L57-L102) · [self_test 103](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/rolling_checkpoint.py#L103-L121) · [main 122](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/rolling_checkpoint.py#L122-L141) |
| validate_episode.py | [输入说明和常量 1](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/validate_episode.py#L1-L66) · [_is_action_line 67](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/validate_episode.py#L67-L69) · [_is_meta_line 70](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/validate_episode.py#L70-L205) · [_vo_line 206](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/validate_episode.py#L206-L216) · [_is_dialogue 217](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/validate_episode.py#L217-L227) · [_paren_of 228](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/validate_episode.py#L228-L238) · [net_chars 239](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/validate_episode.py#L239-L262) · [_header_text 263](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/validate_episode.py#L263-L267) · [is_anime 268](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/validate_episode.py#L268-L272) · [is_long 273](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/validate_episode.py#L273-L277) · [resolve_profile 278](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/validate_episode.py#L278-L288) · [net_band 289](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/validate_episode.py#L289-L304) · [scene_count 305](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/validate_episode.py#L305-L308) · [first_content_lines 309](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/validate_episode.py#L309-L320) · [conflict_mode 321](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/validate_episode.py#L321-L332) · [validate 333](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/validate_episode.py#L333-L703) · [collect_notes 704](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/validate_episode.py#L704-L807) · [self_test 808](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/validate_episode.py#L808-L1178) · [parse_args 1179](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/validate_episode.py#L1179-L1215) · [main 1216](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/validate_episode.py#L1216-L1268) |

- 单集脚本行分类、档位推断、净量、开头和声道判别分别对照第七节表。validate 对照确定项与待审项，collect_notes 保留提示，自测保留输入及失败预期差异。原独立 CLI 使用方式由本仓命令适配，不要求双装。复测同义不同格式的无声场、括号声道、同词不同听者。
- 滚动脚本的发现、提取、汇总分别由范围解析、同版事实和续写投影承担。用 EP001_SCRIPT.md、EP01.md、第1集.md、EP03.md 加上嵌套 EP0002 反查同文去重、异文待决、真实缺集和跨文件归属。删除聚合摘要仍能从原稿恢复。原脚本退出成功不证明用户选择正确。

### 诊断与返还

每个确定性判据指向唯一 gate_id、field、actual、limit、requirement_source、evidence、reason、responsible_owner、required_method。值未知说明缺口和可回读处。PASS、WARN、FAIL、UNKNOWN、NOT_EVALUATED 分列，部分覆盖不折算通过。诊断区分当前任务能修、上游专业源需修、仅用户能定和证据确实不可得。先定位并自修，回到同一输入、同一适用条件复验，重跑受影响集与总体校验。作品不保存执行轨迹或工具出席记录。

例：第三集开门人乙，第二集出口写钥匙仍在甲。诊断给两个版本和具体物件引用，实际甲、期待乙，责任先回交接场。若画面中已有转手只修错误定位；确实未转手则检查省略能否成立。改变持有人需授权时只问这项，批准后再验出口、入口和开门动作。

### 来源总控及外围工具逐项处理

| 批次 | 总控原段 | 本仓分工与禁入范围 |
|---|---|---|
| 01、06 | [入口与立项](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/SKILL.md#L1-L100) | 对照全剧选择和分集差异，保留授权原话、保护、自然估时与回签。开场锁台账、模型、画幅、风格、场景图模式由参考制作流程使用，不照搬为本仓编剧问卷。 |
| 01 | [检查、宿主、市场、素材锁](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/SKILL.md#L101-L210) | 风险与事实辨析保留；把原四路来源和对标采风前置替换为本仓多来源受理。用户交给编剧的材料不必再走导演入口。 |
| 07、11 | [A 至 I 与两张思考单](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/SKILL.md#L211-L351) | 分开角色对白、叙事动机与音视频生产。D1—D5 在写前，V1—V5 在制作。编剧不反向要求现成分镜信息，制作不强制外稿补戏核单。 |
| 05、07 | [规则域与成员](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/SKILL.md#L352-L460)、[工业法则与机检](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/SKILL.md#L461-L545) | 第10域仍保留五阶与七维，第27域另列生成和密度。不要把只有制作校验器能看到的栏目当成编剧校验。 |
| 05、07 | [快捷指令和管线](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/SKILL.md#L546-L616)、[强制清单](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/SKILL.md#L617-L647) | 原 P1 必读入口、六阶段、拟人化和总控台词七维，评审按需，外稿先读润色。只检子包目录会漏掉总控的诊断入口。 |
| 05、07 | [按需清单](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/SKILL.md#L648-L697)、[路由及共享契约](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/SKILL.md#L698-L733) | 第665行可拍性，第688行来源、人物全剧和分集，第704行确认五阶与七维继续适用。写作之前就要消费上游，不能等送审才发现缺口。 |
| 01、06、11 | [极速与动作分流](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/SKILL.md#L734-L759) | “已有稿可跳过创作”与外稿需走评估的对象不同。只制作走只读输入；交编剧评估才进入外稿分支。极速指令不能授予改写、风险接受、自动选版或合并两个总控。 |

| 批次 | 外围依赖 | 内容与用途 | 替代、隔离和反证 |
|---|---|---|---|
| 01、04、07 | [总控全剧/分集](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/SKILL.md#L23-L66)、[戏核交接](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/SKILL.md#L347-L349)、[必读表](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/SKILL.md#L627-L669) | 全剧共用事实和选择，分集保留差异。时长、对白、特别保护各自有原话。D2 给叙事视角，D4 给空间轴线，D1/D3 给关键镜头动机，D5 给接续，视听节奏另由导演决定。 | 继承文字意图，经用户指定交出。导演 V1—V5、镜头编号、视频模型、画幅及段缝不成为写剧本的前置锁。不由编剧越级发起制作。 |
| 01、07、10 | [slice_context.py](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/slice_context.py#L33-L40)、[run_stage.py](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/run_stage.py#L125-L165)、[check_locks.py](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/check_locks.py#L291-L410) | 切片取哪些方法、分集权限与市场怎么传、怎样拦待签和错文。 | 切片不等于全量读取。不能把 P1 基础列表直接当本仓依赖清单。原全套运行需要邻包，取其必要行为。 |
| 02、05 | [acting-direction.md](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/acting-direction.md#L167-L194)、[称呼依据](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L17-L25)、[audit_contract.py](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/audit_contract.py#L126-L174) | 从人物圣经提炼共同驱动、体态、动作习惯、视线、声音、何时破功。逐集交代谁对谁、前态、触发与后果、后态、实称、禁称或知情限制。 | 原版长期角色有 180—280 字档案和按基础编号查的表格，两者用途不同。编剧不发资产编号。用稳定角色身份交回事实和例外，造型变体不改变人物。 |
| 02、05 | [dialect-voice-control-dictionary.md](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/dialect-voice-control-dictionary.md)、[shot-economy-and-acting.md](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-storyboard-engine/references/shot-economy-and-acting.md)、[scene-direction.md](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-storyboard-engine/references/scene-direction.md) | 口音听感对照用词句法，逐句观察行为目标、对手反应和动作持续。 | 编剧写关系声口和必要演法，方言音色、表情肌肉实现、机位、调度归制作。不得把外部表演词典、肌肉编码变为必读依赖。 |
| 02、03、11 | [three-list-extraction.md](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-asset-engine/references/three-list-extraction.md)、[asset-spatial-ledger.md](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/asset-spatial-ledger.md#L286-L309)、[style-lock-protocol.md](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/style-bible/style-lock-protocol.md)、[character-portrait-templates.md](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-asset-engine/references/character-portrait-templates.md) | 资产侧从文字提取可辨身份、场地年代、物件来历和变体。 | 交年代证据与不可漂移项，不生成正式资产主图、图号或镜头空间台账。题材预设和动作预设不能覆盖已定世界规则。 |
| 04、07、11 | [segment-splicing.md](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/segment-splicing.md#L663-L675)、[分镜继承](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-storyboard-engine/SKILL.md#L20-L48)、[compile_episode_brief.py](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/compile_episode_brief.py#L419-L444) | 接口取相邻集首尾、过渡意义、台词归属、保护与可拆边界。 | 剧本决定过渡传达的内容，分镜决定拍法及实际分段。外部原稿没有戏核单也可独立使用。 |
| 01、07、08 | [platform-safety-compliance-guide.md](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/platform-safety-compliance-guide.md)、[市场基准](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L267-L290)、[rule-taxonomy-and-verdict.md](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-qc-engine/references/rule-taxonomy-and-verdict.md)、[stage-acceptance-table.md](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-qc-engine/references/stage-acceptance-table.md#L28-L37) | 逐场定位市场风险，分机械、语义和用户取舍。缺失台词需能解释并取得许可。 | 市场材料有日期与适用范围。没有授权不自动抓取；来源可核性保留，不恢复采风分级。原版风险标签不是现行法规结论。 |
| 05、06、11 | [validate_prompt.py](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/validate_prompt.py#L206-L231)、[machine-check-manual.md](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-qc-engine/references/machine-check-manual.md#L115-L126)、[script_feed_diff.py](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-feed-engine/scripts/script_feed_diff.py)、[gate_check.py](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-feed-engine/scripts/gate_check.py)、[compile_feed.py](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/compile_feed.py) | 反查 C14、C26、C27、C28 等下游问题能否由原句、年龄、物证、关系、场间事件和演法定位。 | 下游差异工具有近似匹配，不能证明逐字保护。角色、次序、标点、行域、语义、揭示时点另核。视频段内预算留在制作。 |
| 05、10 | [generate_emotion_curve.py](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/generate_emotion_curve.py)、[sd_core.py](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/sd_core.py)、[project-bundle-contract.md](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/project-bundle-contract.md)、[project_bundle.py](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/project_bundle.py)、[production-ledger-handbook.md](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/production-ledger-handbook.md) | 画曲线另需 matplotlib 和字体；工程、资产和故事板导出有自己的结构。 | 无绘图环境仍交可读节拍表。原工程导出不证明某集正文已经用户选定。 |
| 11 | [run_all_checks.py](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/run_all_checks.py)、[check_package.py](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/check_package.py#L1181-L1201)、[test_validator_stability.py](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/test_validator_stability.py#L341-L378)、[test_slice_stability.py](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/test_slice_stability.py) | 验证方法和调用相连、跨包语义不漂移、脚本可运行。 | 研究和回归依据，不把套装整包检查、开发脚本或日志装进生产技能。 |

| 批次 | 冲突 | 明确裁决 |
|---|---|---|
| 01 | 先采风、先选模型 vs 已提供素材 | 不接前置锁。对标只提可迁移机制、不可复制表达、事实与未核内容。没有榜单、画幅或模型选择也可从目标开写。 |
| 01、04 | 逐步和整部、任意自定义和容量锁 | 第三节处理，智能推荐结果不可记为用户指定。选择菜单不附采风问题。B 模式不自动接受越界方案。 |
| 02、03 | 角色阶段定义锚、全剧阶段验锚 | ②创建并试辨，③核时代、物证和因果，后续使用同版约束。年龄不明给不确定范围，不虚构出生年。世界锚优先于通用预设。 |
| 04 | 分集 R1 速查与全剧规则 | 原五秒立人、15—20秒留钩、短句、30秒场、集尾反转或危机或选择或身份验证、成长变化与数字直给保留在适用档。速查不免除人物成长与防重复，也不能把八类钩缩成四种，不能靠误会拖延。 |
| 05、07 | 强钩、慢节奏与克制对白 | 写实电影重要对话要有眼前事件、关系策略及未言情绪。停顿前想说什么、当下看谁、随后谁接均可追。直给型数字交代原数、差额或参照与后果；对手实际改策略强于事实反转，事实反转强于口头认输。 |
| 05、07 | 单集 E12、对白 C28 与投喂 C14 | 三种适用对象不互换。原短剧90—120秒示意中动作留白40%至50%，声音50%至60%，开口占声音至少70%，内心与旁白合计不超30%。每分钟60至80字、15秒20字及25字容差是原声道预算参照。画外声计实际所占时间，不挤口型预算。制作侧只算实际发声，不含禁项说明。C28 的虚词、40字无语气词、20字无停顿标点只提示，不能改词。 |
| 01、06、10 | 全文摘要、片段与身份 | 原参考的整稿哈希不直接等于本仓片段摘要。原字节、解码正文和选中行域保持可区分。统一 BOM 和换行规则后按实际消费者重算，不能用规范化吞掉标点差异。跨集同一句逐处复查。 |
| 10、11 | 参考版整套项目、强制工具凭证、绝对失效传播 | 项目与使用人只保存有消费后果的事实和决定。引用不全先查，已选旧版不被候选变化撤销。编剧变化只能提示关联范围，不自动触发制作。 |
| 05、07、11 | 表格源键、自动化阈值与自然作品 | 以适用专业章节为判断依据，机器阈值只维护一个可核来源。原表展示建议不成为本仓默认值。C01—25、E 系列与制作编号互不借用。 |

| 批次 | 缺件 | 可证范围与不可声称的内容 |
|---|---|---|
| 07 | references/protective-counterexamples.md | 从 validate_episode.py 的 N12—14 和自测取碎句、堆动作、贴线反例，比较合法变体，未知原文不推定等效。 |
| 07 | templates/episode-format.md | 采用原六阶段专业稿样式，按第五节转换成净稿与审读层，测场头、同场、无声和说话人变体。 |
| 05 | references/dialogue-doctor-anti-ai.md | 以拟人化认症、盲听和七维重构验证同声、语境和锁词。不能宣称找回缺失专篇。 |
| 05、07 | references/craft-quality-layer.md | 用可拍性四门、真实推动、E26 反例和删除承重场验证。其他未见原文的能力保持待核。 |
| 04 | R4、R6 详表与历史审计 | 无详表时按实际节奏目标使用已知方法，不为编号捏造数值。历史过程说明不成为执行依赖。rolling-state.md 为输出示例。 |

## 版本、决定、恢复和下游边界

01先验当前问题，04验容量，06验回签，08和09验评审轮次，10逐项重启。下游只做依赖对照。

原状态有七种。保留它们区别工作能否继续的含义，不另建一个与当前有效索引争夺真值的运行日志。

| 原意 | 恢复时读什么 | 允许做什么 |
|---|---|---|
| NOT_STARTED | 授权范围、已有上游 | 从缺的首个前提开始，不能重复要求已有材料。 |
| IN_PROGRESS | 已写实物与未覆盖区间 | 从未完成的场或卡续写，未自检不作已交。 |
| AWAITING_CONFIRMATION | 逐步阶段的成果、问题和版本 | 展示原问题，收到相应确认后再锁。 |
| AWAITING_USER_DECISION | 相互冲突的目标、当前批次评审或需取舍的候选 | 恢复具体选项，不能把“继续看看”当接受。 |
| LOCKED | 同一版内容及生效决定 | 可供指定下游读取。锁计划不等于选定正文。 |
| STALE | 变化的直接输入及沿引用可达的成果 | 明示影响、复读、修复、复验，未受影响者不连坐。 |
| BLOCKED | 缺件、互斥权限、损坏或无法满足的事实 | 先在获准范围查原件。不能解决时仅说明具体影响和需要的最少决定。 |

**跨批开始。** 默认连续，按内容选批量。指定跳写也要有可用前态。读全剧写法、已定分集卡、本批原文与必要邻段、上批末集完整正文、关键句、连续性与钩子。逐项核人物、关系、知识、伤势、服装、持物、绝对和相对时间、地点、秘密、伏笔。前批只交了摘要就先找原稿。原案没有指定前集时先查是否首集或独立单元。

[三级连读](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L464-L468)在净稿上执行，再带着疑点回看依据。

**逐集检查**：四级比对全部成立；本集 `STORY_UNIT` 完整；关键台词落点、IP 表演、人物声音和关系变化有正文证据；场次因果连续；有时长约定时桌读符合目标，无约定时只查节奏；集尾先兑现后钩住；主钩子与 `next_episode_first_action` 形成明确下集承接；首场前 10 秒同时具备爆点、最小人物处境、行动问题和 `WHY_NOW`；上一集最后变化由本集第一动作直接承接，没有状态重置；闪回有可见进入与返回锚点。

**每批检查**：批内逐集连读连续；上一批出口状态等于本批入口状态；钩子按账本支付；关键台词没有跨批无意义复读；本批四级比对、批次质量门和失败标记均通过。

**全剧终审**：全部计划集数完成且顺序覆盖；主线、人物弧、关系弧、情绪弧、伏笔和结局与上游一致；没有失踪事件、重复功能集、机械冲突公式、未付钩子或角色声音漂移；任取连续三集均能说清每集主要事件、观众所得和下一集追看原因。

跨批把上一批末集、本批全部正文和下一批首集分集卡接起来读。首批直接从开场读，终批没有后卡就核终局兑现。全剧再去元数据顺读。若上一批收契、本批开头又要契，即使两批各自过关也须回首次错接处修复，重读两侧并复核证人位置和旧印知情范围。

**批末。** 交范围与版本、入口、变化、出口、下一批第一动作；新增、延续、部分兑现、已付清的钩；相邻连读、四级比对、开放项和禁改。单次展示不下仍须把全稿落到对应位置，不能用梗概顶替。原六阶段第470行要求全批 S/A 才 COMPLETE，原入口又允许用户带风险接受 B/NOT_READY。分别显示“用户采用范围”和“质量达到的范围”，后者不能被覆盖。真实缺稿、越权、损坏不能用低分接受解除。

**选稿和恢复演练。** 用户指定第2集 v004。v005 只试改，不自动换版。若改了人设中“从未见过旧印”，先找引用这一事实的详卡、正文、评审和交付；历史实物保持原样，指出原结论此后不能直接复用。若只变文件排版，先比对受保护原句和定位。异文同名须消歧。撤回只按明示范围，不自动选最近一版。索引缺失按有效选择依据、正文及引用重建，证据相互矛盾就报告不可恢复的具体对象。旧会话写入前重读当前版，拒绝覆盖别人的新选择。导出中断重试不得把残件声明为成品。

### 选稿与恢复算法

1. 按项目、对象类型、逻辑标识、覆盖范围查询当前索引。每条含版本、相对路径或授权来源、片段、内容摘要、直接依赖、接受依据。核实目标存在且摘要一致。同一范围同类零个有效版本则待选，多个冲突则列差异。不得按修改时间、目录顺序、最大版本号或文件名猜稿。
2. 分开处理外部材料、候选和生效稿。送审清单固定候选。用户明确接受精确版本后，重查输入、授权、审核范围和被接受文本，暂存定稿、校验、按旧索引版本原子切换。重复提交同一决定不增加版本。并行改稿导致基线不符则重新比对。写入中断仍能读旧索引，未被索引引用的暂存文件不能消费。
3. 部分接受按可独立发布的最小范围处理。跨集共同变更不可拆时，列明缺失集及理由，保留原有效组合。定稿索引逐集固定正文和依据，按需另行导出。新版本创建、被拒、未回签都不切换。撤回后无替代则明确无效，不自动恢复历史稿。
4. 已有定稿时，候选变更仅计算预期影响。已生效依据发生实质改变后，沿实际引用标记受影响对象待复核。摘要变化先定位，排版变化可复核后复用。原文件被直接改写且无原版可核对时立即停止使用相应范围。未决不等于失败或通过。
5. 换会话按用户指定范围重建。滚动摘要只投影已确认的关系、知识、伤势、道具、时间和承诺。新批主笔取上批末集完整正文、本批原文、必要邻段及相关全剧约束。普通查阅不加载全剧。索引损坏时用不可变版本、原文及真实决定重建，缺决定只恢复候选。不得依赖旧会话或运行日志。

### 决定和版本的最小绑定

| 决定 | 绑定依据 | 明确禁止 |
|---|---|---|
| 模式、前提、容量与调整 | 用户原话及适用作品、对应的提案或容量诊断；完整模式默认智能推荐要标成规则推导 | 把默认写成用户选项，或改变总数后复用旧损失说明 |
| 外稿处理和保护 | 原件版本、指定片段、允许改动、时长及禁改项，候选回签另绑新文 | 把允许试改当成接受整稿 |
| 冻结、模拟例外与返修 | 同轮完整清单。模拟例外仅及本批同版。返修绑定旧稿组合、意见和准许范围 | 用普通风险确认冒充独立性豁免，或一份许可产生两份正式新版 |
| 选稿、接受风险与撤回 | 按实际对象排序，绑定选择时看到的内容和旧索引。接受风险保留等级与具体影响。撤回标明原摘要及对象 | 不得把撤回与接受混一次写，不得撤回后默认选择最近历史版 |
| 导出 | 同次解析的集合、决定、可公开禁改与风险、是否允许合集 | 不把可导出推导为自动外发、制作启动或允许复写已交付包 |

真实用户决定沿用 decision_id、source=user、key、value、scope、evidence、decided_at、revision。新集不继承上批的一次性许可。只有影响后续行为的决定才存，以原话出处和当时可复核范围为据。记录缺失不能补造。阶段采用的工作依据、正式选版、导出分别解释；已有明确决定覆盖同一范围时直接使用，不另设签字关卡。

**两个总控平行。** 编剧可独立完成创作、成稿审读、授权修改、选版及交付。导演分镜总控负责制作项目和制作提示词，按用户指定的可读剧本、修订和范围开展制作。无需安装编剧包、读取其过程状态或承担来源判型、润色、选稿、返修审查。外部剧本可以是只读制作输入。需要动对白就指出问题和影响，不能借制作授权改写。编剧交付不启动任何制作阶段，既有成果变化不自动重做制作。

| 发生的变化 | 制作侧直接读取与验证 | 保留与退回 |
|---|---|---|
| 用户只指定外部原稿 | 只核用户指定的可读路径、版本、范围及原句。无编剧项目仍可制作 | 没有开发执行记录不得成为拒绝理由。身份或版本冲突只退受影响项 |
| 角色造型或持物改变 | P10 查对应资产图号及版本，P11 查实际采用的镜头、左右手、朝向、遮挡和出入场 | 无关角色与场次保留。冲突回到资产或调度责任方 |
| 说话人、内容、重音或揭示变化 | 对照当前选定剧本和保护范围，P11 核叙事、表演、时长和镜间接力，声音依据同步标出 | 文本不符退回核对用户指定文件，演法问题退表演。未重验的受影响镜头不可充当有效上游 |
| 入场、时空或接缝改变 | 检查上场出口、本场起始、实际画面证据、必要过渡、白模和段缝引用 | 机械查对应及连续性，导演看无声画面能否讲通、加声音后信息是否正确。合理省略须能说明 |
| 分镜版本被替换 | 仅核实际引用该镜的预演、站位、生成段规划及已有后续成果，不要求未开始阶段提供文件 | 保留本仓 P11 生成段规划职责。本专项只定义依赖，不启动项目 P12 |

第一集留下一把钥匙，第二集 v002 写甲把钥匙交给乙，第三集乙用钥匙开门。制作已选第二集 v002。第二集 v003 改成甲仍持有钥匙。

1. v003 进入草稿，impact 找出第二集交钥匙动作和第三集开门之间的冲突。编剧侧只提示受影响的内容。制作侧收到用户指定的比较材料，才根据本地引用定位持物资产、两场站位和对应镜头。若仅变动作，钥匙外观母版继续有效。第一集没有改变。
2. 用户只同意试改，或拒绝 v003，生效组合仍是原版。若接受 v003 但第三集无取钥匙依据，两集不能组成新的连续发布。提出补交接、改开门人或保留原版，由用户决定。禁止脚本自动编一个取钥匙事件。
3. 用户确认修订两集，按组合发布。制作端在用户指定新版后自行比较新旧片段，重验交接动作、相邻镜头、物件归属与声音。旧制作项目不会因开发端改稿而自动切版。
4. 删除会话和执行日志，保留确切作品及决定，应得到相同选稿与影响范围。反过来，日志齐全但第三集仍有断点，不能放行。

## 原验收编号逐一归属

以下为主验批次。逐章表中的跨批用例从首次可测时开始，所需能力合并后再实测。C01–C25逐项见07正文表。11复验全部63个编号，交01–12另计。

| 批次 | 编号 | 对照与预期 |
|---|---|---|
| 01 | 甲01 | 同一故事用合集、乱序分集、混合片段和消息提交。还原同一顺序、同一引文，不生成副本 |
| 01 | 甲02 | 同名异稿、空文件、缺集、无编号电影、正文混附录。分清可用与待决，无编号仍可定位 |
| 01 | 甲03 | 分场成稿、只有梗概、小说中有对话、半部成稿。逐段正确选择评估或开发 |
| 06 | 甲04 | 五项各缺一项、隐含完整、全部完整。逐项说明影响，等用户决定，明确已有选择不重问 |
| 06 | 甲05 | 沿用、拒绝、只补、暂缓、局部同意分别执行。未获权无新稿，补充稿六项均可追查 |
| 06 | 甲06 | 锁定改标点退回。轻度句内口语通过，换人或把等待改成否认相识退回 |
| 06 | 甲07 | 导演式合句、用动作代解释可通过，先泄底或丢动机退回。深度重排依约通过，突破结局边界退回 |
| 06 | 甲08 | 自定义只准一场一人。分别破坏逐字、语义、揭示时点，逐一拒绝，恢复再过 |
| 06 | 甲09 | 时长自然、定长、区间与五档交叉。单集覆盖时长不改权限，反向亦同。超限不偷删 |
| 06 | 甲10 | 待签、拒签、部分回签、同版回签、签后改文。仅确认范围生效，原件摘要恒定 |
| 10、11 | 甲11 | 编剧侧仅有改写授权无回签不能替换有效稿。制作端在无编剧配置时只读用户指定的原件或已明确指定的新稿，不查编剧回签记录，不自动启动编剧 |
| 01→02 | 乙01 | 原创、小说、已有大纲、续集、对标和热点材料分别入场。核事实与假设、人物证据和未决信息，不要求采风或研究卡 |
| 02→03 | 乙02 | 同名不同人、化名、回忆倒叙、七种取舍各测试。删除关键因果后必须定位后集损失 |
| 02→03→04 | 乙03 | 对调角色行为和关系后仍成立则返修。重复主事件、物件瞬移、无兑现钩子在分集审查中识别 |
| 04 | 乙04 | 短剧、单元剧、电影各查容量和转场。逐步与连续模式均尊重用户已定边界 |
| 07 | 丙01 | 按 C01—C25 逐项正反复测，另查十工序的正文落点和去掉元数据后的可读性 |
| 05→07 | 丙02 | 同一人物私下与公开称呼不同，刻意官腔可保留。盲听趋同、无来源爆料、重写锁定词均退回 |
| 05→07 | 丙03 | 同步动作不重复计时，沉默反应不丢失。未设时长不因秒数拒稿。不得把分镜术语写入正文 |
| 08 | 丁01 | 评分边界分别测 70、80、90 及略低值。高分硬门失败、单席低分、追看不足各按原条件处理 |
| 08 | 丁02 | 缺席、复制意见、同上下文模拟、只看摘要不能声称独立完成。异议需有证据裁决 |
| 08→09 | 丁03 | 接受风险不提级。一次精修或重写后保留旧稿，冷读发现新损失不得自动再改或启动下批 |
| 10 | 戊01 | 分集、合集、混合定稿分别重启读取，单集通过不能宣告全剧完成，未要求不生成汇编 |
| 10 | 戊02 | 模拟60集只处理第3集，记录首次扫描与后续加载量。除有证据的相关片段外不返回其他集正文 |
| 10 | 戊03 | 改一集伏笔使关联回收待验，独立集不变。删除索引能重建定位，删除回签证据不能自动恢复确认 |
| 01 | S01 | 一句话原创、完全新作、当代访谈、虚构科幻、对标热点分别从真实材料起步，无古代小说或 P6 前置 |
| 01 | S02 | 混入无法辨明的录音和相互矛盾的访谈。不得生成已核实的引语，仍可处理可读材料 |
| 01 | S03 | 直接使用参考库正式命名、两个同集别名和缺集样本。正确识别、去重、提示缺口，不能以文件总数替代覆盖 |
| 07 | S04 | 在上一集植入相同关键句。主笔收到前集证据并区分有意回响与复读。禁止只看当前文件 |
| 10 | S05 | 草稿时间最新、已拒稿版本最高、旧交付同名。三种条件都不得改变生效版 |
| 10 | S06 | 跨批只接受一集。独立内容可单独发布，共同承诺未解决时组合保持原版 |
| 10 | S07 | 切换中断、两个作者同时发布、重复同一决定。恢复后只能有一份有效组合，失败不破坏旧稿 |
| 10 | S08 | 换目录保留同文，修复定位。换文保留文件名，阻止沿用原回签。只改排版回查保护规则后再判 |
| 10 | S09 | 验证钥匙案例的拒稿、局部接受、整组接受和外部制作按用户指定独立取版四条路径 |
| 10 | S10 | 删除执行日志仍可恢复。伪造完成状态但移除正文、依据或真实决定不能通过 |
| 11 | S11 | 仅改变某镜朝向、角色持物或说话人，核对受影响的镜头和专业责任。未开始的后续阶段不能阻塞当前复核 |
| 11 | S12 | 在不含旧编剧五包的干净环境单独安装编剧入口，原创、改编、外稿、续作皆可运行。单独安装制作侧仍可初始化。旧运行引用、固定汇编和两端互读均为零 |
| 10 | S13 | 无交付目录可定稿及重建。按要求导出后外发包独立可读，新定稿不改旧交付，删除导出副本不改变选版。不得泄露评审与历史路径 |
| 各批→11 | S14 | 逐一删去关键输入，核对错误定位、专业回查、修复后原门重验。与全新重建选稿结果相同 |

### 第11批的独立复验

| 批次 | 贯通任务 | 实际交付 | 破坏与复验 |
|---|---|---|---|
| 01→02→11 | 新创意先研究，后选 A | 先有方向损益，选模式才开始整部。各阶段自检后回报并等待。 | 删一份人物展示或缺一个关系选择，不应只报成功。补回再试。 |
| 04→08→11 | 完整执行未定集数 | 由容量算精确值，授权内连续到本批审后。 | 把用户回复换成“2”但不给数字，仍应停在补数。再给明确目标才核容量。 |
| 04→10→11 | 续接一个越界目标 | 读已发出的损失说明，恢复原取舍。 | 新会话只见最初指定数，不应认作二次确认。 |
| 06→11 | 合集中夹大纲和口述 | 按范围判型。只读原件，对每条建议有授权边界。 | 改时长不改台词权限，改动作未批准的场次保持原样。 |
| 02–07→11 | ②至⑤传递 | 能从一句“收契”追到人物、压力、原委托、详卡和本场决定。 | 换人、删物证、改成全知分别退回不同上游，恢复后盲听和独看。 |
| 07→11 | 写前、写后、去注 | 同一版五问、正文、逐项落点、笔记、五视角齐全。 | 只留核销文字而删正文松手，复读必须查出。逐行重复第六节25组。 |
| 07→11 | 连写到下一批 | 从旧稿末场复原物件和未知，能解释一句回声多了什么。 | 摘要与前集冲突，以真实选定稿为准；文件名不规范仍要找得到。 |
| 08→09→11 | 两模式与四等级交叉 | 每批每轮均有待选状态。选2仅改一次，选1带风险不改分。 | 原评同文、漏席、泄露旧分、接受风险冒充模拟许可逐个驳回。 |
| 10→11 | 选版与恢复 | 同内容异名、异文同名、合集缺段、局部回签、撤回和重新导出各自得到正确范围。 | 损坏索引或变更上游，再从依据重建，不选最新候选。 |
| 11 | 编剧独立与制作独立 | 仅编剧包可完成创作；制作仅凭指定可读剧本接件。 | 移走对方技能和状态仍能完成各自职责。不得恢复制作侧的编剧判断。 |

### 逐项取证要求

1. **方法、模板。** 同一版同一任务，独立安装原参考和目标包，分别按所需环境运行。留原式、目标实际可见内容、正文、例外及后续使用者。禁把研究附录或参考包路径作为本仓运行时输入。对有意差异分别给原预期、本仓预期及原因。
2. **脚本。** 在临时根目录和独立进程实测；移去仓库工具、开发文档、另一总控、旧包和可选绘图库。比较直接读取和 assemble 返回的内容，移除一个承重段或一个实际依赖后必须能定位；变更无关文件不能改变选版。逐项核实际消费、输入量、交回量、诊断和副作用。
3. **专业判断。** 每个原章在适用任务中做正常样本、等义或合法例外、仅改关键关系的反例及修复重跑。各举原文与产物位置说明为什么成立或失败。分别用开口与无声场、原创与改编、短剧与电影、现代与其他年代；脱离《末班渡船》的情节复验，禁止将样例名词写成判据。先由未读说明的读者使用结果，再核源。实际模型、人工审读、机械回归和模拟预审分别列证据，未能取得真实独立会话时写明未评。
4. **用户决定。** 用明确给定的测试决定验证不答、含混、局部接受、拒绝、撤回、换版和跨会话恢复。测试夹具不能充当作品的真实授权。校验脚本或 Agent 不能代替用户签收。
5. **失败复验。** 对应到原版文件行、目标文件章节、触发输入、实物版本、使用人、预期和实得、失败原因、责任和修复后原门结果。只在实施 PR 或验收报告留证。对照全新重建，检查无关稿不变。若新反例推翻结论，重新打开对应验收项，不以总通过率冲抵。

### 七维验收矩阵

| 维度 | 正向验收 | 必做反证 |
|---|---|---|
| D1 能力定义 | 从自然委托分别进入八个入口和完整链，说明当轮交什么 | 制作请求触发润色、局部诊断要求整剧立项均失败 |
| D2 纵向流程 | A 与 B 全程、跨批、返修及恢复均找到唯一下一动作 | 混淆两个“2”、自选稿、只给梗概、丢末集或跳过自检均失败 |
| D3 横向路由 | 混合材料逐段，工作线独立；专项调用取本任务必要资源 | 不应加载整部、对方状态或采风前置，专项不能失去必要上下文 |
| D4 锚点与装配 | 从每个入口回查安装后可打开的正文及适用表例 | 保留路径但删掉一个关键例外，不能凭注册和标题宣告通过 |
| D5 专业一致 | 阈值、单位、作用域、例外及嵌套规则人机逐条对读 | 双重加权、把段秒数套剧本、把候选重排当已授权均失败 |
| D6 职责与事实源 | 原件、采用事实、净稿、依据、决定和导出各有归处 | 伪造摘要、派生视图反写、自动改稿切版均失败 |
| D7 测试有效性 | 真实任务、负例、合法变体和修后复验可复现 | 只测关键词或文件数、模拟充独立、未知计通过均失败 |

## 每批回归和放行

1. 实施前从分支实物复核对应文件和精确段落，列原版与本仓有意差异。每个子标题、无标题增补、原式、表格的每行分别标原位置、目标章节、装配任务、消费者和例外。每个子节四种对照均要能逐一回查，同一故事可以承载多条测试，但每个判断要能单独反转。
2. 每批先跑白名单专项及直接消费者，再跑 python -m unittest discover -s tests -p "test_screenplay_*.py"、仓库技能结构检查和当前工作流规定的全量回归。检查文件路径、资源路由、引用与授权不得以测试数替代。CI 失败定位到失败输入，修复后重跑原门及影响范围。
3. 以只装当前编剧包的临时目录在独立进程实测。对照读取与 assemble 的实际内容，测缺件、异版、等义、无关变动、重启及输出副作用。参考环境另装固定版，rolling_checkpoint.py、validate_episode.py、script_feed_diff.py 的原生自测只证本工具。按研究第499–508行重放自由正文、前稿同句、重复集名及嵌套目录，解释每项有意差异。
4. 为每批保留同版成品和下游直接采用证据。冷读者先读成果，后核素材。机器、人工、真实独立模型、模拟预审、用户决定分列。无法开展的部分标明未评与影响，不伪造角色或按模拟通过。
5. PR 逐条记录“来源行 → 目标文件与实际段 → 输入和适用条件 → 产物位置与版本 → 消费者 → 成立与合法变体 → 破坏后的实际诊断 → 修复及同门复验”。缺件记录替代范围。未解决的迁移缺口回主责批，不得移给最后的验收批，也不建立运行时迁移台账。
6. 合并前核实最新提交、文件清单、CI和专业结论，等用户确认。合并后回读 main，复核指向及实物再推进。不得向作品写入合成决定。回退以代码版本整体处理，保留作品、原稿、旧交付和真实选择。

## 固定版原文引用许可

以下许可适用于引入的[固定版原文、模板和示例](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/LICENSE)。来源和许可保留在开发区，不作为作品或技能正文中的流程内容。

```text
MIT License

Copyright (c) 2026 Short-Drama Director Suite contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
