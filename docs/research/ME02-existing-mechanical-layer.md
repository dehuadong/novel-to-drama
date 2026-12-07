# ME02 本项目机械执行层现状研究 v0.3
<!-- N2D-ME02-B01 -->
基线 d56a0cfa17eb6670e642cbb150a88dd4679f4360；继承ME01 v0.8、R01–R05及初步机械层设计。静态研究，不修改正式技能、项目或测试。
## B01 总控、锚点、机械入口
树完整未截断：10技能、15阶段、scripts下6 Python、tests下5 Python。总控 ancient-text-to-drama P0/P6；original-work-research P1/P2；story-mining P3/P4；drama-adaptation-development P5；ai-screenplay-development P7–9；visual-asset-prompt-design P10；storyboard-development P11；shot-prompt-design P12；audio-editing-design P13；ai-production-prompt-development P14。保留专业分工与既有锚点，不预设改名或重编号。
AGENTS L112–150规定四状态文件职责、Git历史、并行批次后同步共享状态、作品不跑CI、按需手动核验、提示词交付及全能参考。project-template manifest schema1.0.0，15阶段，work_title/work_version必需；artifact-manifest空数组；task-log 68条任务（模板锚点计数，P1七条）；workflow-state明确manifest为准、覆盖旧状态。source-manifest另存在，本批未核读。状态事实源应保留，派生视图不重复维护。
总控SKILL L23–43路由、L71–100任务及阶段、L102–138按需核验、L167–174授权；workflow-anchors L19–33映射、L37–43标记、L158–180迁移。当前P12仍逐镜视频提示词，与R01–R05按生成段七段式冲突，已知整改项。总控及workflow-anchors均强原著链；P0范围确认以作品/版本为中心，不能直接承载原创/外部素材。ME04设计来源、创作方式、成熟度及依赖适用性，不虚构原著，不强制跳过真正依赖，不改历史ID。
## 机械入口
|文件|现状及调用|处理候选|
|---|---|---|
|scripts/n2d_validation.py|495行，VERSION1.0.0，Check/Report/Validator、skills_cli；总控L126–133入口|复用公共诊断、路径约束、阶段/产物检查；分离数据契约与路由|
|scripts/validate_project.py|5行入口包装|保留兼容入口|
|scripts/validate_artifacts.py|5行入口包装|保留兼容入口|
|scripts/validate_skills.py|5行入口包装；CI L34|增强开发侧资源/锚点契约|
|scripts/scan_suspect_glyphs.py|76行，scan_text/scan_project/main，--project/--edition-dir/--report/--strict；默认特定作品路径L61|ME02-B02核读，通用工具不带作品默认|
|scripts/validate_witness_fidelity.py|183行，normalize/compare/load_approved_edits/validate/main；L167–168默认WUGUO及特定作品|ME02-B02核读，限定适用原著路径|
CI .github/workflows/validate.yml L9–18路径过滤，L32 unittest、L34 validate_skills；5测试文件定位，下一批读实际测试与过滤边界。
## 已确认差距（静态源码）
G01 P1任务漂移：original-work-research L22 N2D-P1-T06已合并排版复核定稿，workflow-anchors L20 N2D-P1-T01—N2D-P1-T06；task-log模板仍保留 legacy-P1-T07 语义，n2d_validation L12 TASKS P1=7，L229/245/250/254/259/270/292诊断仍 legacy-P1-T07。旧锚点兼容映射/迁移需设计，不删除历史记录；新契约应单源。
G02 CI与手动核验边界：总控L102/113/116/138允许不运行；Validator L299附近 ready_for_review 要求auto passed/passed_with_warnings/waived，not_run失败，而accepted允许not_run。实际规则冲突；应按用户决定修复，非必要核验不强制豁免。保留真实内容审查。
G03 原著硬依赖：L12–14 TASKS/UPSTREAM/PROMPT_OUTPUTS固定，L105–149入口要求原著定本及P6交接；load L88–104要求work_title/work_version/source_manifest。需来源适用性及实际输入成熟度路由，不能简单删除所有依赖。
G04 P9电影入口：L115–125注释允许一种媒介，实际跳过scene_outline要求，却仍要求episode_outline，OR条件写在scene_outline分支且不可达。电影单线可能误阻断。按已授权工作线选择对应输入。
G05 P10 L143–149 expected集合收集所有已验收P9剧本，要求input_artifacts完全相等，可能误要求暂停作品一同进入；P10–14入口L130–142也按阶段全局收集，需工作线/批次范围。未核实际项目记录，属源码风险。
G06 workflow同步 L279–280：缺行时 not row 使检查passed，消息却称缺少或不一致；派生视图若允许缺行应明确skipped，不假PASS。
G07 技能核验 L447–485：入口只查字符串存在，任务重复只匹配###标题，P1列表式锚点不覆盖；未验证全部期望任务集合、跨技能重复、缺失整个预期技能目录或资源触发。Markdown链接仅部分形式；不能证明实际调用。ME03/06/07结构化索引与契约测试。
G08 JSON L79–87普通json.loads未拒绝重复键/非有限数；Report L43仅错误/警告聚合，skipped不区分未验证与不适用；L420–427两份报告直接写、非原子；默认项目报告目录可能产生不必要文件。复用Check稳定ID/严重度/证据/整改锚点及路径边界L69–78，改进类型、作用域、状态、输出。
G09 任务状态L310–326按固定TASKS要求恰好一条，not_applicable有reason可用；未核未知任务、分批范围及历史映射。不能将项目任务日志变流水账。
## 下一批
ME02-B02：核读剩余脚本、公共校验器L169–270/327–405、5测试及CI完整范围；核查phase-validation-spec与项目模板source-manifest；抽样真实项目状态结构（不修改作品），区分已实现与缺口。B03再盘点专业技能资源与调用，继承P10/P11/P12既有差距矩阵。未执行测试，未全读全部技能；本批发现均为静态证据或明确标注风险。

