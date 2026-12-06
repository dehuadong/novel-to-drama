# ME05 P10–P14机械执行设计 v0.1
<!-- N2D-ME05-A01 -->
基线 main 7f6fb483088d141b87a47a81171769568414d6e1（PR72已合并）。用户确认暂停P0–P9扩展，已有可用剧本或适配剧本直接进入P10；不强制追溯原著/P9产物，不虚构验收。继承R03–05、ME01–03、ME04范围调整。仅研究，不改技能或作品。
## A01 P10实际资产结构与索引设计
实际核读AGENTS、P10 SKILL、M01/M07、M03完整模板库、ME03、现有artifact-manifest及T01–04资产文件。现有五份P10产物登记accepted v0.1；旧资产正文早于新模板，不将登记accepted等同新模板已应用。T01混合表格、列表、解释；T03主身份标题+引用正文+变体列表；T04含组合标题 L-BEIZHOU-GATES / L-BEIZHOU-CITYWALL，单段可能含多个子空间和状态，不能机械按标题生成独立成品。T02 STYLE-COMMON-01在第2节和第8节分别为完整基准和简化前缀，不能用同名最后覆盖。现有作品样本仅作兼容证据。
### 1 最小数据职责
保留C/G/L/P/V/M编号，不另造编号族；实体ID、视觉变体、图像目标、实际实例、计划参考分别表达。候选 asset {scope,id,kind,aliases,parent_ref,relation,source_locator,version,coverage}; variant {id,asset_ref,visual_facts,applicable_range,design_status}; image_target {id,variant_ref,template_ref,style_ref,slots,reference_plan}; reference_plan {target_ref,role,inherit,exclude}。字段仅必要时存在，不要求所有资产变体、全部模板或图像。实例与持有者/动态状态归P11，不复制P10库。scope含项目/工作线，明确共享授权才跨线复用；资产ID相同不自动共享。正文及专业事实只维护一个源，候选采用现有Markdown稳定结构块+派生索引，或结构化主记录+派生Markdown，R06择一，不双写。旧稿只读适配，未确认字段标未知，不自动迁移。
### 2 实例与检索
C-MEI与C-YONGER转生关系非同脸；C-DANZI-ZHUGE-DISGUISE与C-ZHUGE-REAL不同身份；C-SHENGGU-BEGGAR同实体变体，C-SHENGGU-MOTHER仅表演状态不必出图；C-WANGZE-MOUTH-INJURY按持续状态/实际独立图像需要判断。L-HU-ESTATE包含解库、书院等子空间及富裕/失火/贫困/复业状态，不能一个图覆盖互斥空间/时期；L-PALACE礼部/御花园/资善堂需分目标；组合标题不能自动断言同一实体。STYLE-COMMON-01完整基准与简化前缀按职责定位。模型确认身份/变体/图像需求，脚本只检索及核验显式关系。
候选 query: get-asset(scope,id), resolve-alias(scope,name), list-variants(asset), get-target(id), list-required-assets(scope,unit_refs), get-reference-plan(target), affected-targets(change)。返回实际来源、版本、完整相关段、覆盖、歧义/缺失/过期，不按词频猜出场；list-required依赖已确认场次映射，未索引不等于无资产。初建完整范围盘点，分批读取本批及必要前后文和已有库；补充资产进入同一逻辑查询视图，不强制物理合并或重复建图。
### 3 P10入口与任务机械接线
T01输入实际可用剧本、范围、必要规格及已有资产（如有）；模型提取显性/隐含需求，脚本匹配已确认ID/别名、返回候选和冲突；T02继承用户选型、八维风格与模板；T03/T04按SKILL实际锚点调用完整专业资源，T05逐条文本审查。脚本不生成专业外貌、空间、材质或状态判断。P10不要求P1–9记录齐全，不自行修订剧本；关键缺口才请示。作品画幅与资产板画幅分开（9:16短剧仍可用3:2八格板）。
### 4 当前模板冲突及后续
M03与SCENE-5仍写有真实图才继承/无图删除；M07仍写真实参考才写继承及无图不写平台引用；SKILL下游接线要求实际映射/就绪。正式实施需按已确认占位原则修订：计划参考及职责正常完整，实际媒体状态独立；专业变量未填才报缺失。保持版式、背景、格数和专业规则，不能把占位纠正当重新设计模板。WHITE-EMPTY/BLOCK保留参考继承句，BLOCK归P11。ME03已有提取/渲染契约，不重复研究；A02将按实际模板逐项验证变量映射及固定文字、组合道具例外、计划参考装配，做有限文本编译推演。当前未实现脚本、未运行正式测试。
### 5 候选测试
A01-T01同名异实体/异名同实体；T02转生与伪装；T03临时表演状态不强制出图；T04父空间/子空间/互斥状态；T05组合标题歧义；T06同风格ID不同用途；T07跨工作线隔离及显式共享；T08补充资产检索与未索引；T09无P9登记的可用剧本；T10作品画幅与模板画幅分离。均待正式测试。
## 续接
A02 P10模板机械装配实证及收尾；B P11空间/状态/分镜/预演；C P12生成段及七段式编译；D P13–14检查汇编；E最小跨阶段契约；ME06/07、R06/07。范围仅P10–14，前端扩展延期。提示词最终交付，不检查真实媒体。不得自动合并。
