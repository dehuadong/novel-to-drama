# I02 正式实施交接
<!-- N2D-HANDOFF-I02 -->

## 当前唯一实施入口（2026-12-06）
PR74已合并（325589f8ece98152b0254142ed9a6b6decd7f7f5）。PR75仍开放、draft，分支 implementation/i02-shared-style-p10。最新工程基线 8f6f7a9dd3f63778ab1ae4488b851b338a15bd65，Actions 47664035349 completed/success。交接提交后重新核实实际head及CI，不预判合并。下一任务 I02-E3 最终验收，不重做A–E2，不扩大研究。

## 必读与边界
根 AGENTS.md、R06-integrated-implementation-plan.md v0.3、R06-A-project-initialization-design.md、shared-style-library-implementation-design.md、P10-asset-design-research.md、I02-style-candidate-review.md。按具体问题读其他研究，不重复遍历参考仓库。P0公共初始化决定实际目录与文件名；P1–9与P10–14独立，后者接受实际剧本、范围、制作规格及授权，不强制P9或00-project。前端多来源、多题材、多模式扩展暂停。当前最终交付提示词，计划素材占位合法，不要求真实媒体，不修改projects/。技能开发测试可用CI，创作阶段不引入CI门禁。正式技能不写第三方参考仓库名。每批实际修改、测试、提交、读回；不直接main，不自动合并。

## 研究成果驱动实施与验收（用户确认）
遵守根 AGENTS.md §6.1。E3及I03–I06均先读取对应专项研究正文及已确认适配决定，以正文逐项落实和验收，不以综合方案或交接摘要替代。对照研究正文、正式技能及实际调用结果，检查具体方法、参数、完整模板、示例、条件和例外是否完整采纳；遗漏或不合理删减直接补齐并复验。共享规则须验证实际提取完整。原研究不足才针对性核对参考原资源；重复措辞本身不是缺陷。工程测试不能替代专业验收。此前分批初审不等于已完成逐项迁移验收；不重做已核实成果，不新增重复台账。

## 已实施成果
- A：74张独立JSON卡（01–76排除67/70），11槽814项，14 researched_full_card、60 original_candidate；schema、派生catalog、fit-rules及校验/重建脚本。
- B：list/search/filter/get/recommend/extract，媒介筛选、显式选择、同作者推荐去重、47分支及28/68混合职责、阶段槽位、版本与风险条件；不把推荐分数当专业质量。
- C：P10 M03唯一九套模板、M01–09专业模块、M07文字参考契约、风格选型与转译。四格/八格互斥；固定背景及均匀照明优先，白模灰白。未确认背景、八格内部布局、音色标签等不冻结。
- D：P10五任务正文锚点、26资源登记及条件调用；公共n2d CLI。T03人物板与群像、T04场景/道具/空场白模条件。
- E1：统一状态与退出码、prompt-check、任务及公共CLI测试。
- E2：14完整卡详细视觉/表演示例，60候选660槽初审；E2d4共享转译边界及记录；E2e1–4九套合成样例、统一空间与道具尺寸、15次公共CLI调用检查、模板细节回归、14卡基准参数条件化。
关键提交：90b2910候选复核，c50e0ee空间尺寸，9e8986f公共CLI，b30d91b完整卡基准，8f6f7a9模板细节。对应CI均已通过（47662391147、47662753329、47663342126、47663686032、47664035349）。尚未取得最终测试数量和PR全量差异统计，E3实际读取日志。文字样例不是实际媒体验证。

## E3实际执行记录（2026-12-07）
- E3-01风格库完整性：已核验74卡（01–76排除67/70）、814个参数槽、14 researched_full_card及60 original_candidate、媒介分布56/10/5/2/1、14张完整卡各含visual/performance两类示例及usage、具体reference_roles。P10提取10槽（不含performance），P11/P12/P14提取11槽；不把动态表演要求塞入P10静态资产。60张候选卡narrative_tasks可为空，属于可选索引元数据；每个参数槽conditions也可为空，不能误判为卡片缺陷。
- E3-01新增回归：全库11槽及媒介分布、完整卡示例及参考职责、禁止风格卡混入M01–M09模块简称。
- E3-02资源与模板调用：已核对SKILL任务正文、task-definitions、resource-registry、M01–M09职责及九模板。T01的M06仅连续性复核时调用；T03四格/八格互斥、群像按需；T04场景/道具/白模及M08按需；T05只复核实际适用模板，WHITE-BLOCK归P11，不在P10调用。实际路由测试覆盖上述正反条件。
- E3发现并修复一项索引一致性缺陷：style list/search/filter/recommend此前可能从过期catalog.json返回旧数据；现 query 先校验卡库并与派生catalog比较，不一致时报catalog drift，不自动写索引。新增过期索引查询回归测试。
- 最新验证提交 456272d3c7f286b3b6bc65ac5c6d93adf0d0a6d1；push与pull_request两次Actions均completed/success。push run 47720750373：124 tests OK、skill validation 44 checks/0 errors、style validation 74 cards/814 slots OK。pull_request run 47720755988亦success。
- PR changed files 已核对，无 projects/ 作品目录变更。PR #75保持open/draft，不合并。
- 下一步 E3-03：逐项核对R06-A公共P0独立初始化与旧接口兼容；再做E3-04全量差异、工程/专业边界审查，最后E3-05更新验收与交接。

