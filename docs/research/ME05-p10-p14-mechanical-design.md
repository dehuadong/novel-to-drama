# ME05 P10–P14机械执行设计 v0.4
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

## A02补充：开放题材与能力资源解耦
<!-- N2D-ME05-A02-OPEN-GENRE -->
古代志怪、宋代悬疑、现代都市灵异仅为用户举例，非题材枚举、固定分类、路由表或待建专项库。P10–14接收开放文本题材及剧本实际需求；时代地域、世界规则、影像技法、制作规格分别处理。专业模块按可复用能力组织（身份外观、服饰器物、空间几何、状态变化、超常可见表现、动作、镜头、光影等），不按题材复制技能。模型从实际剧本和用户要求判断需求，调用已有能力及完整资源；机械层按明确资源ID/版本/锚点检索装配，不按题材关键词自动路由，不因未知题材阻断。新增题材优先复用通用能力，项目特有事实/视觉规则进入本项目既有资产或风格基准；确有跨项目重复且现有能力无法覆盖的专业方法才另行评估扩展资源，不能自动创建模块。历史、科幻、现代等背景均不自动绑定视觉技法或模板。R05风格库独立于题材；固定模板由图像目标及用户选型决定。前端P0–9题材扩展仍暂停，本补充仅纠正P10–14资源组织原则，不新增题材库或扩大研究任务。候选测试：未知题材正常进入；混合题材按实际需求复用；同题材不同风格；不同题材同模板；无新资源仍可完成专业设计；新增能力不改主流程。下一任务仍ME05-B01。

## B01 P11空间几何、实例与状态机械设计
<!-- N2D-ME05-B01 -->
实际核读R03、正式P11 SKILL、blocking-and-spatial-design.md、manifest、YONGER T03A首批调度、T02 29–32逐镜、T04全量审查。R03拟任务路由与现行T01–05职责不同，R06协调总控/锚点/验收，不强守旧编号。现行空间资源§9.5仍要求实际图像顺序，§9.6仍有旧模板正文和asset-sheets-and-isometric-blocking.md引用；应统一调用P10唯一模板及计划参考，不重复维护模板，不等待实际媒体。
### 1 空间基准与投影
候选 space_view {scope,space_ref,asset_version,frame,landmarks,regions,connections,obstacles,scale_status}; frame为固定世界方向或局部地标坐标系，不以画面左右作世界方向。地标ID仅需跨引用时建立；区域可有层级（屋脊/街道、井上/井下）、通道有方向/可通行条件；相对描述与精确坐标并存，未知尺度不编造数值。P10固定结构单源，P11仅引用并补充本场调度事实，设计冲突回专业确认。模型判断机位可行、遮挡、动作路径、空间权力关系；脚本检查已明确的区域/连接/地标/方向引用，只有具备足够几何数据才做确定性碰撞或轴侧计算，不强制全场CAD化。轴线记录参与者/地标、有效时间、摄影机侧、重建理由；多人移动可产生新轴，不能全场固定一条。投影 shot_view {shot_ref,phase_ref,camera,visible_instances,occluded,screen_relation,axis_ref}; 不从可见列表推导世界在场名单。
### 2 实例与动态状态
资产定义、视觉变体、场内实例、当前表现形态分离。候选 instance {id,asset_ref,scope,variant_ref}; state按需含space/region/relative_position,body_direction,face_direction,gaze,pose,hand_slots,condition,form,visibility_mode,attachment/support,holder,location,active_effect。固定资产与可变状态分离；同型多个道具可有多个实例，同一实例不得同时处于互斥落点；双人交接允许短暂共同接触，持有、接触、承托分别表达，不以唯一holder禁止真实交接。手位不明标未知，不自动指定左右。群体可按区域/人数或密度记录，明确人数才核对总数，不强制逐群演ID。
事件 {event_id,instance_ref,dimension,from,to,source_locator,story_order,shot_or_phase_ref,certainty}; 同一原子事件可含多个实例/字段更新，先校验全部前态再应用，避免半次交接。入口快照+有序事件派生边界快照，未变化字段继承；无记录不等于没有发生，未知不当作空值。叙事顺序与剪辑顺序分离；闪回/梦境/异境及表现层独立，不能覆盖现实状态。跨场重置局部位置/轴线，继承有依据的伤损/持物/身份；时间省略允许明确未展示转移，不虚构动作。
### 3 实际样本及有限推演
T03A Y01-S02山道与幽宫独立空间，圣姑被带离而媚儿留场；Y02-S02/Y03-S01书房/后房/走廊，茶盏固定落点；Y06-S01/S02旧房锁门后张鸾在外，雷府肉身与旧房画像分别存在，不能以同一可见肉身处理。Y29-S01A 001–005木凳变白额虎并载两人腾空，S01B落屋脊，S01C返回复原；同一P-WOODEN-STOOL实例形态变化，不生成第二只虎，不与M-TIGER-MOUNT合并。S02数夜跳切，不能把剪辑重复当同一时刻；S03只给画面左右，缺固定世界方向应由专业设计补足。现有T04报告的1048镜/235场/161资产是历史报告数据，未重做全量验收。
临时JS从29–32分镜标题和镜头表提取18场、97镜、97唯一镜ID，场预算430秒、镜合计430秒，场预算差异0处；仅该批结构扫描，不等于语义覆盖。另用合成状态对同一凳实例执行stool→tiger、courtyard→roof→courtyard、tiger→stool四次前态检查与更新，四步通过，乘员列表继承；未覆盖飞行中间态、重复夜晚、实际镜头全事件提取，非正式运行器。
### 4 查询与局部重算
get-space(scope,scene), get-state(instance,at,order_kind), get-scene-entry, list-present, get-shot-view, apply-events, diff-state, affected-boundaries。返回来源版本、覆盖、未知/歧义/冲突；禁止按镜头资产列表猜在场状态。事件顺序未确认或前态不匹配报告冲突，模型核对后再提交；修改从最近有效入口重算到状态重新收敛的边界，跨场只传播实际依赖，保留已验收历史。正文与结构化事件单源方案R06确定，不建立重复连续性台账。复杂场按需调用P10 WHITE-EMPTY/BLOCK，计划参考有效；白模人数、颜色映射、地标、落点来自同一已确认状态，图外图例；不要求真实图，不强制普通对话白模。
### 5 候选测试
B01-T01固定方向与画面左右；T02镜外仍在场；T03跨场继承与重置；T04多轴重建；T05相对距离未知；T06明确通道阻挡；T07道具同型多实例；T08双人接触交接；T09原子更新前态冲突；T10凳虎同实例与坐骑区分；T11画像/肉身/魂影不同表现层；T12梦境闪回；T13时间省略；T14群体人数与密度；T15白模计划参考；T16局部重算及版本冲突；T17未知题材复用同能力。正式测试未运行。
下一任务ME05-B02导演决策、节拍/镜头/相位、故事板预演装配及P11收尾。保持开放题材、专业能力模块化，不新增题材库；不修改正式技能或作品。
