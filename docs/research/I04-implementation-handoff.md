# I04 P12 视频提示词专业技能实施交接
<!-- N2D-HANDOFF-I04 -->

## 当前状态（2026-12-07）
I04已按Issue驱动启动。原实施内容曾集中在一个长期分支及PR中；2026-12-07决定改为分批交付。现有PR #83保持Draft，仅作为既有综合变更快照，不作为后续批次的合并入口。各批次将从main建立独立分支及PR，按依赖顺序验收合并。
- Issue：[ #82 — I04：P12 视频提示词专业技能实施](https://github.com/dehuadong/novel-to-drama/issues/82)
- 分支：`implementation/i04-p12-video-prompts`
- I03合并基线：`80b6197922f1fc46e3d4897c53bef184d27b64ea`
- 当前已核实main HEAD：`4bf2bfdbc55a4299138f1e56a9f44fb0335e4bfa`（仅含纠正误落main的三份草稿文件的删除提交；I03合并提交仍为其功能基线）。
- 原综合分支当前HEAD：`f71acfdd3410de3923eb0e0f02f2907e87601f4a`；PR #83仍为Draft、base=main、28个变更文件，作为快照不合并。该分支Actions历史通过不替代批次验收。
- 当前实施批次I04-A：Issue #84、PR #85（已标记Ready for review，未合并），分支`implementation/i04-a-p12-professional-skill`，HEAD `d0b458cb7ce75441914659621146a1346dd9e61b`。最新Actions run `47739597861`通过：149 tests OK；技能结构53 checks/0 errors；P10风格库74 cards/814 slots。PR仅含10份P12专业技能文件及1份必要兼容性测试文件；`projects/`为0。已完成人工研究符合性审查，未进行真实媒体生成/平台挂载测试；等待用户验收及合并。
- `projects/`未修改；没有生成真实图像、视频或音频。
- 纠偏记录：首批三份新增文件创建时曾遗漏branch参数，短暂落到main；已立即将内容补入I04分支，并从main删除这些未审查草稿。Issue #82有完整说明。后续所有文件写入均显式指定I04分支。

## 必读依据（正文优先）
1. 根目录 `AGENTS.md`，尤其§2、§4、§6、§7。
2. `docs/research/R06-integrated-implementation-plan.md`：I04文件清单、P12五任务路由、八模块、数据/CLI契约、ME07测试矩阵。
3. `docs/research/P12-video-prompt-design-research.md` 全文：七段式、净初始态、段内时间轴、参考职责、素材接线、跨段状态、三级转场、五类运镜组合、声音/对白、六步检查、三步复验、十二类诊改、官方能力复核及用户计划素材占位纠正。
4. `docs/research/P12-module-implementation-design.md`（R04）：八模块、五任务、模型适配器、七段式唯一模板、生成段/接线/声音/质量检查契约。
5. `docs/research/P11-P12-existing-skill-gap-matrix.md`（R02）：旧单镜规则、重复白模/模板、P11/P12/P13/P14接口冲突的处置决定。
6. `docs/research/ME05-p10-p14-mechanical-design.md`、`docs/research/ME07-validation-and-acceptance-design.md`：P12记录/Ref/时间域/诊断/工程及专业验收边界。
7. P10现行技能及资源：复用人物、场景、道具、VFX、风格与N2D-P10-M07素材登记，不另建资产库。
8. P11已合并技能、`docs/research/I03-implementation-handoff.md`：复用P11镜/相位/状态/面板，不重复设计。

## 已实施文件
- `.agents/skills/shot-prompt-design/SKILL.md`：重组N2D-ENTRY-P12及N2D-P12-T01至T05；取消一镜一提示词强制要求。
- 新增/重组参考资源：
  - `references/model-adapters.md`（N2D-P12-M01）
  - `references/generation-segment-planning.md`（N2D-P12-M02）
  - `references/reference-asset-mapping.md`（N2D-P12-M03）
  - `references/storyboard-previsualization.md`（N2D-P12-M04，增强）
  - `references/video-prompt-template.md`（N2D-P12-M05，唯一七段式）
  - `references/segment-continuity-and-editing.md`（N2D-P12-M06）
  - `references/audio-and-dialogue-sync.md`（N2D-P12-M07）
  - `references/prompt-quality-review.md`（N2D-P12-M08）
  - `references/seedance-25-text-video-prompts.md`（N2D-P12-ADAPTER-SEEDANCE25，旧逐镜模板改为专用适配）
- 总控注册：`task-definitions.json`、`resource-registry.json`、`workflow-anchors.md`、`phase-validation-spec.md`。
- CLI/文档：`scripts/n2d_video.py`、`scripts/n2d.py`、`scripts/README.md`。
- 测试：`tests/test_n2d_video.py`。

## 研究迁移及验收矩阵
|模块|必须迁移并专业验收的研究内容|实施边界|
|---|---|---|
|N2D-P12-M01 模型/平台适配|模型契约、平台/入口/版本、证据与日期、能力/建议/项目选型/待确认分层|Seedance能力证据按入口适用；Runway字符限制不推广；未知不猜|
|N2D-P12-M02 生成段规划|单镜/多镜/镜内拆分、段ID、镜/相位映射、本地/全片/剪辑时间域、动作对白并行预算、净初态|不强制一镜一提示词；不删剧情或改对白；生成段边界不是剪辑点|
|N2D-P12-M03 参考接线|人物四/八格、场景母版/五格、白模、道具、VFX、群像、故事板、视频/音频参考职责；逻辑槽/平台槽/状态分离|P10事实单源；计划素材占位合法；未生成不虚构已挂载|
|N2D-P12-M04 预演编译|复用P11面板、镜/相位映射，按风险编译独立面板提示词|P11设计面板，P12编译；面板不等于镜头或切点；不复制P10白模|
|N2D-P12-M05 视频正文|唯一七段式、正向可见行为、风格继承、原对白、净初态、可选详略、合法空镜/固定镜/多镜|七段完整且唯一；模板变量必须展开；管理头在正文外；不建互斥模板|
|N2D-P12-M06 连续性/剪辑|三账分离、跨段快照、换场/省略/回切、五类运镜组合、三级转场库、剪辑余量|复用P11状态；不承诺像素级连续；不强制首尾帧/截图/定格|
|N2D-P12-M07 声音/对白|原对白、说话人/画内外、内心/旁白、气口、同步动作声、环境声、声音桥、P12/P13分工|声音和动作可并行；不固定字速/dB/配额；P13负责独立后期|
|N2D-P12-M08 质量审查|六步检查、Q0/Q1/Q2、三步复验、污染专检、十二类反馈诊改及责任路由|P12唯一质量路由，P14复用；结构测试不替代专业审查；用户描述不等于媒体实证|

## I04分批实施安排（2026-12-07纠偏决定）
原I04范围不变，不重做R06设计；改变的是交付粒度和验收顺序。每批独立Issue/分支/PR，前批合并后再启动依赖批次。

|批次|实施范围|主要文件/产物|完成条件|
|---|---|---|---|
|I04-A P12完整专业技能包|P12入口、五任务、八模块、Seedance适配及全部强引用专业参考资源；七段式、生成段、素材、预演、连续性、声音、质量审查|shot-prompt-design/SKILL.md及其9份references；tests/test_production_prompt_contract.py中P12兼容性/专业资源断言|技能入口引用完整；R02/R04/R06专业内容逐项迁移；七段式唯一；计划素材占位合法；研究适用方法完整；专业人工验收通过|
|I04-B 共享注册与跨阶段接口|总控任务/资源注册、workflow/phase验收导航、P13/P14必要接口同步及P11/P12交接边界|task-definitions.json、resource-registry.json、workflow-anchors.md、phase-validation-spec.md；P13/P14相关SKILL与reference；必要的I03/P11-P12交接同步|完整任务/资源锚点注册；不把P13/P14完整实施提前纳入；P13/P14调用P12生成段与唯一质量路由；跨阶段完整ID无歧义|
|I04-C 机械执行层|P12结构校验、文字编译、时间/引用/版本/状态检查、项目查询接口及错误处理|scripts/n2d_video.py、必要的n2d.py/n2d_project.py变更、scripts/README.md|机械契约与ME05/ME07一致；CLI真实子进程验证；读写安全、错误状态及项目隔离明确；不生成媒体、不修改作品|
|I04-D 测试、集成与最终验收|ME07矩阵测试、跨阶段回归、研究符合性证据、PR/Issue及交接收尾|tests/test_n2d_video.py、必要回归测试、docs/research/I04-implementation-handoff.md及必要交接更新|正反例与专业审查矩阵闭合；研究符合性、专业资源、机械能力、兼容性、项目隔离逐项验收；最新HEAD CI通过；用户验收后才合并|

批次边界说明：
- I04-A一次性迁移完整P12专业技能包，避免入口引用尚不存在的模块；I04-B不再拆分P12专业文件，而负责共享注册与跨阶段接口。
- I04-C依赖A/B冻结的数据与专业契约；不得先实现机械结构再反向简化研究规则。
- I04-D最后进行，CI和测试只验证工程契约，不代替专业验收。
- 既有综合分支/PR #83保留为比对来源，不再直接合并；新批次从main按已验收内容逐步重建，避免重复提交和整批合并。
- 当前只启动I04-A；I04-B/C/D不并行开工。I04-A内部研究符合性及工程检查已完成，PR #85已Ready for review；等待用户验收及合并后再启动I04-B。

## 当前机械实现
`n2d_video.py`提供：
- `validate(payload)`：校验项目/工作线scope、P10/P11/剧本输入版本、模型适配证据、生成段/源镜覆盖、镜/相位引用、七段式唯一顺序、净初态时间起点、segment/story/source/edit时间域、ordered_spans视觉区间、计划素材身份/状态、P10/P11/剧本完整Ref（scope/artifact_id/revision/record_id/selector）及版本、对白原文及声音区间。
- 只对明确标注BytePlus/ModelArk的Seedance 2.5适用平台执行4–30秒、30图/10视频/10音频/50总数及30秒参考音视频时长检查；不将其推广至其他平台。
- `compile_prompts(payload)`：只输出完整文字提示词，不调用模型、不生成媒体。
- CLI：`python scripts/n2d.py video validate --input FILE`；`python scripts/n2d.py compile video --input FILE [--output FILE]`（仅编译文本，显式输出采用临时文件替换并保护输入源）。
- 项目查询支持显式登记的`kind=video_prompt`记录，按project/workline隔离；不与作品目录建立隐式绑定。
- 七段式唯一模板在N2D-P12-M05；Seedance专用参数只在适配器资源维护。

## 工程测试状态
`tests/test_n2d_video.py`当前44项P12专项测试，覆盖：
- 两镜一段、单镜多相位拆段、旧稿内切镜只报告不自动拆段、镜/相位覆盖及缺口；
- 七段式唯一/顺序/必填内容、合法空场/无参考素材、缺失reference_plan拒绝、显式空列表接受、未填变量拒绝；
- P10/P11/剧本完整Ref（scope/artifact_id/revision/record_id/selector）、输入版本绑定、初态/出口状态引用、ordered_spans及story/edit/segment/source时间域、剪辑余量；
- P10资产跨工作线/版本冲突、同资产多视图/多职责、全局素材编号与段内槽位、实际挂载证据、计划尾帧占位；
- 原对白及重复次数、括号气口、视觉时间轴从00:00开始、并行声音；
- Seed官方/BytePlus参考数量边界、BytePlus时长限制、Runway 15000字符入口限制、其他平台不继承、未知能力PARTIAL但允许文字编译；
- 五任务及条件资源、八模块、七段式及五种预演用途提取；
- P13/P14生成段交接、P12质量控制器复用、CLI JSON/text输出、原子输出、源文件保护、项目查询工作线隔离、R06结构化Diagnostic、JSON错误不假PASS。

最新已完成Actions run [47734578015](https://github.com/dehuadong/novel-to-drama/actions/runs/47734578015)，head `a32b1f8acdb4a53c7136721d7396c91ba5943129)：191 tests OK；技能结构检查53 checks/0 errors；P10风格库74 cards/814 slots OK。没有真实媒体生成或媒体效果测试。

## 尚待完成
1. 复核当前handoff提交后的最新Actions；确认P12任务资源路由、模块锚点完整提取、技能检查及风格库回归。
2. 对照P12研究正文§7–10及专项补全逐项核对已实施模块，补齐尚未迁移的专业细节/候选库，不能仅凭模块文件存在验收。
3. 完成R06 test_n2d_video.py矩阵全部明确用例；目前测试是首轮覆盖，不代表矩阵已全部关闭。
4. 检查旧技能、总控及P12/P13/P14是否仍残留“一镜一提示词”、真实素材阻断、实际挂载门禁、重复七段式、错误模型上限等冲突；只在I04范围内同步必要接口。
5. 增加完整七段式合成专业验收用例、段缝/状态/素材冲突/声音并行等正反例，注明非作品、非平台生成实测。
6. 更新PR说明、Issue #82、I03及P11/P12交接；检查PR changed files及`projects/`为0。
7. 全部工程和专业验收通过后标记ready for review，等待用户确认合并；不自动合并。合并后再按R06启动I05，不提前实施P13/P14。

## 不得越界
不修改作品目录，不生成真实媒体，不启动P13/P14或I05/I06，不重新研究或设计整体架构，不改写P10/P11已验收成果，不把外部参考库名写入正式技能，不把CI写入作品创作流程，不把平台能力上限当创作目标，不擅自修改已确认剧本事实。
