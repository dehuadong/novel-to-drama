# I06-04：全量回归与最终验收差距审查

<!-- N2D-I06-04-FINAL-INTEGRATION-AUDIT -->

## 1. 范围与验收口径

本报告承接R06 §5/§7、I06-01基线审查、ME05/ME06/ME07、I04-D验收矩阵及I05跨阶段专业回归。只做P0公共初始化与P10–P14生产链的集成收尾，不重建架构、不重复专业研究、不读取或修改真实作品。

四类结果分开记录：
1. 工程测试：真实开发工具/技能测试及CI结果。
2. 机械结构：任务、资源、锚点、引用、scope、版本、覆盖和写入保护。
3. 专业审查：按N2D-Pxx-Mxx正式资源及既有研究报告核查；机械测试不能代替。
4. 用户验收：独立确认；PR合并本身不自动标记阶段accepted。

## 2. 当前工程基线

### 2.1 任务与资源

main核对结果：
- `task-definitions.json`：29项唯一任务，覆盖P0、P10、P11、P12、P13、P14。
- `resource-registry.json`：90项唯一资源ID。
- 资源指向33个不同的正式技能/参考文件路径，全部可从main读取。
- 88项带稳定锚点的资源逐项检查，88/88均在对应文件中恰有一个有效HTML注释锚点；另2项（workflow-anchors、phase-validation）是整文件资源，不要求局部锚点。
- 29项任务引用的必需/条件资源ID均已注册；任务依赖缺失/循环由既有资源解析测试覆盖。
- P12五任务/八模块、P13四任务/四模块、P14五任务/五模块的正式路由由`test_n2d_resources.py`核验；P14-T04复用唯一P12-M08质量规则。

### 2.2 正式技能与研究证据

| 范围 | 现有专业迁移/验收证据 | I06结论 |
|---|---|---|
| P10 | R03/P10设计与实施交接；九类资产模板；74卡风格库、11槽结构；`test_n2d_assets.py`、`test_n2d_templates.py`、`test_style_library.py`、P10提示词示例/资源测试 | 结构与资源索引有测试证据；风格适配和具体提示词质量仍需专业审查，不由脚本替代 |
| P11 | R03、P11模块实施设计、I05-IMPL-01/04/05；九模块、七模板；`test_n2d_storyboard.py`、P12跨阶段集成用例 | 空间/动作/镜头/状态/面板结构及声音意图有正式资源与合成证据；真实场景导演判断仍需专业审查 |
| P12 | R04、I04-D验收矩阵；八模块及Seedance适配；七段式唯一模板；`test_n2d_video.py`、`test_n2d_p12_integration.py` | 专业边界和P10/P11来源接线已有独立审查；结构通过不等于模型生成效果通过 |
| P13 | I05-B04及I05-IMPL-04；四模块；Cue Sheet可选；声音事实归属/状态真实性16项桌面矩阵 | 文字专业设计已完成桌面回归；实际配音、音频生成、听审、混音未执行且不属于当前范围 |
| P14 | I05-B04及I05-IMPL-04；五模块；引用式终审；与P12-M08复用 | 专业终审规则有桌面证据；本轮I06增加机械覆盖视图和源保护，不替代内容审查 |

上述是现有研究/专业回归证据的继承，不声称在本轮重新逐字复审R03/R04全部正文，也不把专业桌面演练等同真实媒体验证。

## 3. R06全链路测试矩阵核对

| 范围 | 当前工程证据 | 状态 |
|---|---|---|
| P0初始化 | `test_n2d_initialization.py`覆盖预演/应用、production-only、screenplay-only、双部分、增量启用、禁止覆盖、回滚、并发锁；`test_n2d_cli.py`覆盖真实CLI生命周期 | 已覆盖；本批把P0 init命令纳入P10–P14端到端子进程用例 |
| P10资产/模板/风格 | `test_n2d_assets.py`、`test_n2d_templates.py`、`test_style_library.py`、`test_p10_resources.py`、`test_p10_prompt_examples.py` | 工程结构覆盖；创作质量仍专业审查 |
| P11分镜 | `test_n2d_storyboard.py`覆盖任务/模板、97镜18场合成样本、空间/投影/状态事件、未映射旧面板不猜、CLI和项目查询 | 结构覆盖；真实作品场景审查不由CI承担 |
| P12生成段 | `test_n2d_video.py`、`test_n2d_p12_integration.py`、`test_n2d_integration.py` | 七段式、时间域、素材引用、P10/P11来源、版本和工作线接线有测试 |
| P13声音 | `test_n2d_audio.py`、`test_n2d_sound_records.py`、`test_n2d_integration.py` | P12 sound_refs与P13四类记录编译有合成测试；不生成实际音频 |
| P14汇编 | `test_n2d_package.py`、`test_n2d_integration.py` | 映射、覆盖、状态、selector、版本、未提供/不适用/未索引及写入保护有合成测试 |
| 旧CLI/legacy | `test_n2d_cli.py` | 统一入口与旧脚本help保留；legacy只读改为临时合成manifest验证 |
| CI隔离 | `test_ci_scope_policy.py`与workflow路径过滤 | workflow不监视`projects/**`；测试本身不得读取真实项目目录，见第4节修正 |

### 3.1 P0—P10—P14真实CLI子进程链

