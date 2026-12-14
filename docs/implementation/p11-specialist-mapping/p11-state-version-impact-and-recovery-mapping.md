# I01-E-02 状态事件、版本、上游影响与原任务恢复接口映射

## 1. 批次定位与范围

- 父工单：Issue #244；父批次：I01-E；子批次：I01-E-02。
- 目标：将P11世界状态事件、产物版本、显式记录引用、跨阶段影响分析、回退及原任务恢复，逐项映射到当前项目状态结构、P11/P12技能规则、n2d_project读取器和现有测试。
- 本批依赖I01-E-01已合并的产物字段/路径分层结论；不重新定义P11状态模型，也不新增状态机、事件数据库、版本服务、自动失效系统或恢复台账。
- 集成基线：`52c15ee61c366f498f61af543cb100e38edbe71e`；实施分支：`implementation/p11-i01-e02-state-impact-recovery`。
- 本批只映射现有接口及限制；不修改项目作品、production-state、artifact-manifest、project-manifest、配置、N2D-RECORD、读取器、校验器或测试。

## 2. 证据基线

| 来源 | Blob SHA | 本批核对范围 |
|---|---|---|
| `scripts/n2d_project.py` | `9ac3c4850cea10b7c1851769fc71c051953e8767` | canonical Ref解析、record版本、uses、relations、build graph、affected传播、selector保守处理及诊断 |
| `scripts/n2d_core.py` | `cc35e3e45b3b35f57803af05a10d2b3106ebe78f` | script_ref、revision、SHA-256读取及项目配置 |
| `scripts/n2d_validation.py` | `b6e7384ca30a4424c3c6bc4621d6cdca724ab9ce` | 阶段状态、产物状态、depends_on版本核验及项目内容验收边界 |
| `tests/test_n2d_build_relations.py` | `e5e922ddf358948ea51be96f6cec3070b9b7deee` | 关系角色、构建依赖、循环、selector、脚本版本变化及affected只读测试 |
| `tests/test_p10_p12_artifact_routing_acceptance.py` | `0ee6524989b23a8703714683da20ff1dce6a2c98` | P10修订回P12、P11镜头修订、P12原任务/生成段恢复及受影响引用复核 |
| `.agents/skills/storyboard-development/SKILL.md` | `1756501cdf96933968f68d820239fc4544400094` | P11 M07状态、P10/P12反馈回退、project affected和原任务恢复规则 |
| `.agents/skills/storyboard-development/references/storyboard-and-state-templates.md` | `ad9adc0037157a3bba3bf6e9bca068771c9b8199` | M07入口快照、事件、出口推导、实例/镜头/相位引用 |
| `.agents/skills/shot-prompt-design/SKILL.md` | `82017eedb41a9f589ee1182d7597479e6d671f7d` | P12回退责任、原任务上下文和恢复流程 |
| `docs/implementation/p10-p12-artifact-routing-design.md` | `5919cad0e269b5536d07251a41bf1baf3884e4c8` | 原任务恢复最小信息、显式引用和受影响范围边界 |
| `.agents/skills/ancient-text-to-drama/references/phase-validation-spec.md` | `50d4f9aa65f16a5f00a8d6a0e4fda13fc16ad0e9` | 阶段状态、上游变化后的复核原则、CI与创作核验分离 |
| `projects/san-sui-ping-yao/00-project/production-state.json` | `aec7150f45efdce8f3afb110677c439da4c70fba` | 当前项目production状态样例 |
| `projects/san-sui-ping-yao/00-project/project-manifest.json` | `dd478b2585dd3149b9319de681f55813f4d51955` | 当前项目阶段状态样例 |

## 3. 状态事件：P11唯一动态世界事实源

### 3.1 M07状态结构

P11 `N2D-P11-M07`是P11动态世界状态与分镜主数据事实源。其状态表达采用：
- 场入口快照：按需记录人物身份/造型/伤损、位置/朝向/姿态、道具实例/持有者/手位/落点、空间可变物和持续特效；
- 状态事件：镜/相位ID、实体ID、前态、可见动作/原因、后态、生效顺序、后续继承范围；
- 场出口：由入口快照和有效事件推导，不另造重复出口台账；
- 无变化不创建事件；画面外不等于离场；镜头切换不自动重置世界状态；
- P10固定资产身份/外观不复制进P11状态；P11只记录动态实例和实际变化。

