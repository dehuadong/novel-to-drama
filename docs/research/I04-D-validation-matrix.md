# I04-D P12跨阶段集成与验收矩阵 v0.1
<!-- N2D-I04-D-VALIDATION -->

## 1. 本批范围与依据

本矩阵只验收I04已实施范围：P12专业技能/共享注册/机械执行，以及P10资产、P11分镜/状态到P12生成段的明确接口。依据：

- `AGENTS.md` §1–6：分支、PR、Issue、项目隔离、工程测试与创作分离。
- `docs/research/R06-integrated-implementation-plan.md` §1–5、§7：I04 P12文件范围、N2D-P12-T01—N2D-P12-T05与N2D-P12-M01—N2D-P12-M08迁移、ME07检查族及I06后续完整集成出口。
- `docs/research/ME05-p10-p14-mechanical-design.md` C01/C02/E：生成段、镜/相位映射、参考素材逻辑接线、时间域、七段式正文、Ref及单源事实归属。
- `docs/research/ME07-validation-and-acceptance-design.md` §1–6：V01–V09、165项候选追踪、Q0/Q1/Q2、状态分层及专业验收边界。
- `docs/research/P12-module-implementation-design.md`（R04）及P12研究全文：七段式、P12专业审查与计划素材规则。
- I04-A/B/C已合并实现及对应测试。

**范围澄清：** 本批新增的是P10/P11→P12的集成验证，不等于R06 I06的全阶段端到端测试。P13声音编译、P14交付汇编机械功能仍未实施；当前只核查其任务/资源注册及P12质量单源引用，不把注册存在误报为机械功能完成。真实媒体生成、平台挂载、实测配音及成片效果不属于本批。

## 2. R06测试矩阵与ME07检查族追踪

| 检查族 | 本批适用验证点 | 当前证据 | 结论 |
|---|---|---|---|
| V01 入口/范围/授权/开放题材 | 显式项目配置、workline隔离、无P9强制门禁、跨阶段引用不得跨作品串线 | `test_n2d_core.py`；`test_n2d_assets.py::test_scoped_queries`；`test_n2d_resources.py::test_p14_entry_does_not_require_p9_phase_acceptance`；`test_n2d_p12_integration.py` | 已覆盖本批范围 |
| V02 资源/锚点/风格/模板 | 任务与模块资源可提取、P12八模块与Seedance适配分离、74卡/11槽索引、七段式唯一顺序 | `test_n2d_resources.py`；`test_style_library.py`；`test_n2d_video.py::test_exact_seven_sections_and_order` | 已覆盖注册与结构；风格语义转译仍由专业审查 |
| V03 资产身份/实例/引用 | P10资产记录精确解析、引用版本/record_id、P12逻辑素材不等于资产ID、歧义拒绝 | `test_n2d_assets.py::test_unified_reference_identity`；`test_n2d_p12_integration.py` | 已覆盖本批显式记录引用；身份语义仍由专业审查 |
| V04 空间/状态/连续性 | P11状态事件原子前态、P12入口/出口状态引用同一已登记P11源、范围一致 | `test_n2d_storyboard.py`状态事件测试；`test_n2d_p12_integration.py` | 已覆盖引用和结构；物理动作/空间合理性不机械判定 |
| V05 分镜/预演/时间/覆盖 | P11镜/相位精确映射；P12源镜时间域、段内时间域、顺序、缺口/重叠 | `test_n2d_storyboard.py`；`test_n2d_video.py`；`test_n2d_p12_integration.py` | 已覆盖确定性结构；节奏与切分仍由模型专业判断 |
| V06 对白/声音/剪辑 | 原对白与括号气口保留；P12声源引用结构合法 | `test_n2d_video.py::test_original_dialogue_and_parenthetical_pauses_are_preserved`及sound_refs结构检查 | P12范围部分覆盖；声音并行预算、后期配音/音乐/剪辑归I05 |
| V07 计划素材/文本交付边界 | 计划素材引用保留；无真实文件时仍可通过；不得虚构挂载 | `test_n2d_video.py`计划素材与挂载证据测试；`test_n2d_p12_integration.py::test_plan_placeholder_is_valid_without_media_file` | 已覆盖本批边界 |
| V08 依赖/版本/汇编/写入保护 | P11/P10引用版本核对、精确record_id、CLI原子写入及失败保护 | `test_n2d_core.py`；`test_n2d_video.py`CLI写入测试；`test_n2d_p12_integration.py` | P12直接引用已覆盖；全量局部失效传播与多阶段汇编留待I06/I05 |
| V09 诊断/专业审查/单源治理 | ERROR/PARTIAL不冒充PASS；结构通过仍需专业审查；P14复用P12质量单源 | `test_n2d_video.py::test_video_validation_does_not_claim_semantic_acceptance`；`test_n2d_resources.py::test_p14_quality_review_reuses_p12_single_source`；本批集成测试 | 已覆盖状态边界与注册单源；内容语义须人工复核 |

