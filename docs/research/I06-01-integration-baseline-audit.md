# I06-01：R06集成验收基线盘点与契约差异

<!-- N2D-I06-01-INTEGRATION-BASELINE-AUDIT -->

## 1. 依据与范围

本轮依据：
- `docs/research/R06-integrated-implementation-plan.md` §1、§2、§3、§5、§6、§7。
- `docs/research/R06-A-project-initialization-design.md`，尤其P0公共初始化、production外部剧本入口、部分隔离和I06端到端要求。
- 当前main上的总控技能、任务定义、资源注册、工作流导航、统一CLI、P10/P11/P12实现及既有测试。

I06目标是验证既有实现是否能协同工作，不重建P10—P14架构，不重做专业研究，不迁移/修改真实作品。I06开发测试使用临时项目和合成夹具；不得把CI、机械结构检查、专业审查和用户验收混为一体。

本报告是基线盘点，不声称已运行Python测试或GitHub Actions。远程仓库文件核对不等于本地测试执行。

## 2. 当前仓库基线

### 2.1 任务与资源

main当前：
- 任务定义29项，覆盖P0、P10、P11、P12、P13、P14。
- 资源注册90项。
- 任务定义已包含P12-T01—T05、P13-T01—T04、P14-T01—T05；I05之后不能再沿用旧README“P12—P14仍未注册”的陈述。
- P13任务资源已分别引用声音基准、逐句配音、声音/音乐、剪辑模块；P14任务资源已分别引用覆盖、连续性、提示词展开、终审和交付模块。
- I05已修正workflow-anchors中的P11导航范围为N2D-P11-M07—N2D-P11-M09。

### 2.2 已存在的开发模块

| 能力 | 当前实现 | 证据/边界 |
|---|---|---|
| P0初始化/配置 | `n2d_core.py`、`n2d.py init/config` | 有dry-run、显式apply、增量extend、路径保护；按R06-A使用显式配置路径 |
| 任务/资源提取 | `n2d_resources.py`、CLI task/resource | 按注册表解析任务依赖、资源依赖、条件资源和完整锚点 |
| P10模板 | `n2d_templates.py`、CLI template | 九模板槽位编译；风格库由P10 style_library.py提供查询/提取 |
| 项目记录查询 | `n2d_project.py`、CLI project | 显式config/workline，按scope查询、context和affected |
| P11结构核验 | `n2d_storyboard.py`、CLI storyboard validate/apply-events | 可核验分镜结构和原子状态事件；不替代专业审查 |
| P12生成段核验/编译 | `n2d_video.py`、`n2d_compile.py`、CLI video-check/compile video | 七段式唯一编译；可关联P10资产及P11分镜来源 |
| 旧项目只读兼容 | CLI legacy | 显式项目路径/清单/工作线归属，不自动迁移 |
| 旧脚本入口 | validate_project.py、validate_artifacts.py、validate_skills.py | 保留旧命令兼容 |

### 2.3 已有测试

仓库已有：
- `test_n2d_core.py`、`test_n2d_initialization.py`、`test_n2d_resources.py`、`test_n2d_cli.py`。
- `test_n2d_assets.py`、`test_style_library.py`、`test_n2d_storyboard.py`、`test_n2d_video.py`。
- `test_n2d_p12_integration.py`：现有P10资产→P11分镜→P12生成段的项目记录/版本/工作线/素材计划集成测试，并包含video-check CLI子进程用例。
- `test_ci_scope_policy.py`、`test_production_prompt_contract.py`及相关技能/引用测试。

当前未发现R06命名的`tests/test_n2d_integration.py`。已有`test_n2d_p12_integration.py`不是P10—P14全链路端到端测试，不能替代I06目标。

## 3. 对照R06 §3命令契约：已实现与缺口

R06 §3列出的统一编译命令为`compile image|preview|video|audio|package`。当前`scripts/n2d.py`只注册`compile video`，`scripts/n2d_compile.py`的`compile_prompt`也只分派video，其余类型返回`UNSUPPORTED_COMPILE_KIND`。