状态事件字段属于P11专业内容契约。当前`n2d_project.py`不会解析或校验P11的`state_events`业务结构；通用读取器仅解析N2D-RECORD身份、kind、uses和引用版本。因此不得把M07专业模板描述成已经由project query完整验证的事件Schema。

### 3.2 与其他对象的边界

| 对象 | 负责事实 | 不等于 |
|---|---|---|
| P10资产母版/静态拓扑 | 身份、固定结构、静态外观、静态道具/VFX | P11动态状态事件 |
| P11实例/状态事件 | 当前实例、持有、位置、姿态、伤损及可见变化 | P10资产全文或P12生成段 |
| 摄影投影/camera | 摄影机可见范围、机位与画面投影 | 世界坐标或实体状态 |
| 动作相位/actions | 镜头内可见动作过程与结果 | 独立状态机或自动切镜 |
| 面板/panels | 故事板/预演画面及镜/相位映射 | 新镜头或剪辑点 |
| P12 generation_segment | 生成段、入口/出口状态引用、时间区间、模型表达 | P11镜头、状态事实或剪辑策略 |
| EDIT剪辑方案 | 切点/禁切区、组接、转场、节奏/省略 | P12生成段边界或P11面板边界 |

## 4. 版本与canonical引用

### 4.1 文件级版本

production-state中的artifact记录提供：
- `artifact_id`：文件级稳定身份；
- `path`：相对项目根的真实文件路径；
- `revision`：项目记录的版本标识；
- `kind`：文件类型（P11为`storyboard`，P12为`generation_segments`）；
- `workline`：所属制作工作线；
- 可选`shared_with`：允许共享访问的工作线列表。

`n2d_project.records()`读取已登记文件字节，计算整份文件的SHA-256，并为每条N2D-RECORD生成：
- `source_locator.artifact_id/path/line`；
- `version.revision/sha256`；
- `scope.project/workline`；
- `access.requested_workline/shared`；
- `payload`（实际JSON业务记录）。

因此revision是项目维护的版本标签，sha256是读取时按文件字节计算的内容摘要。二者同时用于识别已消费的文件版本；只改revision不改内容、只改内容不更新登记revision，都不能被视为规范完成的版本维护。

### 4.2 canonical Ref结构

现有记录引用采用canonical Ref：
- 必须有`scope.project`、`artifact_id`、`revision`；
- `scope.workline`可限定工作线；
- `record_id`可限定源文件中的N2D-RECORD；
- `sha256`用于核对实际文件内容；
- `selector`可表达字段级范围；
- `shared`用于跨工作线共享引用授权。

引用示意（结构说明，不是当前项目新增记录）：

```json
{
  "scope": {"project": "PROJECT-ID", "workline": "WORKLINE-ID"},
  "artifact_id": "P11-STORYBOARD-FILE-ID",
  "record_id": "SHOT-OR-STORYBOARD-RECORD-ID",
  "revision": "r2",
  "sha256": "SHA256-OF-WHOLE-SOURCE-FILE"
}
```

identity resolution先按项目/工作线/artifact_id/record_id解析目标，不因revision过期而丢失目标身份；随后独立比较revision/sha256并报告`STALE_REFERENCE`。这使旧版本引用仍能定位到责任源，供诊断而不是误判为“目标不存在”。

### 4.3 三类版本不可混同

| 版本字段 | 所属对象 | 含义 |
|---|---|---|
| artifact-manifest `version` | 通用产物登记 | 产物业务版本标签 |
| production-state `revision` | production文件登记 | 查询器用于源文件版本识别的修订标签 |
| N2D-RECORD引用`revision + sha256` | 被消费的源记录/文件 | 消费者声明的版本基线；sha256按整个源文件字节计算 |

artifact-manifest的`depends_on[].version`与production-state的`revision`并没有在现有代码中自动同步；不要假设修改其中一份登记会自动更新另一份。具体更新责任留E-05复核。

## 5. 引用、关系和构建依赖的实际语义

### 5.1 payload.uses

