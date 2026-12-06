# ME03 结构化资源体系设计 v0.1
<!-- N2D-ME03-B01 -->
基线 e151132556c8b29098509447961e26b3bab9cfc7；继承ME01 v0.8、ME02 v0.3 G01–19、R05 v0.3及机械层初步研究。仅研究候选，R05用户确认方案不变。
## 1 分类与事实源
|资源|唯一维护源|派生/消费|
|---|---|---|
|阶段/任务定义|候选task-definitions.json（阶段、任务、入口、适用性、依赖、资源关系）|总控导航、初始化、校验器；历史锚点兼容|
|专业模块|现有Markdown完整正文；候选resource-registry.json仅维护定位/类型/版本及调用元数据|按需提取完整模块，不能用摘要替代|
|固定模板|现有Markdown唯一正文；结构化参数契约维护变量类型/必需/条件/默认授权|确定性展开、校验；不另存重复模板正文|
|风格|R05 cards/{ID}.json完整11槽|catalog.json自动派生，style_library.py保留候选接口|
|模型适配|候选JSON能力/模式/限制及证据状态|已验证值检查，未知UNVERIFIED，不硬编码未经验证限制|
|原著/故事/剧本|现有正式文本|派生人物/事件/场景/对白索引，语义提取须专业确认|
|项目状态|现有manifest/artifact/task-log/workflow-state职责|范围化查询，workflow-state派生导航，不建平行总账|
任务定义与资源元数据分别维护各自事实：任务→资源调用关系只在任务定义维护，资源→适用任务反向索引自动生成；资源固有能力/类型在registry，任务特定required/conditional/互斥/顺序在调用边。若已有Markdown调用声明暂保留，实施时迁移为引用或生成导航，不能长期双维护。目录位置、schema及入口由R06冻结。
## 2 候选契约
任务定义字段：id, phase_id, skill_id, entry_anchor, title, applicability, dependencies, resource_calls, outputs, legacy_aliases。任务实例另由现有task-log记录scope/状态/证据，不复制定义。T00前置检查不自动变正式任务。P1 T07历史兼容映射需区分旧T06/T07语义，不静默合并历史状态。
资源字段：id, kind(module/template/style/adapter/protocol), path(仓库相对), anchor(精确), revision或内容摘要（派生，不手填hash）, extent(whole_file/section/explicit_range), requires(资源自身不可分依赖), parameter_contract_ref(适用时)。调用边：resource_id, requirement(required/conditional), condition(可确定谓词或professional_decision), selection_group, order/dependencies, purpose。互斥组选型未决返回NEEDS_DECISION，不默认四/八；不以关键词猜专业条件。条件未知区别false。
示例（研究示意，非正式schema）：P10-T03调用M02/M09/M03、CHAR-4或CHAR-8（已确认选型）、按需GROUP-3/M06、M07；P9-T04调用EXEC-P9-T04及ENTRY-P9-T04、M01–03完整内容，专业无需改动不等于未加载；P13参考覆盖T01–04可按节提取但共同声线/时间约束保留。
## 3 单源与索引生命周期
权威源→严格解析→校验ID/路径/锚点/依赖→确定性派生索引→查询/装配。派生索引包含schema版本、源路径及内容摘要、稳定排序；无时间戳导致无意义diff。新增资源不修改检索算法；索引缺失可从源只读重建内存，过期明确STALE，不返回旧内容当最新。显式build-index才写文件，原子写入；索引是否入库按可移植/审查价值R06决定，避免每次创作提交缓存。Markdown正文改动使相关索引失效；资源索引不包含全部正文，不用向量库/数据库作为必要依赖。
## 4 提取与完整性边界
现有P10锚点位于标题之后（M03、CHAR-8/4、SCENE-MASTER/5、PROP-1/4、GROUP-3、WHITE-EMPTY/BLOCK），静态特效标题无独立锚点；P9 M01–03锚点亦位于标题后。不能简单从锚点截到下一锚点（会吞下下一标题/遗漏无锚点节）；按明确section heading边界或显式范围，保留标题、正文、子标题、代码围栏、条件例外、共享前置。重复/缺失锚点、围栏内伪锚点、越界路径、循环依赖、空模块必须诊断。完整加载仅证明提取，不证明模型阅读理解。资源未结构化时可按文件完整读取，不能假称机械已验证。
## 5 风格与项目索引边界
R05 74卡、11槽、14源+60候选、媒介分支、作者组去重、未知身份、67/70缺席均保留；不再创建第二风格目录。通用资源索引仅登记风格库入口，卡级检索委托style_library；共享底层待ME06。项目索引只从实际正式文本/已确认结构化事实派生，标记原著/改编/推断及版本；不能用人名出现次数推断关系或情节完整。无必要不持久化索引，不新增强制档案。
## 6 后续批次
B02：资源检索、完整模块提取、条件路由与装配协议（含实际锚点边界例）；B03：模板变量契约、派生索引更新及异常测试、R05接口协作；视研究结果调整分批。ME04/05负责专业数据契约，ME06统一入口/独立性，ME07测试，R06冻结实施。未实现脚本/schema、未执行测试；本批核对R05、初步研究、P10模板锚点及ME02现状，不重新逐字审查所有资源。候选JSON文件名、字段、缓存策略未经用户逐项确认。
