# I01-E-01 P11产物字段与项目输出路径映射

## 1. 批次定位

- 父工单：Issue #244；父批次：I01-E；子批次：I01-E-01。
- 目标：将P11主产物、世界状态/镜头/面板等内容字段、Markdown机器记录、项目产物登记、项目阶段状态和配置输出路径逐层对应到当前仓库已存在的模板、项目样本、读取器及校验器。
- 本批只映射字段、路径和现存接口；不新增字段、Schema、模板、产物路径、状态台账或机械校验；不修改项目作品。
- 集成基线：`94f03283515c245c1bc9e6c98183e1522ba3b78e`；实施分支：`implementation/p11-i01-e01-artifact-fields`。
- 本批交付路径：`docs/implementation/p11-specialist-mapping/p11-artifact-field-and-output-path-mapping.md`。

## 2. 证据基线

| 来源 | Blob SHA | 本批核对范围 |
|---|---|---|
| `.agents/skills/storyboard-development/SKILL.md` | `1756501cdf96933968f68d820239fc4544400094` | P11主产物、归档路径解析、production状态文件、N2D-RECORD、P10资产查询、P12反馈及原任务恢复 |
| `.agents/skills/storyboard-development/references/storyboard-and-state-templates.md` | `ad9adc0037157a3bba3bf6e9bca068771c9b8199` | M07主数据、镜头字段、状态事件、空间、面板/故事板和映射 |
| `docs/implementation/p11-specialist-mapping/director-storyboard-core-mapping.md` | `837957477c62e4ead4c5faff8d423000dcbdcc21` | M07既有字段集合、产物路由、P11/P12边界 |
| `docs/implementation/p10-p12-artifact-routing-design.md` | `5919cad0e269b5536d07251a41bf1baf3884e4c8` | 项目归档根、状态文件、查询记录、用户正文与机器记录分区 |
| `scripts/n2d_core.py` | `cc35e3e45b3b35f57803af05a10d2b3106ebe78f` | 配置schema_version、project root、parts、state_path、output_paths、路径边界 |
| `scripts/n2d_project.py` | `9ac3c4850cea10b7c1851769fc71c051953e8767` | production-state记录读取、N2D-RECORD、storyboard类型、canonical uses、版本摘要 |
| `scripts/n2d_validation.py` | `b6e7384ca30a4424c3c6bc4621d6cdca724ab9ce` | project-manifest、artifact-manifest、phase及artifact字段校验 |
| `project-template/00-project/project-manifest.json` | `365e5df8f64ea7eed86de9edfdd49d8bfae6af93` | 项目阶段状态字段及配置文件路径指针 |
| `project-template/00-project/artifact-manifest.json` | `08944e0f51c515b2a160ffd22abef9ef99fda766` | 通用产物登记容器模板（初始空数组） |
| `project-template/00-project/task-log.json` | `60100948afd331ae6e0a741e282424c380dd75ad` | 任务锚点、任务状态及证据登记容器 |
| `projects/san-sui-ping-yao/00-project/production-config.json` | `c3ef3804576a8ab93f1a7bc19a315e2175e4847e` | 实际项目production状态文件路径及P10/P11输出路径 |
| `projects/san-sui-ping-yao/00-project/production-state.json` | `aec7150f45efdce8f3afb110677c439da4c70fba` | 实际项目生产状态与P10 artifact登记；当前尚无P11产物记录 |
| `projects/san-sui-ping-yao/00-project/project-manifest.json` | `dd478b2585dd3149b9319de681f55813f4d51955` | 实际项目P11阶段状态；当前为pending |
| `projects/san-sui-ping-yao/00-project/artifact-manifest.json` | `e87f6c73cddb464d8c15067d913a709b5ea3861a` | 实际项目通用产物登记；107项现存记录中没有P11/storyboard记录 |
| `tests/test_p10_p12_artifact_routing_acceptance.py` | `0ee6524989b23a8703714683da20ff1dce6a2c98` | P10—P12隔离验收样例：P11 storyboard产物路径、N2D-RECORD、生产状态记录、P12 uses引用及回退 |