ME07 §2所列165项是候选追踪基线，不等于165项测试执行通过。本批只对R06-I04/P12适用部分给出证据；其余阶段条目按R06依赖顺序交由I05/I06处理，不将“未实施”伪装为通过。

## 3. C01生成段候选追踪

| 候选 | 对应证据 | 状态/边界 |
|---|---|---|
| C01-T01 单镜/多镜生成段 | P12多span单测；本批单镜集成用例 | 已覆盖结构 |
| C01-T02 镜内拆分/同镜多段 | `test_repeated_shot_ref_is_allowed_for_distinct_spans` | 已覆盖引用重复合法性；动作完整性仍属专业判断 |
| C01-T03 源区间缺口/重叠 | source/local interval overlap、gap、intentional gap测试 | 已覆盖显式区间 |
| C01-T04 并行声音轨 | 当前只校验sound_refs引用，不存在P12完整多轨时间预算编译 | 留待P13/后续集成 |
| C01-T05 剪辑余量 | edit interval域检查 | 结构字段已检查；余量是否合理需专业判断 |
| C01-T06 未知平台能力 | `test_unknown_platform_limits_are_not_hardcoded`、未知时长PARTIAL | 已覆盖不伪造能力 |
| C01-T07 已确认能力上限冲突 | 当前未引入平台上限硬编码 | 不适用未确认限制；未来以官方能力证据补测 |
| C01-T08 局部素材编号 | binding顺序及token绑定测试 | 已覆盖局部绑定 |
| C01-T09 同资产不同表示 | 现有角色职责字段；无完整表示冲突跨阶段用例 | 部分覆盖，列入后续专业复核 |
| C01-T10 多职责 | roles结构及controls/excludes检查 | 已覆盖结构 |
| C01-T11 @图1/@图10 | 精确token匹配测试 | 已覆盖 |
| C01-T12 空栏不等于无资产 | 不从空栏自动推断资产需求；本批不作语义推断 | 专业审查，不机械补值 |
| C01-T13 计划尾帧 | 通用计划素材可无实际媒体；尾帧具体意图未独立用例 | 部分覆盖；不强制首尾帧 |
| C01-T14 循环依赖 | 资源/任务依赖环测试；生成段引用环未作为构建依赖 | 注册依赖已覆盖；叙事关系不自动视为构建边 |
| C01-T15 跨段净初态 | 当前集成核对P11源状态引用，未验证多段连续继承 | 留待完整P12专业审查/I06 |
| C01-T16 换场/回切 | 不从镜头排序自动推断故事顺序 | 专业审查；非本批机械结论 |
| C01-T17 原对白跨镜 | 编译保留原对白和括号气口 | 文本保留已覆盖；跨镜不重复发声需专业/声音阶段核验 |
| C01-T18 职责冲突 | controls/excludes冲突测试 | 已覆盖结构 |
| C01-T19 版本局部失效 | P10/P11引用版本过期负例；项目affected只读接口保留 | 直接引用过期已覆盖；精细局部传播待I06 |
| C01-T20 无实际媒体正常交付 | 计划素材无文件测试 | 已覆盖 |

## 4. C02七段式编译候选追踪

