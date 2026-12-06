# ME01 参考仓库机械层源码研究 v0.8
<!-- N2D-ME01-B01 -->
基准：dehuadong/manju-laoli-skill commit 5b7befe9d5ecde9ee4e624adf4456d4fe89aca2f，实际 commit tree 82d59868bcc3900e09274e3ad28b8d595fee2a46；HEAD递归接口返回未截断。静态核读，未执行脚本。继承R01–R05及十点初研，不修改正式技能。
## 覆盖清单
实际27个Python脚本，无独立JSON文件；Markdown资源、内置Python数据、运行时JSON并存。路径以下按目录分组。
- 根目录：run_stage.py、run_all_checks.py（本批核读）。
- short-drama-director/scripts/：compile_feed.py、slice_context.py（本批核读）；sd_core.py、audit_contract.py、build_board_lite.py、check_asset_blocks.py、check_locks.py、check_package.py、generate_emotion_curve.py、project_bundle.py、validate_prompt.py（部分已核读，见B02）；style-lock-ladder.py、style-lock-recommend.py（继承R05静态研究，待补接口）；test_p12_regression.py、test_project_bundle.py、test_slice_stability.py、test_validator_stability.py（待核读）。
- sd-feed-engine/scripts/：autofix_feed.py、export_feed_bundle.py、gate_check.py、script_feed_diff.py（待核读）。
- sd-script-engine/scripts/：rolling_checkpoint.py、validate_episode.py（待核读）。
- sd-storyboard-engine/scripts/check_p45.py、sd-qc-engine/scripts/validate_seedance_segment_map.py（待核读）。
## B01 调度、切片、编译
### run_stage.py（blob c9048b5d167982e4a8f18db66556d0989be53e3b）
argparse + subprocess + sys.executable，ROOT相对路径；SCRIPTS映射六个脚本。P0 check_locks（可选--multi-segment），P2 check_asset_blocks，P45 check_p45，P4 gate_check(--model/--aspect)和audit_contract均运行，均通过且--board才build_board_lite。_run将非零归为失败；入口缺文件/参数2，检查失败1，成功0。self_test只检查六个脚本存在，不验证调用正确。吸收显式阶段路由、依赖定位、可选派生产物；不复制强制门禁或阶段编号；ME06比较共享入口与独立技能。
### run_all_checks.py（blob 79e1d68a79da64ede0ef1a72459f92f810c949e0）
CHECKS十项：check_package、check_locks、audit_contract、gate_check、rolling_checkpoint、validate_episode、export_feed_bundle、autofix_feed、build_board_lite、run_stage；除包检查外--self-test。main逐项捕获输出，失败保留尾部，汇总退出1/0。未包含编译、切片和四个test文件，不能把总检当全覆盖。吸收开发期独立回归入口、聚合结果；不作为作品创作CI或语义验收。
### slice_context.py（blob d6c720555558b60132bf87943eec2bf411da000f）
STAGE_FILES P0–P5，COMBAT_FILES R1–R3；resolve_files按阶段、来源3/4（P0/P1）、动作档（P3/P4）、previs追加路径并保序去重。model参数未参与路由，mode只用于输出说明；不能声称按模型和素材模式真实筛选。chapter_pages识别frontmatter、代码围栏、最外层标题；软行数预算，不截断章节。build_slice逐文件分页，输出实际行区间、未加载范围、缺失文件、续页命令；不自动证明已读。缺文件仅报告，不必然非零；非法页码/预算ValueError经argparse报错。build_estimate基于字符启发式及经验产出、8000 token固定预算，不是实测。CLI --stage/--combat/--model/--mode/--source/--previs/--lines/--page/--estimate/--episodes/--chars-per-episode/--self-test；标准库、stdout。调用证据：short-drama-director/SKILL.md L101–102明确调用--estimate及切片阅读；blob e023b1005d76728a6f7f2d0ed3f3372b9f27fdd9。
吸收原文按锚点/完整章节提取、真实coverage、未加载提示、条件路由；本项目优先复用现有技能锚点，不另维护重复路径表；模型/媒介条件须实际参与筛选，缺必需资源明确错误；不引入固定token配额或虚假已读回执。ME03/ME06深化。
### compile_feed.py（blob f62b94b4342a7f50aa7fa5b74efbf6c2ed917118）
CLI --state JSON、--out Markdown（省略stdout）、--self-test；标准库及同目录sd_core；compile_project_to_feed读取locks、world_anchor、receipt、characters、scenes、props、segments。显式校验model 2.0/2.5、正整数画幅、seam 1–4；逐段输出七段式代码块，段外管理信息和桥接，M1全局接线表按图号去重。镜行含start/end/no/spec/action/sound/dialogue，整数秒转换；_orientation_word按比例输出方向，_ensure_focal缺焦段时按景别补默认，_is_crowd_class_c关键词/特写/双人启发式判群像。第二段起缺bridge抛ValueError（实际代码已不同于旧注释所述自动桥接）。self_test构造双段并调用validate_prompt与gate_check，验证返回码及部分WARN；未运行。build_g7_mount_table独立函数硬写就绪态，main未调用。调用证据：总控SKILL L509明确sd_core --init-state及compile_feed；sd-feed-engine/SKILL未发现直接脚本名。
限制：每段遍历全部characters/props，未按实际段筛选；图号存在即生成引用，未证明挂载；去重可能掩盖图号冲突；默认现代/写实、默认插件和已读回执、固定空间锚、声效及焦段会制造未确认信息；时间int截断小数，缺end默认+4；seam1自动末秒定格不应作为所有生成段的默认动作；是否定格由镜头接续需要决定，与生成模式无必然关系；人物状态遍历未见按段事件过滤；资产另册声明默认文件名不证明文件存在；异常未统一机器可读格式。以上为静态推断，非运行故障复现。
吸收七段式机械装配、画幅一致性、真实上游bridge必填、管理信息隔离、编译产物与验证器联测；不复制默认剧情/摄影/群像/回执/挂载或C码。P11事实源→实际段资产与状态→模型完成专业正文→机械展开及校验；小数时码保留，缺字段诊断，实际挂载独立确认。ME05深化。
## 下一批
B02核读sd_core、check_locks、validate_prompt及调用证据；随后投喂/项目包/剧本/分镜/测试。当前4个脚本核读，2个继承，20个待核读；ME01未完成。未运行、未实施、未修改作品。

