# N2D-P12-M02｜生成段规划与时间预算

从原稿每次发言查到镜、生成段及该段引用的声音事件。拆句须连续读回同一人原句，跨镜延续同一事件只核一次。核对时长和动作同步，再由事件回查原文。漏句修回最早缺失的镜或事件，复核关联段及后期去向。


## 职责
必读 storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07。按已确认场序读取源镜。N2D-P12-T01 估算返回 generation_plan 候选。先保整镜，再减少调用，优先场界、剪辑点并避免短尾。仅在 resume_ms 内选未穿过 speech、protected 的点，keep_next 禁止镜末拆分。容量或槽位不足先重排。无解报告镜号、时窗与限制，确需改导演事实才回原任务。生成段可包含单镜、多镜、一个镜头的多个相位，或在必要时拆分单镜内部的可执行区间。段记录必须引用`storyboard-development`入口/出口状态；段本地、全片故事、源分镜及剪辑区间使用不同domain，不得混用。划分依据是叙事节拍、动作/对白容量、空间与状态交接、模型适配能力及后期剪辑意图。

先按工作线、单元、段和当前修订核实开工决定。缺决定、撤回或范围不明退回总控核定，不能凭缺图免板。逐段按实际区间展开，按次序在 ordered_spans 给每次出现唯一 span_id，核源镜号、镜内起止毫秒、相位顺序、入口出口与段缝。跨场逐场取源格，逐镜仍回所属场。镜内拆分、获准重叠与复用保留各自区间和目的，本地时窗另算。再由 shot_map 对照实际镜号、连续时码及景别。不得以镜号集合或镜数相等代替逐次核对。

有生产板时必读 `shot-prompt-design/references/reference-asset-mapping.md#N2D-P12-M03`，合并格逐镜展开。合法免板沿 ordered_spans 与 shot_map 直接转镜行，接线说明保留生效决定及段例外理由，panel_map 留空。旧文字范围只约束相应生产板。免板不减镜、不改对白或终稿预演职责。源相位缺失退回分镜，段界变化后重新组板、重新接线并复验邻缝。

## 输入与输出
输入：`storyboard-development`场/节拍/镜/相位版本、状态入口/出口、`visual-asset-prompt-design`资产及风格版本、有效模型适配、剧本对白定位。
输出：生成段映射、段内ordered_spans、全片计划时间映射、剪辑边界意图、对白/动作/声音并行预算及风险说明。

## N2D-P12-TPL-SEGMENT｜生成段记录
实际 segment_plan 只由本单元按序 generation_segment 构成。SEG 加六位数，order 从 1 连排，逐段登记 strategy、cut、entry、exit、五项 intents（同源场五项格式，取本段实际镜栏），后段 entry 对齐前段 exit 并写 handoff。每次 ordered_spans 用 source_interval 记镜内左闭右开毫秒，镜内拆分补 handoff，跨场续镜补 board_ref，多入口同状态用 entry_ref。重叠须有当前单元、P12、段及版本的 segment_overlap 决定，附 decision_id 与 purpose。叙事只计一次。

候选只有在相位明确时才返回 plan_revision。多相位镜内续接先按源相位落点补齐各次 phase_refs，不能整串复制。另选合法分组时用 production_video.plan_revision(boards, model, groups) 按授权场稿记录序、模型键和各段 ordered_spans 计算。接线及终稿预演记录同值。只改误映保持计划，模型或组段变化重核单元覆盖、变化段及左右缝，旧引用查 project affected。核销时按执行计划版本区分历史段，未标版本的明确义务与声音记录仍逐项核。旧稿只读，获准重编先核原区间和许可，原格无可用瞬间时不得推定可复用。

直接消费剧本的记录使用项目级 Ref（scope 仅含 project，artifact_id=script-input，record_id=SCRIPT），revision、sha256 取自实际消费时的 project context；变更查询使用当前剧本 revision、sha256，不覆盖旧消费基线。未登记依赖不得视为无影响。

段ID｜模型注册标识（segment.model_key）｜`visual-asset-prompt-design`/`storyboard-development`/剧本完整Ref及版本｜源场/节拍/镜ID及镜内相位区间｜本地起止时间（从零）｜全片计划时间｜动作及对白并行预算｜切点/连续意图｜入口/出口状态引用｜参考需求｜风险。

