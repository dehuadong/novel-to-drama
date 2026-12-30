# P11 导演生成段规划回归、跨段专业协作、故事板体系及 P12 视频模型适配职责重构

[设计审查 #1163](https://github.com/dehuadong/novel-to-drama/issues/1163) · [设计基线 0fcaaa30](https://github.com/dehuadong/novel-to-drama/tree/0fcaaa30792ef961161077d6f6aae8b6ef55fdc8) · [仓库规范](../../AGENTS.md) · [四层验收](../standards/skill-gate-method-collaboration.md#method-proof)

本方案规定目标行为。新增名称和字段均为拟议契约，不能当成现行命令或已交付能力。实施须另行批准。适用于制作总控 P0-B 与 P10—P14，外部剧本只读，保留现有工作线、分集和非分集布局。运行时不得依赖开发材料。

**裁决**　先完成文字分镜和可供沟通的人工预演，再由 P11 在最后一步确定导演生成段及其专业交接。P12 经用户确认视频模型与模式后，在每个导演段内适配、逐段组板、接线和编译。从实际终稿重新出预演板，独立反查。P11 段号在模型更换时保持稳定。

## 依据、变更与保留范围

|依据及原位置|沿用的能力|本方案替换的部分与理由|
|---|---|---|
|[原始故事板研究](../research/p11-p12-production-storyboard-benchmark.md)及[原两板设计](p11-p12-production-storyboard-and-previs-design.md)|生产纯图和终稿反读分工，源镜逐格对应，未见图不作看图结论|整场沟通与模型生产有不同读者，改为三份独立目标。取消新项目两板开关和单镜自动免板|
|[导演源镜与生成规划迁移设计 §3](p11-p12-direction-and-generation-plan-design.md)及[面板分档](p11-panel-delivery-files-and-coverage-design.md)|独立源镜分母、逐次出现、镜内时窗、许可、模型换版不回写源镜、跨场引用|撤销 P12 对导演分组的写权和 P11 整场生产纯图义务。也不恢复早期与模型绑定的场稿 segment_plan|
|[专业角色设计](p11-professional-role-convergence-design.md)及[整包复验](../audits/skill-system/p11-professional-role-convergence-final-verification.md)|先验证成果再采用、同版只读一次、按缺口委托、独审和修复分离|段缝源判断随规划前移。既有验收不能证明新路径能自主触发|
|[资产接线](p10-p12-scene-blocking-reference-design.md)、[模型与容量](p12-model-confirmation-and-capacity-gates-design.md)、[连续性](p11-p14-continuity-design.md)|入口白模与融合图、固定图号、模型实限、独立总审、实际声桥|替换默认模型直通，拆开导演段与执行区间。无用户确认不启动模型生产|
|[治理总单](https://github.com/dehuadong/novel-to-drama/issues/1094)及 PR [#1152](https://github.com/dehuadong/novel-to-drama/pull/1152)、[#1154](https://github.com/dehuadong/novel-to-drama/pull/1154)、[#1156](https://github.com/dehuadong/novel-to-drama/pull/1156)、[#1158](https://github.com/dehuadong/novel-to-drama/pull/1158)、[#1160](https://github.com/dehuadong/novel-to-drama/pull/1160)、[#1162](https://github.com/dehuadong/novel-to-drama/pull/1162)|七专业正本、视觉资产、九标题、结构化声桥、总控自然路由与导演协调|只改受新决定影响的职责、读取和消费关系，不重开治理，不复制卡库或重写专业方法|

### 原方法的适用边界

仅据[既有对标定位](../research/production-stage-method-equivalence.md#method-origin)和指定仓库 dehuadong/manju-laoli-skill。以下为开发溯源，表内行号指固定版。运行时保留可独立执行的方法与模板，去除来源信息。

|原任务与固定版本|等效采用|不沿用的条件|
|---|---|---|
|[分场导演 P1—P4](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-storyboard-engine/references/scene-direction.md)、[计划与局部时钟](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/compile_feed.py) 的 plan_units、mapping_lines、local_units|先静音看因果，再带声音复核，先定导演段再映射局部时码|不套用仅整镜的超限终止策略，保留合法镜内续接|
|[分镜表第 29—125 行](https://github.com/dehuadong/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-storyboard-engine/references/storyboard-sheet-template.md#L29-L125) 及逐格交接第 161—179 行|入口、过程、结果按需取格，P12 纯图与外部说明分开|默认纸面可变，不强制每格成为镜头或已挂图片|
|[剧情推演第 95—109 行](https://github.com/dehuadong/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-storyboard-engine/references/plot-deduction-grid.md#L95-L109)、[终稿预演第 29—95 行](https://github.com/dehuadong/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-storyboard-engine/references/p45-previs-storyboard.md#L29-L95)|按因果选剧情格。终稿保留目标、风险、制图提示词、看图三点与逐格六问|复杂场景只触发专项推荐。终稿不以 P11 旧稿或文字指纹抵交|

用户确定 P11 收尾、默认 30 秒、三默认三可选、每页最多 12 格、十格 4/4/2、画布可选和 P12 必须确认。以下的任务编号、存储、判优顺序及兼容策略为本仓设计选择。示例的题材、台词、秒数与假设模型均非生产常量。

## A　P11 最后确定导演生成段

### A1　权属与顺序

沿 [storyboard-development](../../.agents/skills/storyboard-development/SKILL.md) 的 N2D-P11-T01 至 N2D-P11-T03 定意图与节拍、空间表演、摄影动作特效。剪辑结论在定源镜前采用。N2D-P11-T04 落正式文字分镜、世界事件、可续接位置和人工预演，按 C 追加已选附件。N2D-P11-T05 静音复核空间因果、再带声查气口和反应，独审只读，发现错误回原责任处。新增 N2D-P11-T06 依赖 N2D-P11-T05，作为唯一写导演段的收尾任务，含边界专业复核及交接。既有 T05 不再单独宣告整阶段完成。可单独诊断、看板或修一镜，不将局部完成当作整单元通过。

以工作线、UNIT、授权版本为输入，读取已核场序及全量 ordered_shots、五项 source_intents、专业成果、入口状态、相位、事件、载明演法的发声窗、剧本定位及相关 P10/P13 基准。逐场核 artifact、revision、摘要、locator 后取正文。跨场依合法场序，跨集只传继承状态，不合并生成。P11 不解析视频模型、图片槽或字符容量。30,000 ms 仅来自 P11 规划规则，P0-B 不问。用户明示特殊预算仅覆盖指定范围并留依据，不覆盖剧本、禁断或正在进行的发声。

### A2　可计算的候选与专业确认

1. 以正整数毫秒把镜内半开区间 [0,duration_budget_ms) 顺接为 UNIT 时钟。按剧本原话、说话者、语速、气口、重音、停顿、听者反应核时间，复用现有对白估算并标估算或实测。对白与动作并行取真实占用并集，不能重复相加。正式静止镜登记一个持续状态相位，无须虚构动作。独立讨论稿不强制结构化。
2. 枚举合法镜末与 resume_ms，后者默认空。keep_next 禁止相应镜末分开，cut_after 只表示偏好。speech 和 protected 内部不得断开，端点仍须满足许可、动作因果、真实长镜与冻结约束。未许可跨场不合。每条候选边须正长且不超有效预算，至少有一条完整覆盖路径才可提交。无解列首个受阻源镜、时间窗、保护对象、已试方案和责任专业，先核误登及替代位置，不能加暗切、改台词、加速或静默超时。
3. 对合法全局路径按以下顺序比较，消除[现有候选函数](../../.agents/skills/shot-prompt-design/scripts/production_video.py#L3072-L3116)先比较调用次数的差异。先最少镜内断点，再最少跨过有明确分开依据的场界，再最少跨过有剪辑依据的优选镜末，再最少段数，再最小各段剩余预算平方和，平局按断点时刻序列字典序。只计经过专业确认的优选点，普通镜末不自动加优先权。保留仍合法且已确认的同版选择，不因重算评分随意换界。候选按有序时间点做全局寻优，禁止逐镜贪心填满。
4. 对每个拟用边界执行 B 的状态检查。多相位不能推定时只给候选，不签发正式版本。必要时剔除不成立的位置重求。确认后双向读首尾和邻缝，分别核叙事时长、动作与声画，再登记正式计划。真实切点可在段内，连续镜头可跨段，换页无时间语义。
5. 正常覆盖一次且仅一次。沿用有明确决定、用途和范围的重叠或复用，按出现项单独计实际预算，叙事覆盖去重，声音不无因重复。省略须有上游依据，不能以省略掩盖漏镜。

### A3　导演稿、记录及引用

沿用 [P0 归档](../../.agents/skills/storyboard-director/references/p0-production-contract.md) 的 P11-storyboards/`<WL>`/ 和 records/`<WL>`/P11/，启用 scene_unit_map 时在两个根后均加 `<UNIT>`/。`<SC>`.md 末节“导演生成段与邻缝”逐段写段号、源镜与区间、单元起止、预算、选择理由、必须继承、允许变化、接口与风险。配对 `<SC>`.json 在既有 storyboard 记录增 director_segments，段归首镜场，续场仅引用主段，按 UNIT 汇总。避免把自身文件摘要写回自身，场内用稳定局部 ID，跨场用独立源内容版本和已有登记定位，反向索引由查询生成。旧 segment_plan 不作为新字段。冻结源内容后派生计划，变更计划不重写未变专业内容。

下为契约片段，省略通用头和完整 Ref，整数为毫秒。示例同一 42 秒跟拍按 23 秒许可拆开，遮挡已覆盖、未换镜。实交须补齐专业引用及正文定位。

~~~json
{
  "director_revision": "D7",
  "budget_ms": 30000,
  "director_segments": [
    {"id":"SEG000001","order":1,"unit_interval":[0,23000],"entry":"S0","exit":"S1",
     "ordered_spans":[{"span_id":"SP1","shot_ref":"SC000001-SH0008","start_ms":0,"end_ms":23000,"phase_refs":["追随","遮挡"]}]},
    {"id":"SEG000002","order":2,"unit_interval":[23000,42000],"entry":"S1","exit":"S2",
     "ordered_spans":[{"span_id":"SP1","shot_ref":"SC000001-SH0008","start_ms":23000,"end_ms":42000,"phase_refs":["遮挡","出巷"]}]}
  ]
}
~~~

导演段身份由工作线、UNIT、director_revision 和段号共同确定，span_id 在本段内唯一。版本绑定有序源内容版本、预算、许可、已选边界、相位和交接依据，不含模型。计时、相位或许可变更须核相关段及左右缝。换模型只变执行版本。验收从全部获准源镜建立分母，逐次还原原时窗，不能从已交段列表推出应交量。

## B　实际资源调用与跨段专业交接

### B1　装配、执行、采用分别举证

从 [制作总控](../../.agents/skills/storyboard-director/SKILL.md) 定位阶段或直达专业。按 [CLI](../../.agents/skills/storyboard-director/references/production-cli.md) 用 production.py project context、project query 核实工作线、版本和实际记录，再用 production.py task `<完整任务ID>` --context `<实际条件文件>` 获取 [任务定义](../../.agents/skills/storyboard-director/references/task-definitions.json) 和 [资源注册](../../.agents/skills/storyboard-director/references/resource-registry.json) 装配结果。必须打开返回的正确正文和模板，检查传递依赖、标题边界及版本。只返回 ID、传入 true、出现工具成功码都不能证明已采用。安装路径由实际入口解析，不写死仓库根。

- N2D-P11-T04、N2D-P11-T05 正式生产装配 N2D-P11-M07、N2D-P11-WORLD-STATE-CONTRACT、N2D-P11-M08 的人工预演与共用版式。T05 保留 N2D-P11-M09。专项方法按实际选项切片，单独咨询不加载整场。撤掉靠 storyboard_artifact 布尔值决定默认板是否可读的分支。
- 新增 N2D-P11-M10，正本拟放 storyboard-development/references/director-segment-planning.md，随 N2D-P11-T06 固定装配，含预算、候选、交接模板和判据。必读 N2D-P11-M07 与世界状态契约，按需读审查及专项。由现有 N2D-P12-M02、N2D-P12-M06 迁入导演选界与专业判断，保留模型执行和表达复核在 P12。P11 设计源缝不读模型。既有调度和剪辑的 segment_boundary 条件在设计源缝时改指 N2D-P11-M10 的边界部分，只有核对真实下游映射才读 N2D-P12-M06。区分职责，防止传递回环。
- 同版成果有依据、可定位、覆盖当前瞬间且无冲突时，标明采用位置并直接使用。已有方法足以确定时补读局部。事实缺失或有冲突才发专业委托。新建按各入口设计任务，以下列局部诊改为例。独审核各专业实际审查入口，不用诊改冒充独审。

|发现的风险与原任务|专业入口及真实条件|专业交回与消费判据|
|---|---|---|
|N2D-P11-T01 揭示提前、反应缺动因|[director-narrative-design](../../.agents/skills/director-narrative-design/SKILL.md) N2D-P11-DIR-T02，按实际填齐必选条件，命中 perspective、audience_information 等读对应方法|能见信息、知情者与反应顺序进入意图及保护窗，后段不再首次发现|
|N2D-P11-T02 无因换位、持有冲突|[scene-blocking-design](../../.agents/skills/scene-blocking-design/SKILL.md) N2D-P11-BLOCK-T02，spatial_continuity、prop_interaction、segment_boundary 按需|地标、进退场、朝向、遮挡、双手及唯一持有写入事件和入口，白模按进入时刻核|
|N2D-P11-T02 反复起情、听戏中断|[acting-performance-design](../../.agents/skills/acting-performance-design/SKILL.md) N2D-P11-ACT-T02，dialogue_or_listening、emotional_arc_or_choreography|刺激是否已发生、身体事务、重音气口、未完反应进入逐镜及声音窗，下一段从当前程度继续|
|N2D-P11-T03 运动重启、投影或清晰对象有误|[cinematography-design](../../.agents/skills/cinematography-design/SKILL.md) N2D-P11-CAM-T02，camera_geometry、camera_movement、optics_and_focus、composition_and_framing、lighting_color_and_texture 按因选择|交当前观察位置、轴线、速度趋势、剩余路径、焦点和光向。变焦核视角，移焦核清晰对象。不能传未注册的 segment_boundary|
|N2D-P11-T03 接触重复或受力缺失|[fight-scene-director](../../.agents/skills/fight-scene-director/SKILL.md) N2D-P11-FIGHT-T02，读取 N2D-P11-FIGHT-M01 至 N2D-P11-FIGHT-M03|支撑、重心、力向、接触、反馈与剩余轨迹进动作相位和禁断窗。日常递物不自动升级为交锋|
|N2D-P11-T03 动态效果重新触发|[visual-effects-design](../../.agents/skills/visual-effects-design/SKILL.md) N2D-P11-VFX-T02，N2D-P11-VFX-M01 与 N2D-P11-TPL-VFX|发生、范围、介质、遮挡、衰减和残留进入事件，静态外观回 P10，附属特效不改动作机制|
|N2D-P11-T04 匹配切失效或把续接当切镜|[editing-and-transition-design](../../.agents/skills/editing-and-transition-design/SKILL.md) N2D-P11-EDIT-T02，continuity_boundary、segment_boundary、transition_design 按需|可切、禁断、可省略、转场依据进源镜。T06 据此定段，剪辑不写模型计划|

### B2　从源事实求任一许可点

以 [状态模板](../../.agents/skills/storyboard-development/references/storyboard-and-state-templates.md) 和 [世界状态契约](../../.agents/skills/storyboard-development/references/world-state-contract.md) 还原场入口，沿故事顺序应用截至 t 已生效事件。持续相位按与实际时窗的交集取用，点事件在 t 只归后一区间执行，前段记录截至 t 前的结果，后段注明边界变化。已生效结果可被继承，禁止重复表演事件。重叠相位允许同时有效，不把全部相位复制给每段。无精确时窗时按可观察依据确认，不线性猜测运镜、表情、力或焦距。

在原镜头剪辑栏对每个 resume_ms 给可定位的相位、事件、状态依据、保护条件及余下动作。按需补充非事件型的运镜、焦点、重心和演法进度。既有依据充分只引用。无据位置不发许可。段缝模板为“前后段与源时刻｜连续、换视点、省略、换场｜事件与投影依据｜已完成、正持续、尚未发生｜必须继承与允许变化｜声画关系｜风险与返回位置”。机器侧复用 entry、exit、handoff、phase_refs、professional_refs 及稳定 Ref，引用同一有效状态或有据的变化。仅在许可点和实际缝求值，无逐毫秒表。

连续同视点保持运动趋势和剩余动作。换视点重新投影左右、光向、视线与遮挡，不能据此换手。省略有导演依据才跳到结果。换场重建空间和光源，继承有效伤损、服装、便携物及持续声音。跨段声音区分同步、余音与 P13 后期桥。先读前出口推后入口，再由后段首个可见动作反推前置条件。状态 ID 相同而正文换手仍判专业失败。没有真实媒体不承诺帧级连续。

### B3　诊断、返修与恢复

先查当前模型表达、区间、图号、版次和接线，能自修则留 P12。执行细分无解，携已试位置和模型限制回 N2D-P11-T06。错误分组由 T06 修，缺许可或相位回 T04，缺专业事实再按 B1 返回。P10 静态目标、P13 声音基准分别回原责任任务。改冻结事实、剧本或超授权范围须用户决定。

按[横向实例](../../.agents/skills/storyboard-director/references/production-workflow-anchors.md)与[专业复核契约](../../.agents/skills/storyboard-development/references/professional-review-contract.md)设 cross_professional_review、upstream_recovery，分别判定。以 update-state 记录真实实例、模式、授权、源版本、工作线/UNIT、原任务/文件/标题、导演段、执行区间、镜与相位、完成边界、问题、返回条件。只读诊断用既有 professional_review 独立留证。授权返修才改源。沿用一次活动实例及既有独立返修保护，禁止循环重派。专用 project handoff/resume 只用于已支持的 N2D-P12-T03 → N2D-P11-T03 → N2D-P11-CAM-T02 投影路径或受支持的 P10 入口增补，不同时启动通用实例。

修订登记后查 project affected，审阅显式影响和未知覆盖，重装同版方法，重查原问题、左右邻缝、受影响阶段及全量门。返回原文件原区间，展示新结论实际落入的镜行、图号或声画窗。若旧区间已废，先按同一源时窗定位新出现项，再恢复，不能盲用旧段号。缺证保留阻塞和解除条件，不把上游完成视作本段完成。

## C　三类默认故事板与三类专项附件

### C1　决定及交付

新契约下三类默认板随正式任务必交，无 P0-B 选配、段级自动免板或默认伪用户决定。默认交可复制制图提示词、对应说明与机器映射。实际出图、看图和平台挂载分开核证。用户只咨询或指定局部时仅做该范围并标未覆盖，不计整阶段交付。用户明确拒绝正式必交内容时说明交付差异并保留决定，不伪报完成。

|类型、位置与消费者|实际内容和检查|示例画格或用途|
|---|---|---|
|P11 人工预演，拟用 director_previs，文字分镜后按场，供导演、七专业及 P12 查源|读源镜、节拍、相位、资产及成片风格，逐镜取能辨认因果的可见瞬间。彩色成片构图，块外列镜号、时间、对白、机位和沟通问题。重读检查观众何时看见、人物能否感知|近景，男子指尖悬停，扇骨横在印章前，视线尚未抬起。确认观众先看清阻挡再看反应|
|P12 生产板，UNIT-wiring.md 按导演段及实际执行区间，供制作与可选参考|只取区间内合法源瞬间，转为独立 CLEAN_GRID 纯图提示词。白底 #FFFFFF、极细纯黑线，无色、灰洗、排线阴影、渐变、泛黄、对白框、文字、数字、箭头、标签、水印。格号只在编排指令中|保持案沿与两手相对位置，扇骨遮住手指前进路径，印仍落案。禁止把前格动作画成再次挥扇|
|P12 终稿预演，UNIT-previs.md，供独审及 P14|冻结 UNIT-video.md 实际正文，先遮住源稿独立还原，再与 P11、接线和邻段对照。沿用[终稿方法](../../.agents/skills/shot-prompt-design/references/storyboard-previsualization.md)的四项、六问、镜号景别、合镜理由及看图三点。按成片质感出完整板|若文字只能画出左手已经拿印，保留反例，回查终稿镜行。改文后重新派生，不能照抄首板或仅刷新摘要|
|P11 story_deduction，剧情推演格|按指定节拍选 4/6/9 格等合法组织，核信息因果，不强制逐镜|察觉、试探、阻拦、对视，遮后格仍能理解触发|
|P11 line_art，线稿分镜|按指定镜查构图、空间与遮挡，保留镜号|从门框后观察，核前景是否遮掉关键手势|
|P11 action_previs，动作预演|按指定连续动作或相位查支撑、接触和结果|伸手、横扇、停手，核阻挡只发生一次|

N2D-P11-T04 进入附件范围时集中询问一次“需要剧情推演格、线稿分镜或动作预演吗？可多选、全不需要，或指定集、场、镜、动作区间。”已明确不再问。局部点名直接做点名项，不外推全场。复杂情形只推荐，未答不代选、不建空件，继续独立工作，正式全范围核销时未决保留 NEEDS_DECISION。追加或撤回只影响对应附件及真实引用。复用 decisions，拟用 storyboard_extras 记录选项与范围，空列表代表明确全不选。专业设计义务与附件选择独立。

### C2　源格与生产格分离

P11 依 A3 根在 panels/`<SC>`/`<selection_kind>`.md 及对应 JSON 分档，director_previs 为新类型，manual_previs 和 production 仅历史读取。沿用 panel ID、locator、occurrences、shot_ref、phase_refs、key_ms、source_refs、creates_cut=false 和合格理由。正文每页独立标题与一个 text 块。先覆盖全部源镜与必要相位，允许一镜多格。P11 不预写 P12 纯图块，不要求 P11 的沟通图直接投喂。

P12 每个执行出现项至少有一条合法映射。选择满足 start_ms ≤ key_ms < end_ms 且相位相容的瞬间。优先用 P11 已有格，未画出的时刻可用同版明确的源镜相位、投影和状态事实派生成生产格，须能回指原事实及准确时刻，不能凭空补导演构图。缺据先查误绑和同段合法细分，仍不足回 P11 补依据。保留 panel_map 每出现一项，拟在项内用 cells 有序引用一个或多个本段生产格，格内引用源格或完整镜相位依据，确定页、格和职责。合并格由相邻项共同指向并可展开，状态翻转、视点变化、需要独立观察的动作不可强合。生产格不得新增镜头、替换身份或改变时序。原[逐格逐字匹配](../../.agents/skills/shot-prompt-design/scripts/production_video.py#L2307-L2352)改验源事实对应、实际页内逐格正文、时窗与展开顺序，取消彩色沟通文与黑线生产文逐字相同要求。终稿读实际镜行另建对应，禁止由前两板数量推定。

## D　单页排版的唯一规则

共用正本拟放 storyboard-director/references/p0-production-contract.md 的独立锚点 N2D-BOARD-LAYOUT，只切取该段给六类制板任务。登记同一版式表供脚本解析或生成文档并校验一致，P11/P12 不维护两套常量。两阶段只在制作或核板时读取。画布默认 16:9，支持 9:16、4:3、3:4、21:9 等常规正整数比例，归一化等比值，非法比例说明问题。指定页面优先于指定板、工作线及默认。画布比例与每格成片安全构图分开。竖画布仍按下表行序，行内调整留白，不转置或裁掉必要动作。

|实际格数|1|2|3|4|5|6|7|8|9|10|11|12|
|---|---|---|---|---|---|---|---|---|---|---|---|---|
|逐行格数|1|2|3|2/2|3/2|3/3|4/3|4/4|3/3|**4/4/2**|4/4/3|4/4/4|

先按合法合格、拆格后的实际画格计数，按板连续每 12 格分页，末页按余数，整除不补空页。自左向右、自上而下，短行居中，无空格占位。13→12+1，22→12+10，26→12+12+2。页不跨场级附件或执行区间，生产与终稿页归原导演段，段内跨执行区间格号继续递增。切页不能改镜数、段数和时码。图上禁编号的板只在指令与块外定位。

复用现有配对记录，按板增加 pages 数组。例为 22 格中末页的版式投影，完整记录另含有序 panel 引用、标题及块 locator、版本和成片画幅。

~~~json
{"page":2,"canvas_ratio":"16:9","frame_ratio":"9:16","row_counts":[4,4,2],"first_cell":13,"last_cell":22}
~~~

机械核页序、行分布、实际格行、唯一标题、页内单块、页间连续、源引用与汇总覆盖。旧 rows×columns 不能证明非矩形正确。十格 2×5、13 格单页、漏末页、页间重复、空页、改成片画幅均拒绝。人工逐页查可读性、焦点、人物与道具延续。无图仅验提示词及映射。

## E　P12 确认视频适配、组板、编译和终稿反查

### E1　先确认再解析

[shot-prompt-design](../../.agents/skills/shot-prompt-design/SKILL.md) 的 N2D-P12-T01 改依赖 N2D-P11-T06 和 N2D-P13-T01。进入真实制作时先展示“本次采用 Seedance 2.5 全能参考，还是其他模型及模式？适用范围为当前工作线的指定单元。”列已登记备选并允许用户明确其他模型。未明确模式时补问缺项。已在当前有效范围明确指定模型与模式则引用原话，不重复问。默认推荐、配置值、preset、继续、沉默均不能代答。P0-B 不预填模型授权，P11 不受未确认阻塞。咨询及能力查询只读。

沿用 [决策解析](../../.agents/skills/storyboard-director/scripts/production_decisions.py) 的 video_model、source=user、decision_id、key、value、scope、evidence、decided_at、revision。value 保留 model_key、模型来源 source 并增加 mode，区别于决定外层 source。production_spec.video_model 保存同值与引用，未确认时允许未绑定。项目范围确认可覆盖其明确包含的工作线与单元，局部覆盖按最具体有效 scope 解，不能用单元选择改写项目全局。局部引用存现有该单元的执行记录，未建执行记录时先从 decisions 解析。相同范围取最新，撤回不回退到静默默认，冲突保留 NEEDS_DECISION。禁用默认执行路径作正式授权，模型选择与能力可信度分别检查。无决定仍允许装配确认指引，不提前 resolve_model_adapter。P12 各入口、恢复、编译、核验与直接请求共用同一解析，防绕过。

按[模型正本](../../.agents/skills/shot-prompt-design/references/model-adapters.md)核模型版本、模式、时长、正文字符、图片/音频/视频分类及合计、画幅、声画能力、首尾帧与延长的适用条件和证据。seedance25 全能参考保留完整投喂块 15000 字符上限、九标题七主栏加 STYLE/PERFORMANCE，实际计数沿用现有单一实现。仓库该适配器单次 30 秒与 P11 默认预算等值但独立。其他模式按已核契约生成，不能照搬 Seedance 限制。未登记、未知、未验证或部分满足的必要能力不得宣称可执行，先给出具体欠缺和可行调整，不自行换模型。

### E2　同一导演段内的模型执行区间

1. 读取导演段原顺序与版本。能整段执行即一对一，长容量也不跨导演段合并。字数、图数或素材冲突先在段内消除重复和等效重排，不能丢控制职责。仍超限，只能在导演已准镜末及镜内位置细分。禁断、发声、相位和中间状态沿用 A/B，未支持的边界禁止。P12 不改 SEG、源镜顺序、导演时长、切点或许可，不生成第二套导演规划。
2. 对同段所有可执行方案优先完整镜、有效专业落点、较少执行请求和均衡尾段。只取交集内有效相位并按出现顺序保留，重叠需有原授权。新增执行切入点必须可据原事实复原。缺候选先查错误绑定、兼容表达、已许可替代位置，确无解回 B3。不能为了容量截断发声，亦不能把模型限制倒灌成为 P11 常规预算。
3. P11 保留 SEG 为导演段 ID。P12 现有 generation_segment 作为执行记录，继续使用其现有合法 ID 域，按 UNIT 内实际请求顺序编号，新增 director_segment_ref、execution_order（父段内序号）与 director_interval。两种 SEG 由阶段、记录种类、artifact、版本和完整 Ref 区分，禁止用尾号相同进行关联。人读标题展示“导演段 SEG000001 · 执行 2/2”，保留实际执行记录 ID 供编译定位。现有下游 segment_id 一律指 P12 执行记录。即使一对一也显式关联。
4. 源镜时刻 t 在出现项中的本地时间为 local_start + t − source_start。执行区间各自从零开始，导演段、UNIT 时钟连续，剪辑省略及获准复用单独映射。先核导演段覆盖，再核执行出现项与导演段的有序交集，最后比对 shot_map、panel_map、正文与声音。不能以镜号集合、相同格数或自比代替。
5. plan_revision 绑定 director_revision、模型与模式、适配器版本、决定引用、实际有序区间及相位。相同计划下只修误绑不改计划，但更新接线版和受影响正文。正文摘要另算，反查绑定实际块与版本。变更边界重算相邻缝、参考入口、声画和所有受影响页。按显式依赖复用未变源事实，不给过期执行引用换标签。

**示例**　另一导演段 27 秒，假设测试适配器单次上限 15 秒，14 秒有合法续接。执行 1 覆盖 [0,14000)，执行 2 覆盖 [14000,27000)，段内第 16 秒事件在第二次本地第 2 秒。若第 14 秒落在发声窗内且无其他解，拒绝生成，提交冲突时窗。该 15 秒只用于测试。下例为第二次单镜出现的局部投影，正式记录用完整 Ref。

~~~json
{
  "id":"SEG000002",
  "director_segment_ref":{"record_id":"SEG000001","director_revision":"D8"},
  "execution_order":2,"director_interval":[14000,27000],
  "planned_generation_duration_ms":13000,
  "ordered_spans":[{"span_id":"SP1","shot_ref":"SC000002-SH0001",
    "source_domain":"shot:SC000002-SH0001",
    "source_interval":{"domain":"shot:SC000002-SH0001","start_ms":14000,"end_ms":27000},
    "local_interval":{"domain":"segment","start_ms":0,"end_ms":13000},
    "phase_refs":["持续","收束"],"handoff":"遮挡已经形成，继续原向移动，保留脚步余音"}]
}
~~~

### E3　各任务真实装配及产物

以下为目标装配差异，保留公共交付契约、风格转译与适用依赖。正式产物置于 P12-video-prompts/`<WL>`/`<UNIT>-{video,wiring,previs}.md` 与 records/`<WL>`/P12/ 同名 JSON。逐项核 path、record_path、摘要和实际标题/块定位，禁止机器字段混入投喂块。UNIT 仍用 EP 四位或 SC 六位。

|任务|固定与条件读取|产物与回查|
|---|---|---|
|N2D-P12-T01|确认后读 N2D-P12-M01、N2D-P12-M02 和 N2D-P11-M07，实际细分、跨段继承、入口变化时在定执行区间前补 N2D-P12-M06|在 video 对应段先登记模型、执行映射及版本草稿，未编译不作正式交付，不另建计划文件|
|N2D-P12-T02|N2D-P12-M01、N2D-P12-M03、N2D-P12-M04、N2D-P12-M05、N2D-P12-M06、图号登记及 N2D-BOARD-LAYOUT。把生产板模板迁入 N2D-P12-M03，解除整份 N2D-P11-M08 依赖，仅取源格接口|wiring 每执行区间独立组板、页与接线，reference_plan 记控制/排除、图号、页 Ref、panel_map、别名及适用状态。这里只预判终稿风险|
|N2D-P12-T03|N2D-P12-M01、N2D-P12-M03、N2D-P12-M05、N2D-P12-M06、N2D-P12-M07，读同版声音基准|video 按实际出现写连续镜行与局部时码、声音、特效、具体别名，冻结每个可复制块。保留完整段内时轴，不能靠图替正文|
|N2D-P12-T04|N2D-P12-M08、N2D-P12-M04 及版式。正式复核开启 model_capacity、reference_mapping、segment_boundaries、seven_section_body、audio_dialogue_sync。实际有邻缝、细分、入口变化、反打、接续媒体或跨场时必须开启 cross_segment_continuity 装入 N2D-P12-M06|对 T03 冻结块按 C 做完整终稿板，逐段写 previs。局部诊改单独声明范围，改正文先重新冻结再预演。单设 segment_boundaries 只装规划方法，不可据此签连续性|
|N2D-P12-T05|保留 N2D-P12-M01、N2D-P12-M03 至 N2D-P12-M06、N2D-P12-M08 及版式，核 N2D-P13-T01|只读从末段倒查首段，按实际执行记录运行 compile video 与 PREVIS-FEED，核源段、接线与终稿。差异回原任务，不代签|

条件由已登记事实和实际请求共同判定。正式跨段案件未传必要条件，应补装并重新检查，不能假定未命中。装配入口若无法访问产物，先在项目上下文求条件，正式核销时对照实际出现项拒绝漏核。孤立 task 查询不可冒充生产任务完成。

**反查输入示意**　导演段 SEG000001 的执行 2/2，接线块外写“图8，第二次执行入口，控制书案与两人位置。图9，本段生产故事板第 1 页，仅控制构图、关系、节拍和顺序”。图号为示例，真实图号来自登记。实际正文片段可写“参考 @图8 的左右站位，按 @图9 的动作顺序。0—2 秒，扇骨已挡在右手前，印仍在案上。沿原方向缓推，男子抬眼，焦点由扇骨移到眼睛。”反读时若只能看到指尖而看不到眼睛，先核是否缺少构图变化。此片段不能替代完整九标题。无计划图片则删除相应别名并用可见事实写清，不能删除生产板交付。

### E4　素材与终稿的证据界线

沿用[素材映射](../../.agents/skills/shot-prompt-design/references/reference-asset-mapping.md)。人物锁身份，场景锁结构，道具锁形态。每次执行取实际切入时刻的几何、在场、朝向、遮挡、持有和道具位置，按 WB01—WB07 检查。分离方案用 entry_white_ref，融合方案用 entry_layout_ref。复用同版匹配目标，误绑自修，缺目标回 P10 增补。仅换投影不必换物理站位图。旧图仍可服务原入口。

生产板提示词必交，实际图片参考可选。仅同版、同序、同范围、逐页可追溯的 CLEAN_GRID 进入计划，控制构图、关系、动作节拍、镜序，排除线稿风格、拼贴、身份和首尾帧。多页分别核图号和容量，不能拼成超限大板。两类人工预演不占槽。真实尾帧、普通参考或延长须核可用媒体、来源区间、同视点和能力。计划别名不证明实挂，无回执不得填 actual_slot 或 mount_evidence。投喂块改变时旧终稿板立即失效，按同一判据重读，不能只更新哈希。

## F　总控、下游、迁移和实施边界

### F1　单一事实源及变更影响

- P0-B 继续核项目、剧本授权、工作线、成片画幅、表现形式、风格、场景资产选择等既有决定。删除新建流程的两板开关、段级免板、模型默认执行和预算提问。版式未指定直接采用规则。自然语言“给这一场分段”进 N2D-P11-T06，“给已定段适配视频模型”进 N2D-P12-T01，“只看这一招”进 N2D-P11-T04 局部动作预演。混合请求按依赖先后执行，无交付权限的诊断只读。
- 项目 query、context、affected、恢复与编译按有效工作线、授权范围、UNIT、版本及完整 Ref 取同一事实。P11 独立验收不要求 P12 文件、模型或实图。P12 要求当前 P11 已验收的导演段以及有效声音基准。新任务进入阶段完成集合、任务顺序、资源清单、切片、阶段验收和安装分发，不仅改入口标题。
- [audio-editing-design](../../.agents/skills/audio-editing-design/SKILL.md) N2D-P13-T01 继续供前置声线，N2D-P13-T02 至 N2D-P13-T04 读同版 video 的实际区间、镜行、说话者和同步声，输出 voice-profiles.md、`<UNIT>`-audio.md 及配对记录。模型分次不自动产生剪辑切点或新声桥。按已批准声画关系对齐 J/L-cut、连续底声和静默，必需跨段桥逐项核实际结构化桥，合法无桥不补造。后期配音、音乐和混音仍由 P13 负责。
- N2D-P14-T01 至 N2D-P14-T05 复用独立质检与交付，读取实物和决定。按 UNIT 从已批镜序到导演段、执行区间、镜行、三板、已选专项、素材及声桥双向核销，另查跨集边。维持 delivery.md、review.md、六节交付与九项终审、离线交付和暂存签收边界。计划文本合格、图片实看、媒体实挂、成片评估和用户签收分列。P14 不改责任源。
- 仅改画布重画涉及的页，复核真实引用；改源镜按现有更新确认处理受影响的板、阶段和版本，默认必交不等于可静默覆盖冻结成果；只改模型重算执行、接线、正文、终稿、声音映射和终审影响，不回写导演段。只改正文需重跑该段编译、反查、左右缝和真实下游影响。所有变更审阅未知依赖，不以同号推断同版。

### F2　兼容与回退

显式区分已登记旧场稿 segment_plan、迁移版 P11 源格加 P12 自主计划、新版导演段加执行引用。新记录拟增加契约标记 planning_contract=director_segments_v1，校验器按已登记格式和必备字段判别，混合、未知或同一 UNIT 双权威均拒绝。既有已验收旧稿、manual_previs、production、免板和默认模型路径保留原只读解释，不能自动折算新交付或新确认。无新标记不能静默降级绕过新工作要求。

授权重编时先按原版本盘点源镜、许可、板、旧决定及 P13/P14 消费，建立相同源时窗映射。旧 SEG 只作候选，P11 重核边界和人工预演，P12 取用户确认重建实际执行映射，逐页复验，不复制旧免板。沿现有重开机制保留旧登记依据，成套校验成功才切换有效引用，失败恢复原有效版本及阻塞位置。未授权不迁移，不改全库配置版本，不增加项目日志或平行目录。

### F3　后续实施边界及依赖

下表为待审批的最小影响面，实际文件白名单在独立实施前按调用关系核定。路径相对各自技能包，测试位于仓库 tests/。共用文件按函数、锚点拆分所有权。每批只提交本批目标，前一批实际交付和未决项核实后才能进入下一批。

|顺序与专题|主要改动位置|必须联动的消费及回归|
|---|---|---|
|1　D 共用版式|storyboard-director 的 p0-production-contract.md、resource-registry.json、production_contract.py，两个板读取器共用同一分布判据|production_preview.py、production_video.py，test_p11_panel_delivery_files.py、test_final_previs.py，先验证新旧版隔离|
|2　C 与 F 的 P11 决定及预演|storyboard-director 的 SKILL.md、p0-production-tasks.md、production_decisions.py、production_records.py，storyboard-development 的 SKILL.md、storyboard-and-previs.md、production_preview.py|配套 task-definitions.json、resource-registry.json、路径与决定验证，test_p11_storyboard_delivery_decision.py、test_production_natural_routing_contract.py|
|3　A/B 导演计划及协作|storyboard-development 的 SKILL.md、storyboard-and-state-templates.md、新增 director-segment-planning.md、production_storyboard.py。共用 production_validation.py、任务和资源注册、阶段顺序|迁移 production_video.py 选界权，调度/剪辑只动命中依赖。test_board_plan.py、test_n2d_storyboard.py、test_p11_specialist_integration.py、test_n2d_resources.py|
|4　E 决定与模型执行|shot-prompt-design 的 SKILL.md、model-adapters.md、generation-segment-planning.md、segment-continuity-and-editing.md、production_video.py，总控 production_decisions.py、production_resources.py、production_project.py、production_records.py、项目与状态 schema 中实际限制|test_model_adapter_review.py、test_board_plan.py、test_entry_recovery.py、test_p10_p12_artifact_routing_acceptance.py|
|5　C/E 逐段板与终稿|shot-prompt-design 的 reference-asset-mapping.md、storyboard-previsualization.md、video-prompt-template.md、prompt-quality-review.md、production_video.py 及 production_compile.py|test_panel_feed.py、test_final_previs.py、test_fused_slots.py、test_n2d_p12_integration.py，验内容和真实编译|
|6　F 总控及下游闭合|production-phase-validation.md、production-workflow-anchors.md、production-cli.md、production_runtime.py、production_validation.py、production_compile.py，必要时 production_audio.py 及对应门禁来源|test_production_runtime.py、test_i03_delivery_contract.py、test_p11_p14_continuity_a.py、test_p11_p14_continuity_b.py、test_p14_quality.py，隔离安装和全量回归|

各批同步修本批入口、锚点、definition_version、实际装配和门禁引用。过渡期已发布路径继续按原契约工作，新增读取先于写入，完整闭合后才切换新建默认，不允许中间版本写出下游无法消费的正式记录。若拆分无法独立验证，使用同一集成分支顺序核验后再切换，不以双写维持两套权威。七专业正文、P10 资产方法、P13 音乐、P14 无关交付及剧本开发不在改写范围。无直接失败证据不改恢复引擎，不新增平台、并行状态机或模型供应商。

## 验收设计

### 证据与判定

**文档**　从隔离安装的实际入口走到已装配方法、模板、判据、消费与返回处。所有专业方法脱离开发文档仍可完成。**脚本**　只验用户决定证据、版本、数量、引用、顺序、时窗、版式与可计算容量。沿用现有 gate_id，诊断含 field、actual、limit、requirement_source、evidence、reason、responsible_owner、required_method 及对象位置。**专业判断**　展示实际前后文、已读方法、所选方案与替代取舍、下游采用位置和失败原因。**用户决定**　保留选项、授权、冻结与签收边界。PASS、WARN、FAIL、UNKNOWN、NOT_EVALUATED 分列，PARTIAL 和未知不计通过。

以下每行以同版输入跑合法、单一关键错误、修复后复跑。除指定的机械结果外，涉及动机、构图、受力、演法等语义的错误由专业复核判定。每次记录首个错误、责任人、修复范围、原门结果和真实消费证据。涉及预演的判例都检查实际画格内容，不能只匹配标题。验收材料留开发侧。

|编号|合法输入与预期|错误对照、回源与恢复判据|
|---|---|---|
|A01|无模型的 P11 对 68 秒场面按有据边界给 24/27/17 秒|缺末镜或把 30 秒当必须填满均退 T06，按完整源序重算|
|A02|测试预算 12 秒、四镜各 6 秒，首镜末有明确优选、其余普通，按平局规则取 1｜2｜3+4|若仅因少一次请求跳过优选则失败。移除优选后取 1+2｜3+4，核实际比较次序|
|A03|42 秒单镜按 23 秒许可分成两段，源镜仍一个|许可落在 protected 或 speech 内、keep_next 处强断均拒绝。恢复合法窗再算|
|A04|静止空镜以稳定相位通过，多相位按实际交集确认|空 phase_ids、整串错配、漏同镜第二次出现不能通过，回 T04 后再比对|
|A05|有据跨场、多镜一段、授权复用保留顺序和真实成本|跨 UNIT 合段、缺授权重复、用同一份映射自证均拒绝，回全源重算|
|B01|信息先被观众看到、人物后知情|第二段提前反应，回导演叙事，检查保护窗和终稿反应时机|
|B02|跟拍中途遮挡，保持位置、动势、剩余路径|下段从原机位重启，回摄影后复核前景和背景视差|
|B03|环绕中变焦或移焦，分别继承观察方位、视角、焦点|把移焦写成推近或无因逆向，读取光学与运动方法重核|
|B04|多人穿行反打，屏幕左右变化但物理持有不变|无因换位或同一状态引用下右手变左手，查调度与摄影，不能只修 ID|
|B05|拦截已完成、手悬停、道具未离案|重复拦截或重复交物，回接触与承托相位，核唯一持有|
|B06|长对白结束，听者动作和情绪未结束|断开否定词、重新听见或重置情绪，回表演及发声窗，重核声画|
|B07|交锋跨段从既有重心恢复，受力方向连续|重新起势、穿过接触点或无反馈，回动作机制并重放相邻相位|
|B08|异象已触发，持续后消退，后果仍存|重放释放或无因清除伤损，回特效及状态事件复核|
|B09|合法省略、真实切镜与隐藏续接分别处理|把换页或模型拆分当切点，回剪辑核依据，复核邻缝|
|C01|同一场三类默认板各有独立来源，专项明确全不选|拿沟通图抵生产页、复制生产页抵反查或缺一类均退相应任务|
|C02|只选一场剧情格、两镜线稿或一次动作预演，支持组合及追加|复杂场次自动开专项、撤回后仍计义务或未答当拒绝均纠正决定范围|
|C03|单镜多相位、合格逐次展开、同镜跨执行区间各选合法瞬间|key_ms 等于区间末、重复错误格、凭空补图，先纠映射再依法回源|
|D01|六类板逐一核 1—12 格，10 格 4/4/2，11 格 4/4/3|2×5、假空格、错误行分布拒绝，修后比对图块及记录|
|D02|13、22、24、26、35 格分页，26 格为 12+12+2|超 12、漏末页、重复、空页、页间换状态失败，修后镜段数量不变|
|D03|16:9 默认及 9:16、4:3、3:4、21:9 画布与竖屏成片独立|画布覆盖成片或挤掉主体，纠正版式，重核受影响真实引用|
|E01|明确确认 Seedance 2.5 全能参考，授权范围内不重复问|静默、继续、默认配置、旧版撤回、跨线套用、只报未定模式，均不得投喂|
|E02|已确认其他模型且能力已核，27 秒按 14+13 执行，换长容量恢复一次|并段、越权增切、未知能力放行或改写 P11 均失败，核导演版本不变|
|E03|Seedance 完整正文 15000 字符及素材临界值可核|15001、单类或合计越限、缺固定扩展栏，先优化再复算全块|
|E04|同入口复用白模，实质变化按分离或融合选择正确目标|旧入口误绑、伪图号、把预演当参考或虚报挂载，修后重核实际别名|
|E05|换模型或细分后重新派生真实生产页与终稿页|旧 plan_revision、同段号旧页、未更新正文摘要均拒绝，重跑编译|
|E06|从冻结正文盲读后逐格对照，空镜、画外反应均可解释|正文将手写反而源稿正确，修 T03 后重新推演，独审从末段倒查|
|F01|自然请求分别路由到分段、模型、专项，横向直达保持原能力|直接编译绕过确认或 P11 引入模型依赖，纠正总控与入口再隔离安装|
|F02|七专业逐一执行已有成果直用、独立诊断、授权修订、跨会话恢复|少读方法、未经授权写源、只更新版本未采用、恢复错区间均失败|
|F03|两集四执行段三条边，含跨集继承、必要声桥与合法无桥|漏必需桥、把同镜分次当声桥、错误集档混入，回对应阶段后重跑 P14|
|F04|两类历史格式只读，授权后迁移、失败回退、新格式独立核销|默认旧决定冒充新确认、缺板误免、双权威、跨版误绑均拒绝|

### 真实生产路径验收

1. 隔离安装到非仓库目录，仅给正式获准剧本、资产、用户范围和可用配置。分别以完整场次、单专业自然请求、P12 已有段局部错误开局，不在输入中透露目标方法、期望任务号或条件布尔值。另用显式 task 条件跑机械对照，确认漏触发究竟来自识别、注册、装配还是采用。
2. 取 B01—B09 覆盖七专业。记录真实执行所见的请求、任务和上下文、返回资源及实际阅读位置、采用前后文、配对记录、编译结果和恢复定位。加入无关条件关闭、同义替换和重复读取对照。换人物、道具、场景、方位仍须保留同一因果判据，不锁定示例文字。
3. 在实际段中暂停，重开会话，用受限投影专路和普通专业实例分别恢复。注入错误版本、错误专业条件、未授权修订与错误返回位置，验证原记录不被覆盖。修复后从最终文字、页、声音和 P14 实物反查同一源事实。按实际配置跑项目查询、影响分析、单段编译、阶段门、独审与全量测试。
4. 只有脚本或预置上下文时，结论限机械可达。没有独立 Agent 轨迹标自主触发未评，没有实图、实挂、实测音视频分别标未评。不得以人工模拟、CI 或历史治理通过代替相应证据。不得为了验收创建新的作品侧常驻台账。
