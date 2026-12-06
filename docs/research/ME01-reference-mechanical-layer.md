# ME01 参考仓库机械层源码研究 v0.2
<!-- N2D-ME01-B01 -->
基准：dehuadong/manju-laoli-skill commit 5b7befe9d5ecde9ee4e624adf4456d4fe89aca2f，实际 commit tree 82d59868bcc3900e09274e3ad28b8d595fee2a46；HEAD递归接口返回未截断。静态核读，未执行脚本。继承R01–R05及十点初研，不修改正式技能。
## 覆盖清单
实际26个Python脚本，无独立JSON文件；Markdown资源、内置Python数据、运行时JSON并存。路径以下按目录分组。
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
限制：每段遍历全部characters/props，未按实际段筛选；图号存在即生成引用，未证明挂载；去重可能掩盖图号冲突；默认现代/写实、默认插件和已读回执、固定空间锚、声效及焦段会制造未确认信息；时间int截断小数，缺end默认+4；seam1自动末秒定格不适合本项目默认无首尾帧；人物状态遍历未见按段事件过滤；资产另册声明默认文件名不证明文件存在；异常未统一机器可读格式。以上为静态推断，非运行故障复现。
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
