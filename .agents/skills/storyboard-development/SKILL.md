---
name: storyboard-development
description: 依据获准剧本及P10视觉资产设计导演节拍、空间调度、人物站位与表演、动作/术法、摄影镜头、文字分镜及按明确交付范围决定的故事板预演（P11）。适用于分镜新建、镜头表现调整、站位/动作/运镜重设计、术法与战斗镜头、世界状态及跨镜连续性、故事板预演和既有分镜局部修订；不负责静态资产母版或P12视频生成段编译。
---

# P11 分镜与故事板设计

<!-- N2D-ENTRY-P11 | skill: storyboard-development | phase: N2D-P11 -->

直接消费剧本正文的本阶段产物，必须在读取正文时通过 `project context --config FILE --workline WORKLINE` 取得实际剧本 revision 和 SHA-256，并在对应 N2D-RECORD 的 `uses` 中登记 Ref：scope 为 {project: 实际项目ID}，artifact_id 为 script-input，record_id 为 SCRIPT，revision 和 sha256 为本产物实际消费值。仅间接消费剧本的产物沿既有 build_dependency 追踪。不得因查询或其他批次更新而刷新旧消费基线；只有实际复核或修订该产物后才更新其消费引用。剧本变更时以 script-input、当前 revision 和 sha256 构造 CHANGE.json，调用 project affected 核对受影响范围；来源或依赖未验证时不得宣称无影响。

## 执行原则
P11以已验收剧本为唯一剧情依据，以P10资产身份、场景固定结构、已选画风和必要模板为输入。P11设计导演节拍、世界空间中的人物动作、摄影机投影及状态事件；不承担P12生成段编译，也不改写剧情。主产物为文字分镜，空间图/故事板/预演附件根据明确的预演交付需求与风险决定是否制作。允许计划素材占位，不要求真实图片、视频或音频。

## 任务入口与路由
<!-- N2D-P11-T01 -->
### N2D-P11-T01｜场次与节拍
读取获准剧本、P10资产及风格，确认场次目标、信息变化、节拍和导演意图；调用 N2D-P11-M01，复用 N2D-P10-M01、N2D-P10-M09。
<!-- N2D-P11-T02 -->
### N2D-P11-T02｜空间、站位与表演

同时读取 N2D-P11-M07 的状态记录契约。
建立场景空间基准、人物初态、站位、群像和道具交接，并设计可观察表演；调用 N2D-P11-M02、N2D-P11-M03，复用 N2D-P10-M04、N2D-P10-M06；当场景存在多层/多区/垂直空间关系且文字空间基准不足以表达走位，或本场明确需要白模辅助调度时，必须完整读取 N2D-P10-M08 及唯一白模模板 N2D-P10-TPL-WHITE-BLOCK；否则明确记录本场不需要白模，不调用该模块。
<!-- N2D-P11-T03 -->
### N2D-P11-T03｜摄影、动作与术法镜头
读取 `../visual-asset-prompt-design/references/style-library/translation.md`（N2D-STYLE-TRANSLATE），继承已确认风格基准，按实际镜头任务转译适用候选，不重新选型。按节拍设计景别、摄影几何、构图、运镜、光线和镜头；调用 N2D-P11-M04；当镜头包含身体对抗、武器交锋、追逐或其他需要编排动作因果的复杂动作时，必须完整读取 N2D-P11-M05；当镜头包含术法、异象、超自然现象或视觉特效表现时，必须完整读取 N2D-P11-M06。两类对象均不存在时，分别明确不调用对应模块。
<!-- N2D-P11-T04 -->
### N2D-P11-T04｜分镜与故事板、预演
按 N2D-STYLE-TRANSLATE（`../visual-asset-prompt-design/references/style-library/translation.md`）核对面板风格与继承证据。完成逐镜文字分镜与状态增量，调用 N2D-P11-M07，并明确填写 storyboard_artifact。当交付范围包含生产故事板、剧情推演格、线稿卡或人工预演附件时，必须完整读取 N2D-P11-M08 及对应模板和验收要求；当交付仅包含文字分镜与状态记录时，明确填写 storyboard_artifact=false，不装配N2D-P11-M08、不制作故事板或预演附件。
<!-- N2D-P11-T05 -->
### N2D-P11-T05｜专业审查与交接
读取 N2D-STYLE-TRANSLATE（`../visual-asset-prompt-design/references/style-library/translation.md`），审查风格基准及实际变化。审查剧情忠实、空间可拍性、动作因果、连续性、台词、映射及交接；调用 N2D-P11-M09，局部修订后交付P12。

模块可按实际任务迭代，不是不可回退的机械瀑布。N2D-P11-T02必须明确填写 complex_space；N2D-P11-T03必须明确填写 action_complexity、spell_vfx、style_fit；N2D-P11-T04必须明确填写 storyboard_artifact。触发事实存在时必须读取对应模块，不得因熟悉模板或时间限制省略；触发事实不存在时明确标记 false 并不装配该模块。故事板/预演是否制作按T04的交付范围决定，不得使用模糊措辞作为调用判断。P12生成段规划后可回填映射并复核受影响镜头，但不得反向改变已验收剧情。

## 产物归档、查找与跨阶段回退

发生上游回退时必须读取 ancient-text-to-drama/references/workflow-anchors.md 的“回退与变更传播”章节；剧本事实、行动或因果问题按总控路由进入对应 P9 专业任务（用户直接提供剧本时遵循实际授权），不得用镜头或提示词改写掩盖源头问题。保留原任务精确位置，复核影响后恢复。