## B02 公共解析、用户选型与验证器架构
<!-- N2D-ME01-B02 -->
### sd_core.py（ff8acf9db81ad3900083d83a615e20999f1334c2）
标准库；TIME_RE三类时码、SHOT_TAG_RE镜号、frac_to_sec按位数转换、parse_time_ranges返回(start,end,line_no)、parse_shots返回(no,start,end,line)。两者round到两位，中文N-N秒分支小数未捕获，静态可见0.5-3.5秒会失去小数；无镜号自动编号，任意匹配行可能误入，解析不等于有效性验证。MODEL_LIMITS/WORD_LIMITS/SEVEN_SEGMENTS为源包常量，不作为本项目已核实平台能力。
--init-state写入示例JSON（直接覆盖目标路径），schema_version 7.4.23；locks/receipt/world_anchor/characters/scenes/props/segments；含示例现代人物、声线、图号、状态、镜头、已读凭证，不是空白真实项目初始化。verify_feed_against_state返回issues/warns，STATE-1–9检查画幅、素材形态、年代、禁用元素、声线、M0年龄、配饰偏离、机位组合及面板镜行。主要用全文字符串包含关系，不能证明每段、每角色正确继承；面板只查存在任意镜行，未建立逐面板映射。self_test覆盖部分时码和无issues，不要求无warn。总控SKILL L509调用初始化；validate_prompt L3539–3540导入状态对账。
建议：共用时间解析、稳定ID、结构化段内上下文；拒绝自动编号掩盖缺失；区分世界时间、生成时间、剪辑时间；以现有成果为事实源，按段派生而非大型重复project_state。初始化只写空结构或显式示例，禁止伪造确认及已读。ME02/05/06深化。
### check_locks.py（a860e3cf9d7333b71073adbc2a8b26fb737f57e4）
audit_text(text,multi_segment)返回passed/fails/warns；LOCK-LEDGER BEGIN/END内[LOCK]行按竖线拆name/value/src/ev/ts。实际REQUIRED七项（来源、模型、画幅、交付、板式、场景方案、风格），多段加D共八项，旧docstring六/七已过时。检查存在、src=user、证据关键词、日期形态、部分值域、重复原始名称；别名匹配支持子串。局限：src及ev均为自填文本，不能证明真实授权；日期仅正则形态；同义别名重复可能绕过原始名称去重；D值域未严格互斥；来源值未见专门值域校验。run_stage P0调用。吸收显式决策字段、规范化ID及来源状态，不强制每阶段重复询问或凭证台账；已有真实用户决定直接继承，默认/建议/确认分离，脚本不代授权。P6及ME04深化。
### validate_prompt.py（083fac076eb7e59af401ec1df93140f89a18c0bc）
6026行；本批核读入口、时间轴主要逻辑、分段、跨段、最终判定、状态对账调用；未逐条核读全部专业C规则及自测样例，不标全源码覆盖。L255–316仍独立定义LIMITS/TIME_RE/_frac_to_sec/SHOT_TAG_RE，公共内核未真正单源。validate入口剥Markdown元数据，按段解析时间、按关键词识别文戏/打戏并应用规则；返回issues/warns/stats。_looks_like_feed及_segment_is_feed形态启发式，非稿件exit3；参数/读文件错误2，issues非空1，否则0。main默认按段标题切分，逐段校验、跳过非投喂形态、无镜行回退全文；cross_segment_alerts再跑全文仅提取五类跨段warn，使用全局_BY_SEG临时开关；finalize_checks按交付类型调用audit_contract，依赖异常fail closed，24类高危前缀升级issues，--allow-warn可跳过升级。_warn_code解析展示标签后的机器码，避免标签导致严重度丢失。--json输出issues/warnings/stats等，但此前已有进度print，多段stdout不保证纯JSON。规则仍含关键词、固定配额、特定模板正则；C35/36等只识别特定镜行格式，存在漏检风险；跨段仅筛warn且按文本去重，不能证明状态完整。以上静态观察，未运行。
建议：解析一次得到有类型结构，按段/相邻边界/全篇分别路由；结构诊断字段rule_id,severity,scope,artifact_id,segment_id,location,evidence,status独立，展示不影响严重度；stdout纯JSON、日志stderr；缺必需输入或解析失败标不可核验，不假PASS；预期段ID覆盖核对，不能静默跳过损坏段；语义启发式仅提示人工复核，禁止将固定焦段、镜数、时长配额或源包C码直接迁移。平台契约须独立核实。ME05–07深化。
### 覆盖状态
B01四个脚本；B02两个完整核心脚本及validate_prompt架构专项（专业规则与测试尚待补读）；两风格脚本继承R05。其余17个脚本待核读。下一批投喂四脚本与audit_contract，重点数据转换、修复边界、交付契约及真实调用。未运行、未实施。

