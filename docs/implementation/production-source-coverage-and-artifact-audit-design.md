# P10—P14 全流程交付契约与产物核销整改设计

[设计工单 #954](https://github.com/dehuadong/novel-to-drama/issues/954) · [阶段执行与核销研究](../research/manju-laoli-delivery-contract-and-stage-audit.md) · [F1—F6 复现实验](../audits/skill-system/P10-P14-delivery-contract-and-artifact-audit.md)

## 1. 目标与边界

**每次做完整交付，都要能从获准剧本找到成品，也能从实际交给制作人员的每一块正文回到剧本、专业方法和对应记录。** 全片只有第一场成品时，先指出缺第二场。图号齐备而出图块只写姓名时，指出缺哪幅图的哪些内容。朗读句与登记原句不同时，把问题定位到实际可复制块。

采用三项做法。开工列出应交对象，制作时按实际选用的方法逐对象完成，交付前打开真实文件核销。复用[正式文件与记录契约](https://github.com/dehuadong/novel-to-drama/blob/1a59bba9f50a6347f7ce8d17d88bf1d485ec6d3f/.agents/skills/storyboard-director/references/p0-production-contract.md#L53-L96)、[脚本归属设计](production-script-ownership-and-execution-design.md)和[用户决定与机械检查规则](production-gates-and-decision-rights-design.md)。范围限定为 F1—F6。

- 制作总控继续独立接收用户指定的剧本。P0-B 负责建项、范围及决定。导演意图、情绪转折、动作、选镜理由与对应镜头在 P11 现有场头、节拍和逐镜栏落实。无需外部编号、机位配额、独立情绪表或剧本开发状态。
- 不增加工作流引擎、永久核销表、交付目录、版本库、签收凭据、第二套用户决定或独立总审命令。保留原有只读输入、真实登记、授权、重开和发布规则。用户未要求的媒体制作不进入文本签收。
- 人读稿提供专业正文，配对 JSON 提供对象、关系和定位。Agent 必须读两者。机械检查只确认可证事实。专业取舍由责任技能对照原文判断。用户保留范围、授权、规格、可选交付和最终签收决定。

## 2. 最小执行流程

| 时点 | 责任与必做动作 | 允许得出的结论 |
| --- | --- | --- |
| 开工或恢复 | 直接进入阶段和由总控分发，都先核当前项目、工作线、任务、启用阶段、授权和指定剧本范围。运行 project context，先读原稿侧应交内容，再看已有登记 | 知道本轮要做哪些对象，已具备什么，哪些尚未核实 |
| 开始每项专业工作 | task 装配必读和实际命中的条件方法，完整读取正文。资源被截断时用 resource 定点重取。按方法回填现有产物，不把方法说明粘进投喂块 | 能指出该对象采用的任务、资源、模板和例外依据 |
| 每完成一个对象 | 调本阶段专业函数核候选块，回读同一对象的正文与记录。修错后重跑原检查 | 只说明被查对象及具体检查项 |
| 阶段提交 | 以真实文件重建应交与实交差异。check 复核工作线、上游与本阶段。候选发布和正式验收共用判据 | 只对已启用且本阶段应到期的内容判定，拒绝缺项或未核项目冒充通过 |
| 最终交付 | P14 重新从获准范围出发，核各单元真实交付文件、源稿、执行块、专业审查和用户决定 | 文本、媒体分别说明。编译成功、清单有勾或已有状态都不能单独宣布完成 |

**示例。** 工作线授权全稿，第二场出现船夫，接过林晚的铜钥匙并说“明早开船。”。从开工起按下表追踪。此表是示意，结果由现有命令按需生成，不写新的项目文件。

| 依据 | 在什么阶段核什么 | 首个缺口如何处理 |
| --- | --- | --- |
| 第二场场头及正文 | P10 确认所属单元与场景、人物、道具，P11 核正式场文件和镜号 | 清单无第二场先回 P10。已有场但缺分镜回 P11 |
| 船夫、铜钥匙 | P10 核新建或复用目标、固定图号和实际出图块。P11 核入镜身份及交物前后持有关系 | 已有同一钥匙可复用。漏列角色或错用道具要指出原稿位置 |
| 交接动作 | P11 核哪一拍交付、双方手位及状态变化。P12 核镜头、生成段、接线和预演是否承接 | 专业判断动作是否讲清。能定位到状态事件时核对象和顺序 |
| 船夫该次发言 | P10 识别说话身份，P11 落镜，P12 登记发声事件与归属，P13 按归属核保留或实际后期朗读块，P14 从原句反查 | 报缺该次发言，不能用同句的另一次出现补位 |

## 3. F1 的开工范围与反向核销

### 3.1 应交集合先于成品

[现有 project context](https://github.com/dehuadong/novel-to-drama/blob/1a59bba9f50a6347f7ce8d17d88bf1d485ec6d3f/.agents/skills/storyboard-director/scripts/production_project.py#L182-L187)保留 script、records、diagnostics 和 coverage。在原 coverage 下新增只读 source 字段；不新增命令。总控先用现有 read_script 读取授权输入，再独立构造原稿视图，最后才把登记项作为实交侧加入。即使 records 为空也应列出原稿内容。已有登记损坏时保留明确错误，原稿可读时仍给出独立范围诊断，不把读取失败当成无任务。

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

统一入口记为 B，即 `<SKILLS_DIR>/storyboard-director/scripts/production.py`。以下示例使用已解析的项目配置 C、工作线 W、完整任务 ID、实际上下文和登记定位。只用现有命令。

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

### 7.2 依赖与变更范围

- **优先验证 A1。** 从[资产提取任务](https://github.com/dehuadong/novel-to-drama/blob/1a59bba9f50a6347f7ce8d17d88bf1d485ec6d3f/.agents/skills/visual-asset-prompt-design/SKILL.md#L22-L29)、[正式契约](https://github.com/dehuadong/novel-to-drama/blob/1a59bba9f50a6347f7ce8d17d88bf1d485ec6d3f/.agents/skills/storyboard-director/references/p0-production-contract.md#L53-L91)与[P14 范围反查](https://github.com/dehuadong/novel-to-drama/blob/1a59bba9f50a6347f7ce8d17d88bf1d485ec6d3f/.agents/skills/ai-production-prompt-development/references/prompt-assembly-and-review.md#L35-L51)打通一个完整场及单句遗漏的最小案例。先让源侧集合可见，再验证缺项、合理排除与回补。不能先从交付包生成应交名单。
- **各阶段按职责处理。** A2、A3、A4 复用同一定位和诊断约定，业务判据相互独立。A6 接 A1 的场和发言定位。A5 消费前述结果，A7 贯穿验收。此处只说明技术依赖，不预设多批工单或合并顺序。
- **文件边界。** 共享调整限第 5 节所列总控脚本、现有命令说明、正式契约、任务资源和门禁登记。专业调整限表中对应模块、技能入口和第 4 节方法页。文档、装配和运行时判据同批校准。新增位置字段只用于 F1 歧义定位；其余优先复用已有数据。无新增生产目录、外部服务或运行时安装要求。
- **测试落点。** A1、A5、A7 以 test_i03_end_to_end.py、test_multi_episode_layout_717.py、test_n2d_package.py 及 test_production_acceptance_gates_728.py 为主。A2 复用 test_n2d_templates.py、test_p12_deliverable_contract.py。A3 复用 test_n2d_audio.py 和全链测试。A4 复用 test_artifact_header_gate_740.py。A6 复用 test_production_layout_v2.py 与全链场稿。登记变动由 test_production_gate_registry_728.py 及对应资源引用测试覆盖。
- **完成条件。** 每项均提供失败前后同一输入范围、实际文件定位、诊断、真实输出与原任务恢复证据。用同一组正反例比对直接与总控调用，要求同责任、同对象、同失败原因；允许返回范围不同，不允许把未查项计为通过。全量测试与仓库结构、锚点、安装隔离验证通过。检查实际专业正例及未评范围，不用单测数量或 CI 代替专业判断。设计确认与实施授权分开。
