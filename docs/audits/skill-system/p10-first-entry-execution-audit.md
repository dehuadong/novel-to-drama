# 首次调度、暂存发布与分层核验联合审查

[整改设计](../../implementation/p10-first-entry-execution-design.md) · [#1028](https://github.com/dehuadong/novel-to-drama/issues/1028) · [#1029](https://github.com/dehuadong/novel-to-drama/issues/1029) · [#1030](https://github.com/dehuadong/novel-to-drama/issues/1030) · [#1031](https://github.com/dehuadong/novel-to-drama/issues/1031)

## 审查口径

[主线 b3d16e8a](https://github.com/dehuadong/novel-to-drama/commit/b3d16e8ae825898c7a42e43237380fe249260f7d) 与 [#1016 第三轮报告 f7101e2a](https://github.com/dehuadong/novel-to-drama/blob/f7101e2a2fb6ea19e22cfccb5aec4cda2c19ef3a/docs/audits/skill-system/p10-p14-natural-language-joint-acceptance-1016.md) 分开取证。前者是执行版本，后者是草稿 PR #1018 中的观察记录。#1023 的[前序设计](../../implementation/p10-entry-recovery-joint-design.md)经 #1024 至 #1027 合并，分别交付定位恢复、分集核销、首次调度、融合入口。保留既有单项结果。其第 5.2 节要求实际调用专业方法，第 7 节要求回原工程。此前受限稿可回传的证明未覆盖专业实例从登记到落栏。

按[七维框架](../../standards/skill-system-comprehensive-audit-framework.md)和[协同规范](../../standards/skill-gate-method-collaboration.md#method-proof)专项抽查。核对 rerun16/evidence/frozen 四份清单全部已列文件，分别复制生产目录，用主线入口只做预检和只读复核。以下新重放可与第三轮同名原回执对比，非第五次制作。原始材料留在获准环境。第三轮独立读稿中途看到登记摘要的一次复核只作辅助，采用另一次隔离复读确认的结论。

## 去重后的发现

以下四项均为 confirmed，置信度高。代码定位相对 storyboard-director 的 scripts，行号固定在上述主线。问题状态只代表已经证实，未实施修复。

|工单及维度|等级、类型|可重复证据及后果|首修位置|
|---|---|---|---|
|#1028 D1、D2、D3、D5、D6、D7|S0 实质冲突及调用断链|乙直接与总控进入首场后，原请求各自通过独立的定义、身份及八份源引用校验，但启动均报 RECOVERY_ALREADY_PENDING。甲两路能发稿却找不到横向启动完成链。合规执行受阻，缺证稿仍能回传|production_state.py 469–483、578–603、655–755 和 production_blocking.py 178–269。首次恢复内的专业执行及回传证据|
|#1029 D2、D6、D7|S1 实质冲突|四路历史首发均见 CONFIG_LOCATION。重放甲直接、总控，分别只改变根目录写法，两个 recover 都成功。相同配对、原状态和空暂存目录，点号预检通过，绝对根均失败|production_state.py 91–118 与 production_records.py 1626–1724。临时配置的路径解释及恢复|
|#1030 D2、D4、D5、D6、D7|S1 规则冲突|甲直接两集各三次。四格三项或八格一项分别可定位，文头却拒绝另一模板。将母版改填 planned 并请求全部时，两集均漏取 I3 至 I5。全片 P10 复核两集无问题，不能消除逐项矛盾|production_provenance.py 228–310、production_contract.py 73–87、692–699。对象筛选与整档来源分开|
|#1031 D2、D6、D7|S1 复核误判|乙两路首场均在途。直接全片退出 2，两集各待补入口。总控退出 1，首集 1＋38＋36，次集 1＋42＋40，依次为保护、计划缺失、对象缺失。真实差异仅就保护集投影而言是前置声线是否被过滤|production_records.py 1727–1750、production_state.py 359–363、audit_contract.py 693–754、579、600。验证对象完整性与业务读取边界分开|

### 关键反证

1. #1028 的两个原始启动输入为乙直接 work/blkrequest 和乙总控 work/1798161365928365760/block。直接用 _new_horizontal 验证请求仅用于排除参数原因，未写状态。即使删掉启动拒绝，_managed 仍排斥两种顶层上下文，guard_draft 仍要求当前指针为导演任务，protect_managed_context 又限制在途改稿。complete 要求已登记证据，而先交整场再补登记违反执行顺序。draft_entries 已核图号、剧本、段计划、相位和几何，却不核哪一个专业实例形成哪一栏。first_entry 组装三个纵向任务只保证取得资料。
2. #1029 在临时同名目录重读配置。合法绝对根仍指原处，位置检查正确拒绝。内部绝对剧本原有临时外部只读处理没有解决根定位，且阶段验收在该处理前已经可能读取配置。只在末尾修一处 records 调用不能保护全部路径。相对根可用不代表应要求旧工程重建。
3. #1030 的任务定义按板型装入模板，八格且母版待制才追加四格依据。production_resources.py 715–748 要求真实命中。artifact_contexts 重放分集请求后用当前条件覆盖同任务上下文，且历史交集以记录短 ID 为主。单纯改为全量并集有借错档或旧版依据的风险。该风险属于设计负例，未列为新实测缺陷。合并请求中的缺失是选板过滤结果，不能由此放宽逐项义务。
4. #1031 交接时保护所有登记项。对照 evidence/view.log，乙直接完整和投影均为 8 项且摘要相符。乙总控完整 9 项匹配，P10 全片和单集投影均为 8 项，差项仅 voice-profiles.md。check_line 取记录失败后仍用空行集核销，首错后产生 156 条连带诊断。不能把它们登记成 156 件缺稿。普通阶段待补与独立复核错误可以同时存在。

## 纵向与横向反查

|阶段与职责|自然语言对象及正本|实际消费、冲突和退出位置|
|---|---|---|
|P0-A、P1—P9|剧本开发独立，用户授权制作输入|不触发、不读其管理档案。P0-B 核配置根、输入范围、决定及只读来源，暂存后必须回同一工程|
|P10|“按已有身份补耳侧细节”“缺站位先查入口”。visual-asset-prompt-design/SKILL.md#N2D-P10-T03、同入口 N2D-P10-T04 与 N2D-P10-T05|从清单、场景几何、固定图号、适用集、人物板与已选风格回查每个独立正文。两组沿用已选 07 与 12 的 v1，不重选、不因风格改变模板固定项|
|P11 受限准备|“把递物时谁还没松手说清”“盘中倒影转到纸角”“桥上挡棍后起墙”。storyboard-development/SKILL.md#N2D-P11-T02，续核摄影和状态|站位与承托交 scene-blocking-design，身体及反应交 acting-performance-design，投影交 cinematography-design，切点交 editing-and-transition-design。按发力和术法条件分别交 realistic-combat-design 与 fantasy-combat-design。需叙事取舍或武技机制才分别进入 director-narrative-design 或 martial-combat-design。回同场受限稿，不能提前交正式板|
|P12、P13、P14|按已批准入口消费图号，声线只提供身份和声音依据，终审按范围独立复算|受限稿不供正式视频、两板或终审签收。前置声线可存在，P10 业务视图不取其正文。暂存成功不等于签收。正式下游仍未评|

自然语言执行证据取第三轮四次原始请求，表中短语是审查对象。对照 storyboard-director/SKILL.md 第 116 行、storyboard-director/references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT 及 storyboard-director/references/production-cli.md#N2D-FIRST-ENTRY。前两者要求先登记，后者只讲纵向回传，缺少同场合法登记路径。原资产触发、专业判断、实例保护和用户签收各有职责，均须保留。

### 实际装配和专业反查

从 task-definitions.json 条件经 resource-registry.json 回到正本及模板，用当前 task 装配器查正文。乙直接原调度上下文取得 28 项资源，含布局、群体、承托和连续性。摄影任务同时启用 camera_geometry 与 optics_and_focus 从 6 项变为 12 项，几何和光学正本分别返回 2302、2131 字符。人物四格和已有母版的八格各装配 10 项，对应模板分别为 841、763 字符。长度仅作版本观察，不能作为验收阈值。实际使用仍须查正文。以下现场与第三轮报告的独立读稿互证。

|正本与应有动作|从结果反查的偏离|责任和测试缺口|
|---|---|---|
|scene-blocking-design/references/spatial-layout-and-paths.md#N2D-P11-BLOCK-M02 与 scene-blocking-design/references/prop-interaction-and-state.md#N2D-P11-BLOCK-M05，先核可站面再核占手|甲直接 white-blocks.md 第 22 行固定炉贴墙，第 41 行却把人放在其间。甲总控图14至17的双持需合读姿态与持物位置|调度先解净空及接触，再回资产图。相同双锚和单个主持者不能证明有空间或只有一手|
|cinematography-design/references/camera-geometry-and-axis.md#N2D-P11-CAM-M02 与 cinematography-design/references/optics-and-focus.md#N2D-P11-CAM-M03，先投影再移焦|甲总控次场第 69 行要求朝南移焦看北柜。甲直接次场首镜前景在机后|同框判定失败应换机位或切镜，再核轴线、反射路径与揭示顺序。单测焦段字段不足|
|acting-performance-design/references/dialogue-and-reaction.md#N2D-P11-ACT-M03、editing-and-transition-design/references/continuity-and-boundaries.md#N2D-P11-EDIT-M04|甲总控图19灯灭后仍看已藏的纸角，次场末镜侧耳缺状态承接。乙静态图不能给出轮转、避让和受力次序|从上一动作结果重演身体、视线及道具位置。不能凭跨集快照相等、文字关键词或一张空场证明动作合格|

### 测试有效性

主线单跑 tests/test_entry_recovery.py 共 16 项通过。test_first_round_trip 在 start 后直接 register 再 finish，不能证明专业执行。tests/test_production_runtime.py 的 test_horizontal_design_lifecycle_and_no_silent_overwrite 验独立实例。两者相加仍缺同场组合。tests/test_production_layout_v2.py 的 test_publish_dry_run_query_compile_and_tamper 应补等价根及临时配置还原。tests/test_task_contract.py 的 test_char_four_real_templates_missing_record_and_recovery 与 tests/test_artifact_provenance_headers.py 的合同检查不能覆盖同档双板型。tests/test_production_audit.py 的 test_single_no_neighbor_reads_and_task_budget 应保留，再叠加在途完整保护集。旧测试的成功断言只在各自范围成立，禁止删掉负例以换取通过。

结论限定在四个接口与样本专业退修。未证实每项创作偏差都由未登记直接造成。没有依据宣称所有专业模块缺失，也不能仅修运行时便解除退修。按[分批方案](../../implementation/p10-first-entry-execution-design.md#batches)验证后，仍回 #1016 做独立制作及下游实物复验。
