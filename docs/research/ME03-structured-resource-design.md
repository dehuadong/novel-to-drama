# ME03 结构化资源体系设计 v0.2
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

## B02 检索、完整提取、条件路由及装配协议
<!-- N2D-ME03-B02 -->
实际核读P10 SKILL、asset-image-layout-and-purity及P9 screenplay-writing全文，另取P10 visual-style-and-character-assets、scene-prop-vfx-assets、image-prompt-delivery及P9 editorial-pipeline标题/锚点行。以下为设计推演，不是已运行解析器。
### 1 检索接口候选
resolve-task(task_id, scope, confirmed_context) -> 调用计划；get(resource_id, revision?) -> 完整资源；filter(kind, tags, media, ...) -> 候选元数据；search(query) -> 辅助候选（不代替必需调用）；assemble(plan) -> 完整专业上下文及来源映射。名称仅候选，ME06协调统一入口。精确ID优先，别名唯一才解析，歧义返回候选不擅选；搜索空结果与资源损坏不同；风格卡查询委托R05，不重复库。scope含项目/工作线/批次/任务及真实输入版本，资源本身不绑定作品。
### 2 真实边界案例
|文件/资源|实际边界|装配结论|
|---|---|---|
|P10 visual-style-and-character-assets M09|L16–58，含2.1/2.2|保留子节|
|同文件 M02|L59–77为标题树；L78–112另有年龄服装、提示词结构、模板调用、验收|仅按同级标题截取会漏专业内容；候选显式连续范围L59至文件尾，或登记独立附属节并声明依赖；正式迁移前核正文|
|P10 scene-prop-vfx-assets M04/M05/M06|L7–28/29–43/44–60，L61–66共同交付|共同尾节需显式装配，不能按最后锚点自动归属|
|P10 image-prompt-delivery M07|L27–63含四个子节|完整保留|
|P10 模板库 M03/CHAR-8/CHAR-4|锚点在标题后，模板在text围栏|M03共同纪律+唯一选中完整模板+出稿核对；不加载互斥模板|
|同模板库静态特效|无独立锚点，位于WHITE-BLOCK后|正式实施补稳定定位，不把特效误归白模；T04按需调用；共同核对独立定位|
|P9 screenplay-writing ENTRY-P9-T04/M01–03|父级##包含三个###模块；前置文风/场景写作、后续编辑/连续性/验收另有章节|父范围已包含子模块，不重复拼三份；保持两参考必读要求，定向修订仍回查整场|
|P9 editorial-pipeline EXEC-P9-T04|L48–54，另有输入、审稿、复审等章节|执行入口不能替代P9全流程必读|
### 3 提取协议
UTF-8严格解码、保留原始文本及换行（若规范化须明确）；识别围栏开闭（反引号/波浪线、长度、缩进）、ATX标题及合法独立HTML锚点；围栏内标题/锚点不计。仅支持已声明Markdown子集，未知Setext/HTML嵌套等不猜边界，使用whole_file或显式定位。section从所属标题至下一个同级/更高级标题前；anchor-before/after heading必须明确绑定，歧义报错；显式范围优先稳定起止锚点而非易漂移行号，行号仅诊断。whole_file保留全文。跨节资源用有序片段及共同依赖；不默认从锚点截到下一锚点。检查重复/缺失/空/未闭合围栏/路径逃逸/版本不一致；源摘要和行区间可复查。提取完整不等于专业应用。
### 4 条件与依赖
条件采用有限类型化谓词(eq/in/all/any/not/exists等候选)，禁止eval任意表达式；区分true/false/unknown，not unknown仍unknown。已确认选型优先于默认，冲突不静默覆盖；专业条件由模型提交有依据判断，不以题材关键词自动决定。互斥组按作用域恰好一项（仅当适用），零项未决NEEDS_DECISION、多项CONFLICT；群像与单人模板按资产类型分流，不把群像强制套单人四/八格。按需资源false为NOT_APPLICABLE，unknown为NEEDS_DECISION/UNVERIFIED，不能默默跳过。依赖拓扑排序+显式专业顺序，循环/缺依赖报错；同ID不同版本/同路径不同摘要冲突，不静默去重。
### 5 装配与上下文预算
计划先列必需/条件/已选/未决/不适用及原因；解析完整内容后输出任务范围、确认参数、专业正文、模板、项目输入引用及来源映射。内部导航与最终投喂正文分离。去重按同源版本+范围覆盖+职责：父范围包含子范围可一次加载并记录覆盖，不按相似文本删除规则；跨任务共享资源可复用当前上下文中确实存在的同版本内容，不以曾加载/缓存存在推断当前模型可见。源变更、工作线/选型/输入版本变更重新解析相关部分。上下文预算不足按完整模块/任务分批，必需模板不截断、不摘要代替；单模块超预算明确阻塞或完整文件分段阅读后再执行，不能宣称完整装配。无固定token上限猜测。
### 6 输出及失败语义
机器输出候选：schema_version, task_id, scope, input_versions, resources[{id,path,revision,digest,spans,requirement,condition_result,content_status}], unresolved, diagnostics, assembly_status。正文可独立文本输出，JSON纯净，日志stderr；只读默认。READY仅结构装配就绪；PARTIAL/NEEDS_DECISION/ERROR/UNVERIFIED不等于专业失败或验收通过。脚本不可用按现有SKILL路径/锚点完整读取，标记manual/unverified，创作不强制CI；确实缺必需专业内容不得假称已应用。无实际参考素材时可完成规划，素材就绪另记。Seedance全能参考可按需使用上一段实际尾帧或其他关键帧，不强制。
### 7 验收候选
真实P10 M09子节/M02跨节/共同尾节、P9父子去重、四八互斥/未决/群像、静态特效不混白模、围栏伪锚点/未闭合、重复锚点、路径逃逸、缺依赖/循环、同ID异版本、过期索引、未知条件、预算不足不截断、纯JSON及手动降级。B03深化模板变量与派生索引更新，R06冻结接口；本批未实现或运行解析器、未修改正式技能，M02范围为候选需正式迁移核正文。
