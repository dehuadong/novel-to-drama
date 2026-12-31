# 编剧研究｜从创意和来源到制作可用的确认稿

[设计工单 #1230](https://github.com/dehuadong/novel-to-drama/issues/1230) · [正式替换设计](../implementation/screenplay-engine-replacement-design.md) · [本仓基线](https://github.com/dehuadong/novel-to-drama/blob/03bfec5e1e86b8e910db1dda74ea07fd3b11a9ec/AGENTS.md#L135-L142)

本轮以用户指定的 dehuadong/manju-laoli-skill 主线 9dcdc52816e68e28134e738a6d3b4ea5d801e731 为依据。研究范围按总控立项、剧本资源索引、实际脚本调用和下游消费追踪。下文的 P1、P2、P3、P4 在参考库分别指剧本、资产、导演分镜和投喂，与本仓编号无对应关系。对照实验只在临时目录运行被测函数，其他结论来自静态读码和文档核对。未运行真实作品或整套制作。

**核心发现**　编剧链有成套创作方法和返修保护，但阶段交付、分集制作、滚动续写采用三种查找方式。能找到某份正文，仍然无法回答它是否是本次获准的版本。要保留专业方法，重新设计定稿发布和依赖关系。旧编剧包不作为新流程的骨架。

## 1　导演如何接收需求

| 入口证据 | 事实与影响 |
|---|---|
| [分集入口](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/SKILL.md#L25-L30)、[独立授权](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/SKILL.md#L60-L66) | 全剧立项、全剧制作规范、创作档案分别承载用户选择、执行要求和创作依据。各集引用核对过的版本，只写覆盖及本集原稿。来源、市场属全剧。时长与对白分别继承。 |
| [素材分流](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/SKILL.md#L198-L209)、[来源与外稿判断](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L50-L95) | 原创、原著改编直接登记。对标、热点先采风并经用户确认。成型稿先体检。材料类型、创作目的和允许改动的范围是三个独立问题。 |
| [采风入口](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-recon-engine/SKILL.md)、[source-ladder.md](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-recon-engine/references/source-ladder.md)、[recon-evidence.md](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-recon-engine/references/recon-evidence.md)、[intel-card.md](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-recon-engine/references/intel-card.md#L14-L34) | 采风入口同时出现十一与十三字段，按详细模板核对。剧名、平台上线、体量、题材、主创、热度来源、故事、回报结构、观众反馈、可迁移、不可迁移、缺项和采集记录。分开核对平台事实、指数代理和讨论样本，不能将评论编成事实。 |
| [导演写前判断](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/SKILL.md#L347)、[screenplay-gate-engine.md](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/screenplay-gate-engine.md)、[emotion-beat-curve.md](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/emotion-beat-curve.md) | 视觉吸引、情绪与权力移动、无声动作、空间、未完成任务落实到场。五阶提供从前提到可读稿面的校核。曲线用于观察重复、衰减和回报，不能替代逐场判断。 |
| [连续与逐步执行](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L142-L163)、[验收和收束](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L204-L219) | 允许连续创作与逐步确认。每批圆桌后仍等决定。全剧完成须所有批次获接受。不得因总控自动续跑吞掉未决选项。 |

### 本仓可用研究材料

[原始材料整理与整体研究](https://github.com/dehuadong/novel-to-drama/blob/03bfec5e1e86b8e910db1dda74ea07fd3b11a9ec/.agents/skills/original-work-research/SKILL.md#L10-L83)支撑版本、正文范围、内容连贯、人物关系与背景核对。[故事挖掘](https://github.com/dehuadong/novel-to-drama/blob/03bfec5e1e86b8e910db1dda74ea07fd3b11a9ec/.agents/skills/story-mining/SKILL.md)提供故事单元边界、冲突、关键证据与价值判断。[开发研究](https://github.com/dehuadong/novel-to-drama/blob/03bfec5e1e86b8e910db1dda74ea07fd3b11a9ec/.agents/skills/drama-adaptation-development/SKILL.md#L17-L81)提供受众、改编空间、视听表现、形式适配和风险。[已确认选择](https://github.com/dehuadong/novel-to-drama/blob/03bfec5e1e86b8e910db1dda74ea07fd3b11a9ec/.agents/skills/drama-director/SKILL.md#L83-L102)只能在适用范围内继承。上述材料均可选，不导入旧创作任务。

将方法迁到当代题材时，访谈、现场照片和行业笔记也可分别证明叙述者观点、空间条件与行业背景。它们不能相互代证。原创科幻的虚构规则由用户设定或经确认的创意建立，研究只约束指定部分。新闻或对标只能支持经核实的事实与可迁移机制。无原著的原创不伪造章节出处，只有概念时先解决主角选择、对抗机制、代价与受众承诺。以上是本仓推导，参考库未提供任意多媒体自动转录或所有行业资料解析器。

## 2　沿实际文件追踪六个阶段

[总流程表](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L27-L40)与[资源索引](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L190-L206)给出应交物。下表列明文件职责和消费者。“生成”指文档要求执行者交付，未发现由一个脚本完整生成全链的依据。件套数常按职责分组，不能按文件数量验收。

| 阶段及来源 | 主要落盘对象 | 怎样被下一步使用，改动会影响什么 |
|---|---|---|
| ① [source-registration.md](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/source-registration.md#L7-L45) | 项目根 PROJECT_MANIFEST.md、SCRIPT_PIPELINE_STATE.json 和 00_source/SOURCE_MANIFEST.json。每块有类型、自然范围、内容摘要与覆盖，扫描角色证据、别名、时序冲突 | 登记仅证明存在。角色开发需回原文。新增材料按内容去重、保留原标识，缺页与异稿影响相关人物和事件，不能把全书未读部分视为已覆盖 |
| ② [角色与六项交付](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L346-L410) | 01_ip 下 01_IP_BIBLE.md、IP_CANON_MANIFEST.json、VISUAL_IDENTITY_BIBLE.md、STYLE_PROFILE.md、IP_PRESENTATION_PACKAGE.md、HANDOFF_CARD.md | 从证据推出角色层级、选择、缺陷、好感、记忆、关系、言行、成长和概念识别。三阶段继承人物版本与禁改，概念形象不等同于制作资产 |
| ③ [全剧交付](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L658-L671)、[世界约束](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md#L201-L224) | 02_story 下故事圣经、原创核心、人物小传、世界价值、改编蓝图、容量报告、事件/人物事实/规则三本账、知情矩阵、伏笔与钩子候选、故事清单和交接卡，另有世界及人物锚卡 | 通过观众、事实、改编三遍通读建立因果。候选钩子尚未绑定集号。人物与世界约束流向分集、资产和表演，改变规则须追到依赖它的场次 |
| ④ [分集清单](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L653-L681)、[分集交接](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L83-L91) | 03_episodes 下 03_EPISODE_PLAN.md、EPISODE_PLAN_MANIFEST.json、VIEWER_RETENTION_MAP.md、EVENT_COVERAGE.md、HOOK_PAYOFF_LEDGER.md、HANDOFF_CARD.md，另附因果与关系表 | 核用户集数选择、事件唯一主落点、回响、关系前后态、相邻过桥及兑现位置。主笔据此回源，不能把下集才揭示的事实提前写进对白 |
| ⑤ [正文及审稿层](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L283-L376)、[主编十工序](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L441-L456) | 04_scripts 下 SERIES_SCRIPT_STRATEGY.md、EP###_SCRIPT.md、SOURCE_ADAPTATION_MAP.md、SOURCE_DIALOGUE_LEDGER.md、CONTINUITY_LEDGER.json、EDITORIAL_REVIEW.md、SCRIPT_SET_MANIFEST.json | 正文与审稿证据分层。新批读取前批末集完整正文和本批原文，不能只靠滚动摘要。基础检查后送审，文件名中的“正式”不能证明已被用户接受 |
| ⑥ [批次评审目录](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L297-L315)、[防止无依据高评](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md#L437-L488) | 04_roundtable 下全剧评审账、批次输入快照、两主编和三观众意见、分歧讨论、报告、返修建议、评审清单、用户选择与交接 | 先隔离审读，再处理分歧。保留证据、失去兴趣处、实际立场和用户决定。模拟须标明方式，不能把角色扮演当成真实观众或真实独立审稿 |
| 授权返修 [返修周期与复核](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L515-L566) | 04_refinement/BATCH-###/CYCLE-### 下输入快照、回源地图、理解简报、意见分流、模式、修改计划、REVISED_SCRIPTS、差异、回归、修订稿清单、周期清单及交接 | 旧稿和旧评审只读。先读来源及上游再读意见。一次授权一个候选，十二项回查后由新一轮冷读决定。完成返修并不自动替换正本 |
| 全剧收束 [最终清单](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L208-L219) | FINAL_SCRIPT_PACKAGE_MANIFEST.json 指向批次、集、版本、文件、风险和开放问题 | 能说明编剧包范围，但制作端按分集路径取稿，仍需证明该路径实际绑定了哪一版 |

外稿另走 [成稿润色分支](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/external-script-polish.md#L77-L135)。01_polished 下 POLISHED_SCRIPT.md、POLISH_CONFIRM_CARD.md、POLISH_FINDINGS.md 分别解决修改内容、用户确认和超权问题。成稿入口把已具备表演层的稿件直接放行，本次用户明确增加先评估、沟通、再由用户选择的要求。不能把每部外稿都强行送回六阶段重写。

## 3　脚本到底检查了什么

| 读码依据 | 实际读写与判定 | 不能由此推出 |
|---|---|---|
| [slice_context.py](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/slice_context.py#L33-L40) | P1 基础清单装配入口、主流程、人物、分集和两类对白资源。按来源有条件加入采风 | 基础列表未列齐外稿、登记、可拍性、圆桌方法。切片技能资源不负责为项目寻找有效稿 |
| [check_locks.py](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/check_locks.py#L329-L382)、[继承规则](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/check_locks.py#L418-L488) | 分集立项回查全剧版本与覆盖。审读可查原句、保护和权限。下游另查确认及正文摘要。check_spoken 读取分集目录内固定 01_polished/POLISHED_SCRIPT.md，与镜头对话逐项比对 | 不会根据最终包清单自动选中返修稿。动作替代解释后的语义等价、身份和动机仍须专业复核 |
| [run_stage.py](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/run_stage.py#L125-L171)、[validate_episode.py](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/validate_episode.py#L1216-L1247) | 有相应配置时先做 P1 授权检查，再把当前文件和市场交单集检查器。P3、P4、FULL、QC 在相应权限配置下另查确认状态。P2 调资产结构检查 | P1 自身能通过不代表允许发布。P2 不在此处同一回签条件里，不能把资产块结构检查当作上游选稿证明 |
| [单集检查](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/validate_episode.py#L333-L356)、[前集比对](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/validate_episode.py#L524-L530)、[shootability-and-pacing-v51.md](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/shootability-and-pacing-v51.md) | 检查器区分格式、净字数、动作台词、市场和前集重复，另给保护性提示。剧本入口第206行所述人工阶段清单与实际存在的单集检查器必须分开理解 | 单集规则不覆盖整套角色、故事和批次质量门。脚本中提到的 episode-format、dialogue-doctor-anti-ai、craft-quality-layer、protective-counterexamples 在该包相对路径均返回 404，不能作为新包必读依赖 |
| [rolling_checkpoint.py](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/rolling_checkpoint.py#L14-L80) | 单层扫描名称、读所有匹配正文，提人物和金额，摘要取最近两集。可标准输出或写指定文件 | 不认识稿件身份、签收、批次有效性，也不校验正文版本 |
| [compile_episode_brief.py](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/compile_episode_brief.py#L419-L444)、[audit_contract.py](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/audit_contract.py#L127-L160)、[三项创作依据](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/audit_contract.py#L848-L850) | 前者根据分集立项裁剪要求，待确认有拦截，默认标准输出。后者从全剧管理/创作档案读取创作索引、因果与称呼、角色表演档案，查世界人物依据、关系变化与表演继承 | 这些名称和编剧六阶段目录不同。编译说明不会自行完成从人物圣经到分集表演依据的语义提炼 |
| [three-list-extraction.md](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-asset-engine/references/three-list-extraction.md#L4-L18)、[check_asset_blocks.py](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/check_asset_blocks.py)、[acting-direction.md](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/acting-direction.md)、[scene-direction.md](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-storyboard-engine/references/scene-direction.md#L7-L30) | 资产提取和表演调度需要剧本事实，导演结合入场状态、视线、持物、空间、声音和前后镜。从原文补可见动作，改事件和对白须退回确认 | 角色姓名命中或镜号连续无法证明用的是同一套身份、说法和物件状态 |
| [compile_feed.py](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/compile_feed.py#L588-L595)、[gate_check.py](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-feed-engine/scripts/gate_check.py#L467)、[stage-acceptance-table.md](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-qc-engine/references/stage-acceptance-table.md#L32)、[rule-taxonomy-and-verdict.md](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-qc-engine/references/rule-taxonomy-and-verdict.md) | 编译检查导演稿确认与文本一致，再复核对白，后续有立项和分级验收。语义风险需要具体判断 | 下游通过不能反向补造用户决定。单独检查当前导演稿也不能要求未来投喂产物已存在 |
| [project-bundle-contract.md](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/project-bundle-contract.md#L52-L65)、[project_bundle.py](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/project_bundle.py#L204-L252)、[sd_core.py](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/sd_core.py#L95)、[production-ledger-handbook.md](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/production-ledger-handbook.md) | 工程 JSON 导出资产和故事板文件，运行基础与制作账本各有用途 | 这条导出路径不承担剧本定稿发布，不可把导出副本当成编剧正本 |

### 最小复现

在固定版本下从 rolling_checkpoint.py 载入 find_episodes 和 build_checkpoint，从 validate_episode.py 载入 validate。使用独立临时目录，每轮保留上一轮文件。文件正文同含“【场景】门外”“【人物】甲”“甲：你好”。无真实项目读写。

| 追加文件 | 识别出的集号 | 解释 |
|---|---|---|
| EP001_SCRIPT.md | 空 | 与第⑤阶段正式命名不匹配 |
| EP01.md | 1 | 短名可识别 |
| 第1集.md | 1、1 | 同内容同集仍被计两集 |
| EP03.md | 1、1、3 | 显示第1至3集共3集，实际缺第2集 |

另取两行“【场景】办公室”和“甲：请你明天把钥匙交给我哥哥。”。不传前集时 3 项失败、4 项警告。传入相同前集后仍有 3 项失败，警告变成 5 项，增加 E8 复读。这里只比较增量。run_stage 的 P1 调用没有传 --prev，不能依赖总控这一条命令完成跨集审读。

### 三处接缝及导演侧对照

1. **创作到发布**。参考库已区分初次正文、审核、返修周期与旧稿保护，但未见统一的草稿区和仅包含当前生效版本的定稿入口。首稿、返修稿都叫 EP###_SCRIPT.md，批次目录不能替用户决定。用修改时间挑稿会把较新的被拒稿误送制作。
2. **发布到分集制作**。最终包清单、分集拍摄稿和全剧创作档案服务不同读者。本次所查链路未见按接受范围从清单自动解析、同步三者的整体操作。若第二集获准合句，检查也须取改后的第二集，且第一集和第三集仍指向各自版本。全剧重拷会掩盖差异。
3. **跨集及跨轮恢复**。锁定是供指定下一环节使用，送审、用户接受、整剧可交付分别判断。创意变动、引用改变、实际文本变动造成的影响不同。源文件移动且内容相同只需修复定位。若伏笔移集，要复核种下、回收及观众知情顺序。
4. **本仓边界**。[开发阶段门](https://github.com/dehuadong/novel-to-drama/blob/03bfec5e1e86b8e910db1dda74ea07fd3b11a9ec/.agents/skills/drama-director/scripts/drama.py#L260-L282)核登记与用户验收，不能单独证明实际采纳。[制作输入](https://github.com/dehuadong/novel-to-drama/blob/03bfec5e1e86b8e910db1dda74ea07fd3b11a9ec/.agents/skills/storyboard-director/scripts/production_state.py#L141-L149)按单一文件读入与校验。[制作退回](https://github.com/dehuadong/novel-to-drama/blob/03bfec5e1e86b8e910db1dda74ea07fd3b11a9ec/.agents/skills/storyboard-director/scripts/production_recovery.py#L98-L110)已有退回与恢复入口，可沿用其职责。后续验收应直接改动获准输入，观察哪些依赖失效、哪些不受影响、重验能否恢复。运行次数、历史会话、模板出现次数均不能代替这些事实。

## 4　专业方法与授权证据

### 先确认版本和权限

主依据为 dehuadong/manju-laoli-skill 的 [分集体系变更 b5830ade](https://github.com/dehuadong/manju-laoli-skill/commit/b5830ade15ae276aed939323a071be5cc81245e9) 与 [后续按场导演变更 9dcdc528](https://github.com/dehuadong/manju-laoli-skill/commit/9dcdc52816e68e28134e738a6d3b4ea5d801e731)。前者新增分开的时长和台词权限，后者明确分场导演与上游回签边界。另核对原作者 [lixiaoxiao9888-create 发布线](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/f31e76a5995bb90893a93c06766ae005ce433a0c/sd-script-engine/references/dialogue-naturalization.md)。该发布线虽标 V9.5.25，未包含本次指定的分集五档规则。版本号不能代替提交差异。

| 实际调用位置 | 直接证据及裁决 |
|---|---|
| [总控开场选择](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/SKILL.md#L60-L64) | 第10项管时长，第11项管台词，第11.1项另保护指定句及揭示。按剧情自然估时不等于允许改词。 |
| [编剧入口](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L10-L14)、[外部润色开头](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/external-script-polish.md#L5)、[正式流程开头](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L3) | 新增优先说明限定旧三禁的适用层。先获权改写，再补表演。即使是导演式改编，镜头制作也无权现场另改。 |
| [授权、分集覆盖与回签](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L3-L24) | 五档分别约束改动，保护项优先。审读时交代逐场、整集估时与对白差异。新稿待确认期间保留此前有效稿及成果。 |
| [凭证和剧本核查](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/check_locks.py#L288-L382)、[分集保护和自定义边界](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/check_locks.py#L478-L492) | 核对用户来源和范围、原句与角色顺序、保护锚点次数、回签正文摘要。不能确认人物动机、语义和揭示是否正确。 |
| [阶段入口](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/run_stage.py#L126-L136)、[导演继承](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-storyboard-engine/references/scene-direction.md#L7)、[下游检查](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-feed-engine/scripts/gate_check.py#L467)、[回归反例](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/test_validator_stability.py#L341-L372) | 审读可以先检查。未回签不传播。下游逐句按已确认稿复核，新增事件、动机、对白或揭示顺序变化均须返回确认。 |
| [旧局部规则](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/external-script-polish.md#L39-L57) | 正文同时有五项任缺和三项免检的旧表述。采用五项逐一评估，另按本次用户明确要求，无论建议润色或免润色都先沟通，由用户选定。不得擅自启动。 |

### 来源到能力的逐项映射

[参考入口和专业索引](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L190-L227) 的八份内部参考、滚动脚本及外部依赖分别核对。六阶段是创作方法顺序，不改变本仓 P1—P9 的定义。甲至戊对应设计中的专业模块。

| 原始资源与定位 | 必须迁移的实质 | 目标与验证 |
|---|---|---|
| [独立入口](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L32-L180) | 识别成稿、创意、原著、续作及已有成果。逐步或连续执行，明确最后有效版本与开放决定。 | 甲、乙。已有决定不重问，逐批审核后仍停。 |
| [来源登记与裁剪](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/source-registration.md#L7-L39)及后两节 | 文件或消息、自然范围、摘要与增量，人物证据扫描、同名消歧、删减损失追查。 | 甲、乙。改一处只重建相关依赖。 |
| [成稿体检与六项补充](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/external-script-polish.md#L83-L147) | 原场逐行对照、发现清单、审读稿和回签。保留六项补充的全部职责。 | 甲。免润色、拒绝、局部同意和授权重写各有独立出口。 |
| [角色与故事开发](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/story-bible-and-ip.md) | 核心选择、好感与缺陷、角色关系、记忆及声音、成长、视觉识别、跨题材、概念表达。故事三遍通读、事实变化、七种取舍、非线性叙事、容量及集数选择。 | 乙。复用已批准的人物和事件证据，保留受众、世界、代价、伏笔、赌注及追看承诺。 |
| [九遍策划](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/episode-planning.md#L89-L135)及分集模板、转场与物理因果 | 从集数到受众复核，局部结果、上下集过桥、不同题材节奏、物件接触和传递。 | 乙。电影用序列和场次；单集可独看，连读无重复。 |
| [主笔及锁稿](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L97-L480)、[授权返修](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L494-L566) | 权威链、全剧策略、十道主编工序、干净正文和审稿层、25项锁稿、一次性改稿和复审。 | 丙、丁。逐句与逐事件回查，返修不动旧版本。 |
| [人物语言生成](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md)、[七维诊断](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/dialogue-doctor-7d.md) | 称呼依据、口语化、打断掉尾与重复、借物和潜台词、同声同气检测、克制风格、对白诊断。 | 甲、丙。诊断和获准改写分开验证。 |
| [圆桌与连续性](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/roundtable-review.md) | 五席独立首读、评分与等级、市场证据、反捧杀、完整叙事、双入口、跨集过桥、全上下文深读及风险接收。 | 丁。保留本仓的真实独立性要求。 |
| [可拍性与长篇节奏](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/shootability-and-pacing-v51.md#L7-L28) | 可见动作、实物来路、认知顺序、真实切场、开篇推进和长篇防重复。优化成稿不得擅换姓名、世界和剧名。 | 丙。用剧情反例，不把出现否定词当成不可拍。 |
| [滚动检查点](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/scripts/rolling_checkpoint.py#L17-L76) | 已写分集的状态续接。原实现遍历匹配文件且读取各篇，文件名和表面抽取不能保证语义。 | 戊。按受影响范围恢复，回查证据，不把摘要改成正文。 |
| [五阶门控](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/screenplay-gate-engine.md)、[情绪曲线](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/emotion-beat-curve.md)、[市场风险参考](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/platform-safety-compliance-guide.md) | 前提、结构、因果节拍、实体边界、专业排版并入既有任务。按需分析情绪变化，区分市场和题材。 | 乙、丙、丁。参考数值作为指定风格的诊断工具，未经核实的市场说法不写成法规。 |
| [阶段切片](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/slice_context.py#L110-L186)、[交付核销](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/audit_contract.py) | 切片遍历技能文件。不能据此推断能解析用户任意目录。按真实成果验证来源与下游采用。 | 甲、戊。独立安装不读开发仓，不注册两套运行时。 |


### 参考代码隔离对照

从固定版本 check_locks.py 的第61—62、274—369行提取原函数和常量，使用临时原稿、构造的测试凭证及单场两句对白，调用 _policy 和 check_script。未运行整套参考项目，模拟凭证不构成用户授权。

| 改变的条件 | 观察结果 |
|---|---|
| 锁定原文改第二句 | 拒绝 |
| 轻度、导演式、深度、限定第二人的自定义，改第二句句内措辞 | 四档均通过这两项函数，不能证明语义及自定义边界满足 |
| 轻度换说话人 | 拒绝 |
| 深度改掉受逐字保护的第二句 | 拒绝 |
| 导演式稿待确认、同版确认、确认后换文 | 下游依次拒绝、通过、拒绝 |
| 原文未变且正文摘要有效 | 通过 |
| 轻度将“我等他。”改成“我从没见过他。” | 机械通过。人物行动意图和信息发生变化，专业复核必须退回。 |

结论只适用于测试函数与范围。来源、对白、角色、版本和保护项能够分别核实。用户选择、授权边界、语义与戏剧效果必须在实际作品中有各自证据。不能用切片清单、字段存在或机械通过替代。


## 5　对后续设计的约束

- 从新包开始。移除旧编剧方法、入口绑定、固定文件与相应测试约束，保留研究事实、双总控独立和用户已有作品。首轮对照只做历史证据。
- 给所有创作对象定义归属、可读范围、获准版本、使用证据和退回点。只有候选进入评审，只有被用户选定的范围进入制作。草稿、审查意见、成稿和历史版本分开查阅。
- 机器根据真实输入、用户选择、作品引用和可复查的依赖运算。专业人员判断效果和语义。取消以 Agent 步骤、模拟出席、工具次数或进度表代替成果的验收条件。导演分镜同样执行。