本批未发现独立的P11产物JSON Schema文件。下述“字段”分别来自现有模板、配置/状态文件读取器、校验器和测试样例；不得把它们合并称为一个已经存在的P11 JSON Schema。

## 3. P11产物与四层项目记录的关系

P11文字分镜是主产物。它可以同时承载镜头/节拍/世界状态内容，以及供查询器读取的N2D-RECORD JSON围栏；但以下四种项目管理记录不是同一对象，不能互相替代：

1. **project-manifest.json：** 项目总体元数据和各阶段生命周期状态。
2. **artifact-manifest.json：** 跨阶段通用产物登记与依赖/来源元数据，供项目校验器检查。
3. **production-state.json：** 当前production工作线下可查询的文件登记，供project query/context/affected读取；路径由production-config.json指定。
4. **P11 Markdown内N2D-RECORD：** 文件中的单条结构化业务记录，供读取器解析镜头/故事板等对象及其显式引用。

`workflow-state.md`是可选/兼容派生视图，不是另一份阶段状态事实源；`task-log.json`记录任务执行状态和证据，不是产物内容数据库。

### 3.1 记录层级与字段归属

| 层级 | 当前正本/读取方 | 主要字段 | P11用法与边界 |
|---|---|---|---|
| 项目配置 | production-config.json；`n2d_core.load_config/validate_config` | `schema_version`、`project_id`、`title`、`root`、`parts.production.state_path`、`parts.production.output_paths`、`inputs.script_ref`、`inputs.scope`、`inputs.workline` | 决定项目根、生产状态文件、storyboards输出根和当前工作线；不在P11源稿内另造配置 |
| 项目阶段 | project-manifest.json；`n2d_validation` | `phases.P11.status`、`auto_validation_status`、`content_review_status`及验收证据字段 | P11生命周期状态在项目manifest；不能用production-state.current_phase替代阶段验收 |
| 通用产物登记 | artifact-manifest.json；`n2d_validation` | `artifact_id`、`artifact_type`、`phase_anchor`、`path`、`version`、`status`、`source_refs`、`depends_on`、`updated_at` | P11主产物类型对应现有校验器的`storyboard`；记录产物身份、阶段、路径、版本、状态及依赖 |
| 工作线生产登记 | production-state.json；`n2d_project.records/query/context/affected` | 根字段`schema_version`、`project_id`、`part`、`current_phase`、`status`、`workline`、`range`、`artifacts`、`open_questions`、`current_task`、`next_phase`、`validation`；每个artifact至少使用`artifact_id`、`path`、`revision`、`kind`、`workline` | P11源稿需以`kind=storyboard`登记；记录是文件级查询索引，不是镜头/状态的重复台账 |
| Markdown业务记录 | P11产物文件；`n2d_project.records` | `<!-- N2D-RECORD: ID -->` + JSON围栏；payload至少有`id`、`kind`；可包含`uses`及业务字段 | 一份P11源稿可包含一个或多个业务记录；记录ID须在同一工作线唯一 |
| P11专业内容 | M07/TPL-SHOT/TPL-STATE/TPL-SPACE/TPL-PANEL | `scenes`、`beats`、`shots`、`actions`、`instances`、`state_events`、`panels`及镜头/状态/空间/面板字段 | 这是P11专业业务内容，不是production-state顶层字段或artifact-manifest字段 |
| 任务追踪 | task-log.json；`n2d_validation` | `task_anchor`、`status`、`evidence` | 记录N2D-P11-T01—T05任务状态及证据；不承载分镜正文、镜头状态或产物版本 |

## 4. P11主产物专业字段映射

### 4.1 M07已明确的主数据集合