| 候选 | 对应证据 | 状态/边界 |
|---|---|---|
| C02-T01 七段完整及顺序 | `test_exact_seven_sections_and_order` | 已覆盖 |
| C02-T02 缺必填节 | `test_missing_section_is_rejected` | 已覆盖 |
| C02-T03 合法不适用项 | 七节固定、无真实媒体门禁；无每类不适用语义自动化 | 由模型专业确认，不以空白自动猜测 |
| C02-T04 计划素材保留 | 计划素材与无媒体测试 | 已覆盖 |
| C02-T05 @图1/@图10 | 精确token匹配 | 已覆盖 |
| C02-T06 原对白括号/字面内容 | 原对白和括号气口保留 | 已覆盖所测字面案例；不做全局正则删除 |
| C02-T07 非递归渲染 | 编译器按固定section渲染 | 尚无嵌套正文恶意内容专项用例 |
| C02-T08 条件整句及标点 | 当前编译器接收已转译section，不执行条件节点引擎 | 留待有实际条件节点契约时测试 |
| C02-T09 时间轴声音与全段声 | P12分段引用检查 | 结构有限；声画语义由专业审查，P13扩展后复核 |
| C02-T10 风格11槽适用提取 | `test_style_library.py` 11槽与提取测试 | 风格库结构通过；P12逐段转译语义仍人工审查 |
| C02-T11 媒介职责冲突 | reference roles冲突结构测试 | 已覆盖结构；模型适配冲突由专业审查 |
| C02-T12 未知题材 | 不以关键词硬锁题材 | 本批不新增题材门禁；专业适用性按实际题材审查 |
| C02-T13 辅助技法不改变剧情 | 编译器不自动改写剧情事实 | 需人工语义审查，不用脚本关键词代替 |
| C02-T14 净初态 | 读取P11状态源；集成只验证来源与镜/相位映射 | 物理/画面净初态由专业审查 |
| C02-T15 跨段独立 | 本批单段；未执行全片跨段编译 | 留待I06 |
| C02-T16 管理头与正文分离 | 编译输出仅七个正文section | 已覆盖结构 |
| C02-T17 稳定输出/版本失效 | 输出hash与源版本核对 | 直接源版本过期已覆盖；跨段重编传播留待I06 |
| C02-T18 结构通过不等于语义通过 | semantic_status=NEEDS_REVIEW | 已覆盖 |
| C02-T19 合法空镜/旁白/场内文字 | 不设固定人物/声音配额 | 专业审查；不设关键词禁门 |
| C02-T20 无媒体正常交付 | 计划占位可编译，不要求实际媒体 | 已覆盖 |

## 5. 新增跨阶段集成验证

新增 `scripts/n2d_video.py::validate_segment_sources`，并由 `n2d.py video-check --config FILE --workline LINE` 提供实际执行入口。输入来自 `n2d_project.records(config, workline)` 的显式工作线查询结果；不替代段内结构校验，而是解析P12引用到实际P10/P11项目记录：

- P12入口/出口状态引用解析到同一P11 storyboard记录、artifact与revision。
- `source_versions.storyboard`与P11实际登记revision一致。
- P12每个shot_ref必须存在于P11 shots；source_domain必须为对应shot域。
- 每个phase_ref必须存在于P11 phases，且phase.shot_refs包含当前shot。
- `reference_plan_ref`必须解析到登记的P12 reference_plan记录。
- 每个P12逻辑素材ref必须解析到当前项目/工作线可见的P10 asset/variant/image_target记录；同工作线直接解析，跨工作线仅在项目索引明确登记shared_with授权时允许；无record_id且存在多候选时拒绝歧义。
- 继承P12基础校验的PARTIAL/UNVERIFIED状态，不将未知时长或未确认能力升级成OK。
- 不检查实际媒体文件，不把planned标记升级为mounted，不替代动作、空间、风格或剧情语义判断。

新增 `tests/test_n2d_p12_integration.py` 的23项合成测试，使用临时目录和项目索引，覆盖端到端编译、项目感知CLI正反例、未知镜头、相位错配、P11版本过期、P10资产版本/摘要过期、跨项目/工作线引用、显式shared_with跨工作线资产共享、record_id歧义、计划素材无媒体、未知时长PARTIAL、参考计划缺失、入口/出口源不一致、畸形上游数据、项目索引诊断传播及工作线查询隔离。没有读取或修改任何`projects/`作品数据。


## 6. P12专业成果人工复核记录

逐项对照R04、P12研究全文及正式技能，不以脚本测试代替专业阅读：