## B03 投喂转换、修复、对账及交付契约
<!-- N2D-ME01-B03 -->
同一参考commit，静态核读，未运行。
### sd-feed-engine/scripts/autofix_feed.py（07252f83b05592f9103045cce3c26b2efee3cdb3）
158行，标准库，autofix_text返回文本及计数；全篇提取STYLE/PERFORMANCE块，归拢部分禁项，EARLY_NEG_RE直接删除部分否定短语，插入首个画幅/人物字段之后；缺目标则前置；默认覆盖原稿，-o另存，--self-test单段样例。总控SKILL L39调用建议。风险：跨段混合、局部否定语义丢失、围栏与元数据未隔离、计数非真实差异清单。只吸收无损格式修复，默认诊断+diff，明确授权后写入，逐段作用域、幂等及复验；不自动改剧情、对白、镜头、资产或禁止项语义。
### sd-feed-engine/scripts/export_feed_bundle.py（d3e4c79a1e9f8b3ca8777f05e6a537ddfba87470）
112行，parse_feed_md输出schema/segment_count/segments（segment/header/fields/shots/refs）；write_csv逐镜行附段级refs/style；-o JSON、--csv、默认stdout、--self-test。只认第N段标题及特定镜行，B01编译器段N标题、列表镜行可能不匹配；多行字段丢失，同名字段覆盖，图号非资产ID，零段仍exit0。总控SKILL L57列为导出器，未见必跑调用。吸收单源派生JSON/Markdown/可选CSV；统一解析或直接从规范数据渲染，覆盖及无损性检查，不新增固定交付物。
### sd-feed-engine/scripts/gate_check.py（912e9c89afc270de4b1b9230014ddb3e727d57c5）
557行；parse_units标题/围栏启发式，parse_shots重复时间解析，parse_lines提取角色/语气/台词，speech_seconds按字符数、语速档、标点停顿估计快慢区间。main检查括号/镜号、节奏、累计台词时长、段字符、交接话术、图数、图号范围、M0/M1/M2及G7/G8空间交接。--model/--assets/--img-limit/--mode/--tol/--syntax/--aspect/--self-test；默认assets=9、model=2.5。check_asset_mode仅查正文图号是否在接线单，未真正双向逐段核对；图号越库仅大于总数，不验证真实ID存在；G8为关键词检查。run_syntax_engine定位总控validate_prompt并subprocess调用，仅传model/aspect；auto缺依赖或off返回零失败并提示未执行，on缺依赖失败；exit3非稿件阻断，exit1按stdout FAIL行计数（若无匹配可能漏报）。总控SKILL L97/L662、投喂SKILL L83/L117明确入口；投喂SKILL称括号/镜号归C系而源码仍本层执行，文档与实现不一致。另validate_prompt finalize已调用audit_contract，总控又要求单独执行，存在重复核销风险。吸收一规则一实现、一次调度、按段检查、语速估算及素材状态检查；语速仅估计不代替实际朗读，模型能力不继承未经核实数值；缺依赖标UNVERIFIED，真实资产ID集合及逐段挂载职责，统一解析和结构化结果，不靠stdout计数判成功。
### sd-feed-engine/scripts/script_feed_diff.py
parse_script依赖--names（默认示例人物），按剧本/分镜格式正则抽台词；parse_feed复用gate_check.parse_lines；norm去标点，ngram_cov以4-gram在全文拼接台词中的覆盖率，低于0.5缺失、低于0.85弱匹配；best_match最长公共连续子串，短句包含判断，--thr默认0.55用于反向匹配；--script/--feed/--names/--thr/--self-test；缺失exit2、弱匹配1、否则0，新增仅提示。投喂SKILL L30/L75/L105/L118明确以上游分镜为基线。风险：忽略说话者、顺序、重复次数、跨场边界，全文拼接假匹配，未解析任何上游台词也可能通过；名字正则未转义。吸收上下游台词覆盖检查，优先稳定台词ID+角色ID+场/段+顺序+拆分映射，文本相似度仅辅助，明确授权改写与缺失分开；扩展动作/事件覆盖需专业复核，不机械判剧情正确。
### short-drama-director/scripts/audit_contract.py（6c21caeb9383fc88f336b503f2da48d631557a3e）
528行；CONTRACT_ITEMS_FULL与print_init_checklist生成清单，audit_markdown返回issues/warns/passed，--mode auto/full/board-lite、--delivery full-project/agent-bundle/feed-only、--director、--init、--self-test；CLI 0/1/2。_audit_p0a_locks调用check_locks，允许相对路径引用唯一锁台账，realpath/commonpath限制目录；读取异常可能吞掉，依赖失败归warn。按关键词识别交付范围、模板指纹、风格词、站位/故事板/接线/连续性；feed-only过滤契约码，资产另册仅声明即可豁免部分检查；CT5-P4F仅两栏存在，不等于七段齐全；CT1-P1B在清单声明但未见对应实现；P45跨段长镜触发未实际实现（pass空分支），文字宣称三条件；风格硬编码14卡、两词命中即过，未知卡可能静默跳过。总控SKILL L95/L97明确开工及交付调用；validate_prompt finalize亦调用。吸收按任务交付范围生成检查、引用现有事实源、路径边界；不新增人工重复清单，以现有任务锚点/manifest派生，检查真实文件版本、ID覆盖和模板字段，规则声明与实现覆盖测试，未适用与未执行分离，结构指纹不代替语义验收。R05风格卡单源生成验证索引，不硬编码第二份词库。
### B03综合
ME03/05/06/07候选：单源派生、规则注册及作用域、统一诊断、可选无损修复、内容ID对账、交付契约覆盖。当前11个脚本完成本轮专项核读，2个继承风格研究，1个验证器架构专项（规则细目待补），13个其余脚本待核读。下一批project_bundle、check_asset_blocks、build_board_lite、check_p45，继续实际源码与调用处核读。未实施、未运行。

