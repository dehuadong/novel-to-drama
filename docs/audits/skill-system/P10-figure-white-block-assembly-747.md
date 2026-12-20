# P10 图号登记与白模装配专项审查

[审查 #747](https://github.com/dehuadong/novel-to-drama/issues/747) · [上游设计](../../implementation/skill-trim-742.md) · [七维框架](../../standards/skill-system-comprehensive-audit-framework.md)

对照 main b3d5ae28 与 [#746](https://github.com/dehuadong/novel-to-drama/pull/746) bba337d3。下列行号以 main 为准，技能名从 .agents/skills 起算。仅审查这两条规则链。验证了真实资源返回与静态专业判读，未运行模型创作或实际媒体生成。两版本的关键缺口一致，不能归因于本次减字。没有证据表明已有作品发生错误。

## 最小反例

单房间，相邻生成段的关键账簿从甲手转到乙手。文字清楚，用户未要求辅助图，其他条件均不命中。

1. visual-asset-prompt-design/SKILL.md 第154–160行及 references/asset-sheets-and-isometric-blocking.md 第49–64行要求按 WB06 处理。固定几何可沿用空场，入口持有者变化需要新的站位目标，旧图只供旧入口。
2. storyboard-development/SKILL.md 第29行按“否则”会记录无需白模，第127行又要求任一项命中即启用。scene-blocking-design/references/spatial-layout-and-paths.md 第90行允许文字足够时只做文字设计。
3. N2D-P11-T02 传 complex_space=false 不取空间模块，传 true 虽取模块仍无 WB06 定义。纯换机位且无其他变化才是本例的阴性对照。
4. shot-prompt-design/references/segment-continuity-and-editing.md 第48行要求覆盖真实触发。storyboard-director/scripts/production_records.py 第160–173、871行能检查代码、布尔值、引用与跨记录覆盖，无法据此推断原剧本中遗漏的交接。该局部检查的能力边界不能推导为整个项目一定放行。

## 发现与责任

均为 confirmed，高置信度。严重度按框架，按影响排序。

| ID | 维度与等级 | 证据、差异及修复位置 |
|---|---|---|
| ANC-747-01 | D1/D2/D3/D5/D6 · S1 | 上述 P11 入口和 BLOCK 方法存在相反指令。另见 scene-blocking-design/SKILL.md 第58、81行和 references/core.md 第11行。将是否登记白模目标与是否生成媒体分开。按七项先判，命中后不得用文字清楚取消。P11 提供事实，缺目标回 P10 补齐后返回，不转移出图职责。 |
| ANC-747-02 | D3/D4/D5 · S1 | visual-asset-prompt-design/references/asset-image-layout-and-purity.md 第99行指向 N2D-P10-M08 查判据，但模块第6–46行结束，表在第47行起。P10 入口第54行另指本页筛查，能部分补偿。只交空场与完整场段的区别在资源第60行，未随模块返回。需让判据在选择条件前可读，不能仅把表纳入条件模块。 |
| ANC-747-03 | D2/D4/D6 · S2 | visual-asset-prompt-design/references/image-prompt-delivery.md 的 N2D-P10-M07 第40–115行不含第116–122行登记段。入口第145–148行覆盖大部分要求，未明确无参考时的“独立母版，无参考图”。N2D-P10-T03、N2D-P10-T04、N2D-P10-T05 返回均缺该写法。保留前置登记时点，交付与验收共用可提取的标题和参考规则。production_records.py 第886–904行维护旧号、停用及增补，不能替代中文书写要求。 |
| ANC-747-04 | D5/D6 · S2 | P10 入口第156行写少于三人同等复杂交叉或围堵“亦可”，空间资源第52行写“亦命中”。按强制表统一，普通双人同轴对话仍不触发。第53行的远景不可辨人群排除与入口“需保持可辨”相容，保留例外。 |
| ANC-747-05 | D7 · S2 | tests/test_i03_delivery_contract.py 第60–66行检查完整入口，tests/test_n2d_resources.py 第1412、1585行检查资源集合，tests/test_p12_deliverable_contract.py 的 WhiteBlockContractTests 从已登记事实验证。上述检查都不能证明真实返回含前置判据或无参考写法。补正文、反例及前后阶段一致性断言。 |

## 装配证据与复现

storyboard-director/SKILL.md 第89行要求调用专业入口。visual-asset-prompt-design/SKILL.md 第72–79行要求读全任务资源，续读只保证覆盖模块。storyboard-director/references/resource-registry.json 第141–154行登记两个模块。scripts/production_resources.py 第77–81行遇同级或更高标题结束，属于既定提取契约。重试 resource 不能跨过标题。无需全局放宽提取器。

两个版本各执行 29 组 task。复现时在仓库根将 tests 加入模块搜索路径，从 test_p10_resources 导入 task、resource、p10_context。对下表各项调用 task(任务ID, context=上下文)，检查 resources 每项 id 与 content。P10 用 p10_context(任务ID, 覆盖值)，其他直接传条件。对 resource('n2d-p10-m07') 和 resource('n2d-p10-m08') 的 content 分别取长度，LF Unicode 字符由 5748、2826 变为 5475、2776。独立读取文件可见两节，按锚点均不可见。

| 任务 | 输入及组数 | 实测 |
|---|---|---|
| N2D-P10-T01、N2D-P10-T02、N2D-P10-T03 | 各默认一次 | 前两者均不含两模块，人物任务只含 M07。前两者不能依赖后置交付模块做登记。 |
| N2D-P10-T04、N2D-P10-T05 | 各6组，默认、单开 scene_five、empty_white、standing_white、complex_space，以及两种白模和 complex_space、scene_design 全开 | 均含 M07，除默认均含 M08。模板按选择加载。T04 有 WB01—WB07 范围提示，未带逐项表。 |
| N2D-P11-T02 | complex_space 分别为 false、true | 仅 true 装配 M08 及站位模板。两支均无 WB06 定义。 |
| N2D-P11-BLOCK-T01、N2D-P11-BLOCK-T02、N2D-P11-BLOCK-T03、N2D-P11-EDIT-T01、N2D-P11-EDIT-T02、N2D-P11-EDIT-T03 | 各自 white_block 两值，共12组 | 仅 true 取 M08，两支均无 WB06。EDIT 消费既定空间事实，未证明所有剪辑任务都应重判，勿统一增加必读量。 |

路由核对依据为 storyboard-director/references/task-definitions.json。输入单开用于隔离条件，不代表真实项目组合。两版本全体样本均不含字面 WB06，结合入口对照判断覆盖，不能单凭关键词判断能力。main 独立复跑 test_p10_resources 9 项、test_i03_delivery_contract 与 WhiteBlockContractTests 合计 10 项均通过，说明现有检查允许上述缺口存在。

## 整改顺序与验收建议

1. 先统一前置筛查。以现有空间资源七项表为唯一详细判据，设置独立可提取锚点。P10 逐场筛查与 P11 调度复查、独立 BLOCK 涉及空间判定时，在填写条件前明确读取。命中后才按任务载入空间方法和所需模板，保留其他既有独立触发。同步纠正冲突句、模板指向和例外。禁止全局展开文件。
2. 单独处理图号登记。登记前明确读取登记规则；将交付必需的无参考、目标与源图分列、中文标题和绑定状态置于 M07 有效范围。不得让风格选择无条件读全交付模块。未上传图6仍登记图6且无真实槽位，只有无参考母版才写无参考。
3. 验收按实际入口、单资源、任务和下游四层检查。逐测 WB01 少人同等复杂交叉、WB02 五名可辨与不可辨背景、WB03 功能区影响动作与纯布景、WB04 越轴与同轴、WB05 空间变化与静态特效、WB06 交接与换角度、WB07 主动要求与未要求。另测只交空场、完整场段需站位、缺目标回补、旧号沿用及新增号。重跑上表并量测新增读取成本，保持普通分支不载白模模板。
4. 上述整改涉及运行时行为和跨技能引用，须另行批准。#746 保留独立差异，不用精简验收代替此次专业验收。
