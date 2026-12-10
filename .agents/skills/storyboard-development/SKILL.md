---
name: storyboard-development
description: 依据获准剧本及P10视觉资产设计导演节拍、空间调度、人物站位与表演、动作/术法、摄影镜头和文字分镜；当交付范围包含故事板面板或预演附件时设计对应预演（P11）。适用于分镜新建、镜头表现调整、站位/动作/运镜重设计、术法与战斗镜头、世界状态及跨镜连续性、故事板预演和既有分镜局部修订；不负责静态资产母版或P12视频生成段编译。
---

# P11 分镜与故事板设计

<!-- N2D-ENTRY-P11 | skill: storyboard-development | phase: N2D-P11 -->

## 执行原则
P11以已验收剧本为唯一剧情依据，以P10资产身份、场景固定结构、已选画风和必要模板为输入。P11设计导演节拍、世界空间中的人物动作、摄影机投影及状态事件；不承担P12生成段编译，也不改写剧情。主产物为文字分镜，空间图/故事板/预演附件按风险和用途选做。允许计划素材占位，不要求真实图片、视频或音频。

## 任务入口与路由
<!-- N2D-P11-T01 -->
### N2D-P11-T01｜场次与节拍
读取获准剧本、P10资产及风格，确认场次目标、信息变化、节拍和导演意图；调用 N2D-P11-M01，复用 N2D-P10-M01、N2D-P10-M09。
<!-- N2D-P11-T02 -->
### N2D-P11-T02｜空间、站位与表演

同时完整读取 N2D-P11-M07 的状态记录契约。
建立场景空间基准、人物初态、站位、群像和道具交接，并设计可观察表演；调用 N2D-P11-M02、N2D-P11-M03，复用P10场景固定结构 N2D-P10-M04。当本场包含道具状态交接或跨镜连续性事件时，必须读取 N2D-P10-M06；本场不包含上述对象时不调用M06。当场景具有多层、多区、垂直关系或明确要求白模/轴测调度输入时，必须读取 N2D-P10-M08 及唯一白模模板 N2D-P10-TPL-WHITE-BLOCK；普通单空间站位不调用M08。
<!-- N2D-P11-T03 -->
### N2D-P11-T03｜摄影、动作与术法镜头
读取 `../visual-asset-prompt-design/references/style-library/translation.md`（N2D-STYLE-TRANSLATE），继承已确认风格基准，按实际镜头任务转译适用候选，不重新选型。按节拍设计景别、摄影几何、构图、运镜、光线和镜头；调用 N2D-P11-M04。当镜头包含身体对抗、武器交锋、追逐或其他需要动作/战斗编排的明确动作时，必须读取 N2D-P11-M05；不包含动作/战斗编排时不调用M05。当镜头包含法术、超自然现象或视觉特效表现时，必须读取 N2D-P11-M06；不包含术法/VFX表现时不调用M06。
<!-- N2D-P11-T04 -->
### N2D-P11-T04｜分镜与故事板/预演
按 N2D-STYLE-TRANSLATE（`../visual-asset-prompt-design/references/style-library/translation.md`）核对面板风格与继承证据。所有任务完整读取 N2D-P11-M07，完成逐镜文字分镜及状态增量。当本批交付范围包含故事板面板或预演附件时，必须完整读取 N2D-P11-M08 及对应面板/预演模板；本批只交付文字分镜与状态记录时，不调用M08。
<!-- N2D-P11-T05 -->
### N2D-P11-T05｜专业审查与交接
读取 N2D-STYLE-TRANSLATE（`../visual-asset-prompt-design/references/style-library/translation.md`），审查风格基准及实际变化。审查剧情忠实、空间可拍性、动作因果、连续性、台词、映射及交接；调用 N2D-P11-M09，局部修订后交付P12。

模块可按专业事实源迭代，不是不可回退的机械瀑布。M05、M06及M08严格按各自任务入口所列的可观察对象/交付条件调用；不得用主观风险印象代替触发条件。P12生成段规划后可回填映射并复核受影响镜头，但不得反向改变已验收剧情。

## 正式模块资源
- N2D-P11-M01：references/director-decision-and-beats.md
- N2D-P11-M02：references/blocking-and-spatial-design.md
- N2D-P11-M03：references/acting-and-action-design.md
- N2D-P11-M04：references/cinematic-shot-design.md
- N2D-P11-M05：references/action-and-combat-design.md（当镜头包含动作/战斗编排时必读）
- N2D-P11-M06：references/spell-and-vfx-design.md（当镜头包含术法/VFX表现时必读）
- N2D-P11-M07、N2D-P11-M08、N2D-P11-M09：references/storyboard-and-state-templates.md 中三个独立锚点。

## 任务前资源完整读取阻断

每次进入N2D-P11-T01—N2D-P11-T05，先按本批镜头与交付对象确定条件字段，再执行 `python scripts/n2d.py task N2D-P11-Txx --context CONTEXT.json`。CONTEXT.json必须明确标记对应任务字段：T02填写 `prop_state_handoff`、`continuity_event`、`complex_space`；T03填写 `action_complexity`、`spell_vfx`；T04填写 `storyboard_panels`。布尔值必须明确填写true或false，不得省略条件字段。任务返回的资源正文和必要模板/案例须完整读取后才开始对应专业设计；输出被截断时按资源ID执行 `python scripts/n2d.py resource <资源ID>` 续读，直至完整覆盖模块锚点。开始后增加新镜头对象或预演交付时，先补读新增触发资源。