## B04 项目包、资产及预演故事板
<!-- N2D-ME01-B04 -->
同一参考commit，静态核读，未运行。看板HTML表现层未逐行审计。
### short-drama-director/scripts/project_bundle.py（29cdae65e0fffd456a90483bf1c8478fbd0d8a06）
273行，load_project拒绝重复JSON键及非有限常量；validate严格字段/类型、全局ID、引用存在性、段镜时长无缝覆盖、总时长、对白估时，输出结构状态与semantic_status恒needs_review；render同源导出assets-prompts.md与P3CLEAN_GRID.md，明确未生图；export_bundle先校验再暂存整目录发布，拒绝覆盖；CLI validate/export -o、--self-test。总控SKILL L623引用project-bundle-contract.md。吸收结构与语义分离、稳定ID/类型引用、确定性时间检查、原子发布；不照搬全项目单JSON、固定16:9（与八格3:2冲突）、固定语速、入口出口字符串相等或任意非空transition即豁免、sqrt格数及一镜一格默认；状态应基于事件及类型字段，面板由专业预演目标决定。现有manifest/分册优先，按数据性质选择唯一事实源。
### short-drama-director/scripts/check_asset_blocks.py（f423e4540a9d24ab0cf0d67212d98148c123474b）
314行，split_blocks按图N标题及同级/上级边界，classify关键词识别道具/五宫格/白模/九宫格/角色/母版，check_block A1跨条引用、A2画幅（八格3:2例外）、A3宫格、A4角色、A6道具、A7未知、A8白模底图；CLI --min-blocks/--json/--self-test，零块A0失败，0/1/2。资产SKILL L104、总控L571/L574调用。风险：A3声称八字段但仅直接检查三标题及若干关键词；A5声明未见实现；A8编号复用；八格仅查面部标记及声线；母版无专属完整检查；图号重复/真实资产覆盖未查，围栏内标题可能误切，跨条引用正则可能误伤合法参考图。吸收每资产独立可复制、按模板ID/版本/用户选择4或8格验证完整字段、画幅及格数，明确真实参考图与文档省略区别，预期资产ID集合覆盖，模板完整正文仍由专业技能生成；不以关键词命中证明生图效果。
### short-drama-director/scripts/build_board_lite.py（2da9053636a4ce46c8b9c6c10e8329d65e13629e）
1167行，核读parse_md主要分支、CLI、导出及旁册接口，HTML样式/交互及全部自测未逐行核读。MD唯一事实源，parse_md按标题/围栏/表格/时间行拆出meta/assets/asset_prompts/segments/warnings等，原文与拆解并存，缺字段warn仍输出；段镜按解析顺序重新编号，offset按各段末镜最大end累计；build_html离线单文件；export_srt_text按镜头全时段抽首个台词标记，export_timeline_csv_text段内及累计时间；--export-json/--export-srt/--export-csv/--assets-from/--model/--aspect/--out/--self-test。旁册相对路径限制，按code去重合并但冲突不显式报错；默认直接写输出。总控SKILL L506 /看板触发。吸收只读派生视图、原文复制、按需旁册及诊断；不把看板变固定产物，不以解析顺序代替稳定ID，不把生成段累计时长等同剪辑时间或镜长等同字幕真实时长；缺失解析显示未核验，派生视图不可作为正式验收，冲突报告而非静默覆盖。
### sd-storyboard-engine/scripts/check_p45.py（e1c2cfc81121e2471973c11cc6ac38a640796f63）
335行，split_segments段N、prompt_block、check_text检查段结构/格数编号/六问关键词/术语与占位/图片核验声明/预期段覆盖/镜号映射；空镜豁免人物四问；--feed解析text围栏顺序与固定整数时码镜行，P45A核首镜景别/存在性，P45B格数多于镜数warn；--segments/--m2/--json/--self-test。总控SKILL L200默认必出并叠加条件门、故事板SKILL L279明确交付前运行。与B03 audit_contract条件描述不一致，不能直接迁移。风险：任意豁免文字可降级全部缺段，重复段号未明确检查，合并第二镜仅计覆盖不验证存在/景别，缺镜warn，格数大于镜数可能是合法动作相位拆分；六问关键词不证明语义，m2参数不证明实际看图。吸收预演目标、段/镜/格稳定映射、明确豁免范围、空镜条件字段、图片状态真实凭证；预演触发与专业选择由R03/P11-P12既定设计及ME05综合确定，不强制参考仓库默认必出，不把格数等同镜数，支持一镜多相位及多镜合格且有依据。
### B04综合
ME03/05/06/07候选：混合事实源、模板版本化字段契约、真实资产覆盖、派生视图按需、预演映射及明确豁免、原子输出。累计14个脚本专项核读、1个看板核心部分核读、1个验证器架构部分核读、2个继承风格研究、9个其余脚本待核读（B06复核修正）。下一批rolling_checkpoint、validate_episode、generate_emotion_curve、validate_seedance_segment_map，随后四个测试与check_package（按实际剩余清单校正计数）。未实施、未运行。