| R06能力/命令 | 当前状态 | I06处理 |
|---|---|---|
| `compile image` | 未实现为统一compile子命令；P10已有template编译及style库能力 | 先核定R06中image与现有P10模板/风格编译的实际边界，再决定最小复用接线 |
| `compile preview` | 未实现为统一compile子命令；P11有storyboard validate和面板/白模专业模板 | 不假设预演媒体生成；仅核对文字预演/故事板交付是否需要统一编译入口 |
| `compile video` | 已实现 | 纳入端到端回归，保护唯一七段式 |
| `compile audio` | 未实现 | 核对P13正式模块、现有任务/产物结构，提出最小文字声音方案编译接口；不生成音频、不建立第二声音事实源 |
| `compile package` | 未实现 | 核对P14唯一源引用与交付职责，提出最小提示词包汇编接口；不复制上游正文 |
| task/resource | 已实现 | 验证29任务、90资源的完整覆盖与依赖 |
| project query/context/affected | 已实现 | 验证scope、workline、revision、record_id及来源变化影响 |
| init/config/legacy | 已实现 | 验证R06-A 16项初始化边界与旧项目只读兼容 |

这属于R06明示接口与现状之间的真实差异，不能仅通过修改README将其标记为完成。反过来，也不能在未核对P10/P11/P13/P14专业交付源前直接新增并行编译器。I06-02必须先把ME05-D1的声音对象、ME05-D2的派生交付视图及ME05-E的Ref/Relation/时间域/单源规则映射到当前共享记录模型，再决定最小字段和编译器边界。

### 3.2 P13/P14项目记录模型尚未接线

对照`docs/research/ME05-p10-p14-mechanical-design.md`的ME05-D1/D2及ME05-E：
- P13候选对象明确为`voice_profile`、`utterance`、`sound_event`、`edit_link`；P12已生成声音事件由P12维护，P13只引用并补充独立后期事实。
- P14交付视图应由获准范围、P10—P13必要产物、覆盖映射、批次、审查证据及源版本派生；优先扩展现有artifact-manifest必要字段或形成只读派生视图，不另建重复delivery ledger。
- 当前`n2d_project.records()`只解析`asset`、`variant`、`image_target`、`storyboard`、`generation_segment`、`reference_plan`；`project query`也只允许这些记录类型及少量资产视图。P13声音对象没有进入共享项目记录查询，P14交付覆盖/汇编视图也没有现成实现。
- 当前`records()`仅对通用`uses`引用做身份/版本解析；ME05-E要求的`source_locator`、`source_spans`、声音区间、生成内/后期职责、跨镜同句不重复、edit_link及P14覆盖/批次/审查证据还没有形成端到端检查链。不能仅把四个kind加入白名单就宣称ME05-D已完成。

因此I06-02必须先按ME05-D/E和现有P13/P14唯一源稿核准最小记录/汇编契约，再扩展共享解析与查询；不能把Cue Sheet直接复制成独立台账，也不能把P14交付清单变成第二份可编辑manifest。

### 3.1 README陈述过期

`scripts/README.md`当前同时声称：
- P12—P14任务/模块已登记；
- 当前任务注册只包括P0、P10、P11，P12—P14仍按后续批次注册。

后一句与当前29项任务定义不一致，应在I06相应实现批次一并纠正。

README还明确记录P13音频编译及P14交付汇编尚未实现；这与R06 §3的完整编译命令目标一致地暴露了I06剩余工作。

## 4. R06端到端要求映射

| 链路/规则 | 当前已有基础 | I06需要补充验证 |
|---|---|---|
| P0→production | 显式配置、外部剧本只读输入、独立part | 临时项目真实CLI子进程初始化；无P9/固定00-project依赖；配置文件名/路径任意 |
| P10资产与风格 | 风格库查询/提取、九模板编译、资产项目记录 | 计划图占位、风格版本、资产ID/revision/record_id及实际project scope |
| P11分镜 | 分镜结构、镜头/相位/状态、面板引用 | 从P10引用继承到P11，保留状态事件和工作线隔离 |
| P12生成段 | 七段式编译、素材计划、来源版本核对 | 从P11镜头/状态和P10资产接线；执行稿七段顺序与计划占位 |
| P13声音 | 正式专业技能、任务定义、声音/Cue模块 | `n2d_project.records()`未接受voice_profile/utterance/sound_event/edit_link；需按ME05-D1/E补共享记录与compile-audio文字编译接口，不生成音频 |
| P14交付 | 正式专业技能、任务定义、引用式终审模块 | 当前无覆盖/批次/审查证据的派生交付视图和compile-package；按ME05-D2/E复用现有manifest，不新增重复台账 |
| 旧接口 | legacy只读视图、旧脚本help入口 | 旧CLI参数、旧项目只读视图及P0—P9兼容回归 |
| CI隔离 | 专门CI scope policy测试 | 全链路测试不得读取真实作品目录、生成媒体或由作品目录触发Actions |

