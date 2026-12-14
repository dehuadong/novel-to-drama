# D7-PRE-01：S1事实复核与probable问题定性预研

> **当前有效决定（2026-12-14，Issue #513）：** 用户明确确认 Seedance 2.5 文本字符上限为15000；不得关联无关平台参数。下文是历史审查时的记录/判断，关于撤销该上限或认定该值未确认的建议已被此决定取代；当前能力配置与回归以 #513 的验收为准。


- 工单：[Issue #506](https://github.com/dehuadong/novel-to-drama/issues/506)，父工单[#244](https://github.com/dehuadong/novel-to-drama/issues/244)，设计工单[#504](https://github.com/dehuadong/novel-to-drama/issues/504)。
- 基线：`implementation/p11-specialist-integration`，PR #505 squash合并提交 `1a4daed7b591a774fa7cdd0c48d6a22e54b1c5f6`。开工时比较结果identical。
- 依据：[D7整改设计](D7-global-remediation-design.md)、[问题登记](issue-register.md)、[七维框架](../../standards/skill-system-comprehensive-audit-framework.md)、AGENTS.md。
- 状态：`reviewed_static_with_historical_ci_evidence`；建议尚待用户验收；不构成实施授权，不关闭任何AUD。
- 方法：固定提交的完整GitHub文件、递归树、历史提交、PR/Issue及既有CI日志只读核对。未运行测试、CLI、CI或真实作品流程。50份测试/脚本Python文件取得成功（35份测试、15份工具脚本）；文件访问风险检索为静态定位而非运行轨迹。下列行号均指上述固定提交，历史日志单独注明版本。

## 1. 结论摘要

| AUD | 原状态 | 建议定性 | 事实分类 | 主包 |
|---|---|---|---|---|
| AUD-D7-011 | confirmed/S1 | confirmed（高） | 旧契约测试仍活动 | A |
| AUD-D7-029 | confirmed/S1 | confirmed（高） | 来源错配导致强制拒绝；测试固化错误边界 | A |
| AUD-D7-090 | confirmed/S1 | confirmed（高） | 生命周期行为测试缺口，现有机械接口非执行器 | B |
| AUD-D7-033 | probable/S2 | remains_probable（字段类型），truthiness行为已证实 | 缺少正式字段类型契约 | A |
| AUD-D7-085 | probable/S2 | remains_probable（实际访问风险），无运行沙箱已证实 | 静态护栏/运行隔离证据不足 | A |

原始登记及状态保留，未关闭仍为65项（63 confirmed、2 probable）。定性不等于整改或通过验证。对D7-033和085不凭习惯或理论风险升级，也不因尚无实际违规证据关闭。

## 2. AUD-D7-011：旧Validator的实际CI范围

### 证据链

- 原审查：G01-D7-test-assertion-semantic-review-01.md、07.md；I11-21-shared-infrastructure-test-review.md（#493/#494）；I11-20-d7-global-test-coverage-review.md。退役决定在 [旧体系唯一新版决策](new-project-only-no-legacy-compatibility.md) §2、4，历史PR [#186](https://github.com/dehuadong/novel-to-drama/pull/186)、[#188](https://github.com/dehuadong/novel-to-drama/pull/188) 已分别处理真实项目旧测试及旧入口/参数，不代表旧Validator全部退出。
- `.github/workflows/validate.yml`（blob da99b00142fae4c9579f18b6d11b02797b33a505）第21—34行，checkout@v4、Python 3.12、`python -m unittest discover -s tests -v`，无排除旧模块；另运行技能结构及风格索引校验。路径过滤只决定是否触发，不限制执行文件。
- `tests/test_n2d_validation.py`（d048b1db16f0052f76b38b5e4897a7de5b5d1c78）第9行导入TASKS、Validator及validate_skills；第47—626行ProjectValidationTests，第627—702行P11TaskLogContractTests，第703—759行PromptPhaseTests。测试名与TestCase满足discover规则。
- **实跑证据**：[Actions run 49067417713 / job 150932895310](https://github.com/dehuadong/novel-to-drama/actions/runs/49067417713/job/150932895310)，push commit `7b5b597620617390579696145ab16e341c8d66c6`（PR #452）；日志2026-12-13 04:36:15—16 UTC checkout该SHA，04:36:16执行discover，04:36:44逐条记录本模块48个测试ok，04:36:50显示Ran 472 tests。当前基线的workflow、该测试、n2d_validation.py、test_ci_scope_policy.py四份blob与该运行完全相同。此为历史实际执行加当前静态同一性，**不是本批重跑结果**。例如日志04:36:44.8032205Z P1 source_register_waiver、.8081224Z frozen_edition、.8153425Z edition_apparatus，精确测试名见下文。
- 当前 `scripts/n2d_validation.py`（115004564fa382dfa4fcdb97cf9df62283170c5d）旧Validator含validate_original_text_bundle（169—216）、validate_edited_text_bundle（217—270）、validate_phases/tasks/artifacts（271—404）及旧cli（429—446）；新的configured函数从526后独立。旧契约并非当前P1/P2/P5/P10必需；历史退役决策中列为not_an_issue的是旧契约内容本身，不抵消仍在活动CI的退役遗漏，登记确认011/012及D4-016。

### 退役与保留清单（当前48项，42旧契约 + 6现行检查）

| 位置/方法 | 归类及处理建议 |
|---|---|
| ProjectValidationTests: 79—230（17项） | 旧固定布局、任务列表、旧阶段门禁、来源/manifest、P4/P5历史档案，退出活动CI；路径越界/accepted等有价值的通用能力应由新版契约测试保护，不复制旧断言。 |
| 233、244、264、278、298、612（6项） | 保留/迁移：test_skills_validator_detects_wrong_skill_name_and_missing_entry；test_skills_validator_checks_all_horizontal_specialist_entries_without_changing_vertical_p11；test_skills_validator_rejects_each_missing_horizontal_specialist_entry_independently；test_skills_validator_rejects_duplicate_horizontal_specialist_entry_globally；test_skills_validator_checks_frontmatter_and_links；test_skill_anchor_references_do_not_count_as_duplicate_definitions。抽离旧setUp，使用临时技能树。 |
| 309—611（11项） | 旧P1原著/底本/冻结版/辅助文件及P2入口；包括test_p1_accepts_user_approved_source_register_waiver、test_p1_cannot_be_accepted_without_frozen_edition、test_p1_review_requires_edition_apparatus_files，全部退出活动集合。 |
| P11TaskLogContractTests 643—701（7项） | 旧Validator任务日志固定数量与历史project-template，退出活动集合；新版仍保留纵向五任务与横向专业独立路由的现行资源/入口测试。 |
| PromptPhaseTests 715—752（7项） | 旧P10/P11授权/剧本/产物门槛；退出旧契约测试；新版授权和剧本检查由configured/初始化等测试保护，不自动修复旧实现。 |

合计实际42旧/6新。I11-20称47/41，其后历史覆盖矩阵以479为基准；固定当前树逐文件按行首def test_计得35文件480项（差异来自该文件48而非47；历史CI已跑48）。保留历史覆盖结论的原口径，不将本批定向研究冒充重新审完全部480项；后续A包退役前需对照G01-07实际方法证据与计数，修订覆盖矩阵时记录增减缘由，不静默改AUD-D7-002状态。

新版必须保留：`validate_skills` 447—513及`skills_cli`515—523、Report/save_report所需公共能力、`scripts/validate_skills.py` CI入口；`validate_configured`571—614及paired_registration_checks、scoped_artifacts/dependency_checks；`check_prompt_references`617—645（planned/available/bound、占位引用），统一CLI check/prompt-check（n2d.py 550、577）、工作线共享/版本/显式配对检查。新版相关测试包括test_n2d_configured_validation.py、test_prompt_references.py、test_n2d_registration_sharing.py、test_n2d_core.py、test_n2d_initialization.py、test_skill_routing_consistency.py、test_n2d_resources.py。不得移除脚本整体或使旧CLI重新可用。

A包最小边界：先迁移六个结构检查到独立现行测试文件，再仅退役42旧契约（关联012、D4-016；旧源码可明确归档，不提供双套兼容）；复核调用/导入源，验证discover不含旧测试且六项仍被发现、构造错误入口/链接均被拒绝。新版P5输入门槛另由B包037，不把旧P5测试的退役当成新版门槛解决。本批不提交任何补丁。

## 3. AUD-D7-029：模型容量证据与编译边界

原依据：G01-D7-test-assertion-semantic-review-03.md、D12-p12-video-prompt-and-seedance-review.md、I11-17-p12-video-prompt-test-semantic-review.md；关联AUD-D5-005。研究正本 [P12-video-prompt-design-research.md](../../research/P12-video-prompt-design-research.md) 171—189行明示仅Seed官方参数，未确认文本/参考时长不可引入其他平台硬限制。当前M01（.agents/skills/shot-prompt-design/references/model-adapters.md）规定未知留空、继续文字设计、容量PARTIAL。

当前资源登记 `.agents/skills/ancient-text-to-drama/references/resource-registry.json` 1664—1705（70e779ca3e387fa1cfc3070ae0f399108e672291）：
| 字段 | Seedance 2.5 | HappyWan | 依据/边界 |
|---|---|---|---|
| reference_types | image/video/audio | image/video/audio | Seed官方、HappyWan用户提供 |
| max_reference_counts | 30图/10视频/10音频 | 50图/10视频/10音频 | 同上；非推荐必须用满 |
| max_duration_seconds | 30 | 45 | 同上，非最短时长 |
| max_total_references | 50 | 70 | Seedance为三类上限算术和，不单列声称官方独立综合容量；HappyWan用户明确最多70 |
| max_text_characters | 15000 → 建议null | 25000 | Seedance登记1682—83明确无关平台预算，不是Seedance证据；HappyWan用户2026-12-09提供，尚未独立核验 |
| evidence_url / verified_on | Seed官方URL/登记2026-12-06 | null/null | 字段级来源必须分别解释；不得以同条URL覆盖所有数值 |
| 其他统一最短时长、参考总时长、平台专属token/字符限制 | 未确认 | 未提供者不推断 | 留空/待核实，不引入硬拒绝 |

本批再次打开[Seed官方发布公告](https://seed.bytedance.com/zh/blog/one-take-creation-flexible-referencing-introducing-seedance-2-5)（公告2026-07-31），核对单次30秒与30图/10视频/10音频（亦见[英文发布](https://seed.bytedance.com/en/blog/one-take-creation-flexible-referencing-introducing-seedance-2-5)）。未取得Seedance统一15000字符硬限制的字段级来源；此前无关平台具体外部入口/端点未在当前登记保存，不能反向推断其适用于Seedance，亦不需要重新探索无关平台容量来撤销错配。HappyWan按已确认用户参数作为本项目配置，不宣称获得厂商独立验证。保留合法计划素材占位；未确认能力不阻止文本设计。

实际调用：`scripts/n2d_resources.py::model_capability` 163起从注册表取模型；`scripts/n2d_video.py::compile_video` 372—425，先validate_segment，再拼七段式正文（398），399—405从segment.model_key取得caps的max_text_characters，非None且len(prompt)>该值则抛MODEL_TEXT_LIMIT_EXCEEDED。测试`tests/test_n2d_video.py::test_model_text_character_boundary` 71—93先验证HappyWan 25000成功、25001失败，再将同文本换Seedance要求失败，重新构造15000成功、15001失败。故实际编译硬拒绝已静态确定，不是注释或推荐预算。未知字段None的编译分支已存在。其他验证逻辑与项目来源检查不得随错误限制移除。

A包最小边界：源注册仅撤销Seedance文本硬上限并明确字段待核实；保留用户参数HappyWan；检查P12适配、M08与P14复用同一能力记录。测试独立构造合法Seedance文本15000/15001/25001（不将任意长度通过解释为真实平台保证），HappyWan 25000/25001；分别检查未知能力诊断与全能素材结构、时长及各类计数限制仍有效；若需新增文本容量未核实诊断，区分“文本结构有效”与“实际模型容量待核实”，不把未核实变成拒绝。不要新增第二套模型配置，不调整提示词内容和作品。此处为实施建议，不修改字段。

## 4. AUD-D7-090：最小真实任务生命周期设计（B包）

### 当前事实与契约
原审查I11-25（#502/#503）及 [Issue #222](https://github.com/dehuadong/novel-to-drama/issues/222) 第4目标、[归档及回退设计](../../implementation/p10-p12-artifact-routing-design.md) §6；[I01-E-02映射](../../implementation/p11-specialist-mapping/p11-state-version-impact-and-recovery-mapping.md) §7（不新增通用状态机/台账）；P11 SKILL 27、33、62—64及P12 SKILL；总控横向调用契约。历史设计的P11-T03是协调入口，现有摄影问题实际责任包为 **N2D-P11-CAM-T02**，不可强制先跑整场T01/T02/T03设计链。导演负责最终整合，纯摄影不可改变动作或世界状态事实。纯诊断不写，修订须明确授权。

现有测试 `tests/test_p10_p12_artifact_routing_acceptance.py` blob 5ddf36a1b83a9c98096e56e50ab676c3a38c765f：175—179从起点设current_phase=P12,current_task=N2D-P12-T03；262—271测试自己构造并写入恢复对象；273—282手工把P11源稿和revision改为r2；286—297查询affected接受退出2及ID子集；298—305直接读回自己写入的对象并相等比较；306—332手工更新P12提示词、revision、移除恢复对象，current_task从未切换。证明索引可读而非真实恢复。同一文件220—246 P10任务装配与补写也不是实际专业执行（关联091，仍独立追踪）。

接口分工：n2d_resources.task（190起）只解析任务/依赖资源，不写状态、不执行专业任务；n2d_project.records（74起）只读显式已登记文件，query（172起）、context（196起）、affected（293起）返回记录和诊断，不自动写回或恢复；n2d_core.initialize 179—181只初始化状态；scripts/README.md其他工具边界明示不自动判断产物验收、不自动重写。现有production-state具备current_task/open_questions/artifacts等最小落点，已有任务交接记录优先，不新建全局任务数据库/自动状态机/第二份台账。当前缺的是把用户授权的执行者行为通过可测试边界验证，不等于断言真实模型总是失败。

### 最小状态转换（名称为设计描述，不是新增持久状态枚举）

在现有一次任务交接记录中保留：project/workline/集号/范围、原完整task ID及入口锚点、原artifact ID/path/revision/SHA、SEG-001 record ID、P11 SB-001/SHOT-02及phase定位、已完成边界及受保护范围、问题/责任任务及用户授权范围、返回条件、当前参考基线、校验判据。若实际项目无合适落点先提交用户确认，不强迫另建文件。持久化沿已有production-state的current_phase/current_task及现有任务交接。运行中断时恢复记录不能被清空，任务身份与授权不可由输入文本冒充。以下为将来B包的最小执行/验收契约：

| 起点→目标 | 被测执行边界应产生的可观察变化 | 拒绝/停留条件 |
|---|---|---|
| P12执行→P12暂停 | 从实际当前任务和精确记录生成交接；保存已完成边界、原判据；保留既有P12与P11输入快照 | 无原任务/位置、版本歧义、错误工作线：无写回，反馈 |
| 暂停→责任诊断 | 实际路由进入CAM-T02（P11-T03协调时仍委派CAM）；current_task切换到正式责任任务，适用资源完整装配；无授权仅诊断不改源稿 | 无明确局部修订授权、错误责任/范围：只能诊断或等待 |
| 诊断→获准修订 | 调用获准专业任务，产生具有判据/证据的限定修订结果；执行者通过原登记写回接口更新所属P11文件/record/revision，完成责任复验 | 不接受测试手工写最终文件模拟；源版本漂移、越界、未完成或审查失败，保持暂停 |
| 修订→影响核对 | 以真实旧/新identity、revision/SHA、record及适用selector调用affected，解析诊断并限定范围；只标记确需复验的消费者 | 索引损坏/PARTIAL未解释、错依赖、漏项或过宽均不得宣称已满足恢复条件 |
| 核对→恢复P12原任务 | 回读一致的交接上下文，验证真实源稿和责任验收；current_phase/task回到P12/N2D-P12-T03，检索原artifact及SEG-001和精确位置，实际调度原任务执行适用P12模块，不新建无关任务 | 请求恢复SEG-002、其他工作线、错误revision、错误task或未完成上游则拒绝；原状态保留 |
| 恢复→原任务复验完成 | 按原七段式/素材职责/时间域和原验收判据复验受影响段，执行者写回生成段和显式消费基线，更新已有登记；证明其他段、剧本、P10和不相关P11保持不变；复验通过后才消费/清除恢复记录 | 原判据不通过/用户未批准最终验收，保留待修正或待用户验收，不能自动accepted |

任务执行可通过小型可测试的任务交接/恢复操作 + 可注入专业执行边界实现；测试替身只提供受控专业结果/拒绝结果，由被测流程验证、写回、路由、版本更新和恢复。测试不可直接设置期待中的状态、写最终产物或自己清除恢复记录作为断言前置。禁止让test mock只返回期待状态来冒充被测执行器；不自动驱动真实生成模型。专业语义及实际用户验收仍独立。实施接口、文件落点及具体名称须在B包独立Issue核准。

### 正反测试矩阵
| 场景 | 必须观察/断言 |
|---|---|
| P12-T03/SEG-001摄影反馈获准 | 顺序 trace P12暂停→CAM-T02→P12-T03；真实任务入口调用及资源ID/触发理由；登记/record更新由被测写回产生；原段重新执行与复验；仅预期变更 |
| P12段时间重组而非P11问题 | 留在P12、不调P11、不改P11 |
| 纯诊断无授权/授权仅其他镜头 | 允许只读诊断；P11/P12内容与revision不变、不得声称上游完成 |
| 责任包拒绝/错误包/修订复验失败 | 无恢复执行、保留待解决原因及原位置，禁止把缺失记录当通过 |
| 源稿revision或SHA漂移/工作线不符 | 拒绝过期交接，不更新消费基线、不跨线写回 |
| affected预期记录遗漏/额外无关记录/损坏索引 | 精确预期集合及诊断码白名单；可解释PARTIAL与真正ERROR分别处理，不能只断言exit=2；依赖A包092 |
| 错原task/原segment/原位置 | 恢复拒绝，保持上下文和未完成状态 |
| P12复验不通过、执行中断后再次接手 | 不清除交接，不标accepted；按既有记录仅继续同一范围；避免重复提交和无关重做 |
| P12成功但其他段已完成 | 保护字节/摘要或精确结构，只有受影响区域变化；原验收（不含真实媒体）重新执行，用户验收独立 |

依赖A包诊断语义/测试地基、B包091真实上游交付接口与079等生命周期，不能将测试缺口当作专业输出错误。无自动全局回退/状态机，不要求真实媒体生成或改P11专业规则。本批只交付设计。

## 5. AUD-D7-033：配置字段类型定性

原I11-08（#467/#468）、I11-21（#493/#494）证据。正式P0设计 [R06-A-project-initialization-design.md](../../research/R06-A-project-initialization-design.md) 第9、13行与project-template/README.md：公共配置结构含inputs、外部剧本需显式授权、scope/production_requirements必须由用户确定；未指定这些字段的JSON原生类型。正式总控P0入口及phase-validation-spec明确内容/用户授权职责，不能靠文件存在推断授权。递归树核对不存在公共项目配置JSON Schema（存在的style-card.schema.json为P10风格卡，非本字段事实源；旧project-template/00-project非新版契约）。
- 历史 `0eec58bde71fff364ac980b84bf1fa34fe04998d`（明确配置与安全路径）n2d_core.validate_config仅要求inputs对象；`f36808610b4bd84e489ad3a3ebfa855706ba8011`（I01-D1）validate_configured 535—536已经使用truthiness；不是I11新引入。当前n2d_core.py 58—83严格校验schema_version、project_id/title/root字符串、parts对象/state路径/output_paths及inputs对象，没约束scope/production_requirements/authorization值类型。script_path 92—106对external_read_only采用`is True`，它是另一字段，不证明authorization同一类型。
- n2d_validation.py 571—588：通过load_config、脚本存在和state归属检查后，三字段均PASS if data["inputs"].get(key) else UNVERIFIED；n2d.py 550起使用validate_configured。tests/test_n2d_configured_validation.py 13—64及test_n2d_core/initialization样例仅用正常值（scope文本all、requirements对象、authorization真）；样例并非正式Schema。
- 可静态确定：在其他字段合法时，JSON boolean false、null、空字符串/空对象等使对应check UNVERIFIED；字符串"false"、"0"、非空对象/数组会PASS。不得将字符串false等同用户真实同意；但scope、requirements可以合法是文本/结构化对象，不能三字段统一强制布尔，authorization也可能是正式批准记录而非单一布尔。当前未取得授权字段闭合集合或结构正式类型证据，故原probable保持。此不是目前已证实际未授权写入，也非自动阶段门禁，check仅机械辅助（scripts/README.md）。

A包建议：先在独立Issue明确正式配置合同（scope可用范围表达、requirements规格对象或经确认形式、authorization布尔或有明确证据结构，具体需批准），再逐字段构造合法/非法/未提供正反例，区分INVALID_INPUT与UNVERIFIED、确认P0/init/check一致。禁止为满足测试直接统一bool类型或将非空文本当真实授权。本批无Schema补丁，无状态改变。

## 6. AUD-D7-085：CI真实执行路径与隔离

原I11-21（#493/#494）、D8-legacy-retirement-and-ci-test-isolation-review.md及PR #186。现行用户决定开发测试不读取/写真实作品、作品验收不CI化。

### 证据
1. workflow使用完整checkout而非按路径过滤实际文件；历史run 49067417713 job 150932895310日志04:36:16显示git sparse-checkout disable和完整分支checkout，默认普通ubuntu runner、无项目目录权限降级/挂载屏蔽/容器沙箱。step4执行全discover，step5输出RUNNER_TEMP/n2d-skill-report，step6风格索引validate只读；路径过滤不限制代码可读范围。当前workflow blob与历史相同，仓库树存在projects目录（只读树的路径元数据，本批未读取作品文件正文）。
2. tests/test_ci_scope_policy.py 8—17：AST Constant字符串按斜线拆分，含projects路径段即报告；34—40扫描tests/*.py递归并跳过政策示例自身；43—51测试四种字面量路径写法与临时目录反例。不会遍历实际文件访问、helper参数运行结果、字符串拼接/环境路径/别名/符号链接或子进程调用。历史CI确实执行6项政策测试成功，但日志无系统访问审计证据，成功只证明测试断言通过。
3. 当前35份test_*.py + scripts及技能开发脚本（共50文件）全文获取后按路径构造、os.environ/getenv、Path.cwd/chdir、read_text/read_bytes/open/glob、subprocess、tempfile相关调用定向定位。除政策文件的字面量示例，没有在活动tests中发现明确真实项目路径；未发现环境变量直接构造真实项目目录的路径；不是完整动态数据流证明。
4. 具体调用：test_n2d_configured_validation.py 14、33使用TemporaryDirectory；test_p10_p12_artifact_routing_acceptance.py 43、47通过真实CLI进程显式传临时config，脚本、文件、state均在合成tmp；test_n2d_assets.py 14、108、160临时根，读取repo fixture；test_n2d_p12_integration.py 82及194/246/278通过显式临时路径；test_n2d_initialization.py 79和n2d_core.py 134使用系统tempfile.gettempdir（受系统临时目录配置影响），非作品目录的硬保证；test_ci_scope_policy.py 22读取ROOT下相对技能/工作流路径。本次没有发现实际越界路径证据。
5. 真实helper：n2d_core.inside 41—49拒绝声明根外的相对路径/符号链接逃逸；load_config 52—83允许显式解析用户配置根，不判断它是否真实作品目录，因为生产工具必须能服务手动项目；script_path 92—106允许显式external_read_only授权的外部剧本；read_script 109—120读真实输入；n2d_project.records 74—98从明确state/artifacts读路径，先授权过滤再读，不做全目录猜测；n2d.py CLI显式config/input参数，subprocess继承环境和Runner访问能力（未配置隔离）；旧Validator的cli 429—446能指定根但非现行入口。这些是项目范围/生产能力，不是CI进程隔离。运行时若输入被动态构造到真实项目，AST本身不能阻止；无实际路径调用证据，不应推导正在泄漏/破坏作品。

定性建议：隔离保护不充分是静态可证限制；实际读取/写入真实作品的风险仍probable/S2，既不升级为已发生违规，也不降为not_an_issue。后续A包先采用最小措施：静态检查作为快速提示层；CI在**不含真实作品目录**的独立测试工作树/受控临时执行环境运行开发测试（确认脚本依赖、fixture及技能路径可用），并对符号链接、外部路径、环境变量和子进程访问做防护。若仅隔离目录仍可能通过绝对路径访问宿主作品，需采用权限/挂载边界或经批准的运行时访问监控；不能仅靠测试替身patch Path.open声称保护所有子进程。合成canary模拟敏感目录/动态路径/别名/helper/子进程负例；验证正常临时目录与技能fixture正例、真实数据不进入测试执行环境，记录监控局限；是否采用沙箱/容器等具体方案由独立A包Issue确认。历史CI不提供运行时系统访问记录，本批禁止启动测试，无运行沙箱验证。

## 7. 后续依赖及本批验收边界

- A包优先011/012（及关联D4-016）、029（及D5-005），随后根据033正式契约与085隔离方案批准安排；其余A项按已批准设计，不能由本研究自动开工。
- B包090采用上述状态转换及测试矩阵，依赖A的诊断/基础设施以及091上游执行边界；其余B项独立按计划。原#222设计优先于本报告中尚未批准的任何实现建议。
- 五个AUD保留原始证据与状态，只在issue-register追加本报告引用；确认结论需通过独立实施/验收工单闭环。历史35/479覆盖计数差异单独列出，不本批重算历史覆盖或关闭问题。
- 本次完成当前源码、CI定义和历史日志、相关历史设计和调用证据核对，未运行任何生产或测试代码。仅新增本报告并更新问题总登记引用及README索引，不修改生产实现、技能、测试、fixture、Schema、CI或作品。PR仅文档路径；等待用户确认合并。
