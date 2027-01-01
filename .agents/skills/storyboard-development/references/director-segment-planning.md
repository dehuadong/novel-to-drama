# 导演生成段

## 按单元规划导演生成段

仅 director_segments_v1 使用。N2D-P11-T01 至 N2D-P11-T04 按整场意图、调度表演、摄影动作特效、剪辑与逐镜稿形成源。先做 N2D-P11-T05 整单元只读复核，核文字、状态和人工预演，写明复核结论。局部核对、估算或旧版记录不代替同版复核。N2D-P11-T06 先估算，按 director_plan 复核，再把确认的结果写回原场稿与配对记录，复验本任务与阶段。用制作总控 check --task N2D-P11-T06 配合 --estimate 取候选，落稿后改用 --phase P11 复验。两次均给 --config、--workline、--unit、--input，输入列 speakers、budget 和实际 review，按预览回执登记。按授权场序读全 UNIT，不跨单元，不读视频模型、插槽或字符容量。

**先核源镜同版。** 按工作线、获准集场顺序和剧本范围回读正文、状态事件、专业回传及非生产源格。制作稿与登记稿须能还原同一记录身份、类型、位置、完整依赖和正文。内外冲突先回记录源，不能删依赖求同。引用集合按完整引用比对，场、镜、相位和事件仍按原序。只有与配对段稿逐行相符的唯一末节可以单独核对。正文同名句、示例及末节后追加的正文不得被截去。

**再核变化。** 仅追加合法末节，保留同源复核，重新绑定并核对文件引用；整文件摘要、随附录更新的外壳修订和复核凭证不反写源摘要。真正换稿、改变外部依赖或源格，回受影响单元复核再冻结。只换执行模型沿用导演源与父段，预算、保护窗、合段依据或规划决定改变则重算父段并复查相邻切点。旧版失配保留原诊断，补证后重走原检查，不凭重算补签。

1. 依 N2D-P11-M07 将每镜正整数毫秒铺到单元时钟。并行动作、发声只计时间并集。默认 budget_ms 为 30000，例外查用户 director_budget_ms 决定，限项目、工作线、P11、单元与修订。保持真实长镜与源镜数量。镜末 keep_next 禁拆，cut_after 需 cut_basis 才优选。跨场合段须前场 cross_scene 指明 next_scene 与 basis，另有 separate_basis 优先在此分。无跨场依据必须分开。
2. 只取普通镜末及有据许可点。在逐镜剪辑栏逐个写 resume_ms 的毫秒数和理由，配对 resume_evidence 用毫秒数字字符串索引，填 basis、action、focus、motion、sound、constraint。默认空。speech 和 protected 内禁断，端点仍要许可。phase_ids 按开始顺序，单一稳定相位覆盖全镜。多相位在 phase_windows 逐项填 phase_ref、start_ms、end_ms，可重叠不漏窗。欠缺分取依据仅列候选，回源补证，不按比例猜进度。
3. 对每个可达终点回看预算内所有合法前驱，按整条路径依次最少镜内断点、最少跨有据场界、最少跨有据优选镜末、最少段数、最小各段余量平方和、最小断点时刻序。已有同版用户确认 director_boundaries 按 source_revision 核含终点的有序时刻，仍合法就保留。复用前段同镜尾部须 segment_overlap 决定另限后段 segment，列 shot_ref、start_ms、end_ms、purpose，重复部分计实际成本，故事时钟不回退。无解报首个受阻时窗、保护原因、试过的镜末和许可、预算与责任任务，禁止暗切或加速。
4. 在原 storyboard 按候选 scenes 对应场写 planning_contract、director_revision、budget_ms、director_segments、director_refs。首镜场持有整段，续场仅记 owner 与 id。按出现次序核 ordered_spans 的 span_id、shot_ref、镜内半开窗、phase_refs、event_refs、professional_refs，跨场取 board_ref。逐段核 unit_interval、cost_ms、entry、exit 和 handoff，人工补 review 的 reason、inherit、change、interface、risk。源序、源文、状态、相位、许可、决定或边界变更重核，模型与派生末节不参与源版本。不得由下游映射反证完整性。