## 5. R06 §6合成用例保护

I06必须采用R06已有的完整七段式茶室合成用例，不另造测试场景：
- 真人写实9:16、6秒、茶室、甲、素瓷杯。
- P10计划引用：@图1人物、@图2空间；只做文字计划占位，不要求真实图像。
- 原创测试对白：“请坐。”
- 0–3秒中景放杯；3–6秒同轴近景抬眼说话。
- 杯底接触木桌时的同步轻响；持续轻微室内环境声；无配乐。
- 七段式七个固定标题与顺序必须完整；对白只出现一次；同步杯声不得在音效栏重复；不虚构真实素材挂载。

反例必须覆盖：缺七段、未定义的@图10、重复对白、把并行杯声时长串行累加、强制要求真实参考图、引用错误版本、跨工作线读取。

## 6. 当前I06差异矩阵

| ID | 差异/风险 | 严重性 | 归属批次 | 处理原则 |
|---|---|---|---|---|
| I06-G01 | 缺少`tests/test_n2d_integration.py`全链路真实CLI子进程测试 | 高 | I06-03 | 新增合成夹具端到端测试 |
| I06-G02 | 统一compile仅支持video，缺image/preview/audio/package接口 | 高 | I06-02 | 对照R06与现有唯一专业源，最小实现/显式不适用；不得静默假支持 |
| I06-G03 | `n2d_project.records()`未接入P13 voice_profile/utterance/sound_event/edit_link；P14缺少覆盖/批次/审查证据派生视图 | 高 | I06-02/03 | 按ME05-D/E扩展共享记录与派生视图，不新增重复事实源 |
| I06-G04 | README任务注册说明与当前29项任务不一致 | 中 | I06-02 | 同批纠正文档，不把文档修订当作功能实现 |
| I06-G05 | 全资源路径/锚点/任务引用须作为集成追踪覆盖而不只检查P11—P14 | 高 | I06-03/04 | 复用资源解析器和注册表，生成完整覆盖断言 |
| I06-G06 | 旧CLI、legacy只读视图、P0配置隔离需在真实子进程中回归 | 高 | I06-03/04 | 使用临时项目和只读合成旧清单，不访问真实作品 |
| I06-G07 | P13 Cue/声音状态与P14包状态不能误报为实际音频/听审/授权 | 高 | I06-03/04 | 只验证文本方案及planned/estimated/actual/verified分离 |

## 7. I06实施批次建议（遵守R06，不另建架构）

1. **I06-02：共享编译与声音/交付接口最小补齐。** 先核验image/preview是否由现有P10/P11接口承接；优先实现R06明示且当前缺失的P13 audio文本编译和P14 package汇编。若某类媒体输出不属于项目文本提示词目标，明确标记NOT_APPLICABLE，不虚构媒体编译能力。
2. **I06-03：真实CLI端到端集成测试。** 新增`tests/test_n2d_integration.py`，用subprocess、临时配置和R06 §6合成夹具串起P0/P10/P11/P12/P13/P14；验证引用、scope、版本、状态及输出。
3. **I06-04：全量回归与最终验收。** 实际运行所有开发测试，检查全资源追踪、旧接口、CI隔离、文档一致性和未决项，形成I06最终报告。

I06-02的接口字段必须以现有P10/P11/P12/P13/P14源文件及ME05数据契约为准，不得凭空新增重复台账。I06-03测试必须调用真实CLI进程，不可只调用Python内部函数伪装端到端。

## 8. I06-01结论

I06具备可复用的P0初始化、P10模板/风格、P11结构、P12七段式编译、资源注册、任务解析、项目scope/依赖和legacy只读基础；I05已经完成的专业技能与跨阶段声音职责均保留。

但当前尚不能宣称R06全链路已集成通过。最明确的缺口是：统一编译器只有video分支、缺少P13 audio和P14 package编译接线，且尚无覆盖P10—P14的真实CLI子进程集成测试。P10 image/P11 preview的命令归属需要先依据现有专业输出核准，不能把“未实现统一命令”误判成必须生成图像/视频。

**I06-01状态：基线盘点完成；已确认P13/P14记录/汇编接线缺口，I06集成尚未通过。** 下一批按I06-02最小补齐共享接口，再开展I06-03端到端测试；每批独立PR、实际运行开发测试并等待用户验收，不自动合并。