## B05 剧本、滚动状态、节拍及生成段映射
<!-- N2D-ME01-B05 -->
同一参考commit，静态核读，未运行。
### 新增用户确认的总体范围约束（2026-12-06）
通用影视创作技能不限于原著改编；支持用户创意原创、外部素材衍生及已有成果接续。原著改编为专项路线而非所有任务前提。候选P0来源识别/任务路由，支持混合来源；区分来源类型、创作方式、输入成熟度、事实/虚构边界、用户授权。原著定本/忠实性仅适用对应路线；原创不虚构原著，素材路线按实际需求核查事实与使用权限，已有成果不重复生产。公共创作主线及P10-P14共享。ME02核查现有阶段入口/锚点与原著强绑定，ME04专项设计来源路由及公共/专项任务、进入/跳过/继承契约，ME06统一调度，ME07/R06测试四类及混合来源。暂不改阶段编号、正式技能或现有作品；四类是候选分类，用户确认的是范围扩展。
### sd-script-engine/scripts/rolling_checkpoint.py（93c68504ce11e6a9027d7f0d48961aac5b3b9905）
142行，find_episodes扫描单集文件名，extract_ep_summary抽场景/人物/断章/数字金额/末两动作，build_checkpoint全目录扫描汇总角色及金额，最近两集尾态；--ledger仅检查文件存在并写basename“已挂载”，不读取；--out直接覆盖，空目录仍返回文本且exit0。剧本SKILL L209每5~10集调用。风险：不识别批次合册、缺集/重复集未报、中文数字遗漏、金额无主体及状态、全局列表增长、尾动作非完整状态、最近两集不能保证伏笔/人物知识/物品状态完整。吸收按需上下文与断点续接；从现有manifest及正式分册定位范围，索引事件/未闭合伏笔/人物知识/状态变化及来源锚点，按任务装配相关历史与最近接续，不硬限两集；缓存可重建，版本失效，真实读取/缺项诊断，不重复维护全局台账。
### sd-script-engine/scripts/validate_episode.py（84368d37fe6a5d69f2b280a436cffa69539ff05a）
1207行，核读入口、validate L303-656主要规则，未逐行审查全部常量、collect_notes及自测。standard/long/manju档，--format/--prev/--self-test，FAIL/WARN/NOTE，exit0/1/2。E1体量、E2气口、E3场景数、E4-7开篇/断章/情绪、E8前集重复、E9-17对白/旁白配额/估时、E18-27语气/密度/动作/语言、E37-40可拍性。E4前三内容行非真实三秒，E16固定4.5字/s+动作行权重+5秒，E19连续对白非真实15秒窗口，E23仅字段存在且空才报，E39仅本集前文字符串，E10关键词不能判断上下文；固定短剧场数/钩子/旁白配额及大白话不能作为通用硬门。总控SKILL L56提及E37-40；本次剧本SKILL未找到直接validate_episode调用行，待补参考文件。吸收结构检查、统计、重复提示、可拍性诊断、保护性反例NOTE；按用户选定体裁/风格/时长启用策略，专业判断非机械FAIL，古装可用适当仿古对白，电影不套短剧钩子；实际朗读后续阶段，不强制凑字或动作。区分规则适用性与诊断严重度。
### short-drama-director/scripts/generate_emotion_curve.py（62c31cc131c18233e17900145dd2b082fba071ef）
215行，_load_beats接受name/value对象或数组，plot_emotion_curve默认12节拍示例值，matplotlib可选，--input/--out/--self-test；缺绘图依赖自测明确SKIP，解析仍测试。总控SKILL L307列工具，未见强制调用。风险：无实际输入仍生成示例曲线，未检查有限数/0~10范围/时间与节拍ID，等距横轴非实际时长，固定高潮区不通用。只吸收专业节拍数据的可选派生视图、依赖缺失区分；不自动给故事打分、不强制12节拍/PNG，真实节拍来源与专业评估保留，数值范围与时间轴明确。
### sd-qc-engine/scripts/validate_seedance_segment_map.py（4d7287922260e7dec65cd5ca84519e13370969cd）
310行，schema3.0 EDITING_PLAN stage16，validate检查段ID、时长、镜/故事单元、边界类型、cut directive/hidden seam、候选切点及理由、handoff、台词切片及后续ID/角色/声线；首SCENE_ENTRY末SCENE_END，CLI plan/--self-test。QC SKILL L73/L91引用。重要缺陷：profile.max_segment_seconds虽校验但段长实际比较硬编码max_allowed（15/30），不是配置值；数值接受bool、NaN可能绕过比较；安全布尔全true不证明真实安全；entry/exit_state仅要求字段存在未比较，镜ID/故事单元未对账；续接只找任意目标匹配，未检查相邻/顺序/环/完整文本重组；后续段一律要求approved_tail_ref过于绝对；全能参考可按需使用上一段实际尾帧截图，专用FIRST_LAST_FRAME模式不是默认模式。吸收生成边界与可见剪辑切点区分、切点候选及理由、台词ID切片完整性、状态交接；使用已确认模型适配参数（未知UNVERIFIED），实际配置上限，有限数/类型、源ID覆盖、连续状态事件、切片重组及链检查；按需声明尾帧参考及其真实就绪状态，不强制所有段使用或假核验，不移植stage16/schema3.0。三类时间维度独立。
### B05综合
新增多来源入口约束贯穿ME02/04/06/07/R06。滚动状态应为任务范围派生上下文，不是追加日志；剧本机械统计不替代创作；节拍图可选；生成边界独立剪辑。按实际逐文件清单下一批核读check_package及四个测试脚本；此前累计计数有偏差，B06以实际文件清单重新核定，不以计数替代覆盖。未实施、未运行。

