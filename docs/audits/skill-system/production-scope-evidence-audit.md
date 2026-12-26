# 制作开工、分集证据与两板决定联合审查

[整改设计](../../implementation/production-scope-evidence-design.md) · [联合补验 #1016](https://github.com/dehuadong/novel-to-drama/issues/1016) · [第五轮固定报告](https://github.com/dehuadong/novel-to-drama/blob/85169213ceddf126221185722320b84f94fdf0fb/docs/audits/skill-system/p10-p14-natural-language-joint-acceptance-1016.md#round-5) · [审查树 adc9d576](https://github.com/dehuadong/novel-to-drama/tree/adc9d576f43792925556e665e56e0b371b19fb93)

## 1. 结论与证据边界

七项均有可定位的失败，不能用一次全片成功消除单集错误。最早阻断发生在授权范围定位。最危险的静默偏差是少交一件本集资产仍能进入首次调度。先独立修通正式核销，才能用它校验其他入口。事实源分为用户原意、机器可执行范围、专业应交对象、验证用原件和模型实际读物。混用其中任意两项会导致误放、误拦或无法解释费用。

[前序设计](../../implementation/p10-entry-revision-design.md)的同场修订、回填重绑和人物身份分别由 [#1041](https://github.com/dehuadong/novel-to-drama/pull/1041)、[#1042](https://github.com/dehuadong/novel-to-drama/pull/1042)、[#1043](https://github.com/dehuadong/novel-to-drama/pull/1043) 合入。现行 publication、guard_registration、person_figures 保护发布、重绑和人物身份。原工程 105 图与 49 个入口可重放，八场仅一场可回核位。两份 T04 回执各含 36 通过和 15 失败，修订后仍有 14 个 BOARD_SOURCE_CHANGED。保留该差异，不能撤掉原门。四个新工程 55 份已登记图稿可编译，四条正式链路均未通过。新缺口按下列独立工单处理，不重开人物身份整改。

按[七维框架](../../standards/skill-system-comprehensive-audit-framework.md)与[四层规范](../../standards/skill-gate-method-collaboration.md)审查。以下行号相对审查树的 [制作脚本目录](../../../.agents/skills/storyboard-director/scripts)。甲乙分别为《半枚印》《断潮》v1，直调与总控独立。使用隔离副本和既存输出，未发布修正稿。第五轮工单保留原始命令及条件，仓库仅收脱敏结论。

## 2. 从入口到消费者（D1 能力、D2 流程、D3 路由、D6 事实源）

### [#1044](https://github.com/dehuadong/novel-to-drama/issues/1044) S0 正式核销

甲总控已建档 EP0001，同版真实五项请求逐个重跑，预算 48000，预留 5000，输出 1200。audit_contract.py --estimate 五次正常。去掉估算并指定 --phase P0-B，独立命令和 production.py check 各五次均抛 UnboundLocalError，工程摘要未变。production_contract.py:7,772,843 的导入、P12 段计划赋值和开工调用同名，函数局部绑定与实际进入哪个分支无关。另见 264–266，brief 可在 plan 复核前标 CHECKED。仅改名字仍须防止待刷新对象被误读成完成。五项对同一七节实物各有职责，预算成功和已建档都不能证明核销。

### [#1049](https://github.com/dehuadong/novel-to-drama/issues/1049) S2 范围

复查四份首次 context，requested 均为“全部两集”，均未取到场与对白。production_project.py:198–277,282–344 的全稿词表不含数量表达，原句能写入，后续才返回 SCOPE_NOT_LOCATED。按同版恰有两集改用全稿后甲各六句、乙各两句，仅说明分支差异。集目行界还要经过范围包含和重叠检查。集标题含片名时匹配集头后仍有余文，不能据话数断言标题、场号或行号正确。加一个不验数量的全稿别名会对多集原件越权。

### [#1050](https://github.com/dehuadong/novel-to-drama/issues/1050) S1 两板

四路重放 board_scope 与无段计划的 storyboard_acceptance_checks。production_decisions.py:285–332 核开关、依据、非空选择，production_validation.py:301–313,399–486 另限 shot、phase、beat。四条 production + scene 都先 READY 后 STORYBOARD_DECISION_INVALID。仅在内存换成 beat 均转 PANEL_COVERAGE_FILE_MISSING，说明旧读者还会在未成段时索取面板。production-cli.md 第 107 行要求开启时填写选择，[逐段设计](../../implementation/p11-p12-production-storyboard-and-previs-design.md)却以真实段推导生产义务。两者不能靠虚构节拍调和。production_resources.py:610–657 和 production_contract.py:749–757 也消费决定，修复只落在末端会留下装配分歧。

### [#1048](https://github.com/dehuadong/novel-to-drama/issues/1048) S1 风格

乙总控同一原件、同场和同图重放。仅 style_card 被拒，恢复 visual_style 可取静态依据，单改 version 再被拒。production_blocking.py:69–74 消费 style_ref 的 id、version，查询域取项目、工作线、P10、剧本修订。production_decisions.py:59–99 对此键最低仅要求项目，按已写轴匹配。原成功记录实际只写项目。查询域、历史写入域和卡片版次不能互换。视觉方法要求确认，首次交接没给出机器写法，执行者读源码后补键。逐图可编译不能证明用户决定可追溯。

### [#1047](https://github.com/dehuadong/novel-to-drama/issues/1047) S1 变体

重放乙首场原两版。登记引用诊断均为零。仅交换母版与后集变体行，原版 16 变 17，差集仅 T11，独立编号版两序均 17。production_records.py:528–539,1582 与 production_contract.py:338–414 允许按实际记录引用追父，图域受资产和父版限制。production_blocking.py:75–111 却先按 asset_id 覆盖，再以同一粗键处理收窄和缺图。即使改成先筛集，同集多版仍有冲突。T11 是药篓母版，空间母版另有双地标和几何版本约束。不能把同款两件实物并成一个受力点。

### [#1045](https://github.com/dehuadong/novel-to-drama/issues/1045) S1 回传依据

重计乙总控两场 v3 已回传后审计输出。只统计 reports 内 P10 issues 的 UNRESOLVED_REFERENCE，每集限定 P10 各 11，全阶段单集依次 7、4，全片 0。全片仍有 14 项人物板变化、8 项超限、2 项任务需重放。28 图编译无误。production_records.py:1898–1979 保留共档 P10，按阶段和集隐藏场稿，另取融合依据。production_project.py:124–159 在通用嵌套引用检查时先查可见行。首集本应查图18–21，次集图22–28。阶段过滤隐藏本集来源，集过滤又留下邻集引用义务，两种误差叠加。不能删引用检查或把整份 P11 加回交付集。

### [#1046](https://github.com/dehuadong/novel-to-drama/issues/1046) S1 预算

production_contract.py:43–70,676–697,782–790 先选本集，默认吸入同阶段大量记录。slice_context.py:78–96 按路径去重后读取整份 UTF-8，另加方法和请求。audit_contract.py:630–650 分集重算。乙直调单图两个请求分别 225468、225449，均超过 217000。共同白模正文 10443、记录 99494，另一集专属记录虽未列输入仍随档计入。原串长度不含重装、引用、上下文和正文定位成本，不能直接抵扣。

从乙总控 v2 的四份真实估算重新分解，每行原文 259，可用 184800 字符。上游 162636 中单份本集场记录 95494。

|任务|方法字符|方法数 / 不同摘要数|请求|上游|合计|
|---|---:|---:|---:|---:|---:|
|剪辑|117924|28 / 28|503|162636|281322|
|表演|61362|20 / 20|442|162636|224699|
|调度|83626|26 / 26|584|162636|247105|
|摄影|58883|20 / 20|593|162636|222371|

剪辑扣掉整份场记录仍有 185828，且场记录不能删。整项方法摘要无重复，尚不能排除章节交叠。预算为执行者给该批的额度，不能推定模型极限。须实测同场修订依赖、前轮审查与本轮任务实际读物。即使共档修好，也不能承诺横向任务均可装入。

## 3. 权威正文、装配与测试缺口（D4、D5、D7）

对照 [任务定义](../../../.agents/skills/storyboard-director/references/task-definitions.json)、[资源注册](../../../.agents/skills/storyboard-director/references/resource-registry.json)、[判据注册](../../../.agents/skills/storyboard-director/references/mechanical-gate-contract.json) 及现有入口。版本指任务定义。实际方法组成以同次装配为准。

|对象|已具备的能力与边界|现有验证及必须增加的对照|
|---|---|---|
|1044、1049|[总控](../../../.agents/skills/storyboard-director/SKILL.md)开工五任务 v1 分别取自身正文。输入契约、集目和核销命令分散，读取成功未覆盖正式调用|test_task_contract 的全任务装配与旧预览、test_n2d_scope 的依赖范围仍需补真实五任务和计数授权贯通|
|1048、1047|[资产入口](../../../.agents/skills/visual-asset-prompt-design/SKILL.md)选型 v1 取 style-fit、style-translation，站位 v10 取首次交接、世界状态、白模、图号等。确认写法及同键多记录关系在交接失配|test_p10_style_decision_agent_harness、test_n2d_assets、test_entry_recovery 的身份和融合用例补只看随包文档建档、交换顺序及同域两件|
|1045、1046|站位与横向剪辑 v2 分别有图号、专业复核资源。任务预算对原档按路径计一次，不能证明送读范围。投影的签名保护与回传来源校验应同时保留|test_task_contract 的共享预算、禁止拆场、集域测试和 test_entry_recovery 的恢复测试补五种审计视图及实际切片逐字符对账|
|1050|[分镜入口](../../../.agents/skills/storyboard-development/SKILL.md)制板任务 v8 必取 n2d-p11-board-scope，生产板、剧情格、专项及终稿预演分别消费|test_board_plan、test_p11_storyboard_delivery_decision 的版次、装配与段计划测试补从无镜号开工到真实段覆盖的同一决定|

上述七个测试模块在基线共 91 项通过，仍可触发所列反例。未以此认定全库覆盖或专业通过。对标取舍、每单方法、判据、消费与恢复见[设计](../../implementation/production-scope-evidence-design.md)。在四路重跑前，任何单项纠正均不改变联合补验结论。
