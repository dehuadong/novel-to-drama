# I04 P12–P14共享注册与跨阶段接口实施交接
<!-- N2D-HANDOFF-I04 -->

## 当前实施状态（2026-12-07）

- I04-A 已合并：PR [#85](https://github.com/dehuadong/novel-to-drama/pull/85)，合并提交 `ac53602ab046a458626e5f0308b9674d5843d0855`。
- I04-B 已验收并合并：PR [#87](https://github.com/dehuadong/novel-to-drama/pull/87)，合并提交 `02c34ce61c2144c18a22cea69ebe887dfa1e0e5c`；Issue #86 已关闭。
- 当前批次：I04-C P12机械执行层。
- Issue：[ #88 — I04-C：P12生成段校验、七段式文字编译与查询接口](https://github.com/dehuadong/novel-to-drama/issues/88)。
- 分支：`implementation/i04-c-p12-mechanical-execution`。
- PR：[ #89 — I04-C：P12生成段校验与七段式文字编译](https://github.com/dehuadong/novel-to-drama/pull/89)，Ready for review，等待用户验收合并。
- PR基线：`02c34ce61c2144c18a22cea69ebe887dfa1e0e5c`；最新HEAD：`ed2cb9ca5a9c3f28a50d7186b0f5e622e9dbba5b`。
- 代码提交Actions run：`47748825569` success；205 tests OK；53 skill checks/0 errors；74 style cards/814 slots。交接同步后的PR run `47748988601`正在验证，最终状态以PR最新检查为准。
- PR changed files 9项（含两份交接文档），`projects/`为0；未生成真实媒体。
- I04-C合并后进入I04-D：完整测试矩阵、跨阶段集成、专业复核与最终验收。不得提前启动I05/P13/P14机械实施。

## 必读依据

1. 根目录 `AGENTS.md`，尤其§2、§4、§6。
2. `docs/research/R06-integrated-implementation-plan.md`：I04批次、任务/资源注册、跨阶段接口和测试矩阵。
3. `docs/research/P12-module-implementation-design.md`（R04）及 `docs/research/P12-video-prompt-design-research.md` 全文。
4. `docs/research/P11-P12-existing-skill-gap-matrix.md`（R02）。
5. `docs/research/ME05-p10-p14-mechanical-design.md`：C01/C02/D/E。
6. `docs/research/I02-implementation-handoff.md`、`docs/research/I03-implementation-handoff.md`。
7. 当前正式注册与实现：`.agents/skills/ancient-text-to-drama/references/task-definitions.json`、`resource-registry.json`、`workflow-anchors.md`、`phase-validation-spec.md`、`scripts/n2d_resources.py`、`tests/test_n2d_resources.py`。
8. P10/P11/P12/P13/P14正式技能及各自唯一专业资源文件。

交接摘要不能替代上述研究正文。P12已验收专业成果不重新研究；本批只建立可定位、可调用、可追踪的注册和接口。

## I04-A 已完成并冻结的边界

- P12：`N2D-P12-T01`—`N2D-P12-T05`，`N2D-P12-M01`—`N2D-P12-M08`，适配锚点 `N2D-P12-ADAPTER-SEEDANCE25`。
- P12七段式唯一正文在 `N2D-P12-M05`；P12质量审查唯一源在 `N2D-P12-M08`。
- 模型适配只以Seedance官方发布资料为依据。25–30秒是可选创作建议，不是硬下限；不将其他视频平台入口限制纳入技能。
- 计划素材占位正常，不要求真实媒体生成/挂载。
- I04-A工程与专业验收通过；151 tests、53 skill checks/0 errors、74 style cards/814 slots。

## I04-B 正式注册目标

### 任务注册

| 阶段 | 正式任务 | 依赖关系 |
|---|---|---|
| P12 | N2D-P12-T01—N2D-P12-T05 | N2D-P12-T01依赖N2D-P11-T05；其后按任务实际先后依赖 |
| P13 | N2D-P13-T01—N2D-P13-T04 | N2D-P13-T01依赖N2D-P12-T05；其后按任务实际先后依赖 |
| P14 | N2D-P14-T01—N2D-P14-T05 | N2D-P14-T01依赖N2D-P13-T04；N2D-P14-T04显式复用N2D-P12-M08 |

任务依赖只表示执行前置；事实引用、素材使用和连续性关系不得误写成构建依赖。

### 模块及唯一专业资源

| 阶段 | 正式模块 | 唯一资源 |
|---|---|---|
| P12 | N2D-P12-M01—N2D-P12-M08 | shot-prompt-design/references对应八份专业资源 |
| P12适配 | N2D-P12-ADAPTER-SEEDANCE25 | seedance-25-text-video-prompts.md |
| P13 | N2D-P13-M01—N2D-P13-M04 | audio-editing-design/references/voice-sound-music-editing.md |
| P14 | N2D-P14-M01—N2D-P14-M05 | ai-production-prompt-development/references/prompt-assembly-and-review.md |

### 跨阶段单源接口

- P10资产身份、版本、素材计划及实际挂载状态：`N2D-P10-M07`。
- P11世界状态、状态事件及镜头投影：`N2D-P11-M07`。
- P12生成段/视频正文/段内声画：`N2D-P12-M02`、`N2D-P12-M05`、`N2D-P12-M07`。
- P12唯一质量规则：`N2D-P12-M08`；P14复用，不复制。
- P13只维护独立后期配音、声音、音乐和跨段剪辑；不重写P12原对白及生成内声画事实。
- P14负责覆盖、连续性、引用展开、终审和交付；不建立第二份资产库、状态账或质量控制器。

所有跨阶段引用必须使用完整 `N2D-Pxx-Txx` / `N2D-Pxx-Mxx` 标识；机械资源ID（如 `n2d-p12-m08`）与专业锚点（如 `N2D-P12-M08`）不可互换。

## I04-C 当前实现范围与验收记录

### 已实现

- `scripts/n2d_video.py`：P12生成段结构校验，覆盖显式shot/phase映射、source/segment/edit时间域、半开毫秒区间、段顺序、时间缺口/重叠、入口/出口状态引用、参考计划、角色职责、局部token及计划/实际挂载边界。
- `scripts/n2d_compile.py`：共享文字编译分发入口；当前仅启用P12 video，其他媒体类型明确返回UNSUPPORTED_COMPILE_KIND，留待后续批次。
- 七段式正文编译：严格按N2D-P12-M05七节顺序；管理头不进入正文；原对白/括号气口保留；局部token与reference_bindings精确对应；输出semantic_status=NEEDS_REVIEW、media_readiness=NOT_APPLICABLE。
- `scripts/n2d_project.py`：复用P0显式配置、workline scope及Markdown锚点+JSON围栏，只读查询generation_segment/reference_plan，不新建项目总账。
- `scripts/n2d.py`：新增`compile video`及`video-check`；支持stdin、JSON/纯正文输出、显式输出路径、源版本复核及临时文件替换；project查询支持`--project`配置路径别名。
- `scripts/n2d_core.py`：严格JSON拒绝重复键、NaN/Inf及布尔schema_version伪装整数。
- 测试：`tests/test_n2d_video.py`、`tests/test_n2d_core.py`。
- 交接：`docs/research/I04-implementation-handoff.md`、`docs/research/P11-P12-implementation-handoff.md`。

### 明确边界

- 只验证明确结构与引用，不替代模型专业判断，不自动改写剧本、镜头或对白。
- 不按固定时长切镜、不设视频时长硬上限、不强制首尾帧；未知时长保留为UNVERIFIED/PARTIAL，不伪造数值。
- 计划素材占位合法，不检查真实媒体文件、上传、挂载或生成效果。
- P12唯一质量规则仍为N2D-P12-M08；本批不复制质量门。
- P13声音编译、P14交付汇编及多媒体包编译留待后续批次。

### 工程验收

- 最新PR Actions run `47748825569`：205 tests OK。
- 技能结构检查：53 checks / 0 errors。
- 风格库只读核验：74 cards / 814 slots。
- PR变更9项：`scripts/n2d.py`、`scripts/n2d_compile.py`、`scripts/n2d_core.py`、`scripts/n2d_project.py`、`scripts/n2d_video.py`、`tests/test_n2d_core.py`、`tests/test_n2d_video.py`、`docs/research/I04-implementation-handoff.md`、`docs/research/P11-P12-implementation-handoff.md`。
- `projects/`变更0项；不读取真实作品作为CI输入；不生成真实媒体。
- 人工代码审查已检查七段式顺序、任务边界、项目查询scope、诊断状态、计划素材和Seedance唯一模型依据；工程测试不代表专业语义验收或真实生成验收。

## I04-A/I04-B验收证据（已完成）

- 任务定义与资源注册JSON解析、ID唯一、依赖闭合。
- P12五任务、八模块、独立Seedance适配资源均可提取。
- P13四任务/四模块、P14五任务/五模块均可提取。
- P14终审任务调用P12唯一质量模块；P13不复制P12原对白/声音事实。
- P10/P11原注册和现有测试不回退。
- CI验证技能/注册/接口；专业接口人工审查与用户验收单独记录。
- PR #87 changed files为12项，`projects/`为0。
- 最终Actions：PR run `47744040746` success；160 tests OK；技能结构53 checks/0 errors；P10风格库74 cards/814 slots OK。
- 注册读回：任务定义29项（P0/P10/P11既有15项保持不变，新增P12/P13/P14共14项）；资源注册90项（原55项保持不变，新增35项）。新增35项资源锚点逐一核验唯一且可提取；全部任务资源引用闭合。
- 路由复核：P12五任务/八模块；P13四任务/四模块；P14五任务/五模块；P12预演模块按需条件调用；P14终审显式复用N2D-P12-M08。

## 后续入口

I04-C经用户验收并合并后，从最新main启动I04-D：按R06 §5及ME07完成全测试矩阵追踪、端到端集成、跨阶段接口复核、P12专业迁移人工审查及最终验收。I04-D不重做P12专业研究，不扩展真实媒体生成。