## B02 机械脚本、数据契约、测试及实际状态
<!-- N2D-ME02-B02 -->
完整核读scan_suspect_glyphs.py(76行)、validate_witness_fidelity.py(183行)、公共内核剩余主要方法L169–270/327–405、CI全文、phase-validation-spec全文、source模板；五测试文件中CI/production/glyph全文，n2d及witness测试用例与断言索引核读（非全部fixture逐行）。实际项目五状态文件读取并统计，未运行测试或修改作品。
### 原著工具
scan_text逐字符定位ASCII问号、FFFD、BMP私用区，行列/上下文，不修改正文；scan_project glob chapters/*.txt，零文件返回no_hits，strict也exit0；不检查补充私用区、输入路径边界，正常问号也提示，默认特定作品。保留可选纯函数及定位，缺输入UNVERIFIED/错误，实际需要才扫，不自动纠字。
witness工具固定CHAPTERS40、WUGUO命名及路径，normalize删除所有##标题和元数据前缀行（可能删正文），compare首差异，批准修改按顺序精确次数替换；缺注册文件返回空，显式指定不存在也无错误；occurrences接受bool，缺类型验证，路径未限制；空正文双方可相同，未验证来源正确性。保留可选差异/精确修改复核，不把单一见证一致性当原著正确性，不强制批准修改台账。输入由实际作品清单决定，历史专用入口兼容或归档待ME04/R06。
### 新增差距
G10 P1过时双包及附属文档：n2d L169–270要求original/primary包及edited包、README全TXT索引、六份固定附属文档（版本说明/校勘凡例/校勘总表/未决疑点/逐回校读状态/定稿记录）。phase-validation-spec P1唯一核心正文、T01–06、按需来源；测试test_p1_review_requires_edition_apparatus_files锁定旧规则。保留实际正文、明确顺序/覆盖/合订一致、必要疑点和冻结；不强制双包或六文档。freeze_sha256仅非空未重算；全本比较经换行/replace解码并非字节一致；缺chapter_order回退字典序并PASS，中文回次不可靠；布尔可作整数；路径嵌套未全约束。按实际冻结摘要范围核验，不新增繁琐登记。
G11 实际状态不兼容：projects/san-sui-ping-yao/00-project 五文件，manifest P0–11 accepted/P12 paused_by_user/P13–14 pending；P10无auto_validation_status；P12两个workstreams均暂停，永儿12集193镜、下一13–14；贝州6场57镜，next_batch null。P10输入两正式剧本。PHASE_STATES无paused_by_user，AUTO强制字段，WORKFLOW_SYNC无法识别合并阶段行却PASS。应支持用户暂停与明确恢复、按工作线选择，缺可选核验不失败，派生视图非权威。
G12 实际任务范围：模板68、实际94，26扩展均P11，精确ID无重复；例如N2D-P11-YONGER-T01-25-28、N2D-P11-BEIZHOU-REVIEW-41-50、N2D-P11-SHARED-MIGRATION。固定TASKS仅覆盖68，证据检查遍历全部但不验证扩展状态/范围。建议稳定专业任务定义与执行实例分离，scope/批次/父任务关联，兼容旧ID，不增加平行日志。artifact145、source5，现有事实源足够，未逐条核对路径。
G13 产物检查L327–405：未知phase被过滤静默；ID仅truthy可遇不可哈希类型；字段只检查存在，null引用通过or[]；marker解析status但不比对；依赖可无版本、无循环检测，历史依赖仍查当前路径；证据遍历全项目不按phase过滤；P4标题正则只证栏目。保留路径/ID/版本/引用，增加类型/作用域/真实依赖与状态传播；不把标题当内容通过。
G14 测试与CI：CI路径skills/scripts/tests/workflows/README，不含projects；执行unittest discover及validate_skills，无直接项目validator命令。但test_production_prompt_contract.py末尾直接读取真实项目brief并断言Seedance2.5/R2V/首尾帧，故技能CI仍依赖作品文件；应迁移合成fixture。该测试还硬锁30图10视频10音频字串，不能作为已验证模型能力；专业资源存在性测试不能证明调用。test_ci_scope_policy主要字符串断言，未捕获实际READY.GATE冲突；test_n2d_validation含旧六附属文档/豁免规则，test_unaccepted_upstream_blocks_phase实际断言P0 gate passed（名称与断言不符，需核fixture）；glyph三测试无零文件；witness五测试锁40回。保留临时目录、真实路径/引用/版本/冻结/入口负例，补多来源、电影单线、工作线、暂停、not_run、缺输入、重复键、实际调用、原子写入等；不把旧规则当不可改测试。
### 传递
G01–G14统一进入ME03/04/06/07及R06；ME02-B03盘点10技能专业资源、入口和模板调用，重点P0–9及P13–14，P10–12继承R01–R05差距，避免重读。研究未执行任何CI/项目核验，未逐条验证145产物，未复现源码风险；实际状态读取基于本研究分支，不代表main实时状态。

## B03 专业技能资源与调用体系
<!-- N2D-ME02-B03 -->
基线01a18b48c259f5f6408fdcb2360f19a119f555e2，完整树26文件=10 SKILL+16 references，无技能内部脚本/JSON资源。全部10 SKILL入口及任务/引用行核查；P1/P2、P3/P4按标题及重点段落，P5全文；P9两参考、P13/P14参考全文。P10–12继承R01–R05，不重复全读。
|阶段|资源数|现有调用|机械候选与边界|
|---|---:|---|---|
|P0/P6|2|workflow-anchors、phase-validation-spec；总控阶段表、入口锚点、手动CLI|单源任务/依赖/授权索引，用户选择不自动推断|
|P1/P2|0|SKILL内6+4任务、P2交付结构|篇章顺序/覆盖/合订、人物事件定位；阅读与因果专业判断，不强制拆文档|
|P3/P4|0|SKILL内4+5任务，S001档案、故事索引、关联图、档案字段|稳定故事ID、边界引用、关系索引、覆盖；故事独立性及完整事件链由专业判断|
|P5|0|SKILL N2D-P5-T00前置+N2D-P5-T01至N2D-P5-T07；N2D-P5-T07与第8节交付重复|输入契约、用户决定、改编提案定位；四类边界/人物/戏剧/形式为专业判断，不固定评分|
|P7–9|2|P9必读screenplay-writing、p9-editorial-pipeline；T04执行锚点+入口及人物声音、行动表演、节拍衔接三个专业模块|完整模块定位、审稿版本/范围/真实执行方式/问题关闭、对白及场景ID；不自动润色或评分|
|P10|5|N2D-P10-M01 至 N2D-P10-M09及模板锚点，T01–05明确调用/按需/互斥|继承现有唯一模板库、R05风格库；不复制正文或默认选型|
|P11|3|T02 blocking、T03 acting、T04 cinematic，文件级引用|R03模块/预演触发、状态及空间索引；不固定镜数|
|P12|2|T02 storyboard-previsualization、T03 seedance-25-text-video-prompts|R04七段式、生成段/镜头映射、实际素材职责；全能参考默认，尾帧截图按需|
|P13|1|T04 voice-sound-music-editing，内容实际覆盖T01–04|对白/声线/声音事件/编辑时间引用；不自动创作音效或配乐|
|P14|1|全阶段 prompt-assembly-and-review|确定性展开、引用/覆盖/冲突候选、执行就绪；专业终审独立|
### 新增差距
G15 资源调用粒度不统一：P10任务→文件→模块→模板最成熟，P9 T04有执行/入口/三个模块；P11/12文件级，P13只T04显式引用覆盖全部任务的参考；P14整体引用。ME03索引记录resource_id/path/anchor/kind/适用任务/required或conditional/互斥/完整读取范围；不强制每个任务新建参考文件，不将加载证明当理解。
G16 P5 N2D-P5-T00前置检查与正式 N2D-P5-T01至N2D-P5-T07 区分；N2D-P5-T07及第8节重复交付，P9两参考重复改编策略/连续性/验收但有不同专业职责。统一规则事实源与引用，保留必要上下文，不盲删；T00不强制新增日志任务。
G17 P9审稿契约：pipeline第7–10节五岗位、冻结同版、独立派发/隔离会话/模拟预审，模拟不能自动过门槛，用户可明确批准替代；N2D-P9-T07复审、BLOCKER/MAJOR、ACCEPT/PARTIAL/DECLINE/NEEDS_DECISION、批次+全剧。机械仅记录真实执行方式、版本、范围、岗位返回、问题ID/证据/关闭状态、授权；不虚构Agent、阅读、独立性或自动评分。T04三模块完整应用或专业判断无需改动，不以词表/标签覆盖代替润色；古装仿古文言按场景允许。最小交付正文+审稿关闭摘要+必要交接，不增五份强制报告。
G18 P13引用方向/时间：voice文档第6节未来音频在P12按镜头绑定，但P13在P12之后；需区分前置声音规划、外部已提供音频、P13详细设计及后续更新，按生成段绑定，不倒置强制依赖。P13逐句正式对白与P12七段式音效/对白应共享ID及职责，分离表演/生成/编辑时间，允许并行声画、不机械累加。P13无固定音乐Cue，实际音频不必生成。
G19 P14仍旧逐镜/单镜/禁止多机位，SKILL T04与参考第2/5节、总控及phase-validation-spec、P12 T03/04需同步R04；P14第2节人物四视图等措辞需与P10用户4/8互斥模板一致，场景无人条款重复。源稿→执行稿已明确派生，参考编号待提供与可直接执行分级已存在；需区分文本可复制与素材就绪，未挂载不假称可直接执行，保留四类结果。尾帧截图按连续性需要，非默认专用首尾帧模式。
### ME02阶段结论
G01–19累计。保留10技能专业分工、15阶段及现有锚点、公共校验内核、四状态文件；结构化索引/机械工具应服务专业工作，不增平行工作流。ME03优先研究任务/资源/模板索引与完整内容装配，继承R05 74风格卡单源设计；ME04多来源与P0–9，ME05 P10–14，ME06入口与范围，ME07测试，R06综合实施。ME02静态盘点完成，未运行测试、未逐行全读16参考、未逐项验证145产物；无正式修改。下一任务ME03-B01资源分类与单源索引契约。