原场 Markdown 末节标题用二级“导演生成段与邻缝”。每段一行，按下式替换，多个源窗用顿号，续场引用另起行。先列本场持有段再列承接。复读时逐次展开回原镜，查漏镜、重放、首尾缺口及版次。

    SEG000001｜SC000001-SH0001[0,23000)｜单元[0,23000)｜占用23000/30000ms｜手已停稳可续｜右手悬停｜焦点移向案面｜尾音未尽接下一段｜回首镜核手未触物
    承接 SC000001｜SEG000001

### 核对源段邻缝

前后段与源时刻｜连续、换视点、省略、换场｜事件与投影依据｜已完成、正持续、尚未发生｜必须继承与允许变化｜声画关系｜风险与返回位置

从场入口按故事顺序推至许可点，点事件只归后窗执行，持续相位只取有交集者。先由出口推入口，再由首个可见动作反推前提，复用窗分清已发生与新增。镜末特殊承接在原镜 handoff 写 mode、basis、inherit、change、sound、risk。连续保留速度趋势和余程，换视点重投左右、遮挡与光向，不能换手。省略须有依据，换场重建空间并继承伤损、服装、便携物和持续声。区分同步、余音与后期声桥。引用相同也须核正文，未实测不判帧级连续。

### 专业补读与返回

同版成果够用直接引用，有疑问只补读相关方法。缺事实才回原任务，按真实请求选新建、诊改或独审。下列为诊改入口，填齐必选条件，交回原镜及两侧再核。

- N2D-P11-T01 信息提前回 director-narrative-design/SKILL.md#N2D-P11-DIR-T02，按 perspective、audience_information 核谁先看见，写反应顺序和保护窗。
- N2D-P11-T02 换位或持有冲突回 scene-blocking-design/SKILL.md#N2D-P11-BLOCK-T02，按 spatial_continuity、prop_interaction、segment_boundary 核地标、遮挡、双手、进退及唯一持有，回事件并按进入时刻核白模。
- N2D-P11-T02 听戏重启回 acting-performance-design/SKILL.md#N2D-P11-ACT-T02，按 dialogue_or_listening、emotional_arc_or_choreography 核刺激、身体事务、重音气口和未完反应，回逐镜与声音窗。
- N2D-P11-T03 跟拍重启回 cinematography-design/SKILL.md#N2D-P11-CAM-T02，按 camera_geometry、camera_movement、optics_and_focus、composition_and_framing、lighting_color_and_texture 核观察位置、轴线、速度余程、变焦视角、移焦对象与光向，回摄影栏。摄影不传段缝条件。
- N2D-P11-T03 交锋失力回 fight-scene-director/SKILL.md#N2D-P11-FIGHT-T02，读 N2D-P11-FIGHT-M01 至 N2D-P11-FIGHT-M03，交支撑、重心、力向、接触反馈与余势到相位和禁断窗。普通递物不升交锋。
- N2D-P11-T03 异象重放回 visual-effects-design/SKILL.md#N2D-P11-VFX-T02，读 N2D-P11-VFX-M01 和 N2D-P11-TPL-VFX，交发生范围、介质遮挡、衰减残留到事件。静态外观回 P10。
- N2D-P11-T04 续接误切回 editing-and-transition-design/SKILL.md#N2D-P11-EDIT-T02，按 continuity_boundary、segment_boundary、transition_design 核可切、禁断、省略及转场，回剪辑栏。调度和剪辑仅核实际下游映射时另开 downstream_mapping。

先查下游区间、图号、版次与接线，可本地修的留原处。执行细分无解带限制和已试位置回 N2D-P11-T06，缺许可回 N2D-P11-T04，声音基准回 P13。分判 cross_professional_review、upstream_recovery，只读留 professional_review。按横向实例记录授权、工作线、单元、版本、原任务与文件标题、段及执行区间、镜与相位、完成边界、问题与返回条件。投影专路仅用于已支持的投影往返，其他用普通实例。恢复先比版与返回位置，冻结事实、改剧本或越权须用户决定。授权后查影响、复验原门与邻缝，未解保留断点，不循环重派。