- `uses`是业务记录明确声明的上游来源/素材/事实引用；
- `records()`会检查引用能否解析，以及revision/sha256是否过期；
- `build_refs()`也会把payload.uses纳入现有影响图的显式引用边；
- 对generation_segment，除uses外还会纳入`entry_state_ref`、`exit_state_ref`、`reference_plan_ref`及reference_plan中的ref；
- 因此在当前实现中，uses不仅用于新鲜度诊断，也会参与affected的显式引用传播；这不是语义推断，而是对源稿中明示引用的遍历。

### 5.2 payload.relations

当前允许的关系角色：
- `fact_reference`；
- `build_dependency`；
- `review_baseline`；
- `narrative_continuity`。

代码仅将relations中role为`build_dependency`的`to`引用加入构建依赖图；其余三种关系可以保留为显式业务关系，但不会仅凭这些role形成当前build graph的依赖传播边。不得把所有relations都当作构建依赖。

### 5.3 artifact-manifest.depends_on

artifact-manifest的`depends_on`是通用产物登记依赖，`n2d_validation.py`会检查：
- 依赖artifact_id是否存在；
- 依赖路径是否可读取；
- 若声明版本，当前目标版本是否匹配（除明确historical外）。

它与N2D-RECORD的`uses`、payload.relations及production-state文件登记是不同层级。当前`project affected`使用production-state中可解析的N2D-RECORD引用图；不能声称它自动合并artifact-manifest.depends_on形成全项目依赖图。

### 5.4 构建图和工作线隔离

- 引用必须限定同一project；workline范围按scope.workline解析。
- 跨工作线引用必须由目标共享权限或引用`shared=true`明确授权，否则诊断`CROSS_WORKLINE_REFERENCE`。
- 显式构建依赖环会抛出`BUILD_DEPENDENCY_CYCLE`。
- 缺失目标会报告`UNRESOLVED_REFERENCE`等诊断。
- 只有源稿显式登记的引用才进入图；不会根据相似文件名、目录、语义内容或阶段顺序猜测依赖。

## 6. project affected的能力与限制

### 6.1 实际计算步骤

当前`project affected`：
1. 读取production配置及指定workline的已登记N2D-RECORD；
2. 以artifact_id定位源文件记录，可选以record_id缩小目标范围；
3. 比较调用方提供的旧revision/sha256与当前记录版本，得到直接变化记录；
4. 对script-input特殊处理：重新读取当前剧本，核对revision/sha256，并检查显式登记的剧本消费引用；
5. 建立由显式uses、generation_segment引用及relations.build_dependency构成的图；
6. 沿图反向寻找显式依赖当前变化记录的消费者；
7. 返回受影响记录及coverage/diagnostics；可选输入package时，将命中的记录映射到显式ordered_batches/covers_target_ids。

### 6.2 selector边界

- 字段级selector仅在`kind=field`且path为非空字符串数组时，才可用于证明两个字段路径不重叠。
- 变更字段路径与被消费字段路径相同、父子重叠时视为影响。
- 明确不重叠的字段路径可以排除该直接边影响。
- selector缺失、格式未知、anchor selector或无法证明不重叠时，按保守重叠处理。
- 调用方指定record_id或selector会添加`SELECTOR_SCOPE_DECLARED`诊断，说明范围由调用方选定，其他源变化未验证。

### 6.3 明确不具备的能力

- 不做自然语言/语义层面的影响推断；
- 不自动识别未登记的文件引用或遗漏的依赖；
- 不自动更新下游revision、SHA、artifact-manifest、project-manifest阶段状态或任务状态；
- 不自动把受影响产物标记为needs_revalidation；
- 不自动执行上游修订、下游恢复或重新生成；
- 不因没有返回受影响记录就证明不存在影响。

当前代码始终附加`DEPENDENCY_COVERAGE_UNVERIFIED`，detail为“Explicit dependencies only; no automatic invalidation”。因此调用者必须阅读诊断、核对实际变更和责任源，再决定是否修订/复验。

## 7. P11/P12回退与原任务恢复

### 7.1 责任路由