## 用户纠正：生成模式与参考素材分离（2026-12-06）
<!-- N2D-ME01-REFERENCE-MODE-CORRECTION -->
Seedance 2.5默认全能参考模式，不默认使用工具的专用首尾帧模式；允许按跨段连续性需要将上一段实际视频尾帧截图（或其他关键帧）作为全能参考素材，并在提示词中要求当前段起始画面承接。是否需要、参考职责及实际挂载状态分别记录；未生成的截图仅列为待提供素材，不虚构已挂载或核验，不强制每段使用尾帧。
ME05/ME06/ME07/R06须覆盖无需尾帧、需要但待提供、实际挂载三类；可见切点可仅继承状态，连续动作可要求画面承接。具体参考选择由专业判断，不将截图需求等同切换生成模式。

## B06 技能工程测试与执行保障
<!-- N2D-ME01-B06 -->
固定commit树复核实际27个.py。以下静态研究，未执行。
- check_package.py（fe716de0074075f766b7f512ea672578951e98c2，2750行）：核读函数/断言索引及L2606末尾实际执行路径，未逐行核读所有断言。suite_roots/scan_md_files限定13目录；版本/模板/资源触发/调用/规则一致性，check聚合FAILED；◑25实际子进程15个--self-test，timeout300，退出码+PASS/FAIL文本，SKIP可选绘图仍允许总通过；◑27真实编译两段并注入两处C20c，断言两阻断及exit1；◑28执行test_p12_regression。历史注释说明曾因展示前缀使高危码降级。固定数量、关键词、源码字符串及输出文案耦合脆弱；◑26注释称文件数不虚报但实际精确相等；自测名单不覆盖27文件，不能宣称全覆盖。吸收资源→触发→路由→执行→结果的契约检查，真实子进程、多段回归、依赖缺失与跳过独立报告；不复制巨型脚本、固定数量和文案断言。
- test_p12_regression.py（039b90e90bf6da8c5d99981c90c700ec2cf351c7，181行）：六个test，标签码解析、全局_BY_SEG正常/异常恢复、缺bridge/locks、C40作用域、真实中文路径编译及四格式负例、五跨段码真实CLI。后者AST+eval提取自测变量及表达式，依赖内部变量名，易碎；测试部分依赖编译器默认示例状态，不能证明真实生产数据。吸收真实CLI、格式等价、异常恢复、跨段多错误；独立显式夹具、结构化rule_id/severity/位置断言，避免AST挖样例和全局状态。
- test_project_bundle.py（52ac003cfc1bd0beb9a8151046d438d3ad3dc7a3，294行）：内联最小两段夹具、临时目录、输入不变、重复ID/悬空类型引用、bool/NaN/Inf、时长覆盖、状态转换、累积对白估时、确定性导出、已有输出保护、第二文件故障注入无残留、坏JSON及CLI。结构valid仍semantic needs_review。固定资产16:9、固定格布局不继承；按用户模板验证。吸收无副作用、原子发布、类型及负例、语义未验状态。
- test_slice_stability.py（22fd6f00676d5140a0bc809ea8e5ac3486fe5f5e，113行）：章节无损分页、围栏/frontmatter、空/无标题、真实覆盖缺项、非累计页、来源3/4及previs路由、所有真实资源拼接等价、CLI参数及续页、自测兼容。按行splitlines不等于字节无损；资源页覆盖不证明模型已读；来源编号非本项目分类。吸收完整章节/模板装配、缺失诊断、范围覆盖、路由正反例、真实文件与CLI；多来源创作及混合来源单独测试。
- test_validator_stability.py（39d7a1149ad7030f30c09b38887e50437573c70f，158行）：共享对白解析一致、定格与对白预算、镜号模式、交付范围、mock文本/JSON一致、依赖缺失/异常fail closed、台词diff CLI、真实单段CLI及已有自测。真实多段JSON未由该测试证明；feed-only资产另册仅声明的夹具不代表真实资产；允许局部镜号需明确ID作用域。吸收输出协议、错误注入、共享解析、作用域及依赖失败；补真实多段纯JSON、未解析输入、资产真实存在、跨段状态及尾帧三态。
### B06候选工程测试矩阵
资源索引：ID唯一、路径存在、完整模板、触发/入口/实现一致、未适用与缺失区分；路由：四类及混合创作来源、已有成果继承、P10四/八格、P12七段、按需预演；数据：版本/类型/引用/覆盖/状态事件、时间维度独立；编译：确定性、无损、无假挂载、全能参考尾帧无需/待提供/已挂载；诊断：单/多段同严重度、JSON纯净、缺依赖fail closed或UNVERIFIED、SKIP非PASS；输出：原子写入、失败无残留、已有成果保护；专业：人工复核，不把创作经验硬门化。技能开发期运行，不作为作品创作CI。
### 覆盖复核与遗留
27文件分组：根2、feed4、qc1、script2、storyboard1、director17（含2风格、4测试）。B01四、B02三、B03五、B04四、B05四、B06五、R05继承二，共27。已全部定位并有专项研究或继承记录；不等于逐行完成或运行通过。validate_prompt、build_board_lite、validate_episode、check_package为部分核读，风格两脚本需补接口/调用；ME01收尾补资源树及入口证据、校正旧覆盖表、针对遗留关键规则核读，不重复全部源码；然后ME02。正式技能及作品不变。