| P11对象/字段 | 现有来源 | 字段语义 | 结构化状态 |
|---|---|---|---|
| `scenes` | M07主数据与逐镜模板 | 场景对象/场次容器 | 模板明确；读取器未对其定义固定schema |
| `beats` | M01导演节拍、M07主数据 | 场内节拍及叙事任务 | 模板/映射明确；无独立P11 JSON Schema |
| `shots` | TPL-SHOT | 逐镜文字分镜主数据 | 主产物明确；隔离验收样例使用该字段 |
| `actions` | M07主数据、动作相位库 | 镜头内可见动作/相位内容 | 专业模板明确；无独立固定schema |
| `instances` | M07状态/实例语义 | 资产实例、持有、位置等动态实体引用 | 语义明确；不得复制P10静态资产母版 |
| `state_events` | TPL-STATE | 前态、可见原因、后态、生效顺序、继承范围 | 事件模板明确；不是production-state的根级字段 |
| `panels` | M08/TPL-PANEL | 故事板/预演面板及其镜头/相位映射 | 仅当storyboard_artifact=true且交付范围包含面板/预演时产生 |
| `camera` | TPL-SHOT | 摄影机位置/观察方向/高度、景别、起终构图、运镜等 | 镜头对象内的专业内容；字段细分按模板适用性表达 |
| `beat_refs` | M07映射接口 | 镜头引用的节拍 | 引用关系，不等于任务dependencies |
| `state_event_refs` | M07映射接口 | 镜头/相位关联的状态事件 | 引用关系，不等于build_dependency |
| `source_refs` | M07映射接口及通用artifact登记 | 剧本/资产等上游来源 | 与N2D-RECORD内canonical `uses`、artifact-manifest的`source_refs`分层，不能混成同一字段 |
| `projection_ref` | M07摄影投影接口 | 世界空间事实到摄影画框投影的引用 | 摄影投影，不创建第二份世界状态 |

以上字段名来自D-01映射和现有M07接口说明。只有实际读取器/Schema明确解析的字段才可称为机械字段；其余是已定义的专业模板/业务字段。不得因为名称出现在映射文档，就假设当前解析器已校验字段类型、必填项或嵌套结构。

### 4.2 逐镜主模板中的字段组

TPL-SHOT当前为单一逐镜文本模板，包含：
- 场ID/节拍ID、镜ID；
- 预计时长（预算）及剪辑顺序；
- 叙事任务、景别；
- 摄影机位置/观察方向/高度；
- 必要焦段与景深；
- 起幅构图及可见主体/背景；
- 主运镜目标、路径、速度及终幅；
- 表演/动作起势、过程、接触、结果及反应；
- 原台词/说话者/画内外/语义气口；
- 环境声/动作声/必要声桥；
- 状态事件引用；
- 切点或连续运动意图。

字段按适用性填写；不因模板列出字段而虚构对白、动作、光源、精确距离或实测时长。P11镜头剪辑意图与EDIT专业剪辑方案、P12生成段时间域分开。

### 4.3 状态事件、空间与面板字段

- TPL-STATE：场入口快照按需记录人物身份/造型/伤损、位置/朝向/姿态、道具实例/持有者/手位/落点、空间可变物及持续特效；事件记录镜/相位ID、实体ID、前态、可见动作/原因、后态、生效顺序和后续继承范围。
- TPL-SPACE：场景资产版本、固定方位基准/垂直层级、门窗/通道/障碍/固定物/真实光源、人物初始位置/朝向/视线/姿态/手位/事务、群体区域/实际人数/密度、关键道具/承托、轴线/机位可用区、节拍路径及场末变化。
- TPL-PANEL：管理头包含预演用途/风险、源场/镜版本、面板ID到镜ID/相位/时刻映射、实际参考素材状态；正文按格位组织独立画面描述。面板边界不隐式创建镜头或剪辑点。
- 七态动作相位库：起始、过程、接触、顶点、结果、反应、出口是可选可见相位，不是七镜要求，也不自动成为结构化镜头/剪辑字段。

## 5. 产物文件路径与配置映射

### 5.1 路径解析正本

P11归档根来自当前项目配置：

1. 读取production-config.json的`root`，以配置文件所在目录解析项目根。
2. 读取`parts.production.output_paths.storyboards`作为P11分镜根。
3. 若配置未声明storyboards，P11 SKILL现有回退为项目根下`P11-storyboards`。
4. 按实际集号使用`episode-001.md`等稳定文件名；非分集作品使用已确认的稳定场次号/批次号，不伪造集号。
5. 只有交付范围包含预演附件时才创建`previews/`；纯文字分镜不创建空目录。
6. 记录中的`path`相对项目根解析；读取器通过`inside(root, path)`拒绝越界路径。