| 发现问题 | 返回责任源/任务 | 不应修改的内容 |
|---|---|---|
| 人物/场景/道具静态身份、外观、拓扑 | P10相应专业任务；P11暂停并记录缺失对象 | 不在P11/P12另造静态资产母版 |
| P11空间/站位/表演 | P11 T02及BLOCK/ACT | 不由P12自行修补世界空间/角色表演事实 |
| P11摄影/动作/术法镜头 | P11 T03及CAM/REAL/MARTIAL/FANTASY/ACT按问题路由 | 不将模型提示词语法问题误回P11 |
| P11逐镜主稿/状态事件/镜头映射 | P11 T04/M07责任源 | 不新建平行状态台账 |
| P12生成段拆分/时长分配/模型提示词表达 | 留在原P12任务 | 不因此改写P11剪辑点、动作机制或世界状态 |
| P12发现上游导演问题 | 返回P11对应任务，修订后恢复原P12任务 | 不重做已完成且未受影响的生成段 |
| P12发现P10静态资产问题 | 返回P10对应任务，修订后恢复原P12任务 | 不在P12复制替代生图提示词 |

### 7.2 恢复上下文的既有落点

P11/P12现有技能要求把恢复信息放入现有任务交接/当前工作记录；不新增通用挂起状态机或历史台账。最小上下文应能定位：
- 原任务完整ID/任务锚点；
- 工作线、集号/范围；
- 原文件真实路径；
- 原记录ID（如shot/segment）及精确镜头/相位/生成段位置；
- 已完成边界；
- 待解决问题、责任事实源及对应上游任务；
- 返回后继续的明确条件。

production-state当前可承载的字段包括`current_task`、`workline`、`range`、`open_questions`和文件级artifacts。P10—P12隔离验收测试将一个JSON序列化的恢复上下文字符串放入`open_questions`，并核对current_task/path/record/return condition；这是现有测试展示的最小落点样例，不是读取器已强制校验的正式恢复对象Schema。若现有具体项目采用P12当前任务交接记录作为落点，应沿用实际记录，不复制到第二份状态文件。

### 7.3 恢复步骤与版本引用

1. 暂停原任务，保存上述最小上下文。
2. 根据问题事实源调用完整上游任务及适用专业模块。
3. 上游修订写回其固定归档源文件；更新该源文件在production-state中的revision登记。
4. 重新读取源文件并取得当前revision/sha256，核对canonical uses中的源文件/记录ID引用；不要只更新消费者引用而不确认上游内容。
5. 调用project affected，审阅受影响记录及所有覆盖未验证/引用错误/过期诊断。
6. 只修订已确认受影响的下游内容；更新其源稿及production-state登记；如artifact-manifest也登记同一产物，按现有项目流程维护对应版本/状态，不假设自动同步。
7. 返回原任务记录的文件与精确record/shot/segment位置，继续原范围并复验；完成后清除/关闭原阻塞信息，保留current_task实际指向的任务。
8. 交付时说明上游变化、影响诊断、实际复验范围和原任务恢复位置。

## 8. 项目阶段状态与受影响状态的区分

| 状态/结果 | 所属文件/接口 | 含义 | 不代表 |
|---|---|---|---|
| `phases.P11.status` | project-manifest.json | P11阶段生命周期状态 | production-state.current_phase或某一条artifact revision |
| `auto_validation_status` | project-manifest.json | 实际手动执行项目辅助核验的结果 | 内容审查通过 |
| `content_review_status` | project-manifest.json | 专业内容审查状态 | CI或机械检查通过 |
| artifact `status` | artifact-manifest.json | 单项产物生命周期 | 阶段整体accepted |
| production-state `status/current_phase/current_task` | production-state.json | 当前production工作状态/工作位置 | 所有项目阶段统一状态 |
| `STALE_REFERENCE` | project query诊断 | 被消费源文件revision/sha256不匹配 | 已自动修复或自动失效 |
| `project affected` records | affected结果 | 基于显式引用发现的可能受影响记录 | 全语义影响清单 |
| `DEPENDENCY_COVERAGE_UNVERIFIED` | affected诊断 | 只分析显式依赖，覆盖范围未被证明完整 | 可以忽略的普通提示 |
| `needs_revalidation` | 阶段/产物允许状态 | 由实际项目流程决定的待复验状态 | project affected自动写回结果 |

