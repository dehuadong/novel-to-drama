# P11/P12 研究整合与实施交接
<!-- N2D-HANDOFF-P11-P12 -->
状态：R01–R05、ME01–ME03、ME04-B01已完成研究；ME04整体研究完成；下一任务ME05，ME06–ME07、R06/R07待完成。 正式技能尚未实施。
## 1. 接手入口
机械层专项新会话优先读取[专项深化研究交接](mechanical-execution-layer-handoff.md)（N2D-HANDOFF-ME-START），从[ME04专项交接](ME04-research-handoff.md)的ME05入口续接；本总交接继续保留完整R01–R07背景及用户约束。
仓库 dehuadong/novel-to-drama；研究分支 research/p11-p12-skill-design；草稿 PR #72 https://github.com/dehuadong/novel-to-drama/pull/72。先读取仓库 AGENTS.md、PR实际状态及分支最新提交，确认是否已有后续工作，禁止凭本交接覆盖更新。继续使用该研究分支，不直接写main，不自动合并。P10 PR #71 已合并，main合并提交59c1617a58d2d5077ee4386fb0b099a15ef912aa。P10四格/八格均已支持，由用户选，不另开纠正PR。
## 2. 已完成成果（不要重复研究）
原31项重点资源29份完整研究、2份迁移指针（正文已并入segment-splicing），无遗漏或部分。P11 16项、P12 15项覆盖。74组风格目录（01–76排除67/70）：14原参数卡核读、60自主候选扩展卡（34+26），74编号覆盖；不是74位独立导演，也不是74组实测。38/44及28/68存在同人关系，51/75/76名称待核。六组风格文本案例仅T01完整七段式，其余为专项片段或资产板测试；无媒体实测。VFX、投喂检查、连续性、气口、分段、质量门已完成研究。最近质量门提交6ab0b8f，续接1a8b2c9。
## 3. 必读文件（同分支）
- docs/research/P11-storyboard-design-research.md：导演决策、摄影、表演、空间、群像、故事板、动作术法、VFX。
- docs/research/P12-video-prompt-design-research.md：七段式、接线、分段、声音、检查、台账、质量门。
- docs/research/P11-P12-research-coverage-and-next-steps.md：历轮覆盖与纠正记录；以最后状态为准。
- docs/research/director-style-library-research.md：目录、参数、转译、选型及脚本静态审计。
- docs/research/style-cards/extension-A-34.md、extension-B-26.md：60候选卡。
- docs/research/style-cards/style-library-audit-and-translation.md、style-translation-tests-and-handoff.md：媒介、风险、参考职责、共享接口及测试。
- docs/research/P10-asset-design-research.md、P10-skill-implementation-handoff.md；main .agents/skills/visual-asset-prompt-design/SKILL.md及references。
- [R02差异矩阵](P11-P12-existing-skill-gap-matrix.md)、[R03](P11-module-implementation-design.md)、[R04](P12-module-implementation-design.md)：已完成设计。
- [R05共享风格库设计](shared-style-library-implementation-design.md)：已确认JSON卡、自动索引、机械脚本及专业协议。
- [全阶段机械执行层初步研究](mechanical-execution-layer-preliminary-research.md)：十点成果及ME01–ME07入口。
## 4. 研究任务及续接顺序
R01–R05以下为已完成任务范围，不重复执行。当前续接ME04-B01A，建议专项深化后协调R06，正式冻结范围待用户确认。
<!-- N2D-HANDOFF-R01 -->
R01 文档整合：先读两份研究全文及续接记录；处理P11重复§10、P12重复§7及标题版本滞后，保留独有内容，统一最终结论、31项覆盖表及真实路径（prompt-feeding-checklist、quality-gate-review在short-drama-director/references；continuity-ledger在sd-qc-engine/references），迁移指针标明正文位置。历史纠正不再当待办；保留研究来源但不复制到正式技能。核对整合前后各专题、模板、反例、锚点无丢失，提交并读回。
<!-- N2D-HANDOFF-R02 -->
R02 对照main现有总控及P11/P12技能：先列实际文件树、读取SKILL及相关references，按现有能力/缺口/冲突/复用/改动路径建立差异矩阵；不凭猜测新建技能，不修改P10已确认模板。
<!-- N2D-HANDOFF-R03 -->
R03 P11模块设计：导演决策与情绪锚、摄影几何及运镜、表演与对白、空间群像及道具实例、动态状态、动作术法/VFX、分镜与预演板、剪辑意图；按现有模块归并，定义入口、条件调用、输入输出、验收及唯一标记锚点。P10静态资产与可选白模继承；镜头、生成段、面板不可混同。
<!-- N2D-HANDOFF-R04 -->
R04 P12模块设计：模型契约、素材逻辑与实际接线、分段时间预算、自然语言七段式、风格转译、声画、段缝、交付检查。七段为【画幅风格】【场景资产】【核心人物】【站位声明】【时间轴分镜】【音效】【强制禁止项】；管理信息图外。归并CHECK-INPUT/SEGMENT/VISUAL/AUDIO/ACTION/DELIVERY、STATE-ENTRY/CHANGE/EXIT/CARRY、QC-GATE/RECHECK/DIAGNOSE候选锚点，避免重复控制器。Q0/Q1/Q2为候选严重度，状态另记。P11世界状态为事实源，P12不重复建库。
<!-- N2D-HANDOFF-R05 -->
R05 共享风格及模板：14原卡统一迁移与60候选卡审定，11槽映射P10八维、P11摄影表演、P12风格/表演/时间轴/末尾禁项；保留时代地域、媒介及用户选型。目录、参数、适配、转译单一资源，按需加载，禁止整库投喂。人物四/八格、场景五格等继承P10版式，不重造。候选N2D-STYLE-CATALOG/CARD-{ID}/FIT/TRANSLATE须与实际技能锚点统一。
<!-- N2D-HANDOFF-ME -->
ME01–ME07：按[机械层初步研究](mechanical-execution-layer-preliminary-research.md)第10节分批推进；继承R05已确认结构化设计，其他机械化与统一入口仍属候选。先核读实际脚本及数据，不重复影视专业研究；每批提交读回。
<!-- N2D-HANDOFF-R06 -->
R06 实施方案及验收：列拟改文件、模块锚点、调用路径、模板字段、依赖、测试矩阵；测试含正常及反例、跨段/跨场、古装台词、素材未取得、四/八格、风格差异、动作术法、道具单实例、解析失败、跨项目污染；结构与语义分开，文本与媒体分开。技能开发可按仓库规范测试，创作阶段不使用CI。未实测不得声称通过。
<!-- N2D-HANDOFF-R07 -->
R07 研究PR验收：核对PR base/head、diff仅研究文档、锚点及引用、成果覆盖与实施方案；更新PR说明，交用户验收，明确授权后合并。合并后从最新main另建正式技能实施分支及独立PR，按R03–R06方案分批落实、测试、验收；不得把研究PR直接变成技能或作品PR。
## 5. 不得丢失的用户约束
- 当前先技能研究整合，不推进作品；后续《狐女永儿》优先，《贝州风云》暂停。真人写实是作品选型，不是通用技能默认。
- Seedance 2.5默认全能参考模式，不默认使用工具的专用首尾帧模式；允许按跨段连续性需要将上一段实际视频尾帧截图（或其他关键帧）作为全能参考素材，并在提示词中要求当前段起始画面承接。按需要规划素材引用及职责，允许正常占位，不强制每段使用尾帧；实际绑定和核验留待未来媒体制作阶段。当前交付提示词，不生成实际图像视频；实际截图由外部制作阶段按需提供。未核实的时长、槽位、字符、格式、删帧数不写成契约。
- 古装特定场景允许仿古对白；保持原台词，按语义气口和实际时间预算处理，不机械口语化。
- P10模板固定背景与版式，四/八格用户选择；允许计划素材占位，不要求实际图像核验；实际接线与逻辑资产分离。
- 不强制镜头、运镜、空镜、动作、对白、特效固定配额；写实/武侠/术法可混合；VFX按媒介选择，不默认手绘。不默认采用专用首尾帧模式，不排斥首尾帧素材及状态继承。
- 世界状态、镜头投影、生成/剪辑时间分离；入口+事件→出口；只记录变化，必要边界快照，跨场仅继承有效状态；不重复台账或膨胀日志。
- 正式通用技能不出现第三方参考库名称、专用C码或项目样例污染；研究文档可保留来源。标记锚点用于实际调用，不是装饰。
- 每批实际成果先提交并读回，再继续；不反复研究已完成内容；不自动合并、不直接main、不强推、不删除分支；按AGENTS.md执行。
## 6. 新会话启动指令
读取本交接及列出的研究文档，核实PR72和分支当前状态，从ME05开始专项深化，完成后提交并验证，不仅回复计划。参考仓库仅研究机械层，不重复既有影视专业研究，不修改正式技能或作品，待R01–R07完成并获用户验收后再进入独立技能实施PR。
## 7. 当前边界
研究覆盖完成不等于技能实施完成。未运行参考库脚本、未生成媒体、未独立核实模型能力；风格卡和锚点为候选设计。R01–R05、ME01–ME03、ME04-B01已完成研究；ME04整体研究完成；下一任务ME05，ME06–ME07、R06/R07待完成。本交接是续接入口，不替代详细研究正文。