触发事实存在但资源未完整读取时，暂停对应专业设计；不得以已熟悉分镜模板、摘要、任务编号或机械检查成功代替专业方法读取。

## 产物归档、查找与登记

### 固定归档位置

先运行 `python scripts/n2d.py config --config FILE --part production`，以返回的项目根为路径解析根，以 `part.output_paths.storyboards` 为P11分镜根；未声明 `storyboards` 时使用项目根下的 `P11-storyboards`。显式配置路径优先，路径必须位于项目根内。工作线由当前配置/production状态确认，不根据会话猜测；同一配置包含多个工作线且共享路径会发生文件冲突时，先要求项目配置提供不冲突的工作线路径，不得临时创建第二套路径。

新产物按实际集号使用 `episode-001.md`、`episode-002.md` 等稳定文件名。只有本批交付范围包含故事板面板或预演附件时，才在分镜根下创建 `previews/` 并按集号保存；普通文字分镜不创建空预演目录。既有作品先复用production状态 `artifacts` 登记的真实文件路径，不批量迁移。

### 上游资产查找及回退

1. 读取production状态文件 `artifacts` 中当前workline的P10资产登记；通过 `python scripts/n2d.py project query --config FILE --workline WORKLINE --kind asset --id ID` 查询资产；使用 `--kind alias --id ALIAS` 查询别名，使用 `--kind variant --id ID` 查询变体。
2. 读取返回记录的 `source_locator.path` 真实文件及正文，核对资产身份、版本、状态、场景引用和适用性；不能仅凭文件名或P11旧稿认定资产已存在。
3. 查询诊断为 `UNINDEXED_SOURCE`、`NO_INDEXED_RECORDS`、`NO_INDEXED_MATCH` 或路径/登记错误时，先检查production状态 `artifacts`、真实文件、N2D-RECORD锚点及JSON围栏。查询失败不得判定资产缺失；也不得扫描无关目录。
4. 确认人物、场景、道具或静态特效事实确实缺失时，记录当前N2D-P11任务、集号、镜头/段落锚点、缺失对象及所需状态，调用总控路由至N2D-P10对应完整任务及专业模块；P10新增/修订必须写回P10资产根并更新原production状态登记。
5. P10完成后重新读取实际修改文件和登记，复核当前分镜中引用该资产的镜头；只修正受影响镜头，再回到原任务记录的文件与精确位置继续，不重做无关镜头。

### 分镜正文与机器记录

文字分镜、故事板提示词与机器记录必须明确分区。机器记录使用现有 `<!-- N2D-RECORD: ID -->` 锚点及JSON围栏，随所属分镜/预演文件保存；production状态 `artifacts` 登记真实路径、稳定artifact_id、revision、kind、workline。文字分镜登记kind为 `storyboard`；预演附件与主分镜引用关系在对应记录中表达。不得另建平行index目录，不把内部JSON交付为分镜或模型投喂正文。

### 上游变更后的原任务恢复

发生P10资产或P11专业事实修订时，先在现有任务交接/当前工作记录中保存：原任务ID、工作线/集号、原文件路径、标题/镜头锚点、当前完成边界、问题对象、上游事实源及恢复条件。上游修订并更新登记后，使用源artifact_id、最新revision、文件SHA-256及 `scope: {project, workline}` 构造CHANGE.json；局部记录变化可附record_id。运行 `python scripts/n2d.py project affected --config FILE --workline WORKLINE --input CHANGE.json` 核查显式登记依赖，并审阅 `DEPENDENCY_COVERAGE_UNVERIFIED` 等诊断；该结果不是语义影响自动推断。随后回到原文件原镜头位置，按原范围继续并复核实际受影响引用。

## 跨阶段接口
P10提供人物/场景/道具/静态VFX身份与固定事实；P11只记录动态站位、表演、动作、镜头投影和世界状态变化。P10白模模板是唯一事实源，P11引用而不复制。P11状态入口+事件推导出口；镜头投影不等于世界状态，画面外不等于离场。P12按镜/相位映射生成段与时间区间；P13继承声画意图；P14复核交付。镜头、面板、动作相位、生成段、剪辑镜不是同一单位。

## 分镜交付要求
每镜按适用性说明叙事任务、景别、摄影机位置/观察方向/高度、可见范围、起终构图、主运镜、表演/动作、原对白与发声方式、声音意图、状态事件及切点/连续运动意图。不得为了字段完整虚构台词、动作、光源变化或未知距离。人物心理须转为演员可执行、摄影机可记录的行为。动作须让观众看懂空间、方向、接触、反馈和结果。光线继承P10场景基准，仅写必要变化。

## 禁止的机械化规则
不设固定镜数、秒数、焦段、运镜比例、空镜/对白/动作/VFX配额；不强制每句切听者、不强制每场权力逆转、不强制七阶段动作或固定面板数。静止、留白、同景别反打、画外音、合理越轴重建及持续特效均可成立。未经实际制作和测量，镜头时长只标为预算。不得擅改剧本对白、事件顺序或动作结果；发现事实缺口提交用户裁定。

## 交付与验证边界
输出文字分镜、必要的空间调度说明；当本批交付范围包含故事板/预演附件时，同时输出对应可复制提示词。不得声称生成或查看不存在的图像/视频；静态预演不能证明真实运动、口型同步、接触动力学或视频连续性。技能开发测试与作品创作分离；不把CI写入创作流程。
