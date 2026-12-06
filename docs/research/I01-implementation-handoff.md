# I01 正式实施交接
<!-- N2D-HANDOFF-I01 -->
PR73已获用户确认并合并，main研究基线11e637684387f3ce3f3704e27864753cc82ff641。研究结束，当前实施分支 implementation/p0-p10-p14-shared-foundation；先核实实际PR/head及AGENTS.md，不重复研究。当前仅交接，尚未实现或测试。
## 必读
[R06 v0.3](R06-integrated-implementation-plan.md)、[R06-A](R06-A-project-initialization-design.md)（公共P0优先于旧表述）、[R07](R07-research-acceptance.md)、[ME03](ME03-structured-resource-design.md)、[ME06](ME06-shared-execution-design.md)、[ME07](ME07-validation-and-acceptance-design.md)、[ME02](ME02-existing-mechanical-layer.md)。按实际任务读取ME05及R03–05，不重研参考仓库。
## I01执行批次（建议顺序）
|子批|实际工作|验收|
|---|---|---|
|I01-A|核对现有P0、总控、模板、校验器、测试及AGENTS；调整P0五任务及双部分路由、phase-validation-spec、workflow-anchors|P0共用，P1–9与P10–14独立；未选部分无虚假状态；无P9硬门禁|
|I01-B|n2d_core.py公共配置、显式路径、安全解析、诊断、init预演/明确写入；初始化模板按选定路线生成|任意配置名、中文路径、外部只读剧本、增量启用、不覆盖及失败保护|
|I01-C|n2d_resources.py、task-definitions.json、resource-registry.json、n2d.py统一入口；仅注册已实现资源，导航派生|完整锚点提取、条件调用、单源、缺失/歧义明确诊断|
|I01-D|n2d_validation.py及旧CLI兼容、legacy只读视图、旧门禁清理|无前端JSON的独立后端、46历史后端产物可查询、旧接口回归；不迁移作品|
|I01-E|实际运行test_n2d_core/resources/initialization及相关旧测试，更新README及PR说明|记录实际命令与结果，核对差异、提交读回，用户验收后合并|
具体子批按依赖调整并说明，不新增空壳文件。I01只验当批注册；24个后端任务全量验收在I06，P0五任务另计。测试矩阵R06/ME07原165候选及R06-A新增16候选不是已通过测试。无法运行测试须明确未验证，不用JS模拟冒充Python测试。
## 不可变更边界
P0确定项目根、目录及初始文件名，显式--config/--part；--project旧兼容，不硬编码00-project。公共配置+已启用部分最小业务状态，物理文件数按需；不膨胀日志。P1–9专业扩展延期，仅必要公共兼容；P10可用剧本入口不读前端管理JSON。旧作品及46后端产物保持不动，不自动迁移。专业资源完整Markdown，风格74卡11槽JSON，脚本确定性执行、模型专业判断、用户验收。开放题材不枚举；四/八格及固定模板；P12生成段七段式、当前Seedance2.5全能参考非普遍默认；计划素材占位正常，不检查真实媒体；提示词为最终交付。创作不跑CI，开发可测试。正式技能不写第三方仓库名或项目污染。狐女永儿优先、贝州风云暂停，但本阶段不推进作品。
## 后续
I01验收合并后按R06 I02风格/P10、I03 P11、I04 P12、I05 P13/14、I06集成分批实施；每批独立PR，不直接main、不自动合并。新会话从I01-A实际执行，不只回复计划；若已完成则续实际未完成项。


## I04模型能力证据更新
2026-12-06 已通过Seed及BytePlus官方文档核实Seedance 2.5的4–30秒、30图/10视频/10音频能力，详见P12-video-prompt-design-research.md末节。I04必须继承已核实参数并实施适配层边界测试；500字及3600/4000字保留原研究记录，区分平台与工程规则。I01-E2删除旧正文固定字符串断言不代表废弃模型能力。当前仍以提示词为最终交付，合法计划素材占位不得作为阻断。
