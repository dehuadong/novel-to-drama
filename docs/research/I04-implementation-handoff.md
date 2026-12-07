# I04 P12–P14共享注册与跨阶段接口实施交接
<!-- N2D-HANDOFF-I04 -->

## 当前实施状态（2026-12-07）

- I04-A 已合并：PR [#85](https://github.com/dehuadong/novel-to-drama/pull/85)，合并提交 `ac53602ab046a458626e5f0308b9674d5843d0855`。P12专业技能五任务、八模块及Seedance官方适配已进入main。
- 当前批次：I04-B 共享注册与跨阶段接口。
- Issue：[ #86 — I04-B：共享注册与P10–P14跨阶段接口](https://github.com/dehuadong/novel-to-drama/issues/86)。
- 分支：`implementation/i04-b-shared-registry-interfaces`。
- 本批基线：`ac53602ab046a458626e5f0308b9674d5843d0855`。
- PR：[ #87 — I04-B：共享注册与P10–P14跨阶段接口](https://github.com/dehuadong/novel-to-drama/pull/87)，当前待用户验收合并。
- 最新HEAD：`66bbb62617885af1e73ed35d0108e75f59d2189e`。
- `projects/`不得修改；不生成真实媒体；工程CI只验证技能/注册/接口。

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

## I04-B 变更文件（实际执行后更新）

预期变更仅限：
- 总控注册：`task-definitions.json`、`resource-registry.json`。
- 导航与验收：`workflow-anchors.md`、`phase-validation-spec.md`、总控 `SKILL.md`。
- P13/P14任务与模块锚点：两份现有SKILL及各自唯一reference。
- 测试：`tests/test_n2d_resources.py`。
- 交接：本文件、`P11-P12-implementation-handoff.md`。

不得提前增加I04-C编译器、项目查询器、P12校验器或作品级数据结构。

## 验收证据（本批已完成，等待用户验收）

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

I04-B经用户验收并合并后，才从最新main启动I04-C机械执行层：P12校验器、文字编译、项目查询、错误处理及必要共享接口。I04-D负责测试矩阵、专业复核、跨阶段集成和最终验收。不得跳过批次，不重做P12研究或技能迁移。