### E3-03 P0独立初始化与兼容复核（进行中）
- 已逐项对照 R06-A：A01 screenplay-only、A02 production-only、A03双部分、A04增量启用、A05任意中文配置路径、A07外部只读剧本、A08路径穿越/符号链接、A09 dry-run/不覆盖、A10失败回滚、A12部分与工作线隔离、A13缺配置/歧义诊断、A14未选部分不创建状态、A16外部剧本入口等价已有对应测试覆盖。
- 补充A06：配置文件改名后 project_id、root及state_path保持稳定的回归测试（test_n2d_core.py）。
- 补充A11：对现有只读legacy适配断言总计145条产物中完整保留46条P10–P14后端产物，并限定读取视图为P10/P11/P12现有登记范围；没有迁移或改写作品。
- A15：新增旧 validate_project.py、validate_artifacts.py、validate_skills.py 的真实Python子进程 --help 冒烟测试，并确认validate_project保留--project/--phase入口。旧CLI源文件未被本PR改写。
- 上述新增测试提交 eae968377dd8b70c2ff5c2d32321a8b8ec5d3e0d及2c148a2672d48198edb155a400ecce892b294ebd；push run 47721013189、47721143695均success，最新126 tests OK，技能结构及74卡/814槽校验通过。
- E3-03的16项候选逐项均有对应测试或只读兼容证据，现关闭。旧CLI目前完成入口级兼容核对，不声称对全部历史项目内容执行深度验收。
- E3-04开始：全量PR差异、无作品目录修改、正式技能第三方来源名称隔离、研究与技能要求对应及残余未决项复核。

## E3执行顺序
| 批次 | 实际工作与验收 |
|---|---|
| E3-01 | 全量74卡/schema/catalog一致性、14/60、11槽、媒介分布、唯一锚点、版本、查询与提取；核查14卡批量整改残留生硬措辞及原参考职责是否被过度概括，保留有价值的具体方法；不要再次全量研究。 |
| E3-02 | 对照P10 SKILL、M01–09、九模板、task-definitions/resource-registry及实际提取结果。核查T01 M06是否应条件化、T05是否按实际模板调用、T04是否强制无关选择、站位白模归P11；检查锚点完整边界。必要时直接修复，不添加无关流程。 |
| E3-03 | 公共P0独立后端入口、任意配置文件名、无P9/00-project依赖、历史只读兼容及工作线归属；实际执行回归，不迁移作品。 |
| E3-04 | 全量工程测试、实际CI日志测试数与技能检查、PR changed files及projects/零变更；静态特效、身份变体、同类不同人物等研究要求核对是否有文字样例，缺失则最小补齐；不将字符串测试当专业验收。 |
| E3-05 | 写最终验收记录、更新本交接及PR说明；记录实际提交、测试、覆盖、未决项和I03入口。 |
| E3-06 | 等待用户确认验收及合并；合并后从main新建I03独立分支/PR。 |

## 后续 I03–I06
I03 P11分镜及故事板：继承R03、P11-storyboard-design-research.md、ME05及R06，落实空间/站位/状态/轴线/镜头语言/表演/动作/VFX、TPL-PANEL唯一事实源、机械索引与任务锚点、文字预演。复用P10 M07/M09及白模模板，不复制风格库，不强制真实图。I04 P12七段式、生成段、时间轴、素材接线、模型适配；Seedance 2.5研究能力基线须按实际官方平台接口复核，4–30秒及30图/10视频/10音频等不是当前已实测接口；不废弃研究方法，不把500字/3600/4000字工程建议当平台硬限。I05 P13/14声画、汇编验收；I06全量集成。各自独立PR，当前不启动作品。

## 新会话启动语
继续 novel-to-drama 正式实施任务。读取 PR #75 及 implementation/i02-shared-style-p10 分支 docs/research/I02-implementation-handoff.md，从 I02-E3-01 实际执行，遵守根 AGENTS.md §6.1，逐项对照专项研究正文、正式资源及实际调用结果。先核查 AGENTS.md、PR/head/CI及已有成果，继承R06 v0.3、R06-A、R05及全部研究成果，不重复研究、不扩大范围、不修改现有作品。按批实际整改、测试、提交及读回，完成E3验收与I03交接，等待用户确认合并。
