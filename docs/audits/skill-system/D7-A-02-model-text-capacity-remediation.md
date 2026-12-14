# D7-A-02：Seedance 2.5文本容量来源纠偏及模型边界回归

> **当前有效决定（2026-12-14，Issue #513）：** 用户明确确认 Seedance 2.5 文本字符上限为15000；不得关联无关平台参数。下文是历史审查时的记录/判断，关于撤销该上限或认定该值未确认的建议已被此决定取代；当前能力配置与回归以 #513 的验收为准。


- 独立工单：[Issue #510](https://github.com/dehuadong/novel-to-drama/issues/510)，父工单[#244](https://github.com/dehuadong/novel-to-drama/issues/244)，设计[#504](https://github.com/dehuadong/novel-to-drama/issues/504)。
- 基线：`implementation/p11-specialist-integration` @ `78f6f7760b1e301bebfcee757d7acbc66ede7251`，前置PR #509已合并。
- 依据：[D7全局整改设计](D7-global-remediation-design.md) A包、[D7-PRE-01](D7-PRE-01-s1-and-probable-issue-triage.md) §3、[G01容量证据审查](G01-D7-test-assertion-semantic-review-03.md)、[P12研究](../../research/P12-video-prompt-design-research.md)171—189行、现行N2D-P12-M01/M08与七维审查框架。
- 任务：AUD-D7-029及关联AUD-D5-005；本地验证通过后在候选PR中提出resolved，合并前不宣称已进入集成分支。远端CI以对应PR/Issue的实际验收记录为准。

## 1. 能力字段证据与变更

| 模型/字段 | 原值 | 新值 | 证据/适用边界 |
|---|---|---|---|
| Seedance 2.5 max_text_characters | 15000（无关平台来源） | null，待核实 | 既有登记明确错用其他平台预算；[Seed官方公告](https://seed.bytedance.com/zh/blog/one-take-creation-flexible-referencing-introducing-seedance-2-5)及已经批准的预研未确立统一文本字符上限 |
| Seedance 2.5 max_duration_seconds | 30 | 30 | 官方发布资料 |
| Seedance 2.5 max_reference_counts | 30图、10视频、10音频 | 不变 | 官方发布资料 |
| Seedance 2.5 max_total_references | 50 | 50 | 按已知各类型上限算术相加，并非独立核实的综合限制；注释明确区分 |
| HappyWan max_text_characters | 25000 | 25000 | 用户提供的2026-12-09参数速览（未独立核验） |
| HappyWan max_duration_seconds / max_reference_counts / max_total_references | 45秒、50图/10视频/10音频、70 | 不变 | 同上；evidence_url与verified_on仍为null |

使用已批准的预研证据，不重复开展平台新研究。只改变统一注册表Seedance条目的max_text_characters与source_note；JSON对象深度比较确认其他字段、其他模型包括HappyWan记录完整不变。source_note标明未知待核实，禁止将其他入口预算当Seedance硬限制。未虚构新的最短时长/参考时长/token限制、未以字符长度推断平台真实容量。历史G01报告建议HappyWan非独立核验参数留空，与后续用户在#506/#510批准的项目配置适用决定区分，保留用户提供值与其证据标签，不把它描述成厂商独立实测。

## 2. 机械调用与专业审查职责

- `.agents/skills/ancient-text-to-drama/references/resource-registry.json` 是统一模型能力事实源；n2d_resources.model_capability 已支持null，task的adapter_selection用同一记录装配P12各任务及P14-T04。N2D-P12-M01要求字段未确认留空、继续文字设计并将容量核验标记PARTIAL；N2D-P12-M08输入契约不得假装已核实，P14复用其质量审查及N2D-P12-M05七段式。
- `scripts/n2d_video.py::compile_video` 已读取最终七段式prompt长度，非空max_text_characters才执行MODEL_TEXT_LIMIT_EXCEEDED；本次**不修改该拒绝分支或编译器正文拼装、结构校验逻辑**。置null后原有分支自然不拒绝15001等文本。compile video仍能正常返回并写出合法文字结果（exit 0）；并未承诺真实平台接受任意长度。
- 实测暴露单独的容量审查缺口：仅置null时，`validate_video` 仍把完整正文审核汇总报OK且无未知字符容量诊断，违反M01的待确认/容量核验PARTIAL规则。根据#510明确允许的最小诊断处理，在同文件validate_video完整正文编译成功后，仅当指定模型已登记且max_text_characters为null时，追加MODEL_TEXT_LIMIT_UNKNOWN warning，沿用既有PARTIAL汇总及video-check exit 2。结构无效仍ERROR；模型未知已有MODEL_CAPACITY_UNCONFIRMED，不重复发同类诊断；仅segment结构检查不声称已检查文本，不扩大其状态变化范围。无新增字段、无CLI实施修改、无额外执行门禁、无新能力正本。
- `scripts/n2d.py` 的compile.video通过validate_segment及compile_prompt调用原编译分支，video-check使用validate_video；P14任务装配同源，P14专业验收仍独立。活动脚本、技能、测试检索15000/15,000/max_text_characters，仅剩针对旧值的回归长度、null及HappyWan25000；未发现额外Seedance硬编码。依据专业规则留空而非将未知能力或合法计划素材当成错误。

## 3. 正反例与复现过程

| 检查 | 预期/实际证据 |
|---|---|
| 修改前按新测试运行 | 52项中2项失败；Seedance实际15000非null，CLI对25001报MODEL_TEXT_LIMIT_EXCEEDED 25001/15000 |
| 仅改注册null后的测试 | 编译正文已成功，3个长度的完整审查仍OK、CLI video-check仍0，合计4个断言失败，证明审查未核实状态未表达 |
| 最小审查诊断后 | 专项52/52通过 |
| Seedance 15000/15001/25001 | 各自独立合法payload，实际完整prompt长度、七段式顺序、NEEDS_REVIEW、结构OK；审查PARTIAL且仅MODEL_TEXT_LIMIT_UNKNOWN warning，compiled.sha256与实际一致 |
| HappyWan 25000/25001 | 独立payload，25000成功且完整审查OK；25001准确抛MODEL_TEXT_LIMIT_EXCEEDED |
| Seedance CLI真实写出 | 临时合成input与output，25001字符compile.video返回0并写原正文；video-check返回2/PARTIAL、有compiled摘要，无ERROR/拒绝输出 |
| 两模型已知非文本约束 | 各自验证完整官方或用户容量记录；满时长、满各类型/综合参考合法；时长+1ms、各类型独立超1、满综合后音频+1准确报目标错误；受限类型合成能力验证不支持类型分支 |
| 无效结构 | Seedance无效媒体类型仍ERROR，直接compile拒绝VIDEO_STRUCTURE_INVALID；原绑定、缺段、非法占位、计划素材等既有测试继续通过 |
| 未注册模型/缺模型/缺时长 | 既有PARTIAL与诊断回归不变 |
| P12/P14共享源 | test_model_capability_resolution及test_registered_models_share_methods_and_differ_in_capacity增强证据：P12-T01—T05/P14-T04实际同源装配，Seedance null、HappyWan 25000及用户来源空独立核实字段保持 |

test_n2d_video.py原边界方法保留HappyWan测试，拆出单独Seedance无上限、已知容量、无效结构及CLI审查四个新方法（48→52）；test_n2d_resources.py原两项任务级测试增强断言，不新增方法。原438项发现集合增至442项（35文件，AST与discover同数），无loader errors。所有测试使用合成payload或临时项目，不涉及真实媒体平台。

## 4. 本地验收

隔离副本不含projects目录；基线406个非作品文件SHA逐个匹配Git blob；Python 3.12.16。仅使用现行确定性开发命令，未调用模型/媒体生成。

| 实际命令 | 结果 |
|---|---|
| python -m unittest discover -s tests -p test_n2d_video.py -v | 52/52通过，0.654s，exit 0 |
| python -m unittest discover -s tests -p test_n2d_resources.py -v | 86/86通过，8.498s，exit 0 |
| python -m unittest discover -s tests -p test_n2d_p12_integration.py -v | 31/31通过，1.800s，exit 0 |
| python -m unittest discover -s tests -p test_n2d_package.py -v | 24/24通过，0.295s，exit 0 |
| python -m unittest discover -s tests -v | 442/442通过，29.361s，exit 0 |
| python scripts/validate_skills.py --repo . --report-dir ../d7-a02-skill-report | 82检查、0错误，exit 0 |
| python .agents/skills/visual-asset-prompt-design/scripts/style_library.py validate | OK，74卡814槽，exit 0 |

未跳过任何测试。远端CI依原workflow，结果以PR/Issue实际日志记录为准。本地无作品副本不宣称通用CI运行时沙箱，AUD-D7-085不变。

## 5. 范围、结论与后续

- 变更为统一注册表2处字段、n2d_video.py完整审查9行、test_n2d_video.py容量专属测试、test_n2d_resources.py共享任务事实源断言、三份审查文档（报告、登记、索引）。未修改编译器核心、任务/资源解析器、技能、Schema、CI、fixture、作品。
- AUD-D7-029：错误字符边界已撤销，已知参数拒绝和未知不拒绝的行为回归通过；提议resolved/S1。AUD-D5-005：同一来源错误已纠正，未知字段与来源标签明确；提议resolved/S1（非宣称HappyWan获厂商验证）。其余AUD条目不变，D7问题总数仍91，候选resolved 29、confirmed 60、probable 2，未关闭62。正式生效以PR合并为准。
- 先前静态479与实测480计数差异按D7-A-01记录；本批新增4项针对性测试，未重做全量D7语义审查，AUD-D7-002关闭口径不变。不处理033/085、090或其他A/B问题。