| 正式模块 | 研究要求与正式技能现状 | 机械实现边界复核 |
|---|---|---|
| N2D-P12-M01 模型适配 | 当前项目Seedance 2.5 R2V；模型能力/任务模式以Seedance官方资料为依据；未知能力待确认 | 机械层不把未知平台限制写成硬门禁；没有引入Runway或其他视频平台规则 |
| N2D-P12-M02 生成段规划 | 单镜/多镜/镜内相位均可；源镜、段内、全片计划、剪辑时间分离；25–30秒仅建议 | 校验显式source/segment/edit域和区间；不强制一镜一提示词、不设25秒硬下限 |
| N2D-P12-M03 参考素材接线 | 复用P10资产身份、版本、职责；逻辑槽、素材编号、实际槽位分离；planned合法 | 校验逻辑引用、record_id、revision、sha256和挂载证据；跨工作线只接受显式shared_with；不要求真实媒体文件 |
| N2D-P12-M04 按需预演 | 复用P11面板/相位；高风险场景按需，不强制普通场景预演 | 不在P12机械层自动创建预演图、首帧或尾帧 |
| N2D-P12-M05 唯一七段式 | 七节正文唯一来源；管理头在正文外；原对白/气口保留；不残留模板变量 | 编译器按七节固定顺序输出；局部token精确匹配；结构通过仍标记NEEDS_REVIEW |
| N2D-P12-M06 连续性与剪辑 | 世界状态、镜头投影、生成/剪辑时间三账分离；五类运镜组合、三级转场、四类镜头策略按需 | 只解析P11入口/出口来源和镜/相位映射；不推断创意质量、不强加镜头/转场配额 |
| N2D-P12-M07 对白与声音 | 原对白逐字继承；声音类别按需；动作、对白、环境声可并行；P12/P13职责分离 | 只校验sound_refs结构和七段式正文，不重写对白，不实现P13后期声音编译 |
| N2D-P12-M08 唯一质量审查 | 六步检查、Q0/Q1/Q2、三步复验、十二类诊改；P14复用同一单源 | 机械校验不复制质量门；资源注册测试确认P14复用P12唯一质量模块 |

人工复核结论：当前机械实现与P12专业边界一致。未发现把创作建议升级为硬限制、把计划素材误判为缺失、将P11重新设计权转移给P12、或复制P12质量门的情况。真实模型输出、画面质量及平台挂载未测试，不作效果声明。

## 7. 验收分层及未决边界

- **工程测试：** 由GitHub Actions执行完整单元/回归套件、技能结构校验及74卡风格索引校验；实际结果以本PR最新Actions run记录为准。
- **机械结构：** P11/P12单元校验与P10/P11→P12显式引用解析分开报告；ERROR/PARTIAL/UNVERIFIED不冒充PASS。
- **专业审查：** 对照R04及N2D-P12-M01—N2D-P12-M08核查迁移内容、七段式、参考职责、时间轴、对白/声音、连续性、Seedance官方适配和六步/三步/12类质量流程；脚本不替代模型专业判断。
- **用户验收：** 与工程测试、专业审查分别记录，PR合并不自动等于阶段验收。
- **Q0/Q1/Q2：** Q0阻断验收；Q1修复或明确裁定；Q2建议不强制。测试数量不是内容质量分数。

当前明确不属于本批完成项：P13后期声音编译、P14汇编交付编译、P10–P14全阶段端到端I06、真实媒体生成/挂载/配音实测。按R06顺序保留后续批次，不把这些未实施项算作I04-D通过。



## 8. I06后续证据核销（PR #131）

CI #7245，284项测试通过；合并提交 `b535fd1b`。

| 候选 | 新证据 | 核销边界 |
|---|---|---|
| C02-T07 | `test_section_body_is_not_recursively_rendered` | 字面正文不递归替换；通过所测案例 |
| C02-T15 | `test_independent_segments_keep_local_bindings_and_stable_output` | 两段局部绑定与输出独立；不等于全片连续性审查 |
| C02-T17、C01-T19 | 上述稳定输出测试及 `test_revision_change_only_invalidates_segments_using_changed_artifact` | 直接资产版本失效、独立段不受影响、更新引用恢复；不证明传递依赖图自动传播 |
| C02-T08 | 当前接口接收已转译正文 | 条件节点引擎未实现，不宣称通过；是否需要该引擎仍须对照R06/ME05原契约裁定 |

历史矩阵保留原批次状态，本节记录后续证据。C01-T15净初态、C01-T09表示冲突、C01-T13计划尾帧等专业或专项证据仍不能由本批测试替代。