`tests/test_n2d_integration.py`使用临时目录及真实`scripts/n2d.py`子进程：
1. 先执行P0 `init --apply`，采用任意配置文件名及production-only配置；确认不创建固定`00-project`。
2. 读取已登记剧本输入、P10资产、P11故事板、P12七段式生成段、P13四类声音记录。
3. P12只消费明确登记的P10/P11来源；P13只消费P12显式`sound_refs`。
4. P14按8个显式交付目标解析Ref/selector/revision/sha256；实际消费版本清单不包含未引用的索引目录记录。
5. 输出状态保持`NEEDS_REVIEW`/`NOT_ACCEPTED`，不自动验收或推进阶段。

此为合成文本/结构端到端，不运行作品目录、不生成图像/视频/音频，不声称专业语义或真实媒体质量通过。

## 4. 本轮发现并修复的I06-04问题

### 4.1 CI测试曾读取真实作品目录（重要）

旧`tests/test_n2d_cli.py::test_legacy_read_only`直接读取`ROOT/projects/san-sui-ping-yao`。虽然GitHub Actions的路径过滤不以`projects/**`触发，但测试套件在scripts/tests变更触发时仍会把真实作品内容读入CI。这违反ME07、R06及项目CI与创作隔离原则。

修复：
- 将该测试改为在`TemporaryDirectory`内创建合成legacy manifest、artifact manifest及task log。
- 断言production视图只读、阶段筛选及计数正确，并比较测试前后文件字节不变。
- 新增CI策略测试，扫描测试源码，禁止直接拼接真实`projects/`目录路径。

该问题必须修复，不能仅以workflow不监视projects目录作为隔离证明。

### 4.2 README状态自相矛盾

旧README一处已说明`compile package`支持，后文却仍称“P14 package编译未实现”。现已统一为当前main事实：P12 video、P13 audio、P14 package文字编译均已接入；README不再保留过时结论。

### 4.3 image/preview历史命令边界（文字入口误判已纠正）

R06 §3旧表将image、preview、video、audio、package并列，但项目当前目标以提示词及计划素材为主，不生成实际媒体。经对照P10/P11现有入口，明确：
- image媒体编译/生成：NOT_APPLICABLE；P10继续用template/style-library。
- preview媒体编译/生成：NOT_APPLICABLE；P11继续用storyboard/task/resource及按需文字预演提示词。
- video/audio/package：分别对应P12/P13/P14文字提示词与交付汇编。
不新增虚构媒体编译器；该边界已写入README和R06。

### 4.4 P0纳入端到端链

此前D-5用例预先手工构造项目配置，未在同一条P10–P14链中执行P0初始化。本批已将P0 CLI init纳入合成端到端测试，独立的初始化单元测试仍保留。

## 5. ME07九族/165候选的正确解释

ME07已将165项原候选映射到V01–V09九个检查族，缺失主归属0、重复主归属0。这是追踪映射完整，不代表165项都已机械执行或全部专业通过。

本轮可确认的工程执行证据来自具体测试文件、最新Actions结果及上述集成用例。需要模型/专业人员判断的空间、表演、镜头、风格、对白、声音和质量审查，仍按R03/R04/I05/I04-D既有专业审查记录处理；不能强行转成关键词测试。Q0/Q1/Q2与PASS/FAIL/UNVERIFIED/NOT_APPLICABLE及用户验收保持分离。

## 6. 明确不适用及未决范围

| 项目 | 处理 |
|---|---|
| P10实际图像生成/图像文件编译 | NOT_APPLICABLE；当前交付提示词及计划素材 |
| P11实际故事板图/预演视频生成 | NOT_APPLICABLE；当前交付文字分镜及按需预演提示词 |
| Seedance实际生成、真实素材挂载、实测时长 | 未实施，不作为当前提示词阶段验收条件 |
| P13真实配音/音频生成/听审/混音 | 未实施；文字设计与结构编译已覆盖 |
| P14实际成片及版权法律保证 | 未实施；只做引用、覆盖、状态和来源证据检查 |
| screenplay专业检查 | 统一CLI仍返回UNVERIFIED；属于P1–P9范围外/延期能力，不伪报通过 |
| 165项候选逐项自动通过 | 不适用；ME07本身要求机械与专业审查分层 |

## 7. 当前验收结论

- 资源注册完整性：通过（29任务、90资源、33路径、88/88唯一锚点）。
- 工程回归：以本PR最新GitHub Actions为准。
- CI/作品隔离：发现一处测试读取真实作品的违规点，已修复并新增防回归测试；须由最新CI确认。
- P0—P10—P14合成CLI端到端：加入P0初始化后须由最新CI确认。
- 专业内容迁移：继承R03/R04/I04-D/I05-IMPL-04既有证据；本报告不伪称重新逐字复核全部专业正文。
- 实际媒体生产：不适用。

**I06-04工程与机械收尾状态：最新CI已通过，待本批PR及用户验收。** GitHub Actions #7237：281项测试通过（unittest OK）；技能结构53 checks/0 errors；风格索引74 cards/814 slots只读验证通过。#7237用例包含P0 init至P10–P14的合成CLI链、legacy合成只读视图及禁止测试读取真实projects目录的策略检查。此结果确认本轮修复未破坏工程回归，但不等于165项专业候选全部机械通过，也不等于真实媒体生成/成片验收。


## 后续纠正
#136/#137已实现R06 §3的image/preview文字编译入口，撤销将文字入口等同媒体生成的历史判断。实际媒体生成仍不适用。CI #7294实际294项测试通过；未决边界见I06-final-acceptance-record.md。