## 当前续接索引（2026-12-06）
[ME04专项交接](ME04-research-handoff.md)为当前执行入口；[ME01](ME01-reference-mechanical-layer.md)、[ME02](ME02-existing-mechanical-layer.md)、[ME03](ME03-structured-resource-design.md)已完成；[ME04](ME04-creative-route-and-mechanical-design.md) v0.3，B01完成、B01A立项。用户确认多来源与题材模块化研究，P1–4职责待重新研究。当前提示词交付允许计划素材占位，不检查真实媒体、不因无图降级或阻塞；未来实际制作才绑定。旧研究冲突规则以此为准。未实施或运行测试。

## 最新续接状态（2026-12-06）
ME04整体完成，v0.11，提交 0488637bbf58d05e25d238456cf7c7a28e99764d，锚点 N2D-ME04-B04-01/02。B04完成P9创作资源、汇编、连续性、节拍、审稿复审、下游交接及22项候选测试。实际读取12批及2完整稿，60集191主场131子场6300秒、电影75单元120分钟；电影22/54比较差异为幕标题；永儿01–03及完整稿登记版本冲突待核，不改作品。下一任务ME05：P10–14资产模板、空间、分镜、生成段、编译及交付机械层；继承R03–05、ME01–04，素材计划占位正常，不检查真实媒体。先读AGENTS及实际PR状态。临时统计已执行，未实现正式脚本或运行正式测试套件，不修改技能或作品，不自动合并。旧续接段落为历史，以本段为准。
