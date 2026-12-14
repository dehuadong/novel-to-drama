# I11-06：P0—P14专业规则跨层一致性审查（D5）

> **当前有效决定（2026-12-14，Issue #513）：** 用户明确确认 Seedance 2.5 文本字符上限为15000；不得关联无关平台参数。下文是历史审查时的记录/判断，关于撤销该上限或认定该值未确认的建议已被此决定取代；当前能力配置与回归以 #513 的验收为准。


- 批次：I11-06
- 父工单：[#244](https://github.com/dehuadong/novel-to-drama/issues/244)
- 子工单：[#463](https://github.com/dehuadong/novel-to-drama/issues/463)
- 审查分支：`audit/i11-06-d5-professional-rule-consistency`
- 审查基线：I11-05合并提交 `a9c080e6e1e140bd741c9dd22ae1a7820dafaeba`
- 审查维度：D5 专业规则一致性
- 状态：`reviewed_static_partial`
- 审查方式：当前分支源码、任务/资源注册、模板、适配器、测试及既有审查证据静态交叉核对
- 本批未修改任何技能执行规则、任务定义、资源注册、模板、风格库、适配器、配置、机械脚本、测试行为或作品内容；未运行测试、CLI、CI或真实模型/媒体。

## 1. 审查结论

P0—P14已确认的主要专业职责和跨阶段边界总体一致。本轮未发现需要推翻阶段/专业包设计的新冲突。P10四格身份母版/八格补充细节板的历史问题在当前技能、任务编译器、fixture及测试中已形成闭环；P11写实/武侠/玄幻按实际机制分流且允许混合场景协作；P12七段式唯一正文、生成段与剪辑边界分离；P13声音Cue保持可选；P14复用上游专业事实源，这些规则在抽查的跨层实现中一致。

**本批确认的D5实质问题只有一项：Seedance 2.5提示词字符上限仍把无关平台的15,000字符预算写成Seedance硬上限，并由视频编译器强制拒绝。** 这与P12-M01“未确认参数留空并标记待核实”的规则相冲突。沿用既有 `AUD-D5-005`，不新建重复问题ID。

HappyWan的25,000字符值须与Seedance问题分开判读：当前资源登记明确注明该值来自用户于2026-12-09提供的模型参数速览、尚未独立核验；用户提供的参数是本项目已给定的设计输入，不应误写成平台官方独立核验结论。本批不否定该用户输入，也不扩大审查到HappyWan时长或参考数量。其证据状态应如实标注为“用户提供、未独立核验”。

## 2. 审查依据及范围

已完整读取：
- `AGENTS.md`：技能开发/作品创作分流、Issue/设计/PR职责、每批开始与合并两次确认、用户授权后连续执行本批。
- `docs/standards/skill-system-comprehensive-audit-framework.md` §D5。
- `docs/audits/skill-system/issue-register.md`、`P0-P14-routing-and-rule-matrix.md`、P0—P4及P5—P9阶段审查、D10—D15专项审查、I11-02至I11-05报告。
- P0—P14十七个正式技能入口及本轮涉及的完整专业资源；P10资产版式/风格转译、P11七个横向专业包与共享状态/动作契约、P12模型能力/生成段/七段式模板/质量审查、P13声音与Cue、P14制作总审。
- `task-definitions.json`、`resource-registry.json`、`n2d_resources.py`、`n2d_video.py`、`n2d_audio.py`、`n2d_package.py`、对应测试和fixture。

本轮是D5规则语义核对，不替代D4资源装配、D6事实源职责或D7测试断言全量审查。发现跨维度证据时仅引用既有登记，不顺手整改。

## 3. 专业规则追踪矩阵

| ID | 规则与权威依据 | 技能正文/专业事实源 | 任务、模板与配置 | 机械实现/测试 | D5结论 |
|---|---|---|---|---|---|
| R01 | 剧本线与制作线可独立启用；用户可直接提供剧本进入P10；不要求P9 accepted。依据：用户已确认的两部分流程、总控SKILL及workflow-anchors | `ancient-text-to-drama/SKILL.md`“阶段调用路由”；P10入口及P14入口 | P0初始化与production配置分开；P10入口以实际剧本路径、版本、范围和授权为准 | 配置/任务资源机制分别处理P0与P10；不把P1—P9强制作为P10前置 | **一致**。没有把完整P0—P14链误作强制串行门槛 |
| R02 | P1只形成正确、完整、可读的正文；P2读取已验收P1正文做全书研究，不重建P1；P3识别故事边界，P4建立完整档案 | `original-work-research/SKILL.md` P1/P2；`story-mining/SKILL.md` P3/P4 | P1—P9采用Markdown任务锚点，不能因未进入结构化JSON任务表就判为规则缺失 | workflow-anchors提供阶段与任务范围；本轮未对所有P1—P9锚点执行行为测试 | **一致**。既有P1/P2和P3/P4职责未见反向冲突 |
| R03 | P5只分析改编价值/边界，不代替用户决策；P6记录用户选择与授权；P7—P9开展大纲、结构、剧本创作与定稿 | `drama-adaptation-development/SKILL.md` T00—T07；`ai-screenplay-development/SKILL.md` P7—P9 | 总控P6交接与P7/P8/P9入口保持独立 | 现有路由矩阵覆盖相关阶段，但真实模型路由盲测仍由AUD-D3-001跟踪 | **一致**。本轮不把D3覆盖不足误报为D5语义冲突 |
| R04 | 人物身份母版默认四格；八格只按需追加，不能替代四格，且必须引用已有或明确规划的四格身份母版 | `visual-asset-prompt-design/SKILL.md` T03/T05；`asset-image-layout-and-purity.md` M03；`style-library/translation.md` | T03/T05在选择char-8时要求`identity_master_state=existing/planned`；planned条件装配四格模板 | `scripts/n2d_resources.py` L206—208显式拒绝char-8缺少身份母版状态；`tests/test_p10_resources.py` L73—80验证缺失状态拒绝及existing/planned；`test_n2d_resources.py` L542—557核对计划/已有母版装配；CHAR-8 fixture引用CHAR-4且状态为planned | **一致，历史AUD-D5-001维持resolved**。单次只编译一个图像目标不等于四格/八格互斥；CHAR-8补充板仍保留四格母版依赖 |
| R05 | P10按对象选择人物、场景、道具、静态特效、白模及衍生方法；模板骨架只用于内部组织，不得原样作为投喂文本 | P10 T01—T05；M03/M04/M05/M06/M07/M08/M09/M10及唯一图像模板 | task-definitions按对象和交付条件选择资源；风格卡候选槽按适用性转译，不是固定必选参数 | 资源装配测试覆盖对象选择与部分负例；D4/D7遗留装配/集成问题仍按原ID管理 | **专业规则一致**。不将既有资源装配缺口重新登记为D5 |
| R06 | 风格卡仅提供候选技法；用户已选风格优先，媒介/时代/身份/剧情等事实不可被候选覆盖；不要求每槽都采用 | `style-library/fit-and-selection.md`、`translation.md`；P10/P11/P12/P14各自规定阶段转译位置 | style_ref、style_translation及inherited_style为图外证据；P10固定模板的格位/背景/照明约束优先于风格构图候选 | 风格提取与记录匹配只证明字段/证据匹配，不证明专业质量；多卡多对象转译测试范围仍属D7 | **一致**。候选参数、示例和作者名均未被定义为固定画面要求 |
| R07 | P11纵向负责导演协调、整场节拍、主分镜/状态与交接；ACT/CAM/BLOCK/EDIT/REAL/MARTIAL/FANTASY是七个横向专业入口 | 总控SKILL“P11横向专业调用”；P11协调技能与七个专项SKILL | P11 T01—T05纵向任务与各专业包独立入口并存 | I11-02/I11-03对能力与纵向流程的既有审查未发现需推翻的规则；本轮复核对应技能边界 | **一致**。横向专业入口不是新增纵向阶段，专业包不能替代整场导演协调 |
| R08 | REAL=普通写实身体运动；MARTIAL=物理武侠身法/兵器；FANTASY=法术、法宝及超自然机制；混合场景可按真实机制协作，不因题材标签强制互斥 | 三个专业SKILL的“机制分流”及各自必读条件；P12-M08 CHECK-ACTION | P11条件键允许多项同时成立；P12质量审查明确不强制R1/R2/R3互斥 | 相关任务条件/路由fixture按对象分流；本轮未执行真实模型盲测 | **一致**。不存在“全场只能选一个动作包”的现行规则 |
| R09 | P10提供静态身份/外观/空间/道具事实；P11设计动态站位、表演、动作、镜头投影和世界状态；摄影投影不等于世界状态 | P10 M03/M04/M05/M06；P11 world-state-contract、ACT/CAM/BLOCK及动作包 | P11 M07作为动态状态事实源；P11模块共享模板按任务条件调用 | 结构校验器只能验证显式字段/引用，不能推断空间、表演或动作的专业正确性；既有D4/D7问题不并入D5 | **一致**。静态资产与动态设计责任边界清楚 |
| R10 | P12允许一个生成段包含单镜、多镜或镜内相位；生成段边界、面板边界不自动成为剪辑点；各时间域独立 | P12 T01/T03；M02生成段规划、M05唯一七段式、M06状态/剪辑边界 | segment映射源场/节拍/镜/相位；唯一视频正文模板七段固定 | `n2d_video.py`验证结构/容量；`test_n2d_video.py`覆盖多镜段、时间和七段式结构；不能证明实际视频效果 | **一致**。不再存在“一镜一提示词”强制规则 |
| R11 | 模型能力字段未确认时留空并标记待核实；不得把第三方平台参数移植为目标模型硬上限 | P12 M01能力配置与M02预算规则；P12 T01/T04；P14 T04复用P12规则 | registry的Seedance记录把`max_text_characters=15000`写为数值，source_note却明确称该数值采用无关平台参数作为设计预算，并不代表Seedance限制 | `n2d_resources.model_capability`返回该数值；`n2d_video.compile_video` L400—405对非空字符上限强制拒绝；`tests/test_n2d_video.py` L81—93将Seedance 15,000及超出1字符断言为`MODEL_TEXT_LIMIT_EXCEEDED` | **不一致，AUD-D5-005/AUD-D7-029继续confirmed/S1**。Seedance专属文本上限没有已登记的模型专属证据，却进入硬性拒绝链。不得猜测替代值 |
| R12 | HappyWan文本容量为用户提供的模型参数速览值；需与官方独立核验状态分开表达 | 用户于2026-12-09提供的HappyWan参数速览；P12 M01要求记录能力依据和核验状态 | registry记录25,000，`evidence_url=null`、`verified_on=null`，source_note明确“用户提供、尚未独立核验” | 同一编译器和测试对25,000执行硬上限 | **来源状态清楚，但不能称为独立平台核验**。本项目可将用户明确提供的参数作为用户指定的设计输入；报告、registry元数据应持续保留其用户来源/未独立核验身份。本批不改数值，不扩展到时长或参考数量 |
| R13 | P12负责生成段内对白/动作声/环境声同步；P13负责独立配音、音乐、跨段混音与后期声桥；正式对白仍以剧本为准 | P12 M05/M07；P13 T01—T04、M01—M04 | P13 T04按需引用P12-M07；P13 Cue补充/替代P12音乐须带来源引用和批准依据 | 音频编译/项目索引与P14终审有独立校验；Cue级结构化覆盖历史问题按AUD-D7-017追踪 | **职责语义一致**。本轮不把跨阶段资源是否装配归入D5 |
| R14 | BGM Cue Sheet是P13-M03可选模板；简单单段音乐意图可直接文字描述，不为填表而建Cue；无Cue时不要求空记录 | `voice-sound-music-editing.md` M03明确可选；P13 T03/T04明确条件字段 | task-definitions以bgm_cue_sheet/music_search/original_music_prompt等显式判断决定装配 | 测试对false/true分支有装配断言；实际Cue记录/证据边界按既有D7问题追踪 | **一致**。结构化Cue能力不能反过来将Cue Sheet强制化 |
| R15 | P14负责制作域全量覆盖、连续性、引用展开、冲突诊断和交付；发现上游专业源错误须回P10/P11/P12/P13修复 | P14 T01—T05/M01—M05；总控SKILL明确全局统筹由ancient-text-to-drama承担 | P14复用P12-M05/M08及上游引用，不建立第二份专业事实源 | package编译只证明结构、来源引用与版本等机械契约，不证明语义质量或真实媒体就绪 | **一致**。P14不是P10—P13的替代执行技能 |

## 4. 已有D5问题复核

| 问题 | 原状态 | 本批复核 | 处理 |
|---|---|---|---|
| AUD-D5-001 四格/八格身份母版依赖 | resolved | 当前P10 T03/T05正文要求char-8必须声明existing/planned；机械任务函数有明确缺失拒绝；测试覆盖缺失负例及两种状态；fixture已引用CHAR-4 | 保持resolved，不重开 |
| AUD-D5-002 P11—P14专业规则交叉审查 | not_an_issue | I11-02至I11-05及D11—D15报告补足对应能力/流程/路由/装配检查；当前未发现新的正文语义冲突 | 保持not_an_issue；装配/测试问题仍由D4/D7各自ID追踪 |
| AUD-D5-003 旧P1来源登记要求 | not_an_issue | 当前P1明确不建立来源登记/版本档案；旧核验器已退役，不得带回新版P1 | 保持not_an_issue |
| AUD-D5-004 旧CLI参数别名 | resolved | 当前历史登记显示PR #188已删除旧参数别名并补充负例；不属于当前专业方法冲突 | 保持resolved |
| AUD-D5-005 Seedance/HappyWan文本容量 | confirmed/S1 | Seedance 15,000仍是无关平台来源设计预算并被强制执行；HappyWan 25,000明确来自用户参数输入但尚未独立核验 | 保持confirmed/S1；将问题描述精确收窄为Seedance错误硬上限，并澄清HappyWan证据等级 |
| AUD-D7-029 测试反向固化容量 | confirmed/S1 | `test_model_text_character_boundary`仍把Seedance 15,000作为硬边界；HappyWan 25,000属于用户提供参数而非独立官方验证 | 保持confirmed/S1；与AUD-D5-005同根因，不新增ID |

## 5. 冲突证据：Seedance 2.5文本容量上限

### 5.1 权威规则

`N2D-P12-M01`“能力配置”要求读取`max_text_characters`；能力依据及核验日期随配置维护；**未确认的参数留空并标记待核实**。P12 T01也要求记录能力依据及待确认项。P14 T04复用P12模型能力记录，不应自行创造第二套上限。

### 5.2 当前注册值及来源声明

文件：`.agents/skills/ancient-text-to-drama/references/resource-registry.json`，L1664—1683。

Seedance 2.5登记：
- `max_text_characters: 15000`
- `verified_on: 2026-12-06`
- `source_note`明确：字符上限15,000采用此前核查的无关平台参数作为当前设计预算，不代表所有平台统一限制。

该source_note没有提供Seedance专属文本容量依据，且自述为无关平台参数。把这一值写入Seedance的模型能力字段，已经与M01“未确认参数留空”的规则冲突。

### 5.3 强制执行链

- `scripts/n2d_resources.py` L163—187从registry返回模型能力。
- `scripts/n2d_video.py` L400—405读取`max_text_characters`，只要字段非空且正文长度超出，就抛出`MODEL_TEXT_LIMIT_EXCEEDED`。
- `tests/test_n2d_video.py` L81—93验证Seedance 15,000字符通过、15,001字符拒绝。

因此，这不是一个未参与执行的注释预算：第三方API数值已成为Seedance提示词编译器的强制硬上限。其影响是可能错误拒绝合法的Seedance提示词。

### 5.4 结论与整改边界

沿用`AUD-D5-005`及`AUD-D7-029`。后续整改应以Seedance专属、可追溯的官方或可靠模型证据为依据；在证据取得前，不得猜测其他数值，也不得把15,000继续标成已核验的Seedance限制。应由独立整改Issue决定如何处理registry字段、编译器对未知值的行为和对应边界测试。本批不修改这些文件。

### 5.5 HappyWan证据区分

registry L1686—1703记录HappyWan `max_text_characters=25000`，同时明确：
- `evidence_url=null`
- `verified_on=null`
- `source_note`为用户提供的2026-12-09参数速览，尚未独立核验。

这与Seedance的无关平台参数移植不是同一种证据情形。25,000是用户提供的项目参数输入，不能在报告中表述为已独立核验的官方平台上限；也不能因未独立核验就擅自抹去用户提供的约束。本批保留该来源区分，不处理HappyWan时长、参考数量或其他模型字段。

## 6. D5总体判断与跨维度边界

1. P0—P14各阶段的专业职责、事实源和回退边界总体一致；当前证据未显示需要重新设计P0—P14架构。
2. P10四格/八格依赖已在当前机械实现和测试中落实；历史D5-001不应被旧报告中的过期描述重新打开。
3. P11动作机制按实际事件/镜头机制分流，允许多包协作；不按作品题材、角色服饰或风格名称机械互斥。
4. P12七段式唯一模板、生成段时间域与剪辑点区分，以及P12/P13声音事实边界一致。
5. P13 Cue Sheet保持可选；机械记录能力不能改变“未采用Cue时不创建空记录”的规则。
6. P14复用上游事实源；结构化package成功不等于专业内容审查、用户验收或真实媒体验证通过。
7. `AUD-D4-003`等资源装配问题、`AUD-D7-017`等测试/结构覆盖问题仍归其原维度；本批不把这些问题改写成D5专业语义冲突。
8. 本报告只核对抽样及既有重点高影响规则，不声称逐条审阅了所有风格卡、所有测试断言或真实模型行为。

## 7. 验证范围与限制

| 验证类型 | 本批结果 |
|---|---|
| 正式技能正文、关键专业资源静态读取 | 已完成本批选定范围 |
| 任务定义/资源注册/模型配置静态核对 | 已完成相关范围 |
| 机械脚本源码追踪 | 已完成相关执行路径静态核对 |
| 测试与fixture断言核对 | 已检查相关P10/P12测试与fixture；未执行 |
| Python单元测试/脚本CLI | 未运行 |
| GitHub Actions CI | 未触发/未运行 |
| Seedance/HappyWan真实平台模型测试 | 未执行 |
| 生图/视频/音频真实媒体验证 | 未执行 |

本报告结论为`reviewed_static_partial`，不代表P0—P14七维总验收完成，也不代表实际模型或媒体效果通过。

## 8. 本批交付

- 本报告：`docs/audits/skill-system/I11-06-professional-rule-consistency-review.md`
- 问题登记：更新既有`AUD-D5-005`与`AUD-D7-029`证据表述，明确Seedance与HappyWan的来源差异；不新增同根因ID。
- 索引：在审查README登记I11-06报告。
- 本批没有修改任何执行代码或作品产物。

**本批结论：D5静态审查完成；唯一确认的专业规则不一致是Seedance 2.5的15,000字符上限来源错误却被机械硬执行。等待独立PR审查及用户确认合并。**