- 每段本地时间从00:00起；全片计划时间单独记录，不把二者混成一个时间码。
- 沿当前工作线 artifacts 的 record_path、document.path、摘要和 locator 实读同版场稿。逐镜取 ordered_shots 的 shot_id、phase_ids 和 duration_budget_ms，对照 ordered_spans 的 shot_ref、phase_refs 与 source_interval，源区间只占原镜预算内的实际部分。交叉核 shot_map、接线图号、预演格和声线锁。
- 长镜跨段保留原镜号与剧情预算。例如 60 秒长镜在第 24、46 秒各有动作落点，单次上限为 30 秒时可排 0–24、24–46、46–60 秒。后两段本地时码归零，源镜时间接续。段界不增加剪辑点，禁止按上限反切镜头或凑长。
- 镜头时间、镜内相位、生成段本地时间、全片计划时间、剪辑时间是不同域。
- 一个生成段可映射多个镜头；一个镜头也可按必要相位映射到多个生成段。映射必须显式，不能由文件顺序猜测。
- 生成段边界不自动成为剪辑点；故事板面板边界也不自动成为剪辑点。
- 段内明确连续运动还是切镜；不得用“镜头切换”暗示不存在于`storyboard-development`的机位。
- 对白、动作和声音可并行发生；按语义、角色语速和动作持续时间估算，不把所有时长机械相加。
- 预算超出叙事可读范围或单次生成时长上限时，按 N2D-P12-M01 的调整与复核执行：重核实际动作、对白及声音并行预算，再评估段分组和可执行时长，需要调整时交分镜在合理动作结果或语义边界拆段。不得仅缩短数字、机械均分、删剧情、擅改对白或伪造快语速；无法保留获准导演设计时按责任源回退。重组后逐段核对源镜/相位覆盖无无意遗漏或重叠、本地时间重新从零、入口/出口状态及剪辑意图，并重核各段参考与正文容量。
- 先按 N2D-P12-M01 读取有效项目引用及注册能力，再依据其 max_duration_seconds，结合内容、动作/对白预算、剪辑意图复核段长；每段 planned_generation_duration_ms 不得超过该上限。引用无效时按 task 的 NEEDS_DECISION 回查来源和授权，不得先用预算假设或 unknown 生成可投喂段。
- 跨段长动作连续生成存在风险，优先在完整可读动作结果处拆分；不承诺独立生成的像素级连续。
- 生成时长与最终剪辑时长分离；后期余量仅按实际转场/声音需求规划。硬切可以不留余量。

## 状态引用边界
段记录只保存`storyboard-development`入口/出口状态引用及本段镜/相位事件映射。段首净初态、段内状态事件的时间呈现、段末出口及跨段继承语义统一按 N2D-P12-M06 执行；本模块不重复定义状态连续性规则。

## 预算检查
逐项核对：对白原文及语义气口、发声者和画内外属性；动作路径/接触/反馈；镜头相位和机位运动；环境及VFX动态；音效/音乐/声桥。普通中文主要对白按 4.5 字/秒初估，只有普通短促未指定演法的次要对白可用 6 字/秒；演法停顿另计。只估算需要并行执行的内容，不使用统一固定字速、标点秒数、镜数或运镜配额。实际时长未经生成/测量不得称实测。

## 生成段结构化事实与镜行时码