## B07 综合收尾：入口、资源与后续传递
<!-- N2D-ME01-B07 -->
固定参考commit 5b7befe9d5ecde9ee4e624adf4456d4fe89aca2f，27 Python、11 SKILL.md、references目录125文件（总控53含风格8；asset6、combat15、decision3、feed4、qc7、real10、recon3、script8、storyboard7、xuanhuan9）。树定位不等于125正文全读；专业研究继承R01–R05。以下路径D=short-drama-director/scripts，F=sd-feed-engine/scripts，S=sd-script-engine/scripts，B=sd-storyboard-engine/scripts，Q=sd-qc-engine/scripts；总控T=short-drama-director/SKILL.md，其他入口为对应子技能SKILL.md。行号固定版本。
|脚本|调用证据/性质|主要资源或输入|传递|
|---|---|---|---|
|run_stage.py|L75–90 P0/P2/P45/P4子进程|立项/资产/预演/投喂|ME06|
|run_all_checks.py|L14–23十项开发自检|测试入口|ME07|
|D/check_locks.py|T32/94/129；audit调用|锁凭证|ME04/06|
|D/audit_contract.py|T95/97；validator调用|交付契约|ME06/07|
|D/slice_context.py|T101/102|阶段及条件资源|ME03/06|
|D/sd_core.py|T509；validator状态对账|project_state|ME03/05|
|D/compile_feed.py|T509|七段式、接线|ME05|
|D/validate_prompt.py|T503/574/659；gate调用|model-adapters、machine-check-manual|ME05/07|
|D/check_asset_blocks.py|T571/574；asset104|角色/场景/道具模板|ME05|
|D/build_board_lite.py|T506；run_stage可选|storyboard-board-lite|ME05/06|
|D/project_bundle.py|T623条件触发|project-bundle-contract|ME03/05|
|D/generate_emotion_curve.py|T307工具列举，非必跑|emotion-beat-curve、节拍输入|ME04|
|D/style-lock-ladder.py|T96/279；asset87|style-bible|ME03/R05|
|D/style-lock-recommend.py|T279|style-bible|ME03/R05|
|D/check_package.py|T373打包；run_all_checks14|包资源、规则、测试|ME07|
|D/test_validator_stability.py|check_package1319|校验器回归|ME07|
|D/test_slice_stability.py|check_package1323|切片回归|ME07|
|D/test_project_bundle.py|check_package1327|导出回归|ME07|
|D/test_p12_regression.py|check_package2734|编译/多段回归|ME07|
|F/autofix_feed.py|T39可选|投喂文本|ME05|
|F/export_feed_bundle.py|T57列举；总检20|投喂文本|ME05|
|F/gate_check.py|T97/662；feed83/117|feed-mode-and-gates|ME05/06|
|F/script_feed_diff.py|feed30/75/118|上游分镜及投喂|ME05|
|S/rolling_checkpoint.py|script209|分集稿|ME04|
|S/validate_episode.py|总检19；T56规则关联，未见子技能明确生产命令|shootability-and-pacing-v51|ME04|
|B/check_p45.py|T200；storyboard279|p45-previs-storyboard|ME05|
|Q/validate_seedance_segment_map.py|qc73/91|editing-transition-gate|ME05|
### 补核与纠偏
T509确有sd_core初始化/compile调用，B02记录成立。run_all_checks直接十项不含四测试，但check_package L1319/1323/1327/2734间接调用全部四个；此前“未包含”仅指直接名单，不应理解为完全未执行。check_package另有15项自测及真实多段回归，存在重复运行。validator C38 L5604起及L5801–5809仅桥接声明检测，不证明动作/空间实际承接；硬切可显式声明，不能据此强制尾帧。validate_episode L370–374确认E23字段完全缺失不触发；不移植该创作硬门。board L837–845总毫秒一次取整避免1000ms进位错误，L857起CSV累计偏移仍非真实剪辑时长。大型脚本仍为关键逻辑核读，非穷尽。
风格脚本：ladder blob 9291f153773580fb2be122a6263d2489580bbeed，recommend(text,top=4,base=None)、detect_base、detect_combat、route_family，内置STYLES/关键词/否定窗口，返回展示文本；L454起题材位置参数、--base、--demo。recommend blob 656700e416b21f2430e4ab92e81f687adee2c19b，route_genre/detect_combat/recommend返回combat,why,vfx_high,pool,excluded,route_key，render打印，L209起题材位置参数/--demo。两套内置表非74完整卡单源，关键词只能辅助；无参数演示不能作为真实项目结果。继承R05完整74卡、11槽、派生目录、style_library.py候选，不复制两套硬编码；用户已确认媒介/风格优先。
### 采纳边界与传递
直接采纳机制：稳定ID、类型引用、资源完整装配、确定性编译、真实状态、结构化诊断、原子输出、真实CLI回归。改进采纳：按需状态切片而非固定最近两集；资源索引而非散文目录重复；任务锚点路由而非固定源包P号；按生成段七段式、素材按需接续（尾帧无需/待提供/实际挂载）；模板字段完整而非关键词；台词ID对账而非仅相似度；专业判断与机械验证分离。不采纳：巨型全局JSON、固定创作配额、默认假素材/锁凭证、强制全部段尾帧、固定格数、默认所有作品CI、未经核实模型上限、源包编号及名称进入正式技能。
ME02现状盘点以本矩阵为对照，不预设必须新增脚本；ME03资源单源及索引，关联R05；ME04多来源入口与P0–P9专业任务；ME05 P10–P14资产/预演/状态/七段式/参考接线；ME06入口/共享内核/锚点/路由；ME07边界及测试；R06综合实施矩阵。已有成果不重复，正式实施另PR。
ME01研究收尾完成：27脚本均有定位、专项研究或继承及入口证据（列举与实际命令区分），资源树已登记。未运行源包测试、未全读125资源及大型脚本所有分支；不宣称运行验收。下一任务ME02-B01本项目总控、阶段锚点与现有机械入口盘点。