phase-validation-spec要求上游内容变化时标记受影响下游成果待复核，但当前affected函数只返回诊断和记录，不负责修改manifest/state。由执行者结合实际内容审查和用户授权维护项目状态。

## 9. 正反测试证据映射

| 测试 | 断言 | 对E-02的意义 |
|---|---|---|
| `test_only_build_edges_propagate` | relations中fact_reference/review_baseline不进入build graph；build_dependency进入 | 关系角色不能一概视为构建依赖 |
| `test_build_cycle_rejected` | 显式build依赖环被拒绝 | 依赖图循环检查存在 |
| `test_missing_build_target_reported` | 缺失目标产生UNRESOLVED_REFERENCE | 不默默推断或补造目标 |
| `test_selector_overlap_conservative` | 明确不重叠字段可排除；未知selector保守重叠 | 字段级影响不是任意文本推断 |
| `test_script_consumed_versions_propagate` | 剧本revision/SHA变化传播到显式消费者及其构建依赖 | 上游剧本版本基线参与影响分析 |
| `test_script_impact_unverified_and_same_revision_changed_content` | 同revision但SHA变化仍被识别；缺少SHA/依赖登记/源文件不可读时给诊断 | revision不能单独代表内容一致 |
| `test_script_affected_cli_read_only` | affected运行前后配置、状态和源文件字节不变 | 影响查询只读，不自动写回 |
| P10—P12隔离验收 | P10道具修订影响P11 storyboard/P12 segment；P11镜头修订影响P12 segment；P12恢复原T03/SEG-001 | 回退/恢复路径已有可复用样例；不代表真实作品已执行 |

## 10. 缺口与后续责任

| 未决/限制 | 责任批次 | 处理要求 |
|---|---|---|
| artifact-manifest.version与production-state.revision是否由同一既有写入流程维护 | I01-E-05 | 追查真实调用者/更新路径；不假设自动同步 |
| production-state.open_questions中恢复上下文的实际格式及项目级落点 | I01-E-05 | 对照现有P12任务交接/状态读写，明确最小落点；不新增恢复Schema |
| P11 state_events业务字段是否存在任何机械消费/校验 | I01-E-05 | 区分模板语义和真实解析字段；不新增状态校验器 |
| N2D-RECORD uses与relations.build_dependency共同构图的精确边界 | I01-E-06 | 结合E-03注册/资源依赖映射交叉验收，避免把所有事实关系混同 |
| 受影响后状态更新/用户授权/内容复验的责任归属 | I01-E-05/E-06 | 维护现有阶段状态与用户确认边界，不由affected自动变更 |
| 多工作线共享引用的shared_with与Ref.shared一致性 | I01-E-06 | 核对工作线隔离和共享授权正反例 |

## 11. 本批结论与非目标

### 已完成映射

1. P11动态世界状态以M07为唯一事实源；状态事件、镜头/相位、面板、摄影投影、P12生成段保持不同对象边界。
2. production-state文件revision与读取时整份文件SHA-256共同构成实际源版本；canonical Ref显式携带scope、artifact_id、revision、可选record_id、sha256等。
3. payload.uses、generation_segment专用引用及relations.build_dependency进入现有显式影响图；其他relation role不自动成为build graph边。
4. project affected只沿显式引用分析，提供诊断和可能受影响记录；不做语义推断、不自动失效、不自动修改状态/版本/文件。
5. P10/P11上游回退与P12原任务恢复沿用现有production-state/任务交接上下文；不新增通用挂起状态机。
6. 现有测试已覆盖显式依赖传播、循环、selector保守边界、script版本/SHA变化、affected只读以及P10/P11回退后恢复原P12任务的隔离样例。

### 本批非目标

- 不修改M07状态模板或新增P11状态事件Schema。
- 不修改project-manifest、artifact-manifest、production-state、production-config或真实项目作品。
- 不修改n2d_project.py、n2d_core.py、n2d_validation.py及任何测试。
- 不新增自动依赖推断、自动失效、自动回退、恢复状态机、事件数据库或第二份任务台账。
- 不把project affected输出当成内容审查或用户验收。

**结论：I01-E-02完成状态事件、版本、上游影响与原任务恢复接口映射。本结论仅限映射交付，不代表实际项目状态更新、回退操作或运行时机械接线已经实施。**