### 5.2 现存配置实例

`projects/san-sui-ping-yao/00-project/production-config.json`当前：
- `root = ".."`（相对配置文件目录）；
- `parts.production.state_path = "00-project/production-state.json"`；
- `parts.production.output_paths.assets = "06-production-prompts"`；
- `parts.production.output_paths.storyboards = "07-storyboards"`；
- `inputs.workline = "yonger"`；
- `inputs.scope = "episode-01"`。

因此该项目P11分镜根由配置解析为项目根下的`07-storyboards`，不是由技能临时创建第二套目录。测试隔离项目使用`P11-storyboards`只是其测试配置显式声明的路径，不是所有项目固定目录名。

### 5.3 项目样本当前状态

- 当前《新平妖传》production-state.json登记9项P10产物，没有`kind=storyboard`记录；P11尚未开始。
- 当前project-manifest.json的`phases.P11.status`为`pending`。
- 当前artifact-manifest.json有107项通用产物记录，没有`phase_anchor=N2D-P11`或`artifact_type=storyboard`记录。
- 这些是本批核对时的样本事实，不表示P11设计缺失；该项目当前生产状态仍处于P10。
- tests/test_p10_p12_artifact_routing_acceptance.py提供隔离测试实例：显式配置`storyboards`路径、P11文件、production-state中的`kind=storyboard`记录，以及Markdown中`kind=storyboard`的N2D-RECORD业务记录。该测试不是已完成作品产物，不可当作真实P11交付。

## 6. 通用artifact-manifest字段与P11映射

`n2d_validation.py`当前对artifact-manifest条目要求以下字段：

| 字段 | 当前校验/语义 | P11映射 |
|---|---|---|
| `artifact_id` | 必须存在且唯一 | P11主分镜产物稳定ID |
| `artifact_type` | 当前P11提示词输出类型映射为`storyboard` | P11主产物类型 |
| `phase_anchor` | 用于阶段归属/校验范围 | `N2D-P11` |
| `path` | 解析实际项目文件并检查存在性 | 与production-state记录及配置输出路径指向同一源稿 |
| `version` | 产物版本 | P11源稿版本；与文件内容SHA/production revision不是同一字段 |
| `status` | 必须属于现有ARTIFACT_STATES | 产物生命周期状态 |
| `source_refs` | 数组；逐项核对source-manifest中的来源ID | 上游剧本/资产来源登记 |
| `depends_on` | 数组；核对依赖产物存在、路径及显式版本 | 构建依赖，仅用于真实先行构建关系 |
| `updated_at` | 必须存在 | 产物登记更新时间 |

注意：
- artifact-manifest的`source_refs`为来源ID列表；production-state中没有同名必需字段；N2D-RECORD中的`uses`是带scope/artifact_id/revision/sha256/record_id的canonical引用，三者不是同一结构。
- artifact-manifest的`depends_on`可使用产物ID或带版本的对象；N2D-RECORD的`uses`是事实/素材引用，不应自动转成构建依赖。
- P11 phase output类型在当前`PROMPT_OUTPUTS`常量中为`storyboard`；此常量是校验器代码配置，不是外置JSON Schema。
- 当前artifact-manifest模板只是`{"artifacts":[]}`容器；字段约束由校验器代码执行。

## 7. production-state与N2D-RECORD读取映射

### 7.1 production-state文件级登记

`n2d_project.records()`从配置指定的production状态文件读取：
- 状态文件的`project_id`必须与配置项目一致，`part`必须为`production`；
- 根据请求workline筛选artifact；跨工作线访问必须通过`shared_with`明确授权；
- 仅读取kind属于现有允许集合的登记文件，其中包括`storyboard`；
- 每条登记需提供可解析的`path`，文件内容UTF-8读取并计算SHA-256；
- 返回source_locator包含artifact_id/path/record行号，version包含revision/sha256；
- 同一工作线内N2D-RECORD ID不得重复。

文件级登记与业务记录的对应关系：

