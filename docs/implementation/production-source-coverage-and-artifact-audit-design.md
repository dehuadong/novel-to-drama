# P10—P14 全流程交付契约与产物核销整改设计

[修订工单 #957](https://github.com/dehuadong/novel-to-drama/issues/957) · [设计工单 #954](https://github.com/dehuadong/novel-to-drama/issues/954) · [阶段执行与核销研究](../research/manju-laoli-delivery-contract-and-stage-audit.md) · [F1—F6 复现实验](../audits/skill-system/P10-P14-delivery-contract-and-artifact-audit.md)

## 1. 目标与边界

**每次做完整交付，都要能从获准剧本找到成品，也能从实际交给制作人员的每一块正文回到剧本、专业方法和对应记录。** 全片只有第一场成品时，先指出缺第二场。图号齐备而出图块只写姓名时，指出缺哪幅图的哪些内容。朗读句与登记原句不同时，把问题定位到实际可复制块。

采用三项做法。开工列出应交对象，制作时按实际选用的方法逐对象完成，交付前打开真实文件核销。复用[正式文件与记录契约](https://github.com/dehuadong/novel-to-drama/blob/1a59bba9f50a6347f7ce8d17d88bf1d485ec6d3f/.agents/skills/storyboard-director/references/p0-production-contract.md#L53-L96)、[脚本归属设计](production-script-ownership-and-execution-design.md)和[用户决定与机械检查规则](production-gates-and-decision-rights-design.md)。第 2.1、2.2 节规定全流程契约和永久核销，F1—F6 是其中六处已复现的检查缺口。本文为目标设计，新增命令、目录和阶段接入仍待实施。

- 制作总控继续独立接收用户指定的剧本。P0-B 负责建项、范围及决定。导演意图、情绪转折、动作、选镜理由与对应镜头在 P11 现有场头、节拍和逐镜栏落实。无需外部编号、机位配额、独立情绪表或剧本开发状态。
- 建立永久核销台账、专门交付目录和独立总审命令。不增加工作流引擎、版本库、签收凭据或第二套用户决定。保留原有只读输入、真实登记、授权、重开和发布规则。用户未要求的媒体制作不进入文本签收。
- 人读稿提供专业正文，配对 JSON 提供对象、关系和定位。Agent 必须读两者。机械检查只确认可证事实。专业取舍由责任技能对照原文判断。用户保留范围、授权、规格、可选交付和最终签收决定。

## 2. 最小执行流程

| 时点 | 责任与必做动作 | 允许得出的结论 |
| --- | --- | --- |
| 开工或恢复 | 直接进入阶段和由总控分发，都先核当前项目、工作线、任务、启用阶段、授权和指定剧本范围。新开工先预览和建表，恢复时先核集档与索引。运行 project context，先读原稿侧应交内容，再看已有登记 | 知道本轮要做哪些对象，已具备什么，哪些尚未核实 |
| 开始每项专业工作 | task 装配必读和实际命中的条件方法，完整读取正文。资源被截断时用 resource 定点重取。按方法回填现有产物，不把方法说明粘进投喂块 | 能指出该对象采用的任务、资源、模板和例外依据 |
| 每完成一个对象 | 调本阶段专业函数核候选块，回读同一对象的正文与记录。写入集档，修错后重跑原检查并刷新索引 | 只说明被查对象及具体检查项 |
| 阶段提交 | 以真实文件重建应交与实交差异。check 复核工作线、上游与本阶段。候选发布和正式验收共用判据 | 只对已启用且本阶段应到期的内容判定，拒绝缺项或未核项目冒充通过 |
| 最终交付 | 独立总审和 P14 重新从获准范围出发，核各单元真实交付文件、源稿、执行块、专业审查和用户决定 | 文本、媒体分别说明。编译成功、清单有勾或已有状态都不能单独宣布完成 |

**示例。** 工作线授权全稿，第二场出现船夫，接过林晚的铜钥匙并说“明早开船。”。从开工起按下表追踪。下表节选集档中的核销内容，原稿视图每次从授权输入重算。

| 依据 | 在什么阶段核什么 | 首个缺口如何处理 |
| --- | --- | --- |
| 第二场场头及正文 | P10 确认所属单元与场景、人物、道具，P11 核正式场文件和镜号 | 清单无第二场先回 P10。已有场但缺分镜回 P11 |
| 船夫、铜钥匙 | P10 核新建或复用目标、固定图号和实际出图块。P11 核入镜身份及交物前后持有关系 | 已有同一钥匙可复用。漏列角色或错用道具要指出原稿位置 |
| 交接动作 | P11 核哪一拍交付、双方手位及状态变化。P12 核镜头、生成段、接线和预演是否承接 | 专业判断动作是否讲清。能定位到状态事件时核对象和顺序 |
| 船夫该次发言 | P10 识别说话身份，P11 落镜，P12 登记发声事件与归属，P13 按归属核保留或实际后期朗读块，P14 从原句反查 | 报缺该次发言，不能用同句的另一次出现补位 |

## 2.1 全片立项、分集登记和交付目录

本节定义目标行为。源稿覆盖只负责原稿侧的证据。全流程核销还必须覆盖任务选择、必读方法、前置决定、预算、文件、实际正文、专业判断与阶段门。没有原稿台词的任务也必须有交付义务。开工时形成有文件可查的契约，中断后按同一份契约续做，终审重新打开实物。

### 文件布局与正本

下表相对于制作根。WL 是经核实的工作线，UNIT 采用现有 EP0001 或非分集 SC000001。标题更名不改变路径。内部登记与给制作人员的内容分区。

| 位置 | 谁写、什么时候写 | 唯一职责 |
| --- | --- | --- |
| 交付/00_立项包.md | P0-B 初次确认后建立，后续只按获准的全片变更更新 | 固定下列七节。只保留全片依据、策略和全局门，不追加逐集正文 |
| 交付/总索引.md | 总控按授权范围和已知单元生成，每次核销后定向刷新 | 工作线、集号、集名、范围、集档链接、前后集、跨集依据、当前门、未核数、交付链接、下一步。空缺项必须显示 |
| 交付/WL/分集登记/UNIT.md | 每集开工前单独生成，完成对象、受阻、恢复、阶段收口时更新该集 | 本集永久核销台账。首集与续集同规格，单集项目也有独立记录 |
| 交付/WL/跨集共用/资产与承接.md | P10 资产责任方在新增、复用或变体生效时维护，P11 及后续任务引用 | 以已登记资产为准，列身份、图号、适用集段镜、继承、变体或状态、道具叠加、实际源定位与受影响集。不得藏在某集结尾 |
| 交付/WL/对外交付/UNIT/ | P14 核实范围，制作总控按用户要求导出 | 放可用的交付索引和用户选定执行件。内部锁、预算、机检和修正历史不得随包交付。离线导出必须验证相对引用，无权导出的依赖列缺口 |

现有 P10—P14 正式工作目录和 records 配对保持原位。新目录不改变其登记路径。授权决定仍以 production-state.json 的有效 decisions 为唯一机器依据。全片立项包是唯一人读锁台账，引用决定 ID、证据位置及适用域，只由同一有效决定渲染。集档保存全片锁引用及本集适用结果，不抄值、不创造第二套决定。全片常量、工作线限定、集级单独决定分开解析；有冲突先待决，禁止用续集惯例冒充用户确认。

管理文件是内部控制资料，不作为模型投喂产物或额外的交付目标参与自身核销。集档中的应交行、人工判断和回补依据长期保留。机器检查从登记实物重算，索引从集档生成。管理文件采用稳定 Markdown 标题和标识列，脚本只维护指定表区，保留专业说明和已有回执。无须为同一状态再建一个手工 JSON 副本。结构损坏、重复标识或并发修改时停止写入并报位置，不能用空模板覆盖。

### 全片七节及每集必须填写的内容

| 全片立项包固定章节 | 全片正本 | 每集登记从首集起独立记录 |
| --- | --- | --- |
| 一、锁台账 | 有效决定、来源、证据、时间、适用域及缺项。区分用户选择、项目默认路径和专业判断 | 引用正本、适用决定、未答项、获准的本集例外 |
| 二、基准表 | 素材与剧本依据、规格、授权、资产和交付方式、模型能力及制作约束 | 集标题、原文位置、范围首尾、硬边界、计划或确认依据、新增和复用目标 |
| 三、多段判定与段缝规划 | 开工明确使用的能力上限、判定方法、衔接方式和限制 | 记录本集已知时长依据、段数下界、预计边界及接线义务。未知则写待细化原因及责任任务 |
| 四、预算报账 | 预算算法、配置来源、批次边界和超限处置 | 按任务保留估算命令、输入版本、资源数、输入与产出估计、可用额度和结构切批方案 |
| 五、交付契约核销表 | 全片共同任务与证据、各阶段必交与触发规则、方法来源 | 逐对象展开适用义务，按同一列结构逐行核销，不能用六个阶段总勾替代其下明细 |
| 六、机检记录 | 建项校验与全片检查的命令、参数、时间、规则版本、退出码、报告位置与未核范围 | 本集每次实际检查、失败、修复、复验及保留警告。不得把首集结果复制到后集 |
| 七、后续阶段门 | 已授权的续跑方式、必停条件和交接责任 | 当前阶段、实际完成边界、下一任务、待决项、入口承接和向下集交出的状态 |

**时长与预算分别处理。** 基准确认后全程沿用，不得在分镜阶段另改口径。立项时对明确给出的集时长和单段上限计算向上取整的段数下界。90 秒和 30 秒意味着至少三段，只有实际三段时才有两处集内接缝。定格裁切、重叠和连续表演可能要求增加段数。P0-B 必须定下多段判定、段缝方案及其适用边界，P11 核实际镜头预算，P12 再核每处出口、入口、来源、用途与接线，实际计划有变须同步集档。未给时长不能强设 90 秒、强问模型或默认首尾帧。段缝策略有保留决定时按原范围执行。

脚本估算读取本轮真实装配的资源、剧本切片、上游必读文件及预计输出。按同一计量口径分别列全读量、切片量、预留和可用额度。优先使用可用的模型计数器，估算须标示算法与版本。按集、场、段的合法边界装箱，每批重算重复上下文。单个不可切单元超限时报告具体对象；不能静默截断、删减必要方法或心算填数。预算参数缺失标未核，不能用参考项目的阈值补空。

### 开工建表、逐项核销和独立总审

新增 `<SKILLS_DIR>/storyboard-director/scripts/audit_contract.py`。它既是可直接运行的命令，也是 production.py 和各技能调用的同一核销实现。预算由同目录 `slice_context.py --estimate` 负责。两者均为拟实施接口。核销器读现有任务定义、方法注册、文件契约和阶段判据，调用各专业脚本。不得把专业规则复制成另一份关键词词典。

```sh
python "$S/slice_context.py" --estimate --config "$C" --workline "$W" --unit "$U" --task "$TASK"
python "$S/audit_contract.py" --init --config "$C" --workline "$W" --unit "$U" --apply
python "$S/audit_contract.py" --config "$C" --workline "$W" --unit "$U" --phase P11 --apply
python "$S/audit_contract.py" --config "$C" --workline "$W" --unit "$U"
python "$S/audit_contract.py" --config "$C" --all --apply
python "$S/audit_contract.py" --self-test
```

S 指总控 scripts 目录。每次先调 production_decisions.py 的 project_readiness，按当前任务检查有效决定、来源和适用域，并比对锁台账引用。用户决定必须能回到用户证据，缺失或冲突时明确列出受阻动作和可继续范围。跳过总控直接进专业技能同样执行。默认只读，--apply 仅按现有写入授权保存核销资料。--init 在获准范围内建立缺少的全片与集级文件，重复运行按稳定对象合并，不覆盖专业判断。第一次开工就从获准集目建立索引，尚未开工的集列未建档。只授权一集时不可把全剧集目视为已授权。授权范围不明确时不能凭已有集档猜总集数。

- 开工按获准范围、启用任务、条件和方法列应交行。对象未细化时保留待展开父项。已确认图号、镜号、声音事件后展开子项，父项须有完整去向才能关闭。任务、方法或脚本缺失时，显示未装配、未执行的具体原因。
- 每行至少包含工作线与单元、完整任务 ID、对象及触发依据、输入记录和实际定位、必读方法文件及锚点、实际执行脚本及参数、预期文件与必现结构、实际文件与块、机械结果、专业依据、决定引用、修正责任与复验位置。字段分为主表与按行 ID 对应的详情段，避免一行塞入全部正文。
- 当前阶段只核到期内容。独立单集终审重算该集全部启用义务、跨集依赖和真实产物。--all 根据授权清单枚举工作线和单元，与索引、独立集档和实交结果分别对差。缺整集、漏行、无文件的另册、跨集错指、伪通过均须显示。不得扫描目录自创应交范围，不得因材料缺失自动降为局部交付。
- 已登记的状态、勾选和历史命令仅供追溯。重跑时要读取实际输入、产物及适用条件。每次回执记录对象、命令版本、结果与定位。失败后保留原失败和处理依据，不能只留下最后一行绿色。退出 0 仅表示本次声明范围的机械检查通过，1 表示存在确定错误，2 表示未核完或输入无法解析。另列专业复核、用户决定及真实媒体未验项。
- 每批完成先写本集再刷新索引，采用现有原子写和互斥机制。中断后比对集档与索引，重建派生索引，不重做已核实的批次。只有获准范围内、预算可用、当前门满足时自动续跑。出现可自修缺项先回责任源，必停决定、不可替代输入缺失或无法合规执行时保留断点。用户签收不能由自动续跑替代。

### 跨集与迁移

1. 先按标题和实际内容识别整片规则、首集参数、后续集登记、跨集变体和仅属建议的内容。首集核销行移入首集，项目级方法与基准保留全片。段落序号不能当集号。旧文中“见本文件”改为可解析的项目内引用，原始回执按当时口径保留。
2. 跨集复用从原资产的实际图号、身份与变体读起，按生效集、段、镜检查。新增外披、原造型破损状态和道具叠加分别处理。后补高图号只重核实际受影响集；逐图查存在性和使用范围，不用最大全局编号推定资产齐备。前集出口到后集入口检查姿态、位置、持物、声画承接和禁止提前泄露的剧情边界。
3. 分离试算、正式应用和复验。遗漏来源段、重复集、找不到变体正本、目录越界、旧回执冲突或未知规则版本列异常。保留原件，不静默改写旧结论。历史记录不代表当前通过，待确认建议不能自动升级为全片规则。


## 2.2 任务、方法、脚本与实物逐项对应

表内任务链接定位到本次核对的[任务定义](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json)具体条目。方法列列出除任务页本身外的直接必读锚点，同包承接首列技能名，跨包标出所属技能。首列链接可查该任务全部条件表达式，数量是规则数。执行时从安装包的[资源注册](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/resource-registry.json)按资源 ID 取路径与锚点，递归补齐依赖。不能机械全读、忽略条件或把下表当成第二套注册。任务页本身也要读。

每行以首列任务实际启用、输入条件成立为触发。先记输入位置、版本和适用域，核对必填条件，逐条保存命中依据、装配结果和实际采用的位置。条件缺失时遵守定义中的可选性，必填项未明须待决。输入不全回上一责任任务，方法缺失回装配，实物缺损回本行产出方。未启用须可追到范围依据。输出列为核销对象，多个任务可共同完善同一文件，按对象和实际块分开复验。

脚本列为目标调用关系，模块名对应所属技能 scripts 下的 production_模块名.py，style_library 对应 style_library.py，audit 指本次拟增的 audit_contract.py。模块归属见第 5 节，compile、video-check 等经 production.py 调用。现有函数仅作为已有检查基础，新增核销范围见第 2.1、3、4 节。没有专属脚本的判断由责任技能写可核实的依据，共用脚本只核实例、回传与定位。表格顺序不决定调度，例如有角色声线需求须在分镜之前先完成声线核对。

**条件实例。** visual-asset-prompt-design 的 N2D-P10-T03 收到 character_board=char-4，装配该技能 references/asset-image-layout-and-purity.md 的 N2D-P10-TPL-CHAR-4。对每个图号读身份和构图要求，按基础或派生路径使用 templates.compile_template 和对应核验，compile image 提取真实执行块。核对同一 image_target 的标题、正文、四格职责及身份依据。只登记模板名、正文只有姓名时该图失败，其他图通过不能抵消。

**跨任务实例。** 一场临时增加有台词的船夫，先在原场定位发言和身份，盘点新增或复用图号，核声线，再看节拍、反应镜、时间窗、段间状态和生成内或后期归属。后期路径必须能展开朗读正文，生成内路径须在实际视频稿找到原句。收口时对照同一场、镜、段及事件读交付稿。任一处失联，集档列出第一处遗漏和受影响任务，修后重验原链。

### P0-B

| 技能与任务 | 必要输入 | 必读方法及条件 | 机械配合 | 实交及复核点 |
| --- | --- | --- | --- | --- |
| storyboard-director / [N2D-P0B-T01](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L5-L15) 确认制作项目身份与剧本输入 | 项目身份、指定剧本、修订与只读边界 | 任务页 | state.read_script 核输入可读和版本 | 立项一、二节，定位授权原文 |
| storyboard-director / [N2D-P0B-T02](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L16-L28) 确认制作范围、规格与授权 | 启用阶段、工作线、规格和授权原话 | 任务页 | decisions.project_readiness 核适用决定 | 锁台账及待决项，不代填 |
| storyboard-director / [N2D-P0B-T03](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L29-L41) 规划制作目录与初始文件 | 制作根、集目、正式路径 | 任务页 | state.initialize 预览目录，audit 核冲突 | 总索引草案和应建集档 |
| storyboard-director / [N2D-P0B-T04](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L42-L54) 核对剧本输入与制作成果 | 原稿、已有成果和引用 | 任务页 | project.context 对差源稿与已有登记 | 场次和发言缺口，新增或复用依据 |
| storyboard-director / [N2D-P0B-T05](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L55-L67) 独立初始化交付 | 确认后的预览、段缝、预算 | 任务页 | state.initialize 应用后 audit 初始化并回读 | 立项七节、集档、检查回执及首个阶段门 |

### P10

| 技能与任务 | 必要输入 | 必读方法及条件 | 机械配合 | 实交及复核点 |
| --- | --- | --- | --- | --- |
| visual-asset-prompt-design / [N2D-P10-T01](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L68-L98) 资产提取与匹配 | 获准原稿、跨集状态、已有资产 | N2D-P10-M01，条件 1 项见任务链接 | project.context 查漏，records 核映射 | inventory.md 和 inventory 记录，逐场资产去向与条件白模 |
| visual-asset-prompt-design / [N2D-P10-T02](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L99-L115) 风格与模板选型 | 盘点、规格、已选风格和模板条件 | N2D-P10-M09、N2D-P10-M03、N2D-STYLE-FIT、N2D-STYLE-TRANSLATE | style_library 提取卡，records 核风格确认 | style.md 和 style，核选型与实际转译依据 |
| visual-asset-prompt-design / [N2D-P10-T03](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L116-L217) 人物资产提示词 | 身份、造型变化、板式和参考 | N2D-P10-M02、N2D-P10-M09、N2D-P10-M03、N2D-P10-FIGURE-REGISTER、N2D-P10-M07、N2D-STYLE-FIT、N2D-STYLE-TRANSLATE，条件 6 项见任务链接 | templates 核基础或派生，compile image 提取 | 人物分类文件及 image_target，逐图核模板和身份 |
| visual-asset-prompt-design / [N2D-P10-T04](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L218-L490) 场景道具及静态特效提示词 | 空间、道具、静态效果、白模触发事实 | N2D-P10-WHITE-CHECK、N2D-P10-M03、N2D-P10-M09、N2D-P10-FIGURE-REGISTER、N2D-P10-M07、N2D-STYLE-FIT、N2D-STYLE-TRANSLATE，条件 23 项见任务链接 | templates 分型检查，records 核白模与图号 | 分类与条件白模文件，逐目标回读实际块 |
| visual-asset-prompt-design / [N2D-P10-T05](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L491-L892) 提示词验收 | 本集应交资产及全部实际图号 | N2D-P10-WHITE-CHECK、N2D-P10-FIGURE-REGISTER、N2D-P10-M07、N2D-P10-M03、N2D-STYLE-TRANSLATE，条件 33 项见任务链接 | validation.visual_release_checks 和 audit 核差集 | 逐图检查结果、资产复用及 P10 交接 |

### P11

| 技能与任务 | 必要输入 | 必读方法及条件 | 机械配合 | 实交及复核点 |
| --- | --- | --- | --- | --- |
| storyboard-development / [N2D-P11-T01](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L893-L911) 场次与节拍 | 原场、人物图号、前置声线与承接 | visual-asset-prompt-design / N2D-P10-WHITE-CHECK、N2D-P11-M01、visual-asset-prompt-design / N2D-P10-M01、visual-asset-prompt-design / N2D-P10-M09、director-narrative-design / N2D-P11-DIR-T01 | project 核来源，storyboard 核场和节拍引用 | 场头与节拍，明确每个动作的选镜理由 |
| storyboard-development / [N2D-P11-T02](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L912-L953) 空间、站位与表演 | 节拍、空间、初始持物、白模 | visual-asset-prompt-design / N2D-P10-WHITE-CHECK、scene-blocking-design / N2D-P11-BLOCK-T01、acting-performance-design / N2D-P11-ACT-T01、visual-asset-prompt-design / N2D-P10-M04、visual-asset-prompt-design / N2D-P10-M06、N2D-P11-M07，条件 2 项见任务链接 | storyboard.apply_events 对照位置和持有变化 | 逐镜调度与表演、入口及出口状态 |
| storyboard-development / [N2D-P11-T03](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L954-L1027) 摄影、动作与术法镜头 | 场面、运动需求、画幅与动作类型 | cinematography-design / N2D-P11-CAM-T01、visual-asset-prompt-design / N2D-STYLE-TRANSLATE，条件 5 项见任务链接 | storyboard.validate 核镜与相位，横向实例核回传 | 逐镜摄影、光影和动作落点 |
| storyboard-development / [N2D-P11-T04](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L1028-L1057) 分镜与故事板、预演 | 场稿、面板决定及其范围 | N2D-P11-M07、visual-asset-prompt-design / N2D-STYLE-TRANSLATE，条件 1 项见任务链接 | preview 编译面板，validation 核选择和覆盖 | 正式场稿及条件面板，分别查范围与所属镜 |
| storyboard-development / [N2D-P11-T05](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L1058-L1088) 专业审查与交接 | 全场、逐镜、横向结果与实际附件 | N2D-P11-M09、visual-asset-prompt-design / N2D-STYLE-TRANSLATE，条件 1 项见任务链接 | storyboard 与 audit 比镜序、十栏及原句 | 逐场复验及未决项，返回具体责任镜 |

### P12

| 技能与任务 | 必要输入 | 必读方法及条件 | 机械配合 | 实交及复核点 |
| --- | --- | --- | --- | --- |
| shot-prompt-design / [N2D-P12-T01](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L1089-L1105) 输入与模型契约、生成段规划 | 分镜、段缝约束、模型能力、声线 | N2D-P12-M01、N2D-P12-M02 | resources 匹配能力，video 核段镜及时窗 | 生成段计划和镜段映射，核断点 |
| shot-prompt-design / [N2D-P12-T02](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L1106-L1123) 参考素材接线与人工预演 | 图号、段镜、参考职责与预演要求 | N2D-P12-M04、N2D-P12-M03、N2D-P12-M01、visual-asset-prompt-design / N2D-STYLE-TRANSLATE | video 核 wiring 行、预演格和来源 | UNIT-wiring.md、UNIT-previs.md 及对应登记 |
| shot-prompt-design / [N2D-P12-T03](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L1124-L1143) 视频提示词、连续性与声画同步 | 镜段、声画归属、风格、接线 | N2D-P12-M05、N2D-P12-M06、N2D-P12-M07、N2D-P12-M01、visual-asset-prompt-design / N2D-STYLE-TRANSLATE | video.validate_registered_delivery 逐段检查 | UNIT-video.md 及生成段、声音事件、实际投喂块 |
| shot-prompt-design / [N2D-P12-T04](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L1144-L1235) 专业审查与局部诊改 | 三件套、专业方法和失败项 | N2D-P12-M08、visual-asset-prompt-design / N2D-STYLE-TRANSLATE、N2D-P12-M04，条件 6 项见任务链接 | video-check 复查原对象，必要时 project affected | 修正依据及原段复验，不覆盖上游决定 |
| shot-prompt-design / [N2D-P12-T05](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L1236-L1255) 独立交付与P13/P14交接 | 本集各段、边界和声音去向 | N2D-P12-M08、N2D-P12-M05、N2D-P12-M01、visual-asset-prompt-design / N2D-STYLE-TRANSLATE、N2D-P12-M04 | compile video 与 audit 逐段对差 | 三件套、P13 后期清单和交付边界 |

### P13

| 技能与任务 | 必要输入 | 必读方法及条件 | 机械配合 | 实交及复核点 |
| --- | --- | --- | --- | --- |
| audio-editing-design / [N2D-P13-T01](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L1256-L1286) 角色声音基准与声音对象整理（前置） | 本集及跨集说话者、身份和风格 | N2D-P13-M01、N2D-P13-AUDIOVISUAL-PRESETS，条件 1 项见任务链接 | records 核身份，audio 检查声线定位 | voice-profiles.md 与 voice_profile，在 P11 前核全 |
| audio-editing-design / [N2D-P13-T02](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L1287-L1317) 逐句后期配音提示词 | 后期发言、原句、身份、时窗 | N2D-P13-M02，条件 1 项见任务链接 | audio.validate_audio_sources 加实际朗读块核对 | UNIT-audio.md 逐句块和 utterance，生成内对白不重配 |
| audio-editing-design / [N2D-P13-T03](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L1318-L1342) 环境、拟音、音效与音乐 | 环境、动作、音乐意图与保留声 | N2D-P13-M03、N2D-P13-AUDIOVISUAL-PRESETS | audio.validate_cue 核 Cue 与事件引用 | 声音计划及音乐行，明确无乐区 |
| audio-editing-design / [N2D-P13-T04](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L1343-L1383) 声音剪辑、声桥与声画预算 | 段镜边界、各声部和声桥 | N2D-P13-M04，条件 2 项见任务链接 | audio.validate_audio_bridges 核两端及时间域 | UNIT-audio.md 六节、edit_link 与复验 |

### P14

| 技能与任务 | 必要输入 | 必读方法及条件 | 机械配合 | 实交及复核点 |
| --- | --- | --- | --- | --- |
| ai-production-prompt-development / [N2D-P14-T01](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L1384-L1397) 全范围内容与目标覆盖 | 获准原稿、各集台账和实物 | N2D-P14-M01 | package.registered_coverage 与 audit 双向核对 | delivery.md 范围、应交缺口和实际目标 |
| ai-production-prompt-development / [N2D-P14-T02](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L1398-L1412) 跨阶段连续性审查 | 上一集出口、本集入口、跨段关系 | N2D-P14-M02、visual-asset-prompt-design / N2D-STYLE-TRANSLATE | package.validate_continuity_review 对边界 | review.md 连续性证据和冲突位置 |
| ai-production-prompt-development / [N2D-P14-T03](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L1413-L1426) 投喂与参考素材接线质检 | 应展开目标、授权源稿、接线及真实附件 | N2D-P14-M03 与适用阶段判据 | package.registered_text 解析每一处实际块 | 交付映射与可独立执行内容，断链退回 |
| ai-production-prompt-development / [N2D-P14-T04](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L1427-L1445) 冲突与全量质量审查 | 实读结果、专业复核、未解决项 | N2D-P14-M04、shot-prompt-design / N2D-P12-M08、shot-prompt-design / N2D-P12-M05、shot-prompt-design / N2D-P12-M01、visual-asset-prompt-design / N2D-STYLE-TRANSLATE | package 与专业检查回查冲突，audit 汇总 | review.md 逐项证据、责任和处理结果 |
| ai-production-prompt-development / [N2D-P14-T05](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L1446-L1460) 复验与放行 | 六节、九项、用户决定与交付边界 | N2D-P14-M05、visual-asset-prompt-design / N2D-STYLE-TRANSLATE | validation.delivery_review_checks 及 audit 单集和全片终审 | 交付和审查配对、可导出范围、总索引及未验范围 |

### P11 横向专业任务

由具体场镜的专业需要触发。逐实例走 update-state --horizontal-action，带原任务、场镜、调用目的与返回点。设计和修订回到正式场稿，独审结论与场稿分存，按单集或多集正式路径核 reviews/SC000001.md 等审查文件 的实际定位。脚本不代判专业质量。

| 技能与任务 | 必要输入 | 必读方法及条件 | 机械配合 | 实交及复核点 |
| --- | --- | --- | --- | --- |
| acting-performance-design / [N2D-P11-ACT-T01](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L1461-L1717) 人物表演设计 | 设计请求、人物目标、关系与刺激 | N2D-P11-ACT-M01、N2D-P11-ACT-M06、storyboard-director / N2D-P11-HORIZONTAL-CALL-CONTRACT，条件 19 项见任务链接 | state.horizontal_transition 核设计回传 | 可见反应及表演节拍，回填来源场镜 |
| acting-performance-design / [N2D-P11-ACT-T02](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L1718-L1975) 诊断与授权修订 | 诊断请求、原镜、人物目标、关系与刺激及修改权限 | N2D-P11-ACT-M01、N2D-P11-ACT-M06、storyboard-development / N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE、storyboard-director / N2D-P11-HORIZONTAL-CALL-CONTRACT，条件 19 项见任务链接 | state.horizontal_transition 核授权范围和回传 | 可见反应及表演节拍的问题、依据与影响，获准才改并复验 |
| acting-performance-design / [N2D-P11-ACT-T03](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L1976-L2233) 人物表演独审 | 独审请求、人物目标、关系与刺激与实际场稿 | N2D-P11-ACT-M01、N2D-P11-ACT-M06、storyboard-development / N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE、storyboard-director / N2D-P11-HORIZONTAL-CALL-CONTRACT，条件 19 项见任务链接 | state.horizontal_transition 核独审证据，storyboard 核引用 | 只读复核可见反应及表演节拍，记录 professional_review 及原镜定位 |
| cinematography-design / [N2D-P11-CAM-T01](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L2234-L2474) 摄影设计 | 设计请求、构图、空间轴与镜头目的 | N2D-P11-CAM-M01、N2D-P11-CAM-M07、storyboard-director / N2D-P11-HORIZONTAL-CALL-CONTRACT，条件 19 项见任务链接 | state.horizontal_transition 核设计回传 | 机位、景别、焦点与运动，回填来源场镜 |
| cinematography-design / [N2D-P11-CAM-T02](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L2475-L2716) 摄影诊断与授权修订 | 诊断请求、原镜、构图、空间轴与镜头目的及修改权限 | N2D-P11-CAM-M01、N2D-P11-CAM-M07、storyboard-development / N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE、storyboard-director / N2D-P11-HORIZONTAL-CALL-CONTRACT，条件 19 项见任务链接 | state.horizontal_transition 核授权范围和回传 | 机位、景别、焦点与运动的问题、依据与影响，获准才改并复验 |
| cinematography-design / [N2D-P11-CAM-T03](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L2717-L2958) 摄影独立审查 | 独审请求、构图、空间轴与镜头目的与实际场稿 | N2D-P11-CAM-M01、N2D-P11-CAM-M07、storyboard-development / N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE、storyboard-director / N2D-P11-HORIZONTAL-CALL-CONTRACT，条件 19 项见任务链接 | state.horizontal_transition 核独审证据，storyboard 核引用 | 只读复核机位、景别、焦点与运动，记录 professional_review 及原镜定位 |
| scene-blocking-design / [N2D-P11-BLOCK-T01](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L2959-L3253) 场面调度设计 | 设计请求、空间、出入口与持物 | visual-asset-prompt-design / N2D-P10-WHITE-CHECK、N2D-P11-BLOCK-M01、N2D-P11-BLOCK-M07、N2D-P11-BLOCK-M06、storyboard-director / N2D-P11-HORIZONTAL-CALL-CONTRACT，条件 23 项见任务链接 | state.horizontal_transition 核设计回传 | 站位、走位及视线变化，回填来源场镜 |
| scene-blocking-design / [N2D-P11-BLOCK-T02](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L3254-L3549) 调度诊断与授权修订 | 诊断请求、原镜、空间、出入口与持物及修改权限 | visual-asset-prompt-design / N2D-P10-WHITE-CHECK、N2D-P11-BLOCK-M01、N2D-P11-BLOCK-M07、storyboard-development / N2D-P11-M09、storyboard-development / N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE、storyboard-director / N2D-P11-HORIZONTAL-CALL-CONTRACT，条件 23 项见任务链接 | state.horizontal_transition 核授权范围和回传 | 站位、走位及视线变化的问题、依据与影响，获准才改并复验 |
| scene-blocking-design / [N2D-P11-BLOCK-T03](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L3550-L3846) 场面调度专业审查 | 独审请求、空间、出入口与持物与实际场稿 | visual-asset-prompt-design / N2D-P10-WHITE-CHECK、N2D-P11-BLOCK-M01、N2D-P11-BLOCK-M07、N2D-P11-BLOCK-M06、storyboard-development / N2D-P11-M09、storyboard-development / N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE、storyboard-director / N2D-P11-HORIZONTAL-CALL-CONTRACT，条件 23 项见任务链接 | state.horizontal_transition 核独审证据，storyboard 核引用 | 只读复核站位、走位及视线变化，记录 professional_review 及原镜定位 |
| editing-and-transition-design / [N2D-P11-EDIT-T01](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L3847-L4237) 任务入口 | 设计请求、前后镜、节奏与声桥 | N2D-P11-EDIT-M01、N2D-P11-EDIT-M06、storyboard-director / N2D-P11-HORIZONTAL-CALL-CONTRACT，条件 33 项见任务链接 | state.horizontal_transition 核设计回传 | 切点、转场及连续性，回填来源场镜 |
| editing-and-transition-design / [N2D-P11-EDIT-T02](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L4238-L4630) 剪辑诊断与授权修订 | 诊断请求、原镜、前后镜、节奏与声桥及修改权限 | N2D-P11-EDIT-M01、N2D-P11-EDIT-M06、storyboard-development / N2D-P11-M09、storyboard-development / N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE、storyboard-director / N2D-P11-HORIZONTAL-CALL-CONTRACT，条件 33 项见任务链接 | state.horizontal_transition 核授权范围和回传 | 切点、转场及连续性的问题、依据与影响，获准才改并复验 |
| editing-and-transition-design / [N2D-P11-EDIT-T03](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L4631-L5023) 剪辑专业审查 | 独审请求、前后镜、节奏与声桥与实际场稿 | N2D-P11-EDIT-M01、N2D-P11-EDIT-M06、storyboard-development / N2D-P11-M09、storyboard-development / N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE、storyboard-director / N2D-P11-HORIZONTAL-CALL-CONTRACT，条件 33 项见任务链接 | state.horizontal_transition 核独审证据，storyboard 核引用 | 只读复核切点、转场及连续性，记录 professional_review 及原镜定位 |
| realistic-combat-design / [N2D-P11-REAL-T01](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L5024-L5476) 任务入口 | 设计请求、真实动作与接触条件 | N2D-P11-REAL-M01、N2D-P11-REAL-M06、storyboard-director / N2D-P11-HORIZONTAL-CALL-CONTRACT，条件 39 项见任务链接 | state.horizontal_transition 核设计回传 | 受力、反应及后果，回填来源场镜 |
| realistic-combat-design / [N2D-P11-REAL-T02](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L5477-L5931) 诊改 | 诊断请求、原镜、真实动作与接触条件及修改权限 | N2D-P11-REAL-M01、N2D-P11-REAL-M06、storyboard-development / N2D-P11-M09、storyboard-development / N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE、storyboard-director / N2D-P11-HORIZONTAL-CALL-CONTRACT，条件 39 项见任务链接 | state.horizontal_transition 核授权范围和回传 | 受力、反应及后果的问题、依据与影响，获准才改并复验 |
| realistic-combat-design / [N2D-P11-REAL-T03](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L5932-L6386) 审查 | 独审请求、真实动作与接触条件与实际场稿 | N2D-P11-REAL-M01、N2D-P11-REAL-M06、storyboard-development / N2D-P11-M09、storyboard-development / N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE、storyboard-director / N2D-P11-HORIZONTAL-CALL-CONTRACT，条件 39 项见任务链接 | state.horizontal_transition 核独审证据，storyboard 核引用 | 只读复核受力、反应及后果，记录 professional_review 及原镜定位 |
| martial-combat-design / [N2D-P11-MARTIAL-T01](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L6387-L7023) 任务入口 | 设计请求、招式、攻防与方向 | N2D-P11-MARTIAL-M01、N2D-P11-MARTIAL-M06、storyboard-development / N2D-P11-COMBAT-CONSTRUCTION-AND-LOAD、storyboard-director / N2D-P11-HORIZONTAL-CALL-CONTRACT，条件 58 项见任务链接 | state.horizontal_transition 核设计回传 | 攻防相位与落点，回填来源场镜 |
| martial-combat-design / [N2D-P11-MARTIAL-T02](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L7024-L7661) 诊改 | 诊断请求、原镜、招式、攻防与方向及修改权限 | N2D-P11-MARTIAL-M01、N2D-P11-MARTIAL-M06、storyboard-development / N2D-P11-M09、storyboard-development / N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE、storyboard-director / N2D-P11-HORIZONTAL-CALL-CONTRACT，条件 58 项见任务链接 | state.horizontal_transition 核授权范围和回传 | 攻防相位与落点的问题、依据与影响，获准才改并复验 |
| martial-combat-design / [N2D-P11-MARTIAL-T03](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L7662-L8303) 审查 | 独审请求、招式、攻防与方向与实际场稿 | N2D-P11-MARTIAL-M01、N2D-P11-MARTIAL-M06、storyboard-development / N2D-P11-M09、storyboard-development / N2D-P11-TPL-SPACE、storyboard-development / N2D-P11-TPL-STATE、storyboard-development / N2D-P11-M07、storyboard-development / N2D-P11-WORLD-STATE-CONTRACT、storyboard-development / N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE、storyboard-director / N2D-P11-HORIZONTAL-CALL-CONTRACT，条件 58 项见任务链接 | state.horizontal_transition 核独审证据，storyboard 核引用 | 只读复核攻防相位与落点，记录 professional_review 及原镜定位 |
| fantasy-combat-design / [N2D-P11-FANTASY-T01](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L8304-L9222) 任务入口 | 设计请求、效果触发与空间约束 | N2D-P11-FANTASY-M01、N2D-P11-FANTASY-M07、storyboard-director / N2D-P11-HORIZONTAL-CALL-CONTRACT，条件 85 项见任务链接 | state.horizontal_transition 核设计回传 | 效果相位及环境反应，回填来源场镜 |
| fantasy-combat-design / [N2D-P11-FANTASY-T02](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L9223-L10142) 诊改 | 诊断请求、原镜、效果触发与空间约束及修改权限 | N2D-P11-FANTASY-M01、N2D-P11-FANTASY-M07、storyboard-development / N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE、storyboard-director / N2D-P11-HORIZONTAL-CALL-CONTRACT，条件 85 项见任务链接 | state.horizontal_transition 核授权范围和回传 | 效果相位及环境反应的问题、依据与影响，获准才改并复验 |
| fantasy-combat-design / [N2D-P11-FANTASY-T03](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L10143-L11062) 审查 | 独审请求、效果触发与空间约束与实际场稿 | N2D-P11-FANTASY-M01、N2D-P11-FANTASY-M07、storyboard-development / N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE、storyboard-director / N2D-P11-HORIZONTAL-CALL-CONTRACT，条件 85 项见任务链接 | state.horizontal_transition 核独审证据，storyboard 核引用 | 只读复核效果相位及环境反应，记录 professional_review 及原镜定位 |
| director-narrative-design / [N2D-P11-DIR-T01](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L11063-L11212) 导演叙事设计 | 设计请求、场意、叙述视角与情绪转折 | N2D-P11-DIR-M01、N2D-P11-DIR-OUTPUT-TEMPLATES、N2D-P11-DIR-M10、storyboard-director / N2D-P11-HORIZONTAL-CALL-CONTRACT，条件 11 项见任务链接 | state.horizontal_transition 核设计回传 | 信息揭示、焦点及选镜理由，回填来源场镜 |
| director-narrative-design / [N2D-P11-DIR-T02](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L11213-L11363) 导演叙事诊断与授权修订 | 诊断请求、原镜、场意、叙述视角与情绪转折及修改权限 | N2D-P11-DIR-M01、N2D-P11-DIR-OUTPUT-TEMPLATES、N2D-P11-DIR-M10、storyboard-director / N2D-P11-HORIZONTAL-CALL-CONTRACT、storyboard-development / N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE，条件 11 项见任务链接 | state.horizontal_transition 核授权范围和回传 | 信息揭示、焦点及选镜理由的问题、依据与影响，获准才改并复验 |
| director-narrative-design / [N2D-P11-DIR-T03](https://github.com/dehuadong/novel-to-drama/blob/2bda5fa4ae3a7b07de8274091f32527fcb52f84b/.agents/skills/storyboard-director/references/task-definitions.json#L11364-L11515) 导演叙事独立专业审查 | 独审请求、场意、叙述视角与情绪转折与实际场稿 | N2D-P11-DIR-M01、N2D-P11-DIR-OUTPUT-TEMPLATES、N2D-P11-DIR-M10、storyboard-director / N2D-P11-HORIZONTAL-CALL-CONTRACT、storyboard-development / N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE，条件 11 项见任务链接 | state.horizontal_transition 核独审证据，storyboard 核引用 | 只读复核信息揭示、焦点及选镜理由，记录 professional_review 及原镜定位 |

## 3. F1 的开工范围与反向核销

### 3.1 应交集合先于成品

[现有 project context](https://github.com/dehuadong/novel-to-drama/blob/1a59bba9f50a6347f7ce8d17d88bf1d485ec6d3f/.agents/skills/storyboard-director/scripts/production_project.py#L182-L187)保留 script、records、diagnostics 和 coverage。在原 coverage 下新增只读 source 字段，供阶段检查和独立总审共用。总控先用现有 read_script 读取授权输入，再独立构造原稿视图，最后才把登记项作为实交侧加入。即使 records 为空也应列出原稿内容。已有登记损坏时保留明确错误，原稿可读时仍给出独立范围诊断，不把读取失败当成无任务。

1. **先裁范围。** 以项目、工作线、script_input 的版本、scope 和有效决定为准。all 只适用于该工作线获准的全部输入。只制作第一集或只改一个镜头时，先核任务范围在授权内。能从原稿唯一定位的集、场、起止标记按其原文边界裁取。局部任务保留所需邻接证据，不能用局部结果替代整阶段结论。不能将本次已登记的最大场号、文件数、已知人名当作授权边界。
2. **建立独立位置。** 仅规范化换行及文件开头 BOM，按原文从 1 开始计行，行内同类片段按出现次序编号。内部定位使用现有输入版本、行区间、类型和同一行出现序号。稳定场号和镜号仍由原登记管理。来源位置绑定当前剧本版本和原有摘要，输入变动后重算，不以旧行号直接套新稿。原稿没有 SC 编号也要能列候选，禁止按候选顺序改写现有编号。
3. **识别显式结构。** 先取独立场头行的明确 SC 标识、集场标题或剧本式场景标题。支持“第二场 SC000002：…”及标题同行动作。同一标题的编号和名称只计一场。忽略对白中的“第二场”、目录和注释示例。显式场头不能因没有资产、没有说话者、没有映射而消失。保留首个标题前的实质内容。没有明确场头时按自然段给出待定片段，不猜一段等于一场。
4. **独立枚举发言。** 将现有[对白识别与说话者查证](https://github.com/dehuadong/novel-to-drama/blob/1a59bba9f50a6347f7ce8d17d88bf1d485ec6d3f/.agents/skills/shot-prompt-design/scripts/production_video.py#L1720-L1782)拆出可复用的候选提取，由 shot-prompt-design 维护。首次提取不依赖已登记的角色表。含动作前缀的引语、明确角色冒号句、旁白、画外声、内心声均保留位置、原句和候选身份。多句同文保留次数。无法区分说明、引语或发言时列待判，不能静默丢弃或把所有冒号行当对白。
5. **逐段专业提取。** Agent 按范围读全原文，逐场查出场、说话身份、必要场景、物件、动作及状态转折，核是否复用、合并、仅声音或无需独立出图。P10 写入现有 inventory.md 的场次与资产说明，P11 将动作和情绪依据落在场头、镜及事件，P14 在原有范围审查项回指这些证据。未识别片段必须明确归属或说明排除依据。脚本无法穷举自由文本隐含事实，不能给出“所有人物和动作均已识别”的机械结论。

### 3.2 最少数据与歧义处理

| 位置 | 拟定变化 | 边界 |
| --- | --- | --- |
| project context 的 coverage.source | 临时返回 scope、scenes、utterances、unresolved。每项带来源位置、可见标识或说话者、原文定位。check 使用同一计算结果和实际落点返回缺失、重复、错指、待判 | 不写原文副本，不另建待办状态。当前检查未启用的阶段不计通过 |
| inventory 记录的 data.source_spans | 仅在原文不能唯一自动映射时提供位置数组。每项为 first_line、last_line、scene_id。行号为闭区间，scene_id 必须在现有 scene_ids 内。单元沿用 scene_unit_map | 不改变已有唯一映射。仅作剧本定位，不能定义或缩减授权范围。人读稿写对应场、源行及专业理由 |
| 现有文档与记录 | 明确原句、图号、镜、声音事件、复核项之间的既有引用和人读定位。例外引用现有决定或专业证据 | 不新增每句一份台账、每镜一份签收、全量脚本输入副本或新状态文件 |

例如第 8 至 12 行是一个没有可匹配编号的场，专业拆解后确定对应 SC000002，在既有 inventory 数据内写 `"source_spans":[{"first_line":8,"last_line":12,"scene_id":"SC000002"}]`。若原文已有唯一对应的 SC000002，省略此字段。行号须为正整数，起点不大于终点，不能越出当前授权；场号不得与原稿已确定的标识冲突。没有登记任何场时，原稿第 8 行仍出现在开工视图中。

范围文字含糊时，先由 Agent 查现有项目说明和决定。若涉及用户实际授权边界且仍不唯一，返回待决定，不能自行扩大到全稿。仅场次划分含糊由专业人员在授权范围内补定位。自动匹配只接受唯一的标识或已有明确来源映射。多段源文合成一场允许多条不重叠来源指向同一场；拆场按源文区间分开。同一行需拆分、交叠或跨场复用而无法自动证明时，在原人读说明给出精确引文和镜位，由专业复核逐项核实，禁止以任意重叠行段自动通过。

**待判如何关闭。** 机械上能补定位的先补定位并重算。只有语义上无法唯一判别的候选才走专业复核，使用当前阶段已有场说明或审查位置，明确给出“原稿位置、判定、依据、落点或排除理由”。再次核对时只认可对应原稿范围内可定位的处理结果，报告为专业已复核，脚本只确认其证据可定位；原位置仍有确定缺失时继续失败。没有可用范围或必要证据时不关闭。不得单靠一列“已完成”消项。

没有 inventory 的合法入口仍从获准输入构造范围，沿本次已启用阶段的场号、记录和现有专业说明核对。不能强制补做未启用的整个 P10。缺少必要事实时报告具体缺口。对识别歧义、非剧情段或专业合并，现有对应场说明须含来源位置、处理理由和实际落点，明确标为专业判定；保留专业复核责任，不能因此抹去明确的缺场或删句。改变获准事实须有适用的用户决定或更新后的获准原稿。

### 3.3 两个方向都要查

- 原稿到成品按场、身份、事件、出现次序追查。每到一个阶段只检查本阶段已经应交的对象。P10 不等待视频成品；P11 查场与逐镜台词；P12 查生成段及声音事件；P13 查后期句和已生成保留关系；P14 合并全范围缺口。仅声音身份无需为凑数出人物图。
- 成品到原稿保留现有引用和对白出处检查。相同发言按同场、同一身份及顺序逐次消费，不能跨场借用。同一原句拆成多个发声片段时，按明确关联的连续片段顺序拼回原句，不能把同一片段抵扣两次。多机位反应镜、后期接续、同一事件的多处引用仅计一次。
- 确定缺失或错指报 FAIL；范围不能确定、候选未判、缺少可用依据报 UNVERIFIED，指明缺少哪一段证据。授权外对象列明不适用原因，不进入本次分母。同一对象有多个下游缺口时首先报告最早责任源，并列出受影响目标。

## 4. 专业稿如何核销

### F2 · P10 对每个实际图号检查所选模板

由 visual-asset-prompt-design 的 production_templates.py 负责。总控 [registered_prompt](https://github.com/dehuadong/novel-to-drama/blob/1a59bba9f50a6347f7ce8d17d88bf1d485ec6d3f/.agents/skills/storyboard-director/scripts/production_compile.py#L353-L369)继续定位实际块，保留图号、占位和关联检查，再把该块、图号、模板 ID、模式及获准参考传给专业函数。模板编译、登记提取、阶段放行和 P14 展开读取同一判据。

1. 先从 image_target 与关联记录确定类型、模板和基础或派生模式。不能从“正文很短”反推派生。没有足够的派生依据时不享受派生豁免；模式矛盾回选型任务。独立静态特效沿用自己的可执行正文要求。
2. 用现有模板解析器读取选定模式的固定部分、顺序、条件和槽位。候选有 values 时沿用槽位校验。已登记目标只有 Markdown 时，从块内按布局的固定边界顺序核对必需部分，核可区分的必填片段、空值和未替换占位。只对模板明确固定的部分归一换行和排版空白。不能要求整段逐字等于某份历史输出，禁止倒推并保存第二份生成正文。
3. 例如[四格母版](https://github.com/dehuadong/novel-to-drama/blob/1a59bba9f50a6347f7ce8d17d88bf1d485ec6d3f/.agents/skills/visual-asset-prompt-design/references/asset-image-layout-and-purity.md#L44-L60)核四视图及顺序、棚拍、基础身份或派生继承、面部限制和排除项。缺视图要报到该图的 view。完整而自由表达的身份细节由 Agent 逐项回查，不能可靠分离的槽位列明待核。按[基础与派生分工](https://github.com/dehuadong/novel-to-drama/blob/1a59bba9f50a6347f7ce8d17d88bf1d485ec6d3f/.agents/skills/visual-asset-prompt-design/references/image-prompt-delivery.md#L59-L68)保留派生只写变更和保持项的合法路径。其他已选模板按各自布局核，不套用四格规则。
4. 实际投喂块内不得添加检查标记、槽名清单或方法引用。图2只有“林晚。”时，compile image 直接拒绝输出该块，P10 及 P14 定位同一图号。标题、图外说明或别的图有完整内容均不能抵扣。

### F3 · P13 逐句核实际朗读正文

由 audio-editing-design 的 production_audio.py 在[声音事件交接检查](https://github.com/dehuadong/novel-to-drama/blob/1a59bba9f50a6347f7ce8d17d88bf1d485ec6d3f/.agents/skills/audio-editing-design/scripts/production_audio.py#L404-L448)上增加实际朗读块核对。总控从获准工作线按 utterance.performance_locator 取同版正文，只传所需块、记录和已解析事件，专业脚本不遍历目录。

- 先确认 owner、事件、发声身份、声线、时间窗及原剧本出处。owner=post 的应朗读事件必须能唯一定位到该事件所属的独立块。生成内已有对白仅核保留关系，不要求再配音。纯环境声、音乐及无对白段不进入台词分母。
- 沿用[逐句配音规范](https://github.com/dehuadong/novel-to-drama/blob/1a59bba9f50a6347f7ce8d17d88bf1d485ec6d3f/.agents/skills/audio-editing-design/SKILL.md#L25-L30)。标准块将“朗读原文：”置于独立行首，正文至块末。只剥离该标签、格式分隔和围栏引入的末尾换行，统一 CRLF。不得吞掉标点、语气词、内部空白或重复句。多行台词保留原文换行，说明和演法写在标签前。缺少唯一边界、重复标签、块错属或正文为空分别定位。旧格式能唯一定位时读原文，歧义不得猜测。
- 将实际朗读内容与 utterance.original_text、对应 P12 事件保存的原句和获准原句逐项核对。P12 仅在声音栏留后期时窗时，从事件关联回查原句，禁止要求在视频投喂词中重复朗读原文。只比较该次发言，不能在表演说明或其他块中搜到原句就放行。说话者与声线要单独对账。可改演法，不得默改原句。失败时登记音频编译和最终执行稿均不得输出错误文本。

### F4 · 总控逐条解析真实权威源

由 storyboard-director 的 production_provenance.py 复用 production_resources.py 的安装目录解析、任务定义、资源注册、依赖和真实锚点读取。[现有头部检查](https://github.com/dehuadong/novel-to-drama/blob/1a59bba9f50a6347f7ce8d17d88bf1d485ec6d3f/.agents/skills/storyboard-director/scripts/production_provenance.py#L70-L124)保留，消除把多条引用拼成一次命中的做法。

- 每条按“责任技能 / 完整任务 ID → 资源所属技能/references/文件.md#完整锚点”解释，同时兼容现有路径后跟 §锚点的明确写法。多条分别解析，必须逐条成立。检查任务所属入口、允许的资源关系、注册路径和实际章节，不能仅查全局锚点存在。
- 引用必须能由该任务的必需资源、已命中条件、依赖或实际调用的专业任务到达。跨技能以资源所属技能及稳定锚点定位。主任务要符合当前产物职责，协作引用可跨阶段，不能只用一条无关的有效任务代替主来源。缺条件上下文时回原任务装配，不能把全部可选资源一律算作已用。
- 只检查声明与实际必用方法，不强制在头部罗列整个依赖树。方法页是否真的指导了正文，仍由各专业审查判断。引用字段留在可复制块外。报告第几条、哪一段关系失效及应回读的方法，保留合法安装路径和多来源引用。

### F5 · P14 同时核交付索引、实际审查和决定

按 [P14 专项设计](p14-quality-control-and-delivery-separation-design.md) 区分只读展开、专业质检、用户签收与总控导出。P10—P13 各自交付完整执行内容。展开指解析并核实源块，不要求再次创作或默认合册。单集核段间，完整范围加核跨集边。未要求导出时不得以没有导出件为由阻断验收。

由 ai-production-prompt-development 的 production_package.py 核文档，制作总控继续核[用户决定和登记关联](https://github.com/dehuadong/novel-to-drama/blob/1a59bba9f50a6347f7ce8d17d88bf1d485ec6d3f/.agents/skills/storyboard-director/scripts/production_validation.py#L377-L448)。直接编译交付包与最终签收分开，允许在终审前准备候选包。

- delivery.md 按[现行六节](https://github.com/dehuadong/novel-to-drama/blob/1a59bba9f50a6347f7ce8d17d88bf1d485ec6d3f/.agents/skills/ai-production-prompt-development/references/prompt-assembly-and-review.md#L155-L169)核适用单元、引用与实际源稿位置。按本单元实际展开目标逐个回读。必须区分直接交付、依赖、上下文和有据排除。只引用既有正文，不另抄一份执行稿。
- review.md 以 DLV-01 至 DLV-09 各自的标题或结构化表行定位，编号唯一。每项明示本项状态、被审对象、版本及实际位置、提取结果、机械结论、专业结论与依据、问题责任和复验结果。无问题时直说无问题，不能用一句“见记录”替代。先核每项引用是否属于该单元对应目标且可打开，再核结果与 delivery_review.items 的 criterion_id、status、evidence 所指对象及事实一致。允许不同措辞，不能以相同字串当作内容一致。
- “未执行任何审查”、仅有标题、复制九个编号、同一泛化证据串用、正文待审而登记已审均不能签收。能确认的缺项与状态冲突按机械失败处理。实质证据的质量、专业结论和矛盾叙述由 Agent 逐项复核，无法确认保留未决。不以一条否定词正则裁判整篇。
- 文本签收明确保留媒体未生成、未听审等范围。要求媒体时必须核实际证据。用户决定无法替代缺失审查，机械全绿也不能替代用户决定。包编译核实际取用的源对象和交付映射，完整 review 及签收仅在终审和接受时要求，避免形成先签收才能生成审查材料的循环。

### F6 · P11 本阶段即查正式场稿

由 storyboard-development 的 production_storyboard.py 按[逐镜主模板](https://github.com/dehuadong/novel-to-drama/blob/1a59bba9f50a6347f7ce8d17d88bf1d485ec6d3f/.agents/skills/storyboard-development/references/storyboard-and-state-templates.md#L51-L79)核场文件。总控提供同版 Markdown 和 storyboard 记录。现有通用 locator 的 block=0 到下一个同级或更高级标题为止，逐镜标题可能与场标题同级，因此必须在指定场文件中独立索引各镜，不能只读场头片段。

- 先查场号、剧情标题、导演意图与节拍、图号和主体、初始位置及白模结论、光影与声音依据。文档头、空场标题、泛称“沿用设计”均不能代替场内容。
- 以 ordered_shots 为一侧、实际文件中的镜号为另一侧，比较同场归属、唯一性、排序和缺多镜。逐镜核时间预算至剪辑十栏的顺序及实值，按现有方法查时长和对应相位。空镜、固定机位和无对白必须有合乎该镜的表达，不强加不存在的动作或台词。台词再参加 F1 逐次对照。
- Agent 复核该节拍为什么选此机位，起幅、关键变化和终幅能否讲清行为，表演和剪辑是否承接。附件按已有决定独立查，不抵扣正式分镜。单交 P11 时就要拒绝空场；P14 调同一专业判据，保留通用空节兜底。

## 5. 共用入口与脚本分工

[现有模块注册](https://github.com/dehuadong/novel-to-drama/blob/1a59bba9f50a6347f7ce8d17d88bf1d485ec6d3f/.agents/skills/storyboard-director/scripts/production_runtime.py#L11-L26)保持不变。共享定位、范围组装和结果汇总留在 storyboard-director/scripts。各阶段语义、模板和正文核对留在本技能 scripts。两种入口都使用同一组专业函数，不能把命令抄进各阶段再维护五份判据。

### 5.1 直接进入技能也须执行

统一入口记为 B，即 `<SKILLS_DIR>/storyboard-director/scripts/production.py`。以下示例使用已解析的项目配置 C、工作线 W、完整任务 ID、实际上下文和登记定位。这里列出现有专业命令。开工前和交付时还须按第 2.1 节调用建表与独立总审。

```sh
python "$B" project context --config "$C" --workline "$W"
python "$B" task "$TASK" --config "$C" --workline "$W" --context "$CTX"
python "$B" compile "$KIND" --config "$C" --workline "$W" --artifact "$A" --record "$R"
python "$B" check --config "$C" --workline "$W" --phase "$PHASE"
```

上列为时点示例，未发布候选传给相应专业函数或现有候选命令。登记后才用 artifact 与 record 回读。没有上下文参数的任务省略 --context。[P13 角色声线](https://github.com/dehuadong/novel-to-drama/blob/1a59bba9f50a6347f7ce8d17d88bf1d485ec6d3f/.agents/skills/audio-editing-design/SKILL.md#L9-L17)在 P10 身份及风格依据具备后、P11 分镜前完成。后期声音任务在 P12 交接后执行，不能要求 P12 先有全套 P13 后期稿。

| 专业入口须写明的触发点 | 局部对象和共用函数所在模块 | 完整阶段再加的检查 |
| --- | --- | --- |
| visual-asset-prompt-design / N2D-P10-T01 先做盘点，进入对应制作任务后逐图核 | image / image_target，production_templates.py | 原稿范围、全部有效图号、风格与条件白模 |
| storyboard-development / N2D-P11-T01 先定位场，N2D-P11-T05 交接前逐场核 | storyboard / storyboard，production_storyboard.py，选配面板沿用 production_preview.py | 授权场次对实际场文件、镜号、决定与附件 |
| shot-prompt-design / N2D-P12-T03 写段，N2D-P12-T05 交接 | video / generation_segment，production_video.py | UNIT 三件套、镜段覆盖、对白去向、跨段衔接 |
| audio-editing-design / N2D-P13-T01 先核发声人，N2D-P13-T02 逐句回接 | audio / utterance，production_audio.py | 全部声音事件归属、声线、音乐、剪辑、后期正文 |
| ai-production-prompt-development / N2D-P14-T01 先列范围，N2D-P14-T05 再签收 | package / delivery_manifest，production_package.py | 原稿到执行块、六节与九项、启用上游重算、签收目标 |

每个技能的 SKILL.md 在开始、制作、交接三处给出所需命令或明确执行业务步骤、必读方法和返回点。方法规则只维护在对应 references。直接请求方法或单条未登记示例，只做局部判断；独立编译允许局部预览，缺授权或无项目上下文时不能报告项目已验。单独安装阶段包而缺少总控时，明确哪些项目核对未执行。不把“运行某个模块文件后无异常”当成执行了检查。

### 5.2 哪些检查阻止哪个动作

| 动作 | 阻止条件 | 仍允许的工作 |
| --- | --- | --- |
| 读取 context 或 task | 越权、无效定位或必需资源不可读时不能据此作正式结论 | 只读查看有效范围、缺项和修正方法 |
| 编译具体登记对象 | 对象缺件、错指、模板或专业正文硬错误，不得返回可直接执行的错误块。原文依据无法确定时不宣称已核 | 可诊断和修稿。无关阶段未完成不自动否定局部检查 |
| 登记草稿 | 沿用配对、路径、作用域及记录硬约束。明确区分工中缺项与已完成声明 | 可按原有规则保存未完成工作，核销器不能阻断修稿所需读取 |
| check、交接与新签收 | 阶段已到期的硬错误、缺证据、未核或必要决定缺失不能计通过。普通更新与暂存发布调用同一重算函数 | 不改变未受影响阶段及既有授权。签收前按实际候选读，发布后从正式路径重查 |
| P14 展开和终审 | 展开调用被消费对象的专业检查，不让错误投喂块进入交付包。终审额外要求全范围、审查证据和适用决定 | 允许产生标清范围的候选供审阅。总审不能自行改上游正文或自行签收 |

总控 production_project.py 取范围和源定位，production_records.py 读配对与解析位置，production_resources.py 与 production_provenance.py 解引用，production_compile.py 调已登记对象的专业检查，production_validation.py 汇总到现有 [check](https://github.com/dehuadong/novel-to-drama/blob/1a59bba9f50a6347f7ce8d17d88bf1d485ec6d3f/.agents/skills/storyboard-director/scripts/production_validation.py#L450-L562) 与 [签收重算](https://github.com/dehuadong/novel-to-drama/blob/1a59bba9f50a6347f7ce8d17d88bf1d485ec6d3f/.agents/skills/storyboard-director/scripts/production_validation.py#L575-L589)。专业函数接收已解析的对象及必要上下文，返回定位和检查结果，不能反调全阶段 check 或通过重新编译包检查自身。以工作线、单元、阶段与具体对象去重，同一次核对只读同一份输入。

### 5.3 判据和诊断

沿用 [mechanical-gate-contract.json](https://github.com/dehuadong/novel-to-drama/blob/1a59bba9f50a6347f7ce8d17d88bf1d485ec6d3f/.agents/skills/storyboard-director/references/mechanical-gate-contract.json#L1-L16) 和现有诊断结构。以下为拟使用的判据归属，实施时同义已有代码要复用。一个失败保留一个原始责任源，向上汇总时不得丢失该对象。开发区的 F 编号不写入技能或作品。

| 问题 | 判据归属 | 诊断至少指明 |
| --- | --- | --- |
| F1 | 新增 PRODUCTION-SOURCE-COVERAGE，原有 P12-DIALOGUE-SOURCE 继续核反向出处 | 原稿行、出现次序、工作线和最早缺失阶段。未登记时不得捏造对象 ID |
| F2 | 新增 P10-IMAGE-BODY | 图号、模板、模式、块序号和缺失部分 |
| F3 | 新增 P13-UTTERANCE-BODY，记录与事件错配沿用原代码 | 事件、说话者、实际朗读块与原句位置 |
| F4 | 扩展 ARTIFACT-PROVENANCE-HEADER | 文件、来源条目、任务、路径、锚点及不匹配关系 |
| F5 | P14-DELIVERY-PACKAGE-RELEASE 负责编译覆盖，新增 P14-REVIEW-BODY 负责终审正文；原 P14_SIGNOFF 保留 | 单元、复核编号、原文件位置、记录结论和缺失或冲突事实 |
| F6 | 新增 P11-STORYBOARD-BODY | 场、镜、栏位及人读定位。用户附件决定仍独立 |

保留 gate_id、field、actual、limit、requirement_source、evidence、reason、responsible_owner、required_method。无法取得的实际值留明原因。既有 CLI 继续以错误退出 1、未核完整退出 2 表达阶段结果。沿用原有参数或读取错误约定。来源不明确、未执行和专业待判不得折算为 PASS；明确不适用的对象在判据选取时排除并列出理由，不能把一个非 PASS 结果硬塞进要求全通过的签收列表。

## 6. 回补、恢复和兼容

1. 保留原任务的工作线、单元、场镜或图号、实际文件与记录、已完成边界和失败项。由当前任务先核实是消费位置错误还是上游事实缺失。不向用户追问可由原稿和已有决定判定的问题。
2. 当前任务可修的格式、漏写、错接直接修。事实错误回责任源，先查 project affected，再按真实引用重核。F1 从未登记的对象没有可查询的引用边，必须从原稿位置及受影响场重新列出下游义务，不能用“影响列表为空”结束。
3. 仅授权、用户保留选择、改动已批准事实或既有重开规则要求时回用户。缺不可替代材料或权限时写明具体阻塞和恢复条件。按原有更新流程处理，不将核销结论当写入授权。
4. 修后重跑原失败对象和本阶段 check，再查受影响下游，返回原任务和断点。P11 横向实例用已有 horizontal-action。[专门恢复路径](https://github.com/dehuadong/novel-to-drama/blob/1a59bba9f50a6347f7ce8d17d88bf1d485ec6d3f/.agents/skills/storyboard-director/scripts/production_recovery.py#L218-L298)只用于 shot-prompt-design / N2D-P12-T03 回 storyboard-development / N2D-P11-T03 的既有情形。其他路径沿用项目当前任务、未决项和原请求定位；没有持久断点证据时须先重定位，不能声称已自动恢复。
5. 已有 Schema 2 项目不迁目录、不重编号、不补造用户决定、不自动写回历史。新旧数据均先只读诊断。现有位置能唯一解析则直接复用；缺证据在当前适用操作报告并回补。读取旧项目不等于重新签收，也不得因旧稿缺新证据而禁止打开项目修复。

## 7. 验收与实施边界

### 7.1 必跑对照

沿用[审查报告第 6 节](../audits/skill-system/P10-P14-delivery-contract-and-artifact-audit.md)的临时项目与变体，在首次建立引用前构造差异，防止摘要错误掩盖专业问题。另建一套符合真实专业要求的正例。当前精简联调样例只适合接口验证，不能把“见 REVIEW”或一句场头当作验收正例，也不能通过删除旧断言让新检查变绿。

| 验收项 | 反例及预期首次发现位置 | 正例、误伤和修复后复验 |
| --- | --- | --- |
| A1 / F1 | 原稿先增加第二场、船夫、钥匙和交接，新项目仍只交首场。context 必须列第二场，P10 清单不能报齐，P14 不能接受。另只加一句对白，P11 逐镜对照能定位缺句，P12 和 P14 能反查 | 仅授权首场不报第二场；同句两次只交一次报缺一次；同文不同人、场间重名、单元隔离、无标题外部剧本、获准合并和纯动作场分别验证。补齐后回原任务 |
| A2 / F2 | CHAR-4 只有姓名、缺一个视图、错板、挪用另一图内容，均须定位到本图；单图提取与包展开一致 | 完整基础图、合法派生、八格依赖、条件白模、独立静态特效分开验，换行变化不误伤。补本图后同路径复测 |
| A3 / F3 | 只改朗读正文、只改 original_text、同句换人、演法中有原句但朗读错误、错指另一事件均不能输出错误音频稿 | 仅改演法、跨行原句、合法重复、纯生成对白及无对白通过。恢复后实际返回原句 |
| A4 / F4 | 已知任务加虚构路径、有效路径配错锚点、无关真任务、多条混一条假引用均报具体条目 | 合法跨技能引用、条件命中、目录搬迁后按技能名解析通过。修正后确认可实际读到方法 |
| A5 / F5 | 记录齐全而正文称未审、缺一项、错单元、定位不存在、文本结论与记录冲突均不能完成终审 | 六节九项有效，文本签收保留媒体未验。待审能准备候选但不能签收。补证后重核决定适用性 |
| A6 / F6 | 只有场标题、只有场头、缺末镜、错场、缺栏或空栏时 P11 自身失败，不等待 P14 | 同级镜标题、无台词空镜、固定镜、明确不交面板仍能合法交场。补镜后核时序与下游 |
| A7 / 共用路径 | 缺授权、删除已登记文件、错工作线、声明局部预览为全量、旧样例假通过、无效恢复定位 | 同一对象比较直接技能路径、总控单对象、阶段 check、普通和暂存签收、P14 实际展开。核责任、证据、返回点及失败无越权写入 |
| A8 / 建项与预算 | 首集混入全片、锁被覆写、授权冲突、段上限缺失、心算或切批漏计必读方法 | 七节齐备，同锁跨集复用，真实估算可重算，边界改变及时重核，未知项留明示缺口 |
| A9 / 集档与索引 | 缺集、重复集、跨线误引、变体后补仍沿用旧结果、断写、覆盖手工依据 | 首集和续集分存，按生效范围复查，未受影响集不动，重建索引不丢历史，旧稿只读导入预览 |
| A10 / 独立总审 | 已勾但缺实物、必读未装配、未执行误判成功、局部冒全片、导出断链或含内部表 | 无导出请求不写包，按需导出须离线复核。复跑初始化无重复，直接、总控和独立检查同判。检查只读与获准写入、三种退出码、跨集对差、失败修复回原任务及离线导出 |

### 7.2 依赖与变更范围

- **先验证 A8—A10 的两集闭环。** 包括首集立项、续集复用、漏交、回补、独立总审和交付。原 [#956](https://github.com/dehuadong/novel-to-drama/issues/956) 已获原范围授权，因设计修订暂停，不据此扩大实施。**A1 提供原稿侧判据。** 从[资产提取任务](https://github.com/dehuadong/novel-to-drama/blob/1a59bba9f50a6347f7ce8d17d88bf1d485ec6d3f/.agents/skills/visual-asset-prompt-design/SKILL.md#L22-L29)、[正式契约](https://github.com/dehuadong/novel-to-drama/blob/1a59bba9f50a6347f7ce8d17d88bf1d485ec6d3f/.agents/skills/storyboard-director/references/p0-production-contract.md#L53-L91)与[P14 范围反查](https://github.com/dehuadong/novel-to-drama/blob/1a59bba9f50a6347f7ce8d17d88bf1d485ec6d3f/.agents/skills/ai-production-prompt-development/references/prompt-assembly-and-review.md#L35-L51)打通一个完整场及单句遗漏的最小案例。先让源侧集合可见，再验证缺项、合理排除与回补。不能先从交付包生成应交名单。
- **各阶段按职责处理。** A2、A3、A4 复用同一定位和诊断约定，业务判据相互独立。A6 接 A1 的场和发言定位。A5 消费前述结果，A7 贯穿验收。此处只说明技术依赖，不预设多批工单或合并顺序。
- **文件边界。** 共享调整包括第 2.1 节的脚本、控制文件与索引，以及第 5 节所列总控脚本、现有命令说明、正式契约、任务资源和门禁登记。专业调整限表中对应模块、技能入口和第 4 节方法页。文档、装配和运行时判据同批校准。新增位置字段只用于 F1 歧义定位；其余优先复用已有数据。新增交付目录及第 2.1 节命令，无新增外部服务或运行时安装要求。
- **测试落点。** A8—A10 增加独立契约、预算和跨集恢复测试，并纳入总审自测。A1、A5、A7 以 test_i03_end_to_end.py、test_multi_episode_layout_717.py、test_n2d_package.py 及 test_production_acceptance_gates_728.py 为主。A2 复用 test_n2d_templates.py、test_p12_deliverable_contract.py。A3 复用 test_n2d_audio.py 和全链测试。A4 复用 test_artifact_header_gate_740.py。A6 复用 test_production_layout_v2.py 与全链场稿。登记变动由 test_production_gate_registry_728.py 及对应资源引用测试覆盖。
- **完成条件。** 每项均提供失败前后同一输入范围、实际文件定位、诊断、真实输出与原任务恢复证据。用同一组正反例比对直接与总控调用，要求同责任、同对象、同失败原因；允许返回范围不同，不允许把未查项计为通过。全量测试与仓库结构、锚点、安装隔离验证通过。检查实际专业正例及未评范围，不用单测数量或 CI 代替专业判断。设计确认与实施授权分开。

## 实施工单与专业验收

[专项审查 #995](https://github.com/dehuadong/novel-to-drama/issues/995) · [老李漫剧固定版本与任务](../research/production-stage-method-equivalence.md#method-origin) · [举证方法](../standards/skill-gate-method-collaboration.md#method-proof)

以下条目与上文范围共同使用。原文链接供查证方法来源，本仓取舍和用户决定限定实施边界。每项均从实际消费处反查，保留原有验收项。

<a id="case-961"></a>

### [#961](https://github.com/dehuadong/novel-to-drama/issues/961) E01/E02/E13 · A7–A10

对标 [交付复盘](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/references/delivery-pitfalls.md#L11-L27)、[同源导出](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/project_bundle.py)。保留从交付件反查，按本仓授权集目核应交，导出受用户请求控制。

两集授权只交首集时，总审应点出缺集，不能从目录反推完成。补集再核跨集变体及入口，复跑不改首集。未要求导出可收口，显式导出时从离线包打开引用，断链保护旧包。

<a id="case-956"></a>

### [#956](https://github.com/dehuadong/novel-to-drama/issues/956) E01/E02 · F1

对标 [开工锁](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/check_locks.py)、[预算切片](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/slice_context.py)。保留开工范围锁，以获准原稿反查，不从已登记项推算分母。仅定位已有验收。

从授权场次和原句反查各阶段实际落点。删除整场及其全部引用，阶段首次到期仍须发现，局部预览不能抵全量。补场补句后复查原对象和下游，回到中断的签收。

<a id="case-962"></a>

### [#962](https://github.com/dehuadong/novel-to-drama/issues/962) E01–E13 · F4

对标 [契约条目](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/audit_contract.py#L62-L112)。参考契约逐项核销。本仓另核安装包实际章节、触发与消费。

从条件命中的任务追到实读章节及成果使用处。混入同包真实但无关的任务也要指出具体条目。回装配修复后换安装目录重读，合法跨包调用仍可用。

<a id="case-963"></a>

### [#963](https://github.com/dehuadong/novel-to-drama/issues/963) E04–E07 · F2

对标 [三清单](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-asset-engine/references/three-list-extraction.md)、[按形态选板](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-asset-engine/SKILL.md#L42-L102)、[结构判据](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/check_asset_blocks.py)。保留按形态选板，以图号对应的实际出图块核内容，允许等义排版。

取四格身份母版与派生图，逐视图核可辨特征及继承依据，供分镜认人。只写姓名或借别图补视图均失败。回该图补齐后复核派生引用，合法换行仍通过。

<a id="case-964"></a>

### [#964](https://github.com/dehuadong/novel-to-drama/issues/964) E03/E08 · F6

对标 [节拍六列](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-decision-engine/references/emotion-anchor-table.md)、[表演和对白](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-storyboard-engine/references/shot-economy-and-acting.md)。保留逐拍意图和反应，以本仓十栏场稿和横向回传落实。

按实际场次从首镜读到末镜，核台词、可见反应及横向建议的落点，交段计划。删末镜或仅留标题应失败，固定空镜无对白仍合法。补回原镜重读，不扩大附件豁免。

<a id="case-965"></a>

### [#965](https://github.com/dehuadong/novel-to-drama/issues/965) E12 · F3

对标 [声音模板](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-qc-engine/references/sound-design-template.md)、[连续性和质检](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-qc-engine/SKILL.md#L62-L87)。保留声源与表演时窗，朗读按每次发言对原句，演法文字不充当朗读。

同一句由两人先后说，按事件逐条对发声人、原句和实际朗读块，交声音复核。只在演法中保留原句须失败。回正确事件补正文再核声桥，纯生成对白不强造后期块。

<a id="case-966"></a>

### [#966](https://github.com/dehuadong/novel-to-drama/issues/966) E13 · F5

对标 [操作卡](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-qc-engine/references/machine-check-manual.md#L293)、[投喂检查器](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/validate_prompt.py)、[验收表](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-qc-engine/references/stage-acceptance-table.md#L34-L42)。保留从交付实物反查，按本仓两集、九项审查及有效用户决定收口。

从两集六节导航打开实际源块，核三条边及同版决定。记录已审而正文未审、错集、过期决定均退源。补证复核普通与暂存路径，分别验证未请求导出和获准离线包，真实自然语言两组未跑须列未评。
