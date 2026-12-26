# 制作独立建档、静态特效编译与专业材料送读整改设计

[联合审查](../audits/skill-system/production-entry-and-reading-audit.md) · [联合补验 #1016](https://github.com/dehuadong/novel-to-drama/issues/1016) · [治理 #888](https://github.com/dehuadong/novel-to-drama/issues/888) · [索引 #742](https://github.com/dehuadong/novel-to-drama/issues/742)

## 1. 目标、来源和决策

在同版独立安装上保存原授权、工作线、集界和修订位置。建档命令必须能核受限场稿；静态特效命令必须能返回合法单态文字及真实核验范围；每批方法须能完整读回并按实际发送量报账。沿用[前序设计第 2、5–9 节](production-scope-evidence-design.md)、[首次调度修订](p10-entry-revision-design.md)、[自然语言补验](p10-p14-natural-language-joint-acceptance.md)及[四层规范](../standards/skill-gate-method-collaboration.md#method-proof)。不改变技能归属、用户决定、原文、板式、模型或正式阶段门。

### 1.1 对标取舍

依据[对标研究 E01、E02、资产与执行方法](../research/production-stage-method-equivalence.md#method-origin)及[修订后的方法追溯](../audits/skill-system/production-method-traceability.md)。固定对标为老李漫剧 lixiaoxiao9888-create/manju-laoli-skill 的 cbc8e437bf3404b8dad4c0694977e1b954f08127。来源仅留开发区。

|原责任与位置|保留与本仓替代|不采用及原因|
|---|---|---|
|[开工凭据 CT1-P0A 及实际核验](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/audit_contract.py#L145-L200)|开工必须调用真实校验，依赖不可用时说明缺口。由本仓登记器装配，复读授权、两板与受限稿，再算预览|不按参考阶段号直映，不以缺模块为降级放行依据。独立进程、令牌和在途保护属于本仓要求|
|[资产对象及分类 CT2](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/audit_contract.py#L72-L80)|按对象分类核实物。用本仓图号、正文块、风格决定与来源关系做复读|参考中的场景和道具版式不能证明自由单态特效应有固定槽。单态、封套和登记差异由本仓资产方法裁定|
|[完整章节切片](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/slice_context.py#L134-L175)与[预算报账](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/slice_context.py#L234-L286)|保全方法结构和分批依据，分列全读、实际输入、输出、余量。以本仓同源区间复原和 Unicode 码点实计替代估算|不照搬软行限、token 折算、固定输出数和分页通过。方法可定位并不代表模型已通读，同一不可分动作链不能截断|

### 1.2 责任与变更边界

三个工单各一条实施分支、一个独立 PR，建议 #1059 → #1060 → #1061。前两项共用命令和报错边界，先固定初始化，再验图像封套。第三项以修订后的安装和方法正文重新计量。三单无相互放行依赖，上一单故障不得掩盖下一单的原始对照。各单按最新主线复查差异，单独授权实施和合并。下文脚本默认位于 storyboard-director/scripts，资源注册及任务定义在该技能 references。跨包只走技能身份和登记位置。不得更改作品、直接重写集档、扩大输入授权、取消既有审查或重做动作专业包。

<a id="init"></a>

## 2. [#1059](https://github.com/dehuadong/novel-to-drama/issues/1059) 独立初始化与总控同门

**入口与触发。** storyboard-director/SKILL.md#N2D-P0B-T05 指向 production-cli.md 的正式分集建档说明。已有工程先核配置、剧本授权、集目、活动修订与立项差异。遇受限稿读 storyboard-director/references/production-cli.md#N2D-FIRST-ENTRY 和 storyboard-development/references/world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT。读取专业规则不授权发布或解除保护。

**单一装配路径。**

1. production_runtime.py 的注册表、技能身份、载入顺序、路径及同名模块校验为唯一来源。把项目建档的共同装配放到 audit_contract.initialize 进入 plan 之前，直接 Python 调用也覆盖。调用既有 load_registered_modules，重复调用须安全。不得靠先运行另一命令、修改 sys.path、固定安装目录或兜底搜索。
2. production.py 对 audit --init 在全量模块预载前进入同一建档分派和错误边界。保留其他命令与库调用的正常装配，保证 main(argv) 与脚本实调同一处理器。独立 --legacy 仍是分离只读预览，不使用项目授权或创建文件。参数互斥、缺参、帮助、独立总审和任务估算保留原分派。
3. 仅在装配边界捕获已知的模块缺失、依赖导入、路径越界、身份冲突和载入失败。保留原错误归因与缺失技能路径，不将场稿内容错误包装成安装错误。按原登记顺序中止，移除载入失败的半成品，不替换来源不符的缓存。不得以空模块、空镜表或跳过 scene_columns 继续。
4. 两入口同走授权和 checked_state，按原条件核实场稿表头、两件摘要、恢复身份、上游依据与原始决定。先返回真实第一处失败，再由原责任方修复。授权缺失与无受限稿均不能自动创建稿件。计划仅列合法差异，禁止使用新令牌覆盖旧版差异。应用沿用锁内重算及原写入顺序；中断后读回已有文件，重新预览剩余差异。没有变化不得重建工程或重编号。
5. 成功沿用 PREVIEW / INITIALIZED、退出 0。运行时问题为 BLOCKED、退出 1，保留顶层 code、message 并给结构化诊断，禁止空标准输出或裸 traceback。已有待决定、缺令牌等退出 2 语义不变。两端相同输入的对象、状态、差异、预览令牌及责任应一致，不能只比较退出码。

**下游与验收。** 在隔离安装、非仓库工作目录、无环境路径补丁、每次新进程条件下，重放审查 2.1 三组两集双入口的 12 个格子。原版乙两集均须报告 DELIVERY_BASELINE_CHANGED，订正后以及甲对照均须可预览。另核在途修订与无在途、单集、撤权、受限稿缺页、摘要或表头损坏、真实缺模块、同名错源、非法路径。以合法状态另建副本互换两端预览令牌应用，覆盖陈旧令牌拒绝、写索引前中断与原位续做、重复调用无新增写入。核交付/00_立项包.md、分集登记、总索引的计划与实写集合完全一致，其他产物、工作线、原任务、恢复号、修订和决定未变。恢复安装后复核原入口、开工五项、限定 P10、分集与全片，独立阅读立项约束是否仍足以接续原任务。不得把旧状态保护性失败记为安装回归。

<a id="vfx"></a>

## 3. [#1060](https://github.com/dehuadong/novel-to-drama/issues/1060) 静态特效文字与覆盖事实

**判型先于编译。** visual-asset-prompt-design/SKILL.md#N2D-P10-T04 先核来源及当前帧用途。按 visual-asset-prompt-design/references/scene-prop-vfx-assets.md#N2D-P10-M05 判为独立单态后，装配实际 static_vfx 分支、选定风格及 visual-asset-prompt-design/references/image-prompt-delivery.md#N2D-P10-M07。连续发力、效果演进、镜头变化和结果交分镜与视频提示词。仅有静态图不自动触发武打或术法任务。

**结果契约。**

|入口|有权报告的事实|不可推断|
|---|---|---|
|独立 compile image --input|asset_type 为 static_vfx，base，无 template_id。成功时 result.coverage 固定含 kind 为 static_vfx、prompt_blocks 为 1、references 为本次声明列表长度、reference_checks 为实际检查条目数。顶层 coverage 与其同值|没有固定槽，不返回 slots 或 provided_slots。引用条数不是素材数、绑定数或核准数。空列表允许为零|
|已登记的四参数编译|继续从定位的唯一正文块、图号与配对记录核来源和版本。保留原 image_body_reviews、sources、record_id 及现有顶层 coverage 语义，未提供的统计不补造|登记引用不是独立 references 的复刻，不对两个不同结构强求字典相等|
|普通模板、派生及其他编译类型|保持各自原协议，普通图沿用 slots、provided_slots|不改视频、声音、预演或交付的专用覆盖|

production_compile.py 的静态分支在原有正文与引用检查后生成上述事实。风格卡、转译依据、版本和继承检查按适用条件全部有效才可成功。production.py 不以全局空字典掩盖缺失；独立静态结果的覆盖缺失或与原事实不符须给内部契约错误，禁止带出可当成功消费的正文或写文件。原输入不合法时仍优先保留具体诊断。JSON 保留 semantic_status=NEEDS_REVIEW、media_readiness=NOT_APPLICABLE、acceptance_status=NOT_ACCEPTED，text 只交相同正文。文本失败时沿用结构化错误通道。保留源文件保护、输出原子写和输入互斥。

**验收。** 乙直两个原输入分别验证 JSON、text、标准输出及写文件，固定同版登记正文逐字对读，校验图号、风格、引用用途和来源，乙总另两图作异工程对照。合法空引用、多个引用及计划状态分别核实际计数，不能把检查行数写成引用数。空正文、内部占位、模板与派生混入、错误引用、伪挂载、过期风格、冲突转译、缺项目依据、错图错块和损坏返回结构均做单变量失败与原门修复。普通图、派生图与其他命令不变。独立复读同版附着位置、尺度、受光、可见状态和不应出现的内容，回 P11 动作相位及 P12 素材引用处区分出现与消退。缺真实下游仅登记未评，编译通过不能证明效果成立。

<a id="reading"></a>

## 4. [#1061](https://github.com/dehuadong/novel-to-drama/issues/1061) 同批内含方法完整供读

### 4.1 适用对象与不变量

在 storyboard-director/references/production-cli.md#N2D-TASK-DELIVERY-AUDIT 和其实际装配的 TASK-INPUT-BUDGET 中明确读法与恢复。保留 storyboard-director/references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT 的条件判定。专业任务先核真实现场、原要求、同版场稿和待修意见，再确认触发条件。无论入口、专业或阶段，只有使用同一送读函数且满足以下证明条件的块可复用。

- task 返回的必读、命中的条件方法、依赖、预算方法、模板及原始顺序完整保留。每个方法 ID、路径、锚点、版号、定义版、来源、逻辑 size 和 revision 均保留。直接请求单个子模板仍取完整正文。禁止通过关闭嵌套读取、删登记、删方法、改必读为按需、截短例外或删除专业复核来缩量。
- 本单只处理同批内完整包含的方法正文。不跨批、跨文件、跨技能、跨源修订、跨授权范围复用。不把人读稿与 JSON、方法与剧本、原稿与修订意见、同文异处或不同专业强化规则相互抵消。相同摘要不是同位置证明。保留必要上游、校验原件及其各自使用目的。
- 单位仍为最终发送字符串的 Unicode 码点。预算可用量等于 limit 减 reserve 和 output，等于边界可装。原文、换行、分隔、标头、转义、请求、定位和实际重发全部计入。模型、集时长、视频提示词限额不参与替算。

### 4.2 来源证明与确定性选择

1. 在 production_resources.py 同一个提取器内取得内部定位信息，沿用现有可见标题、注释锚点、围栏、层级及 include_nested_anchors 的判断。源身份取登记解析的技能名、完整资源路径与本次同一实际文件快照，保留原件摘要。用提取器实际解码及换行规则得到的同一文本计算零基半开区间。原始字节摘要用于版本护栏，文本坐标不得当字节。全文件以完整区间表示。禁止靠事后全文搜索第一处命中推断来源。
2. 由 slice_context.assemble 在内部把来源证据与方法逐项对齐。检查原区间文本、长度、revision 和资源版本。独立锚点可以各有自己的版号，但两者必须分别符合本次注册表且来自同一源快照。仅无可证位置而现行方法可完整读取时，照常发送全块。已知源漂移、歧义锚点、正文与修订不符则拒绝并回原资源；不得自动选另一份同名资源。
3. 先收齐一批的逻辑方法表，再按同一来源比较区间。只有严格完全包含、子块非空、以相对坐标回取与子块原文逐字相同才可选。部分交叠、等长不同身份、相邻或仅首尾相似均不合并。多个容器取覆盖长度最大的完整父块，同长取原序号最小者。父本身必须完整实发，三级嵌套直接指最外实发块。无循环，无跨批指针，不改变判型顺序。
4. 选择只依赖本批材料与实际编码成本，不依赖预算是否恰好差几个字。替代行不比原块短时保留原文。父后子先也保留逻辑位置，先看完整批，再在原子任务位置读回指定区间，不能以看到后文为由改变本次授权或任务次序。

### 4.3 发送格式、回读和旧账

原块继续为 methods、一个空格、紧凑 JSON 数组 [path,anchor,version]、换行、正文、换行。完整内含块改为一行 **method-ref**，一个空格后是紧凑 JSON 数组 [path,anchor,version,parent_index,start,length]，末尾一个换行，不接空正文行。编码沿用 slice_context.encode。parent_index 是同批逻辑 methods 的零基下标，start 和 length 针对该父正文，不含父标头。保留原有其他块和顺序。此为发给执行者的材料定位，不进入作品正文、图像提示词或对外交付。

- 构造时由结构化块确定边界，不能在任意正文上用字符串拆分寻找伪标头。按逻辑表逐项验证目标属于本批、为实发方法、类型正确、坐标非负且不越界、同源包含及回取摘要相符。没有正文的定位不可单独消费。独立审计从正式输入和同版方法重新构造，不能信任旧指针或自报节省量。
- 标头保留路径、原锚点和版本，执行者按同批父章中该标题或模板读取，无需手数偏移。需要单独取用时由原资源入口取完整正文。实际再发送给模型须在对应批实计。专业复读者须能按每个逻辑方法还原正文，不能仅证明偏移可算。
- 仍按实际字符串计算 costs.methods、costs.packaging、shared、input、remaining、largest、批次摘要、单批对照、累计和 repeated_shared。定位行全计入包装，复用子块的逻辑长度不再进入实发方法费。method_stamp 仍覆盖完整有序方法元数据。每批独立选取，禁止用上一批已读作免费前提。
- 变更发送规则统一标记 unicode-codepoint-v3，预算方法资源同步升版。沿用既有预算与回执容器，无平行台账。已存在的 v2 账单保留历史，当前任务不得沿用旧预览、旧摘要或仅替换算法名。未触发复用的任务也按新算法重算，单列由预算方法文字变更引起的差值。旧版在途任务依原 recovery_id、原输入与授权复核，按现行重入机制重取预览并重放；不伪造完成，不改已签事实。
- production_contract.measure、evaluate、verify_budget、registered_duties 及 audit_contract 的独立复算共用相同的来源解析、渲染和校验。任何已存对象、方法、源摘要、版本、分界或定位变化都回到原任务重新装配。无法证明复用且输入损坏报 INPUT_SLICE_INVALID，批界错误报 INPUT_BATCH_INVALID，旧回执与当前事实不符报 INPUT_REPLAY_REQUIRED。现版确实超过可用量仍报 PART_OVER_LIMIT，保留原令牌失效与写保护。

### 4.4 容量不足时的正式处置

先检查每个条件和依赖的纳入依据。可证同源才能按上节复用。继续沿用既有合法分批规则，按授权原场、已有段界或本可独立核销的不同图对象分批。重新计算每批完整方法、必要上游与包装，按原始顺序复核段缝、同版意见及交接状态。不得拆开一次接触到结果的动作链，不把尚未存在的段当成分界。落稿或升版后必须重新测算。

|原始条件|实施时如何判定|
|---|---|
|乙直首场写实、武打、剪辑|在原请求下验证能否实装，并单列相对审查试算的差值。剪辑仅有 506 字符试算余量，新增指导文字、版本和标头都要实计。若因设计引入额外超限，说明差额并先审查新增重复，未实际装入不得勾选恢复|
|甲两路首场剪辑、乙总首场写实、乙直次场写实与剪辑|给出原批、复用后和合法最小批的逐项成本，逐项核上游的必要性与证据关系。仍超限时确认阻断本身是否准确，保留专业实例、原场相位及待办。预算门判断正确与生产恢复分开验收|
|乙直次集五视图和空场|逐图核输入依赖、视角、适用集及同场证据。原版无已证嵌套重复，不能按专业任务节省量推算。不得借口差额小而跳过判据|

输出须注明最小合法对象、共享量、可用量、最低输入、缺口、最大贡献、不可再拆原因、修复责任和续作位置。若同场必要信息确实装不下，只允许在另有真实可用容量依据时按原对象另测并保留原失败。没有容量依据时停止该项，继续不受影响工作。跨请求共享上下文、跨轮分步供给或更改上游送读义务都会改变原有“一批自足”契约，须另经设计裁定，不随本单引入。该边界不允许把尚未解决的容量缺口从 #1016 消去。

### 4.5 验收矩阵

- 从联合审查原十份请求复算两个入口，逐批保存逻辑方法表、实发字串、区间映射、复原正文、版本与费用差。逐方法与未复用的原始同版提取逐字一致，核整批原文、图文对、修订意见和实际调用上下文。对同一请求分别核独立估算、总控估算、正式预览、允许时应用、集档、阶段、单集、全片。受限稿不得借此成为正式板。
- 正例覆盖父先子后、子先父后、多子、多层、模板单取、多批重发、锚点位于注释、围栏伪标题、中文及补充平面字符、换行差异。负例覆盖同文不同文件或源行、仅部分交叠、同名异版、错下标、负数、越界、环、跨批、伪标头、改源未改索引、删方法、伪造摘要、旧预览与 v2 回执。分别验证保留原文、明确拒绝及原门恢复，不能全部一律拒绝。
- 由实际渲染长度定边界，控制其他条件，测试可用量等于、少一、多一及共享量单独超限。请求本身含预算数值，改变数字位数后重算真实长度。核读无复用、旧甲乙图域、同档多记录、跨档同名、强制整档、往返引用和历史修订的回归。
- 在专业复读中按同一源镜还原动机、视点、手位、动作支点、声画尾部、效果发生条件与场出口。用一处错版或错相位验证能退回原对象。机械还原完全一致只能证明材料保存，不可签发独立专业意见。

## 5. 判据、修复和实施交付

### 5.1 机械与专业分工

沿用 storyboard-director/references/mechanical-gate-contract.json 单点定义。修改判据的实施单同步开发镜像 docs/implementation/production-gate-registry-728.json 和一致性测试，避免第二套阈值。涉及命令的指导在决定分支前可读。每个诊断含 gate_id、field、actual、limit、requirement_source、evidence、status、reason、responsible_owner、required_method，缺值解释原因。不得让通用 EXECUTION_ERROR 掩盖可定位的责任。

|工单|判据与首查位置|恢复与专业职责|
|---|---|---|
|#1059|独立新增 P0B-INIT-RUNTIME，仅管正式分集建档装配错误，依据 storyboard-director/references/production-cli.md#N2D-OPENING-REPLAY。定位预期技能与注册文件、实际载入身份及失败阶段。原授权、基线差异和 P0B-OPENING-REPLAY 不迁入此门|总控先查安装与身份；缺失恢复同版依赖，伪装或冲突拒绝。状态问题按原责任回场稿或决定处。重核计划、立项文本和原场保护|
|#1060|独立新增 P10-STATIC-VFX-COVERAGE，仅管合法静态结果的返回结构，依据 visual-asset-prompt-design/references/image-prompt-delivery.md#N2D-P10-M07。出错代码 STATIC_VFX_COVERAGE_INVALID。原 P10-IMAGE-BODY、引用和风格错误仍由原判据负责|总控核编译返回，资产专业核单态及图外用途。原件错误回资产记录，不能要求创作者给无模板图补槽位。恢复后按同图重编译并对照消费处|
|#1061|复用 TASK-INPUT-BUDGET，以真实请求、批与源区间为证。机械核结构、授权、长度、同源、修订、复原及余量|总控先查送读和分界。装配缺口回方法所有者，专业负责人核真实条件、完整动作链与待修意见，恢复后回原任务原相位|

有事实且权限足够时当前任务自修；原件或上游事实错误回原责任方，已冻结项先核重开授权。只有作品事实冲突、授权范围变化或应由用户保留的真实选择才请用户决定。沿用用户决定的来源、范围、版本、证据、时间、撤回和替代关系，不代签。输入、证据和条件均未变不得循环试错；真实阻塞保留原因、可继续项和解除条件。硬门失败阻断对应项，WARN 不消除失败，UNKNOWN、未评及有据不适用分别记录。

### 5.2 三单实施文件和退出要求

|独立单|直接修改范围及联动条件|必交证据|
|---|---|---|
|#1059|audit_contract.py、production.py、production_runtime.py，production-cli.md 开工复核与建档段、装配版本、门禁登记，tests/test_delivery_init.py 与受限恢复相关测试|原 12 格、缺件及身份错误、换版与中断、无仓库回退、预览不写与合法应用差异。首场保护不退化|
|#1060|production_compile.py、production.py、production-cli.md 的编译约定、visual-asset-prompt-design/references/image-prompt-delivery.md 对应方法与装配版本、门禁登记、tests/test_n2d_templates.py 及命令级用例|两图双格式双出口、登记与独立正文、风格与引用、同版下游和专业正反例。保留原固定模板统计|
|#1061|production_resources.py、slice_context.py、production_contract.py、audit_contract.py 的复算消费处，production-cli.md 预算段与资源版，tests/test_task_input_budget.py、tests/test_production_audit.py 和提取边界测试|原十请求两入口、实发复算及逐块复原、旧账拒绝与恢复、剩余真实缺口，复核旧 #1046 正反例。不改专业正本换余量|

资源正文变化同步 resource-registry.json 对应版本，任务装配关系实变才改 task-definitions.json；涉及诊断映射才改 production_gate_contract.py。每单在 PR 中给出实际改动清单、未改理由、触发与不触发的提取正文、真实原任务失败和修复回放、消费者实物、独立专业判断、证据缺口和全量 CI。设计 PR 只交本设计和配套审查。实施期不得将私有输入、作品或命令日志提交仓库。

### 5.3 联合退出

三单合入后由 [#1016](https://github.com/dehuadong/novel-to-drama/issues/1016) 保留历史失败并复验原断点、同版独立复读和新的两组四路自然语言执行。先查原错误是否消失，再确认新结果是否真的能用。回原恢复号、场稿版本、段和相位，逐级重核关联对象、邻集与全片。旧稿摘要不可跨版冒用。静态文字、首次调度受限稿、已核入口、正式资产签收和正式板分别判定。

正式 P11–P14 仅用合法上游。实际反查两集四段三边、两板、素材与声音、六节交付、九项终审、普通与暂存、独立总审以及获准时的离线读回。专业依据按同版同位置及实质支持判断，等义可成立，逐字相同但引错仍退回。对白等须原样继承处另核。缺真实决定、媒体或环境据实未评。即使三单技术判据全部满足，只要容量、专业退修或授权仍阻塞，就不关闭联合补验。