### 固定归档位置
读取项目实际配置：`python scripts/n2d.py config --config FILE --part production`。P11分镜根目录优先使用 `parts.production.output_paths.storyboards`；未声明时使用项目根下 `P11-storyboards`。路径相对项目根解析，不得自行新建平行根目录。按实际集号保存为 `episode-001.md`、`episode-002.md`；非分集作品使用已确认的稳定场次号或批次号，不伪造集号。仅当本批交付范围包含预演附件时创建 `previews/`，纯文字分镜不创建空目录。

逐镜文字分镜、世界状态入口/事件/出口及面板映射写在同一源稿或既有文件内，不另建重复状态台账。管理头、素材接线与可复制预演提示词分区；N2D-RECORD及JSON围栏只放在用户正文之外，随P11源稿保存并登记到production状态文件 `artifacts`（kind=`storyboard`）。

### P10资产查找与缺失回退
开始分镜前，从production状态文件 `artifacts` 读取P10资产的真实登记路径，再使用 `python scripts/n2d.py project query --config FILE --workline WORKLINE --kind asset --id ID` 或 `--kind alias --id ALIAS` 查找稳定ID、版本和来源路径。按返回的 `source_locator.path` 读取真实资产正文，核对本场适用性；不得扫描无关目录、按文件名猜路径或把查询失败直接解释为资产不存在。出现 `UNINDEXED_SOURCE`、`NO_INDEXED_RECORDS`、`NO_INDEXED_MATCH`、路径错误或登记缺失时，先核对state artifacts、真实文件、N2D-RECORD锚点及JSON围栏。

若人物造型、场景拓扑、道具实体/材质/静态状态缺失或错误，暂停当前P11任务并回到P10对应任务：人物回 `N2D-P10-T03`，场景/道具/静态特效回 `N2D-P10-T04`；按对象完整读取相应P10专业模块。P10修订写回配置指定资产根及所属类别文件，更新真实artifact登记后，调用 `project affected` 并审阅未验证覆盖诊断；返回原P11文件及原场/节拍/镜/状态事件位置，仅复核受影响范围。

### P12反馈与原任务恢复
若P12发现导演节拍、空间站位、表演、动作因果、摄影机位/构图或世界状态问题，回到P11对应任务：空间/站位/表演回 `N2D-P11-T02`，摄影/动作/术法镜头回 `N2D-P11-T03`，逐镜分镜/状态事件回 `N2D-P11-T04`。P12生成段拆分、时间映射或平台提示词表达问题留在P12，不因此改动P11。

暂停上游前，在现有P12任务交接/当前工作记录中保留原任务ID、P12文件路径、生成段ID、对应P11场/节拍/镜/相位、已完成边界、待解决问题、责任事实源和恢复条件；不创建新状态机或历史台账。P11修订后更新P11源稿及artifact revision，执行 `project affected`，再返回原P12文件和精确生成段位置继续，只复验实际受影响范围。未经授权不得修改正式剧本或已冻结事实。


## 正式模块资源
- N2D-P11-M01：references/director-decision-and-beats.md
- N2D-P11-M02：references/blocking-and-spatial-design.md
- N2D-P11-M03：references/acting-and-action-design.md
- N2D-P11-M04：references/cinematic-shot-design.md
- N2D-P11-M05：references/action-and-combat-design.md（对象触发时必读）
- N2D-P11-M06：references/spell-and-vfx-design.md（出现术法、异象、超自然现象或VFX镜头时必读）
- N2D-P11-M07、N2D-P11-M08、N2D-P11-M09：references/storyboard-and-state-templates.md 中三个独立锚点。

## 跨阶段接口
P10提供人物/场景/道具/静态VFX身份与固定事实；P11只记录动态站位、表演、动作、镜头投影和世界状态变化。P10白模模板是唯一事实源，P11引用而不复制。P11状态入口+事件推导出口；镜头投影不等于世界状态，画面外不等于离场。P12按镜/相位映射生成段与时间区间；P13继承声画意图；P14复核交付。镜头、面板、动作相位、生成段、剪辑镜不是同一单位。

## 分镜交付要求
每镜按适用性说明叙事任务、景别、摄影机位置/观察方向/高度、可见范围、起终构图、主运镜、表演/动作、原对白与发声方式、声音意图、状态事件及切点/连续运动意图。不得为了字段完整虚构台词、动作、光源变化或未知距离。人物心理须转为演员可执行、摄影机可记录的行为。动作须让观众看懂空间、方向、接触、反馈和结果。光线继承P10场景基准，仅写必要变化。

## 禁止的机械化规则
不设固定镜数、秒数、焦段、运镜比例、空镜/对白/动作/VFX配额；不强制每句切听者、不强制每场权力逆转、不强制七阶段动作或固定面板数。静止、留白、同景别反打、画外音、合理越轴重建及持续特效均可成立。未经实际制作和测量，镜头时长只标为预算。不得擅改剧本对白、事件顺序或动作结果；发现事实缺口提交用户裁定。

## 交付与验证边界
输出文字分镜、必要的空间调度说明以及在交付范围明确包含故事板/预演时提供可复制提示词。不得声称生成或查看不存在的图像/视频；静态预演不能证明真实运动、口型同步、接触动力学或视频连续性。技能开发测试与作品创作分离；不把CI写入创作流程。
