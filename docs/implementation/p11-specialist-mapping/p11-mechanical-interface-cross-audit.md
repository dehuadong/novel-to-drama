# I01-E-06：P11机械接口链交叉审计

## 1. 批次定位与结论

- 父工单：[#244](https://github.com/dehuadong/novel-to-drama/issues/244)
- 子工单：[#290](https://github.com/dehuadong/novel-to-drama/issues/290)
- 批次：I01-E-06
- 输入：I01-E-01至E-05五份已合并映射
- 审计基线：`implementation/p11-specialist-integration`，提交 `71decbff376a3693533c7bfceb142d03e9c5403e`
- 审计分支：`implementation/p11-i01-e06-interface-cross-audit`
- 结论：**映射层交叉审计通过（带明确后续接线门禁）；不代表八包已完成机械接线或运行时验收。I01-F可进入共享资源依赖映射。**

本批只交叉核对现存接口与五份映射，不修改技能、注册表、schema、脚本、测试、项目配置或作品。

## 2. 核验范围与证据基线

已读取并交叉核对：
- E-01 `p11-artifact-field-and-output-path-mapping.md`
- E-02 `p11-state-version-impact-and-recovery-mapping.md`
- E-03 `p11-task-and-resource-registration-mapping.md`
- E-04 `p11-resource-anchor-extraction-mapping.md`
- E-05 `p11-validator-and-test-assumption-mapping.md`
- `AGENTS.md`、八包实施设计、R01—R07研究文档、七维审查框架。
- 当前实际源码/数据：`task-definitions.json`、`resource-registry.json`、`n2d_resources.py`、`n2d_validation.py`、`n2d_project.py`、`n2d_core.py`、项目模板task-log及相关测试。

本次重新读取的关键源码SHA与E-01—E-05证据基线一致：
- task-definitions：`97930832480d769a4d120708c8773cb0337f823d`
- resource-registry：`6e937d4bc1a06d3e343181b75fb0614785ead28e`
- n2d_resources：`f52f3ada202e67c4b961f7e64c0d884e5bf3b127`
- n2d_validation：`b6e7384ca30a4424c3c6bc4621d6cdca724ab9ce`
- n2d_project：`9ac3c4850cea10b7c1851769fc71c051953e8767`
- n2d_core：`cc35e3e45b3b35f57803af05a10d2b3106ebe78f`
- task-log模板：`60100948afd331ae6e0a741e282424c380dd75ad`
- test_n2d_resources：`043b7ec9a5567387bfa1780d18f374b0916b5559`
- test_n2d_validation：`8cb2bc41db91264df0b9a87e04a47c62b0ba64b5`
- test_module_reference_policy：`ee5949a72027ba1dcbe9230922dcf0f1370afb95`
- test_skill_routing_consistency：`47c349b0dcbf9e045b2c025d97e26b3a5528037f`
- test_cross_stage_skill_routing：`3d15034ebf00e1271d4021411bc961410e09399c`
- test_p10_p12_artifact_routing_acceptance：`0ee6524989b23a8703714683da20ff1dce6a2c98`
- test_n2d_build_relations：`e5e922ddf358948ea51be96f6cec3070b9b7deee`

## 3. 接口关系总表

| 接口对象 | 生产/事实源 | 消费/读取方 | 注册/机械入口 | 校验与测试 | 交叉结论 |
|---|---|---|---|---|---|
| P11主分镜及专业字段 | storyboard-development M07/M08与模板；N2D-RECORD业务正文 | P11纵向协调、横向专业任务、P12/P14 | 当前以纵向P11任务装配M07/M08 | N2D-RECORD通用身份/引用解析；没有完整P11业务schema | 语义层与机械身份层分离正确；不可声称已有完整P11 schema |
| 项目阶段生命周期 | project-manifest.phases.P11 | n2d_validation与项目总控 | 阶段级P11 | phase状态/验收字段检查 | 不等同于production工作位置或单项产物状态 |
| 文件级产物与版本 | production-state.artifacts；读取时文件SHA-256 | n2d_project records/query/context/affected | canonical Ref以scope/artifact_id/revision/sha256定位 | 显式引用、版本新鲜度与affected诊断 | 文件级版本与manifest版本不是同一个字段契约 |
| 通用产物登记 | artifact-manifest.artifacts | n2d_validation及阶段验收 | phase_anchor=N2D-P11、artifact_type=storyboard | 通用产物字段、路径、状态及依赖检查 | 保持P11单一storyboard阶段产物契约 |
| 任务定义 | task-definitions.json | n2d_resources.task/task_with_context | 完整task ID、依赖、required/conditional/context_choices | 资源装配与条件分支测试 | 旧纵向T01—T05已定义；横向21任务只是设计目标，尚未注册 |
| 资源定义 | resource-registry.json | n2d_resources.resource/_read_resource | resource ID、路径、anchor、include_nested_anchors、dependencies | 注册存在、依赖、提取和嵌套测试 | 当前注册仍是旧P11资源，不代表新八包资源已接线 |
| 锚点正文 | Skill/reference中的完整注释锚点及其标题范围 | n2d_resources.extract | 先查精确anchor，再按下一锚点截取 | test_n2d_resources及模块引用测试 | 精确命中与下一锚点边界正则是两层；新后缀ID当前仅前者兼容 |
| 技能入口/横向路由 | 各SKILL frontmatter、总控路由与workflow-anchors | 模型路由、validate_skills、路由fixture | 当前仅登记storyboard-development纵向P11入口 | skill routing、cross-stage fixtures | 新七个横向入口/模块索引尚未接线 |
| 项目任务日志 | project-template task-log.tasks | n2d_validation任务检查 | task_anchor | TASKS与task-log一致性核验 | P11 T05当前缺少模板预置，且TASKS常量仅T01—T04 |

## 4. 交叉发现与后续责任

### E06-01：P11纵向T05跨层记录不一致

- 维度：D2、D4、D7
- 状态：confirmed；严重度：S1
- 证据：
  - `task-definitions.json`定义`N2D-P11-T05`（约第999行起）。
  - `resource-registry.json`有对应任务锚点资源（约第273行起）。
  - 当前P11 SKILL/workflow-anchors及跨阶段fixture含T05。
  - `scripts/n2d_validation.py`第12行的`TASKS`将P11范围固定为T01—T04。
  - `project-template/00-project/task-log.json`第264—281行只预置T01—T04，没有T05。
  - `tests/test_n2d_resources.py`有旧T05资源装配测试，但这不能替代项目任务日志/阶段验证覆盖；`tests/test_n2d_validation.py`没有P11 T05任务验证。
- 影响：T05虽然定义并可装配，但项目验证器不要求/不覆盖它，模板也未预置其任务记录，造成任务定义与项目执行记录契约断层。
- 责任：I10机械接线；I11补充正反回归测试。
- 关闭条件：纵向P11 T01—T05在task definitions、TASKS、task-log模板、workflow/SKILL及项目校验中一致；横向任务仍不得被误设为每个项目的阶段必需任务。
- 是否阻塞I01-F：否；阻塞正式P11八包机械接线验收。

### E06-02：新专业完整ID未进入锚点截取边界正则

- 维度：D4、D5、D7
- 状态：confirmed；严重度：S1
- 证据：`scripts/n2d_resources.py`第72—78行的下一锚点正则只识别旧式`N2D-Pnn-Tnn/Mnn`；E-03已定义的目标专业ID形如`N2D-P11-ACT-M01`、`N2D-P11-REAL-M01`。精确锚点查询使用`re.escape(anchor)`，但后续边界检测不识别新格式。
- 影响：若多个专业模块/任务锚点共处一个reference文件，提取一个旧式或新式模块时可能无法在下一个新式锚点处截断，造成相邻模块串读/错误包含。不能把“精确锚点可命中”误判为“正文范围截取正确”。
- 责任：I10锚点/提取器接线；I11补充共文件边界、嵌套与负向串读测试。
- 关闭条件：新旧完整ID格式均可识别；新模块、同文件多模块、父模块含嵌套模板、相邻任务边界均有实际提取断言；无相邻章节泄漏。
- 是否阻塞I01-F：否；阻塞新专业资源正式注册和装配验收。

### E06-03：技能入口、任务ID、模块ID及目录数量仍有旧式机械假设

- 维度：D1、D3、D4、D7
- 状态：confirmed；严重度：S1
- 证据：
  - `n2d_validation.validate_skills`当前入口字典只登记storyboard-development的`N2D-ENTRY-P11`（约第468行）。
  - `n2d_validation.TASKS`及`test_module_reference_policy.py`的任务/模块正则仍基于旧纵向ID。
  - `test_skill_routing_consistency.py`第94—96行断言技能目录恰好10个；第25行及纵向映射只表达P11主技能。
  - `test_cross_stage_skill_routing.py`的skill路径字典与RT案例仍以当前技能集合为基线，没有七个新专业入口的真实自然语言正反案例。
- 影响：若直接新增七个专业skill而不同步扩展独立横向入口/完整ID验证，技能校验与路由回归将出现漏检或错误失败。
- 责任：I10入口/索引/完整ID接线；I11路由、负向和回归测试。
- 关闭条件：纵向15阶段映射保持原结构；七个横向入口单独注册/校验；完整任务和模块ID可验证；不再硬编码总技能数10；正向、混合、局部修订和负向路由用例齐全。
- 是否阻塞I01-F：否；阻塞I10/I11验收。

### E06-04：manifest与production-state双登记的写入责任仍未形成明确接口

- 维度：D2、D6、D7
- 状态：confirmed（缺口存在）；严重度：S2
- 证据：E-01区分`artifact-manifest.artifacts`与`production-state.artifacts`；前者由阶段校验器读取，后者由n2d_project查询/引用/affected读取。两者具有不同字段和用途，当前映射未证明存在一个统一写入调用者能原子更新两者。
- 影响：仅更新一侧可能造成阶段验收可见性与查询/引用可见性不一致；但不能据此假定应合并两种记录或新增同步器。
- 责任：I10实施设计时追踪现有写入命令/调用者；若现有流程已分别有意维护，则在接口契约中明确调用顺序和责任；I11增加一致性/缺失侧负向测试。
- 关闭条件：确认真实写入者、更新顺序、失败恢复方式和各自唯一职责；若无双写要求，明确哪些产物只进入其中一侧及其原因。
- 是否阻塞I01-F：否；阻塞涉及双登记的正式产物接线验收。

### E06-05：跨工作线共享声明由多个字段共同约束，语义需要在接线前固化

- 维度：D4、D6、D7
- 状态：confirmed（多层控制存在）；严重度：S2
- 证据：
  - `n2d_project.records()`第60—65行以artifact的`workline/shared_with`决定当前工作线是否纳入索引。
  - `build_graph()`第191—210行同时读取引用的`shared=true`及目标artifact的`access.shared=true`，决定跨工作线build edge是否允许。
  - E-02已将多工作线共享引用的`shared_with`与`Ref.shared`一致性列为E-06核对项。
- 影响：这些字段分别参与“记录是否进入当前工作线索引”和“跨工作线依赖边是否获准”，不能互相替代。目标访问声明、工作线白名单和引用方显式共享声明之间的组合规则需要明确，避免出现已授权但未索引、已索引但引用未声明等边界不清。
- 责任：I10共享资源/跨工作线引用接线；I11增加允许、拒绝、未声明及工作线隔离的正反测试。
- 关闭条件：明确三类字段的生产者、授权含义、必要组合和拒绝行为；测试证明无未授权跨线读取，也不误拒绝已授权共享。
- 是否阻塞I01-F：否；共享资源依赖图须记录其为建设/接线前置条件。

### E06-06：产物版本、记录版本与阶段状态是不同维度，不得互相替代

- 维度：D2、D5、D6、D7
- 状态：not_an_issue（现有职责分层正确）；需在后续接线持续保持
- 证据：
  - project-manifest.phases.P11记录阶段生命周期；
  - artifact-manifest记录通用产物类型、phase_anchor、path、version、status、source_refs、depends_on；
  - production-state记录文件级revision及工作线/任务上下文，查询时再计算SHA-256；
  - N2D-RECORD记录文件内业务对象身份与显式引用。
- 裁决：这些字段名称相似但对象层级不同。不能把artifact-manifest.version自动等同production-state.revision，也不能把阶段accepted等同每条产物/记录accepted。保留多层强化与职责分离，不建立第二状态机。
- 责任：I10保持现有接口；I11以跨层错配样例验证拒绝/诊断行为。
- 是否阻塞I01-F：否。

### E06-07：P11 storyboard阶段产物契约与横向专业任务边界一致

- 维度：D2、D3、D6、D7
- 状态：not_an_issue（现有设计边界正确）
- 证据：`n2d_validation.PROMPT_OUTPUTS["P11"] = "storyboard"`；E-01的产物映射及E-05第8节明确横向专业任务是P11主分镜内容/修订，不是七个新的纵向阶段产物类型。
- 裁决：继续使用`phase_anchor=N2D-P11`与`artifact_type=storyboard`。横向任务是否调用/完成，应独立记录，不得因此创建七种phase-level artifact type，也不得将所有21个横向任务设为每个项目的必需任务。
- 责任：I10/I11保持并测试。
- 是否阻塞I01-F：否。

## 5. E-01至E-05跨层闭环核对

| 核对项 | 结果 | 说明 |
|---|---|---|
| 字段生产者→记录容器→读取方 | 通过（职责分层） | M07/M08、N2D-RECORD、两种manifest、production-state的对象边界可区分 |
| task definition→resource registry→资源读取器 | 映射一致，目标包尚未注册 | 旧P11任务资源可追踪；新八包仍为未来目标，不宣称可装配 |
| 任务/模块锚点→正文截取 | 旧ID通过，新ID存在已确认兼容缺口 | 精确命中和下一锚点截断必须分别测试 |
| 条件资源→context_choices→正反测试 | 旧P11条件分支有测试 | 新专业任务条件尚未注册，必须在各专业包建设时提供触发真/假用例 |
| canonical Ref→uses/build_dependency→affected | 既有显式依赖机制边界清楚 | 不将fact_reference/review_baseline/narrative_continuity全部误作build edge；affected只诊断不自动写回 |
| 工作线共享→索引可见性→build edge授权 | 有多层控制，语义待接线固化 | 见E06-05 |
| P11 phase output→artifact manifest→P12消费者 | 阶段级契约一致 | P11主产物仍为storyboard；P12通过显式引用/版本消费 |
| 任务日志→TASKS→任务定义 | 存在T05不一致 | 见E06-01 |
| 技能目录→入口→横向任务路由→测试 | 新八包尚未接线，旧测试有硬编码 | 见E06-03 |

## 6. 七维审查结论

| 维度 | 本批交叉证据 | 结论 |
|---|---|---|
| D1 能力定义 | E-03目标入口/任务职责；E-05入口校验器现状；设计文档第2—3节 | 映射边界清楚；新skill description与入口的实际一致性留I02—I10建设验收 |
| D2 纵向流程 | E-01阶段产物/状态；E-02回退/版本；E-03 T01—T05；E-05 TASKS | 主产物/阶段契约清楚；T05记录断层为S1已确认 |
| D3 横向路由 | E-03七包21任务目标；E-05入口/路由fixture | 纵横分层设计明确；新入口和自然语言路由未实施，留I10/I11 |
| D4 锚点与资源装配 | E-03注册字段；E-04提取算法/嵌套；E-05正反测试要求 | 新完整ID边界正则不兼容为S1已确认；实际装配尚未执行 |
| D5 专业规则一致性 | E-01字段层级；E-02状态/依赖语义；E-03条件资源；E-04锚点截取 | 未发现将不同对象层级合并的设计冲突；新包规则与机械断言需I02—I11逐包验证 |
| D6 职责与事实源 | M07、manifest、production-state、N2D-RECORD、P12引用分层 | 主要事实源边界清楚；双登记写入责任及跨工作线共享组合仍需明确 |
| D7 测试有效性 | 当前测试清单、T05 fixture、嵌套提取测试、affected只读测试 | 旧机制有部分正反测试；新包ID、路由、共享和任务日志缺少真实回归覆盖 |

## 7. 问题总表与I01-F准入

| ID | 严重度/状态 | 问题 | 责任阶段 | 阻塞I01-F |
|---|---|---|---|---|
| E06-01 | S1 confirmed | P11 T05未进入TASKS及task-log模板 | I10/I11 | 否 |
| E06-02 | S1 confirmed | 新专业ID未进入资源提取下一锚点正则 | I10/I11 | 否 |
| E06-03 | S1 confirmed | 新skill入口/完整ID/目录数/横向路由测试仍为旧假设 | I10/I11 | 否 |
| E06-04 | S2 confirmed | manifest与production-state双登记写入责任未证实 | I10/I11 | 否 |
| E06-05 | S2 confirmed | shared_with、Ref.shared、access.shared的组合契约待固化 | I10/I11 | 否 |
| E06-06 | 无缺陷 | 阶段、产物、文件、业务记录版本/状态分层正确 | I10/I11保持 | 否 |
| E06-07 | 无缺陷 | P11 storyboard阶段主产物与横向任务边界正确 | I10/I11保持 | 否 |

**I01-F准入：通过。** E-01至E-05的映射对象、接口层级和主要缺口均已交叉核对；当前发现均可在共享资源依赖图中明确登记责任与建设顺序，不需要为完成共享资源依赖映射而先修改代码。I01-F不得把“非阻塞”解释为“问题已修复”，也不得宣称新八包已运行。

## 8. 明确未执行的验证

本批没有运行Python测试、pytest、CI、资源装配命令或真实项目阶段验证；没有对新八包进行运行时加载（因为新包尚未建设/注册）。上述结论来自固定源码版本、测试代码与映射文件的静态交叉审查。

I10/I11必须按本报告逐项补齐实际接线与运行测试；映射审计通过不替代运行时验收或用户对专业质量的验收。

## 9. 非目标与交付边界

- 未修改技能正文、description、task-definitions.json、resource-registry.json、schema、n2d_resources.py、n2d_validation.py、n2d_project.py、n2d_core.py或任何测试。
- 未修改项目manifest、production-state、task-log、production-config或历史作品。
- 未创建共享资源、专业技能包、路由、锚点或任务定义。
- 未新增第二套schema、状态机、任务日志、依赖系统或自动写回机制。
- 本报告仅交付E组接口交叉审计与后续责任清单。

**I01-E-06完成。E组映射层交叉审计通过；I01-F可启动。**
