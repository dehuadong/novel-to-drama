# 制作侧首次调度执行、暂存定位和独立复核整改设计

[联合审查与复现](../audits/skill-system/p10-first-entry-execution-audit.md) · [#1028](https://github.com/dehuadong/novel-to-drama/issues/1028) · [#1029](https://github.com/dehuadong/novel-to-drama/issues/1029) · [#1030](https://github.com/dehuadong/novel-to-drama/issues/1030) · [#1031](https://github.com/dehuadong/novel-to-drama/issues/1031) · [恢复目标 #1016](https://github.com/dehuadong/novel-to-drama/issues/1016)

## 1. 目标、约束与方法来源

让获准的首次单场调度能真实执行必需专业任务，回到同一份图稿和原未完成位置。合法工程能从暂存回到原根。同档不同板型能独立复验。独立复核能在不读取无权正文的条件下分清真实缺件和无法核实。

沿用[前序第 2 至 7 节](p10-entry-recovery-joint-design.md)、[正式文头契约](artifact-provenance-header-gate-740.md)、[场景与素材设计](p10-p12-scene-blocking-reference-design.md)、[分层举证](../standards/skill-gate-method-collaboration.md#method-proof)及[联合补验](p10-p14-natural-language-joint-acceptance.md)。只涉及制作侧。保持用户指定的输入、版本、选型、画幅、两板决定、签收与重开权。保持图号、机器身份、正文与记录分离。无新媒体要求，不修改剧本、模型限制、独立动作方法或原有交付范围。

### 固定来源与取舍

沿[研究原文 E05、E06、E08、E09、E13](../research/production-stage-method-equivalence.md#method-origin)回查老李漫剧 lixiaoxiao9888-create/manju-laoli-skill，版本 cbc8e437bf3404b8dad4c0694977e1b954f08127。下列来源只用于开发考据。

|原任务与章节|保留及本仓等效做法|排除及理由|
|---|---|---|
|[CT4-BLK 坐标、节拍、群像与转交](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/references/blocking-direction.md#L29-L182)、[站位图 10.3](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-asset-engine/references/scene-grid-template.md#L168-L194)|#1028 保留地标、空间关系、起势至反应、手与物及个体区分。场稿给相位，专业方法落实到镜行，图稿只取该时刻|示例人数、底座、画框位置不决定空间，静态图不承载路线。首次受管权限是本仓设计|
|[CT2 选形态、按模板生成与授权](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-asset-engine/SKILL.md#L48-L93)|#1030 逐人识别现有与衍生需求。按本仓身份四格、必要细节八格分别核实模板和引用，合档保留两类来源|不照搬风格分套、示例数量或出图动作。八格触发与母版状态依本仓规则|
|[原契约 62–112 行](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/audit_contract.py#L62-L112)|#1031 保留先定应交、后查实物。按批准集目、同版记录和有权范围复算|文件特征不能代替确切对象，也不能以过滤后的清单证明未篡改。#1029 根定位与原子发布全为本仓工程要求，无外部授权推论|

## 2. 共同边界

总控维护配置、状态、决定和调用范围。专业包提交本职判断，storyboard-development 负责唯一场稿，visual-asset-prompt-design 负责图稿与入口登记。引用既有决定时重核来源、作用域、修订、适用对象和撤回。用户保留冲突选择、例外、重开、签收和导出。常规机位、净空、板型判定和同义路径由执行者处理。

各操作先在同一锁内重读状态与依赖。预检无业务写入。应用重算，不接受旧状态、已失效依据或换场的预检。沿用原诊断封套，逐项给 gate_id、field、actual、limit、requirement_source、evidence、reason、responsible_owner、required_method，含工作线、集场、具体对象、版本和返回位置。判明不满足为 FAIL，事实不足为 UNKNOWN 或现有 UNVERIFIED，未执行与有据不适用分列。WARN 不能抵消硬错误。保留既有命令退出语义和原始错误码。各判据只登记一次，同步 mechanical-gate-contract.json 与开发区 production-gate-registry-728.json，禁止只靠新错误字符串分派。

<a id="first"></a>

## 3. #1028 首次交接内执行专业任务

### 3.1 单一恢复位置与合法动作

入口为 storyboard-director/references/production-cli.md#N2D-FIRST-ENTRY，执行规则为 storyboard-director/references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT。保留单个顶层 p11_task_recovery，只有 mode=first_entry 可在该上下文内持有一个活动专业实例。其余交接、独立横向实例和跨阶段恢复维持互斥。禁止同时写两个顶层记录。状态仍用既有 open_questions 受管条目，不另建阶段、目录、通用栈或日志。

在该条目内增加三个有界成员。required_tasks 为本场已判定的任务、触发事实、目标定位与方法版本集合。active 为复用既有横向实例结构的当前对象，无活动时省略。contributions 仅保存本场尚待回传的各项设计结论定位、条件、实例标识、源引用、返修依赖和核验状态，以实例和目标去重，不累积操作流水。恢复后随父项清除。正式证据以受限场稿原有镜行、状态事件及同一配对记录为准。

|操作|前提、写入与返回|
|---|---|
|project handoff|只收原资产制作或验收任务，按 P10-STATIC-FOR-BLOCKING 核用户授权、单元、几何、方案、全套静态依据及当前版本。保留恢复号、原任务、已完成边界、原图或待补问题。预检列应判的专业任务，应用前由导演按事实逐项确定，未知项先补读。不得预造镜号|
|update-state --horizontal-action start|先用统一受管解析器识别父项。要求恢复号、工作线、单元、场号、当前剧本与静态依据相符，定位须落在该场原文或已登记本场镜行。只许本场必需设计，拒绝第二活动实例、越场或改范围。复用任务定义、上下文、权限、版本和源引用原校验。父项冻结原返回点，当前指针切到子任务|
|checkpoint、pause、recover、resume|中断保留实例、问题、已完成位置与待复核对象。recover 同时返回父边界和当前专业位置。重算真实引用、决定、任务定义和方法摘要，失效先定位责任，不能继续使用旧结论。暂停只恢复原实例，未解决不得清空。普通全状态替换不能改父子、指针、决定或保护清单|
|checkpoint 提交待核结论|仅该分支新增 submit_for_review=true。必须给本次真实专业取舍、输入和拟落栏位置，记录为待核，释放活动位置并返回单场协调。此步不算 complete，不登记已通过。允许下一项专业依据前项待核结果形成自己的设计，标明依赖。导演汇合后才产生完整可校验的场稿|
|暂存发布|无活动设计、应交专业结论已齐才可提交一份本场受限配对稿。文件沿用 P11-storyboards/工作线/单元/场号.md 及 records/工作线/P11/单元/场号.json。用既有 blocking_draft 绑定恢复号，在该条 storyboard 记录增加仅受限稿所需的 entry_methods，逐项映射实例、定义及方法版本、源定位、实际镜号与相位、正文栏及事件。必须精确覆盖已提交结论，定位到非空实际正文，禁止写自评通过。正式升版时移除临时映射并按正式契约重核|
|complete 与退修|按实例逐项重新激活待核结论，用 resume 指定同一实例和当前草稿版本。读已登记正文和事件，complete 必须核实证据引用、实际落栏、复验判断和影响，不能只传 reviewed。保存绑定当前场稿配对摘要的核验结果，返回单场协调。未通过则暂停返修，不得并行修改同一场。暂存与横向切换仍分两次操作|
|project resume|仅无活动或待核实例、所有应交项按当前版本核毕、独立专业复读无阻断、原有 upstream_complete 与 impact_reviewed 均成立时执行。重新验证静态依据、场稿、段界、相位及实际入口，回传 checked_entries 和原 resume_locator，回原资产任务逐图复验。受限稿不放行正式分镜、制作板、视频、签收|

**实施约束。** 给本分支的 start、resume、complete 输入补父恢复号和结构化单元、场号，不根据定位字符串前缀单独授权。production_state.py 中的受管解析、指针保护、动作分派、恢复显示与 production_provenance.py 的活动任务解析复用同一取值函数。guard_draft 仅认父导演指针或与父项精确绑定的活动指针。只有协调状态或获准的该场修订能写指定场稿，其余受保护登记逐项不变。受管条目内容仅由正式动作更新，普通输入中的伪造完成、替换依据或移除父项均拒绝。新判据 P11-FIRST-ENTRY-EXECUTION 归 storyboard-director，绑横向契约；原 P11-BLOCKING-DRAFT 仍保护文件，不能用执行判据覆盖越界错误。

**返修与中断。** 未发布前需改结论，恢复对应实例重做并使依赖项待核。已发布时按原 repair 仅允许暂停父实例下一个有修订授权的子实例，目标限本场受限稿，禁止递归。使用修前源引用、修后同一身份新版本、实际差异与 affected 复验。修订者不得改原受保护集合或自签；回父实例仍 blocked。新稿发布令旧摘要的所有完成证明失效，未受影响的结论可复读重绑，不能沿用旧核验。只读诊断和独审不在首次交接中插入第二条可写审查档，按原独立审查契约另行执行，阶段复读不冒充正式独审。

**补件和失效退出。** 发现静态源错误或授权撤回时，冻结在途写入。提供仅限首次交接的 project resume --return-incomplete 分支，以恢复号、当前状态摘要、未完成原因和受影响定位预检，应用时重核后退回原资产任务并保持阻塞，禁止与完成声明同传。不得删除已有受限稿，不交 checked_entries，不写完成证据。保留原稿的恢复号及待补原因供重入，不能消费已失效稿。补正后从原位置重新核静态依据和受影响专业。若授权连状态写入也不允许，只报告断点。首次调用前静态源缺失仍按前序设计直接拒绝。

**证据边界。** 所有进入 P10 站位登记、阶段复核和正式场稿升版的读者须识别新旧受限稿。方法映射缺失或与场稿不符时，仍可读取旧件定位，但不得作为新通过依据。禁止通过取消 blocking_draft、整状态替换或手填 entry_methods 跳过回传。回传时按原有入口绑定机制将已核场稿身份及方法映射摘要绑定到实际导演依据，供后续复算。若只因回填图号导致同档升版，重解引用并复读差异，重新核验受影响位置后才重绑。不要在场稿中写入自身文件摘要形成循环。独立复读的实际意见须落到现有复核依据，脚本仅查定位、版本和结论适用范围，不能判定审查者独立性或专业结论。

**兼容。** 未完旧交接用 recover 展示旧依据与新装配差异。同版有效且无草稿时，原 handoff 对同一恢复号提供显式 revalidate 预检与应用，仅刷新经重读的方法及任务集合，保留原边界和保护值。已存在草稿先保留原版，作为待核输入重新实际执行并按原身份升版。已回传但缺实例证据的历史稿，不由脚本倒填，按原场核验后以受限返修重入。重入须验证旧稿、原来源、原授权、未正式签收与受影响依赖，保护集合仅排除该身份该路径的旧受限稿，保存旧版摘要作为修前依据。异场或正式稿不准重入。源或授权已变则停止旧执行，给出差异，按原决定流程重新核准。禁止借升级吞掉失效或复制旧通过状态。

### 3.2 专业方法如何进入实际镜行

先读 storyboard-development/SKILL.md#N2D-P11-T02、storyboard-development/SKILL.md#N2D-P11-T03 和 storyboard-development/SKILL.md#N2D-P11-T04。依 storyboard-director/references/p11-horizontal-routing.md#N2D-P11-HORIZONTAL-ROUTING 定责。首次站位至少要求场面调度、入口摄影。涉及具名人物行为和反应必须加表演，组接与段缝加剪辑。依据已批准的动作条件及实际情节分别调用现有动作专业。叙事视角影响揭示顺序时加导演叙事。任务定义及注册表按目标专业自己的条件重新装配，不能用调用者条件覆盖被调者。客观触发不得关闭。非结构化情节由导演说明触发与排除依据，独立复读有遗漏即退回补办，不以请求列表为完整性证明。

|执行者与实际依据|判断、可接受结果及回源|
|---|---|
|scene-blocking-design/SKILL.md#N2D-P11-BLOCK-T01，核 spatial_layout、prop_interaction、spatial_continuity，群像加 crowd_behavior|先画出两固定地标、真实可站面和障碍，再放足部、躯干、道具及动作扫过范围。两锚之间无净空就换到可达侧，不能移动已定墙体。逐人区分身体、头、视线与人物自身左右。每件物核接触、承托、共同持有、解除、终点，主持者字段不足时同读双方姿态及事件|
|acting-performance-design/SKILL.md#N2D-P11-ACT-T01，涉及对白或听戏装配 dialogue_or_listening|按谁看得见、听得见、何时知道来安排视线获取、停顿、反应和发力。先给观察动作再给反应，转头超出原姿态可行范围须交代转体及手的保留支点。动作完成后回写出口，禁止灯已灭而人仍朝不存在的目标继续原动作|
|cinematography-design/SKILL.md#N2D-P11-CAM-T01，涉及反射或移焦须合查 camera_geometry 与 optics_and_focus|先从镜头向目标沿光轴检查可达、前后次序与遮挡，再判清晰面。移焦要求两目标原本同框。反向目标改为有动机的摇移或切镜，复查越轴和时间。反射画出观察点、反射面朝向及目标路径，分开核角色目视与观众机位，缺角度依据标待核，不虚构实拍|
|editing-and-transition-design/SKILL.md#N2D-P11-EDIT-T01，跨段读 editing-and-transition-design/references/continuity-and-boundaries.md#N2D-P11-EDIT-M04|逐边核左右手、视线、物的可见面、光源、原话及声尾。保留有意遮挡何时解除。不得提前取后段末态，反打换画面方向不得换手|
|realistic-combat-design/SKILL.md#N2D-P11-REAL-T01、fantasy-combat-design/SKILL.md#N2D-P11-FANTASY-T01，各按命中条件装配|前者核支点、力向、阻挡、滑移、回弹及让道净宽，后者核启动条件、作用范围、遮挡、代价、撤除与残留。混合动作按同一时间线核受力者和旁人，不能靠静态效果图补缺失因果。其他机制沿用现有路由，不改动作包|

按 storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07 及 storyboard-development/references/world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT 按事件重演镜前、镜内和出口。脚本核实例覆盖、同版定位、引用身份、事件顺序与入口绑定。导演逐栏读图和稿，专业复读者独立从镜头位置重演，指出成立或不成立的具体动作。等义论据可以成立，照抄方法但指错镜头仍失败。每次改源重查同场后继、跨集边和受影响的白模、融合入口与下游接线。完成 P10 用户验收后才开放正式分镜。

<a id="root"></a>

## 4. #1029 同一工程的配置定位与暂存

判据 P0-PRODUCTION-ROOT-IDENTITY 由 storyboard-director 负责，写入 storyboard-director/references/production-cli.md 的建档与暂存说明。沿用 CONFIG_LOCATION 等原始错误。production_state.py 的 config、script_path、load_config 统一解析，production_records.py 的 publish_pairs 只负责在锁内构造受控临时视图。

1. 对外首先验证原配置、真实父目录、固定文件名、状态路径与授权。允许点号、既有合法等价写法和确切原根绝对路径。拒绝借符号链接、越界折返、异根或伪配置做别名。按原根解析只读剧本并固定身份、修订与摘要，路径解释不依赖调用者当前目录。
2. 复制前检查暂存输入、覆盖目标及中间目录，不跟随链接写原目录。保留配置原字节。临时副本中仅将 production_root 解释为临时根。剧本在根内则指向复制后的同一相对文件；在根外则按原根解析到已授权的真实只读位置。临时改写只用于副本路径解析，不能把未授权输入变为外部获准、不能修改正式状态内的剧本路径。方法、决定和 first_entry 的 settings 摘要始终按原逻辑配置计算。
3. 第一次 checked_state、阶段验收、图号历史和各工作线记录校验之前即准备好临时视图。内部路径解析器接收本次发布绑定的原根与临时根，外部命令不得提供跳过校验开关。所有嵌套读者使用同一解析结果。禁止出现临时根定位失败后回读原工程旧稿的兜底。
4. 恢复原配置原字节，按最终根映射复核只读输入、登记路径与待换入文件。预检清理副本，不更改正式文件。应用前重验原配置、原状态、源文件与候选摘要；漂移拒绝。保持原交换与失败回滚，换入后从正式路径重开配置、状态及受影响配对，确认身份不变且无临时路径后才释放备份。第二次改名或重开失败恢复原件，回滚失败须保留可恢复备份并报告位置。不得留下半套配对。
5. 验收覆盖直接与总控各自相对和绝对根，内外剧本各测相对、绝对定位；在不同工作目录对空差异、真实配对变更、旧工程在途状态分别预检和获准应用。核原配置、剧本和无关稿逐字节保持。注入异根、链接、脚本越界、摘要漂移、临时写失败和交换失败。设计上不通过要求用户改根解决兼容问题。

<a id="boards"></a>

## 5. #1030 同档多板型的来源与对象

适用 visual-asset-prompt-design/SKILL.md#N2D-P10-T03、visual-asset-prompt-design/SKILL.md#N2D-P10-T05。文头沿用 ARTIFACT-PROVENANCE-HEADER 及 storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT。模板正本为 visual-asset-prompt-design/references/asset-image-layout-and-purity.md#N2D-P10-TPL-CHAR-4 和 visual-asset-prompt-design/references/asset-image-layout-and-purity.md#N2D-P10-TPL-CHAR-8。保留人物档原位置、两类真实来源与每图独立可复制正文。

1. 先按授权集目、清单、固定图号及有效更正求应交集。再按工作线、单元、档案身份、当前修订、记录、任务与板型建立临时索引。同文件查文头，当前任务只核本次板型和适用对象。未提交但应有的项仍报告缺失。不得以读到的文件倒推分母。
2. production_provenance.py 的 artifact_contexts 对每个条件来源保留其见证对象。当前请求只覆盖同目标同条件的旧请求，其他目标从有效分集复验输入重放。显式对象与实际命中必须是同一对象，禁止两个不同记录分别满足两半条件。重放先核当前记录、源引用、正文摘要和模板，不能直接采纳历史成功、估算或无关集的调用。同条件多对象不得因 audit_contract.py 的上下文去重丢掉先前仍应交的对象。修订、撤回或同对象更正只保留当前有效关系。
3. 首次合档尚无另一板型回执时，按本档已登记的实际目标及同版有效母版关系重建可确定的板型触发，重新调用 production_resources.py 装配。仅证明文头来源有合法对象，不计该对象任务已执行。其他条件无法确定则给出待补对象和条件，禁止猜真。跨集共享文头只按有权的共用档内实物验证声明，不能读取别集私有正文或把别集目标加入本集。只有别集材料才能确认时返回未核，交有权全片复核。
4. 针对每个声明用各自完整条件装配，禁止将不同上下文布尔并集后创造不存在的组合。无对应模板目标、错角色、错误板型或错版本须退回。八格且母版 planned 可加装四格方法，不能据此登记已交四格。existing 必须解引用同人同版母版。请求对象与所选板型不符先说明应拆分的图号，再按各板型重验；不把输入错选登记成真实文件缺失。
5. production_contract.py 的对象筛选与 audit_contract.py 的分集复算共用此分界。任务、阶段和单集、全片就同一证据给出一致责任。对照四格单档、八格有母版、同档双向先后、两个角色同型、跨集复用、同号异档、旧版记录、伪造条件、漏图和缺失真来源。无权不得改历史。逐图核身份、本人左右、耳侧细节、手指遮挡和对应近景；不能用模板存在证明实际看得见。

<a id="projection"></a>

## 6. #1031 完整保护与有限读取

沿用 P11-BLOCKING-DRAFT 检查不可变登记，P10 入口未齐仍保持 SCENE_ENTRY_PENDING。新增判据 P10-AUDIT-READ-SCOPE 归 storyboard-director，定义在 storyboard-director/references/production-cli.md 的独立复核段。诊断必须区分违反保护、合法过滤、局部不可读和真实缺件。

1. 在 audit_contract.py 的 check_line 构造 AuditView **之前**，由 production_state.py 与 production_blocking.py 对同一次读入的完整状态做只读元数据校验。核工作线、恢复号、父子指针、指定受限稿唯一身份、除本场允许项外全部原始登记的顺序及保护摘要。不得打开范围外文件。完整摘要只证明登记不变，不能担保被过滤文件内容正确。
2. 将核验结果绑定本次状态摘要、原保护值、恢复号、范围和可见项身份，作为仅内存可用的受控视图依据。production_records.py 的 AuditView 继续按原工作线、阶段和单集过滤。production_project.py 的 records、阶段验证及重入均以同一快照核对投影确为合法子集。不得用可序列化的“已验证”布尔值、普通字典或空摘要跳过保护。普通登记、发布和恢复仍执行全量保护。状态漂移须重新读取，拒绝混用两次快照。
3. 指定草稿在本次权限内，才打开配对核场号、恢复号和实际正文。无权时只核登记，标该稿内容未评，不触读相邻集、声线或其他工作线。隐藏项不能当缺件，授权全片检查仍须发现真实损坏。严禁为修 P10 误报而允许消费 P13 内容。
4. 取记录或选择单元失败时，保留首错、责任、证据范围和原返回处，相关对象标未核。禁止将空数组送入计划缺失、实际缺失、段边或跨集推断。可独立读取的其他单元继续，完整保护被改时所有依赖其结果的范围保持阻断。有效读取确为空时仍按原应交集逐项报缺。首错不能被后续待核覆盖，范围不明不得将责任默认指向图稿作者。
5. 有无前置声线、是否已有其他场稿、同场合法受限稿、在途专业暂停及返回后分别跑普通、单集、全片。对照同场关联与不关联的他集，追踪文件访问，单集越权读取须为零。单改受保护项、草稿恢复号、配对摘要及真删目标，分别断言保护错误、关联错误、不可读取和真实缺件。补回后复验相同范围，仍缺入口时只报该真实待办，不期待全部通过。

<a id="batches"></a>

## 7. 分批交付与验收

四张既有工单分别实施、分别 PR、分别等待实施与合并确认。先解决能独立复验的定位、来源和投影，再在完整环境交付专业执行。#1028 是核心阻塞，排在最后便于用两组真实工程验证完整往返。此顺序属于验收依赖，前三项之间没有强制代码依赖。

下表中脚本短文件名均位于 storyboard-director/scripts，除非标明其他归属。每批仅改本条涉及的正本、实际调用者和测试；同步受影响的任务定义、资源注册及版本、诊断与登记映射，未变更的方法不得随意升版。不得把上一批遗留悄悄带进下一批。

|顺序及主责|实施落点|独立退出条件|
|---|---|---|
|1 · #1029 总控发布|production_state.py、production_records.py、调用路径解析的 production_project.py、制作 CLI 说明及 tests/test_production_layout_v2.py|第 4 节全部定位与回滚对照，原两条甲路径重放和乙真实首发，核临时及正式阶段验收读取同一版候选，不能只跑空差异|
|2 · #1030 总控核销与视觉资产|production_provenance.py、production_contract.py、audit_contract.py、production_resources.py 的来源解析、人物选板与文头指引、tests/test_task_contract.py、tests/test_artifact_provenance_headers.py|第 5 节合法分查与错误对照。原两集四次合法分查通过，另两次混报不得变成合法四格交付。两种入口复读同人同版图及实际近景|
|3 · #1031 总控独立复核|audit_contract.py、production_records.py、production_project.py、production_state.py、production_blocking.py、production_validation.py 的视图传递及 tests/test_production_audit.py、tests/test_entry_recovery.py|第 6 节三个检查范围，乙两路冻结状态下均能定位入口待补，完整保护值保持，原 156 条连带诊断消失。篡改不得通过，无权文件不得读|
|4 · #1028 总控状态与单场导演|production_state.py、production_recovery.py、production_blocking.py、production_records.py、production_provenance.py、production_validation.py、受限稿实际读者和 storyboard-development 的场稿模板与 production_storyboard.py。总控入口、横向调用契约、首次入口说明、资产回传、导演任务及 tests/test_entry_recovery.py、tests/test_production_runtime.py、tests/test_p11_specialist_integration.py|第 3 节全流程及下述反例。两组直接与总控分别从首场到次场，核实专业落栏和同版入口，连跑前三批回归，不能用直接登记完整稿替代真实调用|

### 首次调度专项判例

- 第一组从首次交接开始核站位、表演、摄影、剪辑的实例与触发方法。保留共持到真正夹牢，先遮后显，反打不换手。负例依次只变一项，包括不可达蹲位、镜后前景、画外移焦、熄灯后仍在吹灯。要求专业审查者指出具体栏位、空间或表演原因，改位、改镜或补事件后从实际镜前状态重算两集四段三边。
- 第二组按实际触发加写实受力、术法和群像。第一次肩撞前确认支点、避轮及通路，第二场延续接触、代价、断带、解除与落点。只提前效果或只换成变化前入口，均须定位到原相位。复验首次静态依据、实际入镜站位、下一场出口和相应图号，保留未知媒体限制。
- 两种入口均测无触发、条件遗漏、伪造完成、直接发布缺实例稿、在途二次启动、错恢复号、错集、撤销授权、读源漂移、方法版本变化、已签收未重开、未复验恢复、非法嵌套返修。分别在开始后、待核后、暂存后、返修后及回传前中断，重新打开同一工程复验。每次拒绝核状态和受保护文件无副作用。独立横向、普通跨阶段恢复、分离和融合历史用例不得退化。
- 旧在途或已交草稿走第 3 节兼容路径。单纯接入新版本即标通过、用新工程覆盖旧失败、伪造用户记录或为补证先占用实例均判失败。每次恢复必须返回原工作线、原集场、原任务、未完成位置及需复核的图号或入口事实。

### 共同收口

按[四层规范第 6 节的迁移举证要求](../standards/skill-gate-method-collaboration.md#method-proof)从实际消费对象反查用户决定、原研究及本仓取舍、任务与注册版本、条件资源正文、真实产物及后继。每批核安装包正反装配、最小失败、授权内修复、原门及相邻阶段回归、结构校验、全量测试和 CI，报告列出实际文件、证据定位、独立判断和未评范围。同一错误无新证据不得循环重试。当前任务自修表达或接线，错误事实回源，决定变化交用户，契约无合法路径才阻断依赖。

四批合并也不能替代 #1016。保留旧失败后用最新主线隔离重放，再从两份批准输入发起四次独立自然语言制作。未获真实用户阶段验收停在候选。正式下游沿用原分母，逐镜两板、素材与声音、两集三边、六节九项、签收失效、F5 等义与错引、独立总审及按需离线须另有实物。用户未授权的分支保持未评，不能从命令通过或本设计获批推导作品验收。
