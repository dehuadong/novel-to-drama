# ME02 本项目机械执行层现状研究 v0.1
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
G01 P1任务漂移：original-work-research L22 T06已合并排版复核定稿，workflow-anchors L20 T01–06；task-log模板仍T07，n2d_validation L12 TASKS P1=7，L229/245/250/254/259/270/292诊断仍T07。旧锚点兼容映射/迁移需设计，不删除历史记录；新契约应单源。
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