| production-state artifact字段 | 作用 |
|---|---|
| `artifact_id` | 文件级稳定产物ID，供canonical Ref定位源文件 |
| `path` | 文件相对项目根路径，读取器实际读取此文件 |
| `revision` | 文件版本标识，参与canonical Ref版本核对 |
| `kind` | 文件类型；P11使用`storyboard` |
| `workline` | 记录归属工作线 |
| `shared_with` | 可选共享工作线列表；无共享授权不跨工作线消费 |

### 7.2 Markdown内N2D-RECORD业务记录

当前读取器只识别显式记录锚点后紧接JSON围栏：
`<!-- N2D-RECORD: RECORD-ID -->`，空行可选，随后`json`围栏。
解析payload要求：
- payload必须为JSON对象；
- payload.id必须与锚点ID相同；
- payload.kind必须属于读取器允许集合，其中包括`storyboard`；
- 重复JSON键及非标准JSON常量拒绝；
- `uses`中引用必须为canonical Ref并解析到同项目、同工作线或明确共享的目标记录；
- 若引用含revision/sha256，与当前源记录版本不符时报告`STALE_REFERENCE`；
- 查询器仅校验现有通用记录最低身份字段；对`storyboard`未定义专属必填的scenes/beats/shots/state_events结构校验。

当前测试样例中的P11记录示意使用`id`、`kind=storyboard`、`schema_version=1`、`scope`、`uses`、`scenes`、`beats`、`shots`、`actions`、`instances`、`state_events`等字段。但样例中的`schema_version`及各业务字段不是读取器当前强制校验的完整P11 schema；后续E-05记录测试覆盖差异，E-06统一审计。不得在本批把样例扩展成新的正式schema。

### 7.3 用户可复制正文与机器记录分区

- Markdown正文/标题/表格/可复制分镜内容是用户可读交付。
- N2D-RECORD锚点与JSON围栏属于同一源文件内的机器记录区。
- 管理头、N2D-RECORD、JSON不得混入可复制投喂正文。
- 机器记录必须描述真实存在的镜头/面板/状态/引用，不为满足查询器而编造事件。
- 不另建index目录、P11 JSON台账或完整正文副本。

## 8. P11阶段状态、任务日志与兼容视图

| 文件/对象 | 当前职责 | 本批结论 |
|---|---|---|
| project-manifest.json | P11阶段status、自动核验状态、内容审查状态及接受证据 | 阶段状态正本；不能由production-state.current_phase推断accepted |
| task-log.json | 以task_anchor记录任务status/evidence | 任务级进度；与artifact_id/业务记录ID分开 |
| workflow-state.md | 阶段状态派生/兼容视图 | 不作为第二事实源；不得追加历史日志 |
| production-state.json current_task/open_questions | 当前production任务位置与未决问题/恢复信息 | 工作线级当前执行上下文；不是完整任务历史库 |
| artifact-manifest.json | 跨阶段产物及依赖登记 | 产物级状态/版本/来源/构建依赖；不替代N2D-RECORD |

**发现一项待E-03/E-05复核的编号覆盖差异：** workflow-anchors.md及P11 SKILL列出`N2D-P11-T01`至`N2D-P11-T05`五个任务；但当前`n2d_validation.py`的TASKS常量为P11任务T01—T04，project-template/00-project/task-log.json也只预置P11-T01—T04。该差异不在E-01修正，必须进入I01-E-03（任务登记映射）及I01-E-05（校验器/测试编号假设映射），不得因当前文件或脚本只列四项而删除T05协调任务。

## 9. P11产物字段链路总表

