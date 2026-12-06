# ME05 P10–P14机械执行设计 v0.2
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

## A02 固定模板变量映射与机械装配实证
<!-- N2D-ME05-A02 -->
本轮实际读取正式模板库、M09/M02及A01，PR73仍open。临时JS按实际锚点+text围栏提取9个模板，逐个匹配〔〕变量，使用合成样本填充并按顺序检查固定片段保留。结果如下（非正式编译器/测试）。
|模板|占位数|候选槽映射（按原文顺序）|
|---|---:|---|
|CHAR-8|8|style,background,lighting_material,visible_identity,body,face,hair,costume|
|CHAR-4|7|style,background,lighting,identity_body,face,hair,costume|
|SCENE-MASTER|10|style,setting,geometry,landmarks,materials,camera_position,camera_direction,visible_extent,world_light,palette|
|SCENE-5|10|style,space,high_view,front_view,back_view,left_view,right_view,world_light,reference_clause,annotation|
|PROP-1|10|style,object,scale,structure,material,state,background,lighting,camera,annotation|
|PROP-4|6|style,background_light,object_facts,detail_view,back_view_condition,annotation|
|GROUP-3|6|style,background_light,group_identity,member_variation,state,scale|
|WHITE-EMPTY|3|geometry,cutaway,props|
|WHITE-BLOCK|5|geometry,count,people,props,group_zones|
合计65处，P10八套60处，P11站位白模5处；静态特效无固定围栏模板，需独立专业资源定位。槽名称候选，复合槽可由专业子字段确定性组合，不强制每个词拆字段。
### 1 实证结果与边界
- N2D-P10-TPL-CHAR-8：8处，填充=true，固定片段顺序=true
- N2D-P10-TPL-CHAR-4：7处，填充=true，固定片段顺序=true
- N2D-P10-TPL-SCENE-MASTER：10处，填充=true，固定片段顺序=true
- N2D-P10-TPL-SCENE-5：10处，填充=true，固定片段顺序=true，保留@图1计划引用
- N2D-P10-TPL-PROP-1：10处，填充=true，固定片段顺序=true
- N2D-P10-TPL-PROP-4：6处，填充=true，固定片段顺序=true
- N2D-P10-TPL-GROUP-3：6处，填充=true，固定片段顺序=true
- N2D-P10-TPL-WHITE-EMPTY：3处，填充=true，固定片段顺序=true
- N2D-P10-TPL-WHITE-BLOCK：5处，填充=true，固定片段顺序=true
合成样本涵盖二维水墨人物、现代医院场景及钥匙、宋代木匣和差役、白模。并非作品正式提示词；未检查实际成像、机位物理可行性或全部语义。当前简单替换对复杂道具条件、空可选句标点、组合数量、白模参考绑定并不充分，不能作为正式实现。
### 2 固定文本与条件编译
模板版本锁定正文及槽位映射；普通变量只替换对应位置，不能全局替换词语。条件整句需独立结构节点（含标点和换行）；必填缺失、未知键、互斥选项未决拒绝发布，已确认计划素材引用不是未填变量。风格块按目标专业转译，不直接拼完整风格卡；背景、版式、白模材质不被剧情光影覆盖。用户选型与固定模板冲突须明确选择适用模板，不静默改格。
SCENE-5 reference_clause按计划依赖而非媒体存在选择；合成例“继承@图1母版的布局、材质和状态，仅改变观察机位”正常保留。P10编号仅本图计划引用，不预占P12全剧槽位。WHITE-EMPTY/BLOCK固定继承句需绑定明确计划目标，不能无图删除；M02换装参考同样修正为计划引用可用。无依赖的专业设计不虚构参考。
PROP-4背面替换不能靠追加条件句：正式迁移将四个格位定义为可选择视图节点，默认固定正面/45度/顶部/细节，专业确认替换哪一格后只渲染四格；删除旧条件说明及其标点。PROP-1组合例外需对主体数量与排除项同时做受控变体（例如三枚成组印章），不把“唯一一件”与三件并列；不新增模板族。未确认组合是否必要不自动推断。可选道具/群体分区/标注句缺失时删除整句或使用明确适用描述，不留孤立标点。白模人数由确认实例列表计数，唯一颜色及实例ID可检查，位置合理性仍由模型判断。
### 3 交付与验证
模板契约与专业源单一维护，固定片段检查以选定分支为准，不能用原始模板全文哈希要求条件分支完全不变。输出独立正文、源版本与槽位/参考映射（管理信息外置），同输入同版本稳定输出。文本审查分结构、专业语义、参考逻辑；不检查真实媒体。缺少专业设计不能用占位掩盖；计划媒体占位可正常交付。旧P10库不自动重编译或撤销验收。
候选测试：A02-T01九模板完整提取；T02槽位数量/未知键/缺必填；T03固定片段保留；T04四八互斥；T05二维水墨不混真人要求；T06现代题材不混宋代排除；T07五格计划引用；T08白模继承与材质隔离；T09背面替换仍四格；T10组合数量一致；T11可选句标点；T12站位人数与唯一实例；T13静态特效独立；T14专业变量与媒体占位区分；T15重复编译稳定及版本失效。仅临时填充检查已执行，正式测试待ME07/R06。
## P10研究收尾
A01资产索引/入口与A02模板装配设计完成；正式技能、脚本、资源契约及作品未改。下一批ME05-B01读取P11实际空间、站位、连续性资源及分镜样本，研究几何/实例状态与资产查询接线；后续B02导演方法、镜头及预演。研究范围P10–14，前端延期。
