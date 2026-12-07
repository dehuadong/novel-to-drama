# I03 P11 正式实施交接
<!-- N2D-HANDOFF-I03 -->

## 最新状态（2026-12-07）
I03已合并，PR #81 closed/merged；合并提交及当时main HEAD：`80b6197922f1fc46e3d4897c53bef184d27b64ea`。I03验收结果147 tests OK、技能44 checks/0 errors、P10风格库74卡/814槽通过。后续I04已启动，当前入口为 [I04实施交接](I04-implementation-handoff.md)、[Issue #82](https://github.com/dehuadong/novel-to-drama/issues/82)，分支`implementation/i04-p12-video-prompts`。本文件下方I03内容为已完成历史交接，不再表示尚未合并。

## I03历史实施状态（2026-12-07）
I03已在独立分支实施并合并。
- Issue：[ #80 — I03：P11 分镜与故事板专业技能实施](https://github.com/dehuadong/novel-to-drama/issues/80)
- PR：[ #81 — I03 P11 分镜与故事板专业技能实施](https://github.com/dehuadong/novel-to-drama/pull/81)，当前 draft
- 分支：`implementation/i03-p11-storyboard`
- 基线：main / I02合并提交 `e8ed970ae7b1f8639106965d7bd8fc4dc3915dbd`
- 当前代码提交：`6554ac6adc1e0b429aee90448e368ce60f24420f`。
- `projects/` 变更：0；未生成图像、视频或音频。
- I02已完成并合并；旧交接中“PR75 open/draft”等表述已由最新状态段覆盖。

## 必读依据
执行/验收不得以本交接或R06摘要代替专业研究正文：
1. 根目录 `AGENTS.md`，尤其§2、§4、§6、§7。
2. `docs/research/P11-storyboard-design-research.md`：P11专业研究§2–13及导演、VFX专项补全。
3. `docs/research/P11-module-implementation-design.md`（R03）：五任务、九模块、七模板、完整模块映射及文本用例。
4. `docs/research/P11-P12-existing-skill-gap-matrix.md`（R02）：现有技能缺口、冲突和保留/替换决定。
5. `docs/research/R06-integrated-implementation-plan.md`：I03文件清单、任务调用、接口和 `test_n2d_storyboard.py` 测试矩阵。
6. `docs/research/ME05-*` 与 `docs/research/ME07-validation-and-acceptance-design.md` 中P11相关数据契约和验证边界。
7. P10现行技能：`N2D-P10-M01`、`N2D-P10-M04`、`N2D-P10-M06`、`N2D-P10-M07`、`N2D-P10-M08`、`N2D-P10-M09`、唯一白模模板、style-fit及style-translation；P11复用，不复制模板、风格卡或静态资产事实。
8. `docs/research/I02-implementation-handoff.md` 最新状态段及本文件。

## 实施文件
- `.agents/skills/storyboard-development/SKILL.md`：N2D-ENTRY-P11及五任务入口。
- 新增：`director-decision-and-beats.md`、`action-and-combat-design.md`、`spell-and-vfx-design.md`、`storyboard-and-state-templates.md`。
- 增强：`acting-and-action-design.md`、`blocking-and-spatial-design.md`、`cinematic-shot-design.md`。
- 总控同步：`task-definitions.json`、`resource-registry.json`、`workflow-anchors.md`、`phase-validation-spec.md`。
- 机械接口：`scripts/n2d_storyboard.py`、`scripts/n2d.py`、`scripts/n2d_project.py`、`scripts/README.md`。
- 测试：`tests/test_n2d_storyboard.py`。
- 交接同步：`docs/research/I02-implementation-handoff.md`、`docs/research/P11-P12-implementation-handoff.md`。

## 研究迁移核对矩阵
|模块|研究成果落实范围|复用与边界|
|---|---|---|
|N2D-P11-M01 导演决策与节拍|15类情境选择；情绪锚与反向表现；文/文转武/武三轨；镜头经济性；构图例外|叙事任务先于镜头组合；非情绪镜不强填情绪；不设固定镜数或比例|
|N2D-P11-M02 空间与站位|空间基准、轴线、双地标、摄影几何、权力几何、群像A/B/C及R/P/S、四步群像、空间适配、道具原子交接|P10静态资产与白模是唯一事实源；P11不复制空场/站位白模提示词|
|N2D-P11-M03 表演与动作|目标/障碍/策略；大动作、小动作、微表情三通道；听戏；原对白与语义气口；可见表演库|不改写台词，不强制每句动作或重音；古装语体按用户选择与场景|
|N2D-P11-M04 摄影与镜头|九档景别、四轴联动、焦段/景深参考、摄影几何、运镜词库、W1–W5、构图例外、真实光源、画幅适配|继承P10已选媒介/风格；焦段仅参考；无固定运镜配额|
|N2D-P11-M05 动作与战斗|动作八阶段候选、动力链、节奏库、多对手调度、八类自然句、负载诊断、动作预演接口|按需调用；不移植伤害技法，不新增伤损/反杀/招式；样本阈值与500字仅参考|
|N2D-P11-M06 术法与VFX|概念/结构/渲染三层；附着/脱体/聚集/移动气场等状态；尺度与空间；八种可选方法；媒介适配及动态反馈|继承剧本机制和P10静态资产；无攻击不补目标，持续效果不强制消散；不承诺未实测平台参数|
|N2D-P11-M07 分镜与状态|逐镜主模板、场入口快照、镜级状态事件、摄影投影、镜/相位映射、空间/节拍/镜头/状态模板|P11世界状态为事实源；镜头投影和P12生成/剪辑时间分离；只记状态增量|
|N2D-P11-M08 故事板与预演|生产故事板、剧情推演格、人工预演、线稿卡、动作专项预演；面板独立描述和七种模板锚点|预演按风险选做；一镜多相位合法；面板边界不等于切镜；真实素材非前提|
|N2D-P11-M09 内容审查|剧情忠实、节拍、空间/摄影、表演/动作、状态/资产、VFX、台词/声音/预算、面板映射、P12交接；七类专业文本用例|Q0/Q1/Q2继承既有定义；结构检查、专业审查和用户验收分离；局部返工|

## 五任务及条件调用
- N2D-P11-T01：N2D-P11-M01；复用 N2D-P10-M01、N2D-P10-M09。
- N2D-P11-T02：N2D-P11-M02、N2D-P11-M03；复用 N2D-P10-M04、N2D-P10-M06；复杂空间才加载 N2D-P10-M08 和唯一 N2D-P10-TPL-WHITE-BLOCK。
- N2D-P11-T03：N2D-P11-M04；复杂动作按需加载 N2D-P11-M05，术法/VFX按需加载 N2D-P11-M06；确有风格转译才加载P10风格完整卡及fit/translation。
- N2D-P11-T04：N2D-P11-M07、N2D-P11-M08。
- N2D-P11-T05：N2D-P11-M09。
任务注册、资源注册均使用完整阶段前缀。模块可按场景需要迭代，不是不可回退的机械瀑布。

## 机械契约
`storyboard validate`只核验显式场/节拍/镜/相位/实例/事件/面板引用及覆盖；不判断导演质量、空间可拍性或剧情忠实。状态事件要求显式story_order、来源定位及shot/phase引用，事件与镜/相位双向映射；未知前态不猜，单事件所有前态通过后才原子更新。事件按输入顺序应用，不自动排序。面板来源ID精确匹配，不从旧范围猜测；面板边界不创建剪辑点。项目查询仅读取显式登记的storyboard Markdown源，不引入第二份可编辑正文。

## 工程测试
PR #81最新head `6554ac6adc1e0b429aee90448e368ce60f24420f` 的Actions run `47728738694` 已完成并通过：147 tests OK；其中P11专项16项通过；技能结构检查44 checks/0 errors；P10风格库验证74 cards/814 slots OK。早期两次失败已修复（显式状态事件映射字段与测试夹具同步），不隐藏历史失败；以最新成功run为当前结论。PR changed files 20项，`projects/`为0。作品目录不进入CI。

## 完成后收尾
1. 以R02/R03/P11研究正文逐项完成最终专业迁移复核，尤其确认没有P10白模模板重复、没有第三方参考库名/作品专名、没有裸模块编号或P10静态资产与P11动态状态混淆。
2. 获取PR #81最新head的Actions日志，记录完整测试数、技能检查和风格库验证结果；复核PR changed files，projects/必须为0。
3. 更新PR说明、Issue #80及本交接，记录未决Q0/Q1/Q2、测试、提交及覆盖范围。
4. 全部实施与专业验收通过后将PR #81标记ready for review；等待用户验收及合并，不自动合并。
5. PR #81合并后，才从最新main独立启动I04（P12）；不在本PR混入P12实现。

## 不得越界
不修改projects/；不实际生成媒体；不实施P12–P14；不扩大P0–P9多来源/多题材/多模式；不复制P10风格库、资产模板或白模；不把CI写入作品创作流程；不擅自改动已验收剧情；不把结构测试称为专业质量或媒体效果验收。