| 数据/字段 | 唯一正本 | 使用/读取方 | 是否当前机械校验 | 本批结论 |
|---|---|---|---|---|
| 场/节拍/镜头/动作/实例/状态事件/面板 | P11主分镜源稿M07/M08 | P11各专业包、P12、P14 | 仅N2D-RECORD身份/通用引用解析；无完整P11业务schema | 专业模板明确，结构化校验范围不足；不另建第二套业务台账 |
| 世界状态入口+事件+出口 | P11 M07/TPL-STATE | BLOCK/ACT/CAM/REAL/MARTIAL/FANTASY/EDIT及P12/P14 | 无完整事件语义自动校验 | M07唯一事实源；具体专业状态语义由后续专业包提供 |
| 镜头摄影投影 | P11镜头对象中的camera/projection_ref | CAM、EDIT、P12 | 无完整摄影几何schema | 不将摄影投影与世界空间事实混同 |
| 面板/预演 | P11 M08/TPL-PANEL | P12按映射编译 | P11 storyboard_artifact布尔条件由现有任务装配处理；面板内部schema未被通用读取器完整校验 | 仅显式交付范围调用，不把面板当镜头/切点 |
| 文件级artifact身份/版本 | production-state.artifacts | project query/context/affected | 是：登记路径、revision、workline、kind、文件SHA和记录结构 | 供显式查询/引用，不推断语义影响 |
| 通用阶段产物登记 | artifact-manifest.artifacts | n2d_validation | 是：artifact_id/type/phase/path/version/status/source_refs/depends_on/updated_at | 与production-state分层，不能只更新其中一处就假设另一处同步 |
| 阶段生命周期 | project-manifest.phases.P11 | n2d_validation及项目总控 | 是：状态值、验收证据等 | 与当前工作线状态分离 |
| 任务状态/证据 | task-log.tasks | n2d_validation | 是：task_anchor及evidence引用 | T05登记覆盖差异留后续批次 |

## 10. 本批结论、缺口与后续责任

### 已确认

1. P11文字分镜是主产物，M07/M08专业字段来自现有模板；P11不存在独立完整JSON Schema文件。
2. P11归档根必须由实际production配置的`output_paths.storyboards`决定；当前《新平妖传》样本为`07-storyboards`，不能把测试中的`P11-storyboards`当成所有项目固定目录。
3. artifact-manifest、production-state、project-manifest、task-log、N2D-RECORD和workflow-state承担不同职责；不可合并或互相替代。
4. production-state登记`kind=storyboard`文件，文件内N2D-RECORD使用`kind=storyboard`业务记录；两处kind处于不同层级。
5. artifact-manifest的通用P11产物类型为`storyboard`、phase_anchor为`N2D-P11`；其必需字段由现有校验器代码检查。
6. N2D-RECORD当前只对业务记录身份、kind、引用解析及版本新鲜度进行通用检查；未建立完整P11 scenes/beats/shots/state_events schema。
7. 《新平妖传》当前P11尚未启动，生产状态和通用产物manifest都没有P11正式产物记录；隔离测试样例仅用于说明已有查询契约。

### 遗留项

| 遗留 | 责任批次 | 处理要求 |
|---|---|---|
| P11任务T05在workflow/SKILL与TASKS常量/task-log模板之间覆盖不一致 | I01-E-03、I01-E-05 | 逐一核对任务定义、task-log、校验器任务数及相关测试；本批不擅自更改 |
| N2D-RECORD storyboard业务字段无完整专属schema | I01-E-05、I01-E-06 | 区分有意保持开放的专业内容与机械身份字段；不得未经设计新增平行schema |
| artifact-manifest与production-state双登记的更新关系/调用者责任 | I01-E-02、I01-E-05 | 映射现有更新流程及校验边界，确认是否由同一现有操作负责；不假设自动同步 |
| 状态事件、引用与build_dependency语义及版本影响 | I01-E-02 | 逐项映射n2d_project及其诊断边界 |
| 资源ID、模块锚点、嵌套提取及条件装配 | I01-E-03、I01-E-04 | 依据现有task/resource读取器和测试，不在本批接线 |
| 现有验证器任务编号硬编码与八包新任务目标 | I01-E-05 | 映射现有编号假设、缺口和后续真实实施影响 |

### 本批非目标

- 不新增或修改P11 JSON Schema、project-manifest/artifact-manifest/production-state字段。
- 不修改production-config、P11目录、项目manifest、task-log或任何作品。
- 不修改task-definitions.json、resource-registry.json、N2D-RECORD读取器、锚点提取器、校验器或测试。
- 不把D-01中的专业字段清单宣称为现有机械schema。
- 不提前设计新状态机、任务恢复台账、artifact index或自动依赖推断。

**结论：I01-E-01完成P11产物字段与项目输出路径的映射交付。该结论仅为字段/路径映射完成，不表示P11产物schema、状态接口、资源注册或机械接线已经实施或通过运行时验收。**