generation_segment（外层 id 即段 ID，不再复制）必须含 model_key、planned_generation_duration_ms、entry_state_ref、exit_state_ref、reference_plan_ref、ordered_spans、sound_refs、white_block_checks、style_ref、voice_refs、shot_map。
- shot_map 逐项含 local_shot_number（段内从 1 连续）、shot_ref、local_interval（domain=segment 的毫秒区间）、phase_refs、professional_refs；与 UNIT-video.md 的时间轴镜行逐镜同数、同序、同区间。
- 段本地时轴从 00:00 起连续覆盖至 planned_generation_duration_ms。镜行格式为 `00:00-00:04 [镜头1] 景别 · 等效焦段 · 机位角度 · 运镜（用途）。画面主体：… 声音：…`，镜头头部之后只保留这两个字段各一次。发声拍用段内时码内联在画面主体（见 N2D-P12-M05、N2D-P12-M07），不设独立台词栏；发声窗须与 sound_event 的 segment 区间一致。分钟、秒各两位；非整秒写三位小数（如 00:01.500），整数不补 .000；镜号从 1 连续。
- 镜内相位在同一镜行的正文里用具体局部时码展开，不另起镜号，也不暗示切点；真实剪切必须新镜行。镜行头五项景别、等效焦段、机位角度、运镜、用途均来自 `storyboard-development` 摄影决定，不得缺项或改成模板值。
- white_block_checks 按实际进入的场/入口登记 scene_id、entry_span_id、trigger_codes、required。分离方案的 entry_white_ref 指向匹配入口状态的 WHITE-BLOCK／空场 WHITE-EMPTY，融合方案只填 entry_layout_ref 指向 SCENE-FUSED，两项不能同时有值。无触发时 entry_white_ref 为 null。入口从本 span 起至下一入口或段末。触发规则及入口状态事实源按 N2D-P12-M06；不得用旧站位图代替新入口。
- style_ref、voice_refs 指向已登记的有效版本；voice_refs 覆盖本段全部有声线的角色/叙述者及其固定声线档案（声线锁正文只在 `audio-editing-design` voice-profiles.md）；sound_refs 记录本段声音事件的归属；不得把完整专业正文复制到 JSON。
- 视觉参考计划用 reference_plan 的 figure_number 精确指向 inventory.image_figures 的固定图号；每项 roles 与 excluded_roles 写清实际职责、不承担职责；reference_bindings 只在真实挂载后记录实际平台槽与证据。
- 上述字段与 `storyboard-development` 镜/相位覆盖必须一致；任何缺口在 compile/video-check 前补原专业源，不由脚本猜测或补造。其他 `storyboard-development` 事实、顺序与合法性按原 schema；状态连续性统一按 `shot-prompt-design/references/segment-continuity-and-editing.md#N2D-P12-M06` 执行。
## 接续媒体来源（同一参考计划）

决定接续方式前必读 N2D-P12-M01。把源片取用范围、新增时长与合成后位置分开核算。接点按动作结果和声画落点确定，不能用源片时长代替新增预算。先后关系不成立时退回核实来源，不倒置段号。

同一段的 `reference_plan` 一项只能用 `visual-asset-prompt-design` 资产的 `ref` 或前段接续媒体的 `source`，不能同时写。`source.ref` 引用较早的同工作线 `generation_segment`；不伪造 `visual-asset-prompt-design` image_target，也不填 `figure_number`。

- 计划态只须写 `source.ref` 和 `continuity_mode: "first_frame" | "reference" | "extension"`，`media_id` 与起止时间可待实际媒体提供后填写。正文照常用 reference_bindings 已登记的别名与中文用途，例如「前段视频的末尾动作仅作向后延长参考 @视频1，素材待提供」；别名不是已上传或挂载证据，也不按本段图数重编号。`reference_bindings.local_token` 可绑定该逻辑引用。
- 媒体已提供（status 非 planned）时须有 `source.media_id` 与 `start_ms`/`end_ms`；`first_frame` 仅用 image 且为单点，`extension` 仅用 video 且须从 0 覆盖前段整段时长，普通 `reference` 可 image 或 video，取来源时长内范围。未提供前不得编造实际时间或媒体标识。
- `ref` 的 revision、来源顺序（较早 SEG）、同项目同工作线必须成立；已提供的实际范围还须在来源时长内。前段版本、范围或绑定变化使原校验不成立时重验依赖该来源的段。
- 接线表以 `logical_id` 作稳定参考号；首帧／普通参考／延长写实际职责。只有真实挂载才写 `actual_slot`/`mount_evidence`，且同段实际槽不得重复；计划态保持 planned／未挂载。参考职责按 N2D-P12-M03，段界意图按 N2D-P12-M06。

## 对白与动作声音的并行预算

普通中文主要对白 4.5 字/秒初估；只有普通、短促且未指定演法的次要对白才可用 6 字/秒。慢说、换气、句中停顿、吞咽、拖长尾音等指定演法另留时间；标点不算发音字；其他语言按实际朗读估算，不机械套中文字速。逐句按实际发声窗记录字数、估算语速、气口和预算，不以整镜时长替代发声窗；动作余量独立计入，同时发生的动作与对白按时间覆盖核算，不重复相加。整镜足时但发声窗不足不得放行；预算不足时按 N2D-P12-M01 的既定模型内调整，先在已批准时窗内修表达，必须拆段时按许可重排；涉及切点或表演变更回 `storyboard-development`，不得用删字、改原文、换词或加速演法硬塞。
