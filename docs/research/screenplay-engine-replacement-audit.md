# 从外部成稿到分批编剧的能力迁移核查

[设计工单 #1230](https://github.com/dehuadong/novel-to-drama/issues/1230) · [正式替换设计](../implementation/screenplay-engine-replacement-design.md) · [本仓基线](https://github.com/dehuadong/novel-to-drama/blob/03bfec5e1e86b8e910db1dda74ea07fd3b11a9ec/AGENTS.md#L135-L142)

## 先确认版本和权限

主依据为 dehuadong/manju-laoli-skill 的 [分集体系变更 b5830ade](https://github.com/dehuadong/manju-laoli-skill/commit/b5830ade15ae276aed939323a071be5cc81245e9) 与 [后续按场导演变更 9dcdc528](https://github.com/dehuadong/manju-laoli-skill/commit/9dcdc52816e68e28134e738a6d3b4ea5d801e731)。前者新增分开的时长和台词权限，后者明确分场导演与上游回签边界。另核对原作者 [lixiaoxiao9888-create 发布线](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/f31e76a5995bb90893a93c06766ae005ce433a0c/sd-script-engine/references/dialogue-naturalization.md)。该发布线虽标 V9.5.25，未包含本次指定的分集五档规则。版本号不能代替提交差异。

| 实际调用位置 | 直接证据及裁决 |
|---|---|
| [总控开场选择](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/SKILL.md#L60-L64) | 第10项管时长，第11项管台词，第11.1项另保护指定句及揭示。按剧情自然估时不等于允许改词。 |
| [编剧入口](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L10-L14)、[外部润色开头](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/external-script-polish.md#L5)、[正式流程开头](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/six-stage-pipeline.md#L3) | 新增优先说明限定旧三禁的适用层。先获权改写，再补表演。即使是导演式改编，镜头制作也无权现场另改。 |
| [授权、分集覆盖与回签](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/dialogue-naturalization.md#L3-L24) | 五档分别约束改动，保护项优先。审读时交代逐场、整集估时与对白差异。新稿待确认期间保留此前有效稿及成果。 |
| [凭证和剧本核查](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/check_locks.py#L288-L382)、[分集保护和自定义边界](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/check_locks.py#L478-L492) | 核对用户来源和范围、原句与角色顺序、保护锚点次数、回签正文摘要。不能确认人物动机、语义和揭示是否正确。 |
| [阶段入口](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/run_stage.py#L126-L136)、[导演继承](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-storyboard-engine/references/scene-direction.md#L7)、[下游检查](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-feed-engine/scripts/gate_check.py#L467)、[回归反例](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/test_validator_stability.py#L341-L372) | 审读可以先检查。未回签不传播。下游逐句按已确认稿复核，新增事件、动机、对白或揭示顺序变化均须返回确认。 |
| [旧局部规则](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/references/external-script-polish.md#L39-L57) | 正文同时有五项任缺和三项免检的旧表述。采用五项逐一评估，另按本次用户明确要求，无论建议润色或免润色都先沟通，由用户选定。不得擅自启动。 |

## 来源到能力的逐项映射

[参考入口和专业索引](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-script-engine/SKILL.md#L190-L227) 的八份内部参考、滚动脚本及外部依赖分别核对。六阶段是创作方法顺序，不改变本仓 P1—P9 的定义。编号对应设计中的批次。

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

## 本仓需要替换的位置

- [创作入口](https://github.com/dehuadong/novel-to-drama/blob/03bfec5e1e86b8e910db1dda74ea07fd3b11a9ec/.agents/skills/ai-screenplay-development/SKILL.md#L8-L47) 对 P7、P8 仅给出短任务说明。P9 有编辑链和独立局部入口，仍要求开场读两份整篇。保留调用能力，换掉专业方法主体及默认整包读取。
- [现行写作方法](https://github.com/dehuadong/novel-to-drama/blob/03bfec5e1e86b8e910db1dda74ea07fd3b11a9ec/.agents/skills/ai-screenplay-development/references/screenplay-writing.md) 和 [编辑流程](https://github.com/dehuadong/novel-to-drama/blob/03bfec5e1e86b8e910db1dda74ea07fd3b11a9ec/.agents/skills/ai-screenplay-development/references/p9-editorial-pipeline.md#L74-L93) 已有角色语言、连续性和五个专业岗位。原岗位不能直接冒充参考的两主编三观众。把人物、表演、连续性职责放在稿前专审和圆桌审读维度中，不另开重复的五人评审。
- [现行交付](https://github.com/dehuadong/novel-to-drama/blob/03bfec5e1e86b8e910db1dda74ea07fd3b11a9ec/.agents/skills/ai-screenplay-development/SKILL.md#L122-L139) 固定唯一完整剧本。与 [制作输入](https://github.com/dehuadong/novel-to-drama/blob/03bfec5e1e86b8e910db1dda74ea07fd3b11a9ec/.agents/skills/storyboard-director/scripts/production_state.py#L473-L495) 的单文件限制共同形成合稿压力。两端各自修正。不能因编剧端变更就认为制作端已经支持目录。
- [制作识别与投影](https://github.com/dehuadong/novel-to-drama/blob/03bfec5e1e86b8e910db1dda74ea07fd3b11a9ec/.agents/skills/storyboard-director/scripts/production_project.py#L236-L290) 只识别特定标题。前次只读对照中，60份原稿有216个自然场头，直接拼接识别0个，添加内部场号的汇编识别216个。三者都不能用来推定用户要求改写原件。单集正文1571字符与整份返回729886字符分别计量，后者是序列化结果，并非模型实际消耗的 token 数。
- [开发总控状态门](https://github.com/dehuadong/novel-to-drama/blob/03bfec5e1e86b8e910db1dda74ea07fd3b11a9ec/.agents/skills/drama-director/scripts/drama.py#L260-L325) 已检查版本、文件和决定。它无法独自证明台词获权、原意保持、评审独立或用户已签某版正文。

## 参考代码隔离对照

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
