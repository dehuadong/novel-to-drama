# N2D-P11-PROFESSIONAL-REVIEW-CONTRACT｜P11跨专业审查协作契约


- 责任协调方：`storyboard-development` N2D-P11-M09。
- 适用消费者：ACT、CAM、BLOCK、EDIT、REAL、MARTIAL、FANTASY、DIR专业审查/诊改任务，以及`storyboard-development`整场跨专业审查。
- 阶段接口：`shot-prompt-design` N2D-P12-M08、`ai-production-prompt-development`跨阶段交付审查按各自阶段职责引用本契约。
- 唯一用途：规定审查对象、证据引用、判据归属、问题交接、修订授权、影响分析和原任务复验的协作方式。
- 本契约不是专业审查清单、统一评分器、审查状态机或新的事实/问题数据库。

## 1. 触发与必读

以下任一情况发生时，必须完整读取本契约：

- 两个或以上专业责任方共同审查同一交付，或审查发现需要跨专业转交的问题；
- `storyboard-development` N2D-P11-M09汇总整场审查结论、分配问题责任或协调返工；
- 需要确认某项修改是否获准、应写回哪个责任源；
- 需要分析某项修改对镜头、相位、状态事件、下游任务或派生产物的影响；
- 修订完成后，需要恢复原专业任务并确定复验范围；
- `shot-prompt-design`/`ai-production-prompt-development`审查发现 专业事实问题，需要将问题交回 `storyboard-development` 或对应横向专业责任方。

单一专业内部设计、诊断、审查仍必须读取该专业包自己的完整方法和审查模块；本契约不能替代它们。`storyboard-development`整场审查还必须读取`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M09`现有审查方法。不得以本契约代替任何专业判据。

遇到独立审查、授权返修、暂停或复验时，必须执行 `storyboard-director/references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT` 的当前实例及返回规则；只读审查不得通过状态接口绕过专业源写入权限。

## 2. 审查对象与版本定位

每项问题/结论必须能够定位到实际被审查对象，不另建审查对象注册表。使用仓库和项目已有身份、版本及依赖机制。

| 必要信息 | 记录要求 |
|---|---|
| 对象身份 | 项目/工作线、对象类别、稳定ID及真实源文件路径；对象可能是剧本、资产、场/节拍/镜头/相位、状态事件、专业设计、生成段、提示词或交付包 |
| 对象版本 | 被审查对象实际revision；直接消费剧本时，引用实际消费的剧本revision与SHA-256；资产/风格/状态等上游事实引用其实际版本 |
| 精确位置 | 场/节拍/镜/相位/状态事件/提示词段/交付目标ID，或文件中的章节/行范围；不能只写“整集”“动作有问题”等无法复核的笼统定位 |
| 上下游关系 | 仅引用已存在且已验证的artifact revision、build_dependency及项目既有引用；标明上游来源和下游消费者 |
| 审查范围 | 明确本次实际覆盖的对象和部分，以及未覆盖/无法验证的部分；不得将抽样或局部检查表述为全量审查 |

对象revision发生变化时，旧结论只适用于旧版本。不得因查询、其他批次更新或下游重新编译而刷新旧产物的消费基线；只有实际复核/修订该产物后才更新其消费引用。剧本变更按`storyboard-development`既有script-input revision/SHA-256与CHANGE.json、project affected流程追踪影响。

## 3. 事实与证据引用

审查意见必须区分“事实是什么”与“审查者如何知道”。不得把推断、建议或尚未验证的假设写成已确认事实。

| 证据类型 | 可接受的引用 | 使用限制 |
|---|---|---|
| 剧本事实 | 正式剧本文件、revision/SHA-256、回次/集/场/段落定位 | 人物、关系、对白、事件顺序、行动和结果以获准剧本为准；剧本缺口不得由审查者补写 |
| 静态资产/风格事实 | `visual-asset-prompt-design`资产ID、真实源路径、revision及相关字段/段落 | 不以`storyboard-development`推断覆盖`visual-asset-prompt-design`人物外观、场景固定拓扑、道具身份或已锁定风格 |
| 动态世界状态 | `storyboard-development` N2D-P11-M07场入口、TPL-STATE事件ID/前态—后态及源稿revision | N2D-P11-M07是动态世界状态唯一事实源；摄影投影、提示词文本或审查报告不另建状态事实 |
| 导演/专业设计事实 | `storyboard-development` N2D-P11-M01节拍/导演决定、对应专业包产物及版本 | 区分已批准决定与待讨论提议；专业表达建议未获责任方/用户确认前不是正式事实 |
| 文本直接证据 | 精确文件路径、revision、章节/行或对象ID | 只能证明文本中确实写了什么，不能证明真实媒体按文本生成 |
| 真实媒体证据 | 实际存在的图像/视频/音频文件、版本/时间位置及实际检查记录 | 只有确实取得并检查媒体，才可声称图像/运动/声音效果已验证；无媒体时不得虚构截图、抽帧、听审或成片时间码 |
| 推断/假设 | 明确标记为推断、候选原因或待验证假设，并说明依据 | 不可作为上游事实、缺陷根因或写回依据；需由责任方核实 |

证据引用至少应让另一位执行者能找到同一来源并复核。若源文件、revision、素材或依赖无法取得，结论应明确标为未验证/待补证，不得以“看起来合理”替代证据。

## 4. 专业判据所有权与审查分层

### 4.1 判据所有权

| 责任方 | 审查对象与判据所有权 | 典型问题回退 |
|---|---|---|
| `storyboard-development` N2D-P11-M09 | `storyboard-development`整场内容审查的协调、范围汇总、跨专业问题排序与交接；沿用现有N2D-P11-M09九项审查内容 | 不取代专业判据，不越权修改专业事实 |
| ACT | 人物意图的可见表演、身体事务、对白/听戏/反应、情绪与触发条件下的FACS；审查读取`acting-performance-design/references/templates-and-review.md#N2D-P11-ACT-M06`及问题对应`acting-performance-design/references/core.md#N2D-P11-ACT-M01`—`acting-performance-design/references/facs-and-micro-expression.md#N2D-P11-ACT-M05` | 表演/行为/反应问题回ACT责任源；剪辑增删镜头建议交导演/EDIT |
| CAM | 景别、摄影几何、机位可达性、光学、运镜、构图、光影、摄影连续性；审查读取`cinematography-design/references/templates-and-review.md#N2D-P11-CAM-M07`及问题对应`cinematography-design/references/camera-core.md#N2D-P11-CAM-M01`—`cinematography-design/references/lighting-color-and-texture.md#N2D-P11-CAM-M06` | 摄影问题回CAM；人物世界位置回BLOCK；剪辑切点回EDIT/`storyboard-development`导演 |
| BLOCK | 空间基准、站位/朝向/路径/可达性、群像空间组织、道具交接空间条件及调度连续；审查读取`scene-blocking-design/references/blocking-templates-and-review.md#N2D-P11-BLOCK-M07`及问题对应`scene-blocking-design/references/core.md#N2D-P11-BLOCK-M01`—`scene-blocking-design/references/spatial-continuity-and-review.md#N2D-P11-BLOCK-M06` | 空间/群像/调度问题回BLOCK；个体表演回ACT；动态状态事实由`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`维护 |
| EDIT | 导演授权范围内的切点、组接、节奏、转场、跨镜/跨场剪辑关系；审查读取`editing-and-transition-design/references/editing-templates-and-review.md#N2D-P11-EDIT-M06`及问题对应`editing-and-transition-design/references/core.md#N2D-P11-EDIT-M01`—`editing-and-transition-design/references/audiovisual-editing.md#N2D-P11-EDIT-M05` | 剪辑问题回EDIT；切点授权回 `storyboard-development` 导演；摄影/空间/动作事实回对应专业源 |
| REAL | 写实身体动作的影视化构思、运动表现、连续性与安全非操作性呈现；审查读取`realistic-combat-design/references/templates-and-review.md#N2D-P11-REAL-M06`及问题对应REAL模块 | 写实动作机制/表现回REAL；摄影、空间、表演、模型问题分别回CAM/BLOCK/ACT/`shot-prompt-design` |
| MARTIAL | 武侠身法、兵器、招式、角色武学风格及武侠动作结果；审查读取`martial-combat-design/references/templates-and-review.md#N2D-P11-MARTIAL-M06`及问题对应`martial-combat-design/references/core.md#N2D-P11-MARTIAL-M01`—`martial-combat-design/references/group-action.md#N2D-P11-MARTIAL-M05` | 武侠机制问题回MARTIAL；术法转FANTASY、写实身体机制转REAL |
| FANTASY | 术法/能量/VFX、法宝、法阵、法相/巨物、玄幻战场机制及媒介适配；审查读取`fantasy-combat-design/references/templates-and-review.md#N2D-P11-FANTASY-M07`及问题对应`fantasy-combat-design/references/core.md#N2D-P11-FANTASY-M01`—`fantasy-combat-design/references/arsenal.md#N2D-P11-FANTASY-M06` | 超常机制/VFX问题回FANTASY；固定资产回`visual-asset-prompt-design`、空间/群像回BLOCK、摄影回CAM |
| `shot-prompt-design` N2D-P12-M08 | 视频提示词/模型契约、生成段与时间预算、参考接线、声画同步及提示词质量；沿用`shot-prompt-design`现有六步检查、Q0/Q1/Q2、状态和三步复验 | 模型/提示词编译问题留`shot-prompt-design`；上游`storyboard-development`设计事实错误回对应专业责任方 |
| P14 | 跨阶段交付包、源稿/执行稿可复制性、剧本覆盖、视觉连续、P12提示词、声音来源与版权证据的综合交付验收 | P14发现上游事实问题时回相应P10/P11/P12/P13责任源；涉及正式剧本事实时提出可定位问题，由用户确认并提供更新后的剧本；P14不代替专业设计或实际媒体制作 |

表中只确定责任归属，不复制各专业方法和完整判据。专业判据的定义、例外、触发条件及验收方式始终以相应技能入口和专业审查模块为准。一个问题可能涉及多个专业，但必须区分主责任源与协作方，不能把所有问题都交给`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M09`“统一修复”。

### 4.2 各层审查的输入/输出边界

- **专业包内部审查**：读取本专业完整方法、专业审查模块和被审查对象；输出专业结论、证据、责任归属及建议。纯审查不写回。
- **跨专业问题交接**：交接发现问题及证据，指出判据归属、问题责任源、需协作的专业和修订授权状态；接收方使用自身判据独立判断，不接受共享契约替它作专业结论。
- **`storyboard-development` N2D-P11-M09整场协调**：核对剧本忠实、节拍/镜头功能、空间/摄影、表演/动作、状态/资产、术法/VFX、台词/声音/预算、面板映射和`shot-prompt-design`交接等现有审查范围；汇总跨专业冲突并安排回退，不复制各包清单或代替专业审查。
- **`shot-prompt-design` N2D-P12-M08提示词审查**：在 `storyboard-development` 已批准事实基础上检查输入契约、生成段/预算、画面连续、对白声音、动作/VFX及交付全稿；`shot-prompt-design`模型表达问题由`shot-prompt-design`处理，不能借提示词审查擅改 `storyboard-development` 已验收剧情。
- **`ai-production-prompt-development`跨阶段验收**：检查完整交付稿、剧本覆盖、资产与视觉连续、`shot-prompt-design`提示词、声音事实来源及证据状态；引用上游源记录，不创建第二份专业审查、状态或声音台账。

这些审查可按实际任务独立调用或往返协作，不构成必须从`storyboard-development`到`shot-prompt-design`再到`ai-production-prompt-development`的单向流水线。用户可直接指定一个专业任务、局部诊断或既有提示词审查；不得强制补做无关阶段。

## 5. 问题记录与跨专业交接最小字段

问题交接使用现有Issue、任务记录、源稿引用和项目依赖机制。以下是每项问题需要传递的最小信息，不要求新建表格文件、数据库或独立问题ID系统。

| 字段 | 内容 |
|---|---|
| 审查对象/版本 | 项目/工作线、对象类别、稳定ID/路径、revision、精确场/节拍/镜/相位/事件/段位置 |
| 问题描述 | 可观察到的具体差异/风险；避免只写主观评价或抽象标签 |
| 证据引用 | 上游事实来源、直接文本/媒体证据、revision与可定位位置；注明推断/未知 |
| 判据责任方 | 哪个专业模块拥有判断该问题是否成立的标准，引用完整模块/审查资源 |
| 问题责任源 | 应由哪个文件/对象/阶段修订；可与判据责任方不同 |
| 协作方 | 需要提供空间、摄影、表演、状态、剪辑、模型、声音等配合的其他责任方 |
| 严重度/验证状态 | 只有项目现有定义适用时才引用既有Q0/Q1/Q2；另行说明证据是否已核实、媒体是否实际检查。不得新造严重度等级或把未验证等同低严重度 |
| 影响范围 | 已验证的上游/下游依赖、受影响产物/镜头/相位/任务；未知覆盖明确标记未知 |
| 修订授权 | 未授权、用户/授权方已明确授权，或等待用户裁定；建议本身不构成授权 |
| 写回目标 | 被授权修改的唯一责任源路径/对象及允许修改范围 |
| 复验要求/结果 | 原专业任务、原对象定位、必须复核的判据与证据；修订后的对象revision、实际复验结果和未解决项 |
| 原任务恢复定位 | 原任务ID、源文件/版本、场/节拍/镜/相位/生成段位置、已完成边界、恢复条件 |

若既有任务交接机制已包含其中字段，直接复用，不复制一份平行记录。无稳定ID时使用真实文件路径和精确内容定位；不得为满足格式而伪造ID。

## 6. 严重度、验证状态与结论表达

1. 严重度沿用项目已有定义；需要Q0/Q1/Q2时引用其既有定义和责任阶段，不在本契约重新描述、扩展或映射一套等级。
2. 严重度回答“问题影响多大”；验证状态回答“证据是否足以确认”。二者不能互相推断：未验证不等于轻微，已验证也不自动等于严重。
3. 结论必须区分已确认缺陷、待核实疑点、专业优化建议、用户裁定事项和不适用项。建议不得伪装成强制缺陷；偏好差异不得在无专业依据时升级为质量门禁。
4. 没有真实媒体时，结论只能覆盖文本、结构、引用和设计逻辑；不得宣称真实运动、摄影、口型、音质、剪辑效果或模型生成结果已通过。
5. 覆盖不全、源版本不明、依赖未解析、素材不可访问时，必须说明未验证范围；不得使用“全量通过”“无影响”“已复验”等表述。

## 7. 修订授权、责任源写回与影响分析

### 7.1 授权规则

- **纯诊断/审查**：只输出问题、证据、责任源、影响和建议；不修改作品、专业源稿、资产、剧本或派生产物。
- **建议/方案**：提出修复方案不等于用户授权；不得因用户要求“看看/评审/诊断”而默认可写回。
- **授权局部修订**：只修改明确授权的对象、责任源和范围。修订者必须具备该专业任务所需的完整方法，不得由`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M09`或共享契约代替专业包直接写回。
- **用户保留决定**：涉及正式剧本事实、人物关系、对白、剧情因果、动作胜负/结果、能力变化、伤亡、用户已冻结决定或授权边界不清时，先提交用户裁定；不影响该决定的独立工作可继续。
- **跨专业依赖**：一个专业可提出问题或建议，但不能自行改写另一个专业拥有的事实。需要修改多个责任源时，逐项确认授权及写回责任，不以一次“修复此问题”推定所有专业修改均已获准。

### 7.2 责任源写回

- 静态人物/场景/道具/风格资产问题回`visual-asset-prompt-design`对应责任任务；动态位置、姿态、持有、伤损、持续效果等世界状态事实由 `storyboard-development` 的 N2D-P11-M07及既有TPL-STATE维护。
- `storyboard-development`导演节拍/切点授权回N2D-P11-M01；表演回ACT；空间/群像/路径回BLOCK；摄影回CAM；剪辑回EDIT；写实/武侠/玄幻动作机制分别回REAL/MARTIAL/FANTASY。
- 生成段、模型能力、时间域、提示词语法/编译问题回`shot-prompt-design`；后期声音、配音、音效、音乐Cue/混音问题回`audio-editing-design`；跨阶段交付包和汇编问题由`ai-production-prompt-development`按自身职责处理。
- 不将审查报告、评论、提示词执行稿或临时交接文字当成正式事实源。写回后更新责任源自身版本及其既有登记/引用；不另建审查者维护的平行副本。

### 7.3 影响范围

修订后必须使用项目既有版本/依赖关系和project affected机制分析影响：

1. 固定本次实际修订的源对象及新revision。
2. 根据已验证的artifact revision、build_dependency、实际消费引用和对象映射追踪受影响产物/任务。
3. 检查下游是否消费了旧版本，定位具体镜头、相位、状态事件、生成段或交付稿。
4. 将已确认受影响范围与无法解析/未覆盖范围分开报告。
5. 只重做实际受影响对象；不得自动重做整集、无关资产或已验收批次。
6. 依赖链不完整、project affected返回覆盖未知或源引用失效时，保留未知结论并安排补核；不得宣称“没有下游影响”。

不得新建依赖图数据库、同步器、影响台账或第二套artifact版本机制。

## 8. 原任务恢复与复验闭环

修订必须回到发现问题的原专业任务和原对象位置复验，不以“文件已改”“PR已合并”代替专业复验。

1. **恢复**：按交接记录恢复原任务ID、原源稿/版本、场/节拍/镜/相位/事件/生成段定位及未完成边界。
2. **专业复验**：由拥有判据的专业责任方，读取原专业方法和审查模块，按原问题证据及判据检查修订结果。
3. **依赖复验**：核对project affected结果及实际受影响下游引用；检查状态、镜头/相位映射、资产/风格、摄影/剪辑或提示词接口中真实受影响的部分。
4. **版本记录**：引用修订后责任源revision、复验对象revision、判据来源、证据定位和结论；不覆盖旧版本曾经审查的历史事实。
5. **未解决项**：仍有问题、证据缺失或需用户裁定时，明确保留其原定位、责任方、阻塞原因及下一步恢复条件。
6. **恢复下游**：只有原专业复验及必要依赖复验完成后，才恢复被暂停的下游任务；`shot-prompt-design`生成段问题仍由`shot-prompt-design`自身N2D-P12-M08/N2D-P12-M02/N2D-P12-M06方法复验。

复验范围只覆盖本次实际变更及其已验证依赖，不要求无差别重审所有无关内容。真实媒体验证仅在媒体确实存在且已检查时成立。

## 9. 正反案例

### 案例A：跨专业问题的正确闭环

`storyboard-development`审查发现一镜中人物移动路径与已确认场景通道不符，导致摄影机位无法同时看到预期动作结果。

- N2D-P11-M09定位该镜、场景资产版本、`storyboard-development`状态/空间证据和当前摄影设计revision。
- BLOCK按空间/路径判据确认是否存在空间事实或调度错误；CAM独立判断机位与画框可见性；动作专业包只核对动作机制是否依赖该路径。
- 若确认是调度问题，明确授权后由BLOCK在其责任源修订；CAM不直接移动人物世界位置，N2D-P11-M09不替BLOCK写回。
- 修订后使用project affected核对受影响镜头和相邻状态事件，恢复原BLOCK任务，按BLOCK-M07及相关方法复验，再由CAM复验机位可见性。
- 记录修订后revision、证据和未解决项；仅恢复受影响的`storyboard-development`/`shot-prompt-design`任务。

### 案例B：未授权写回必须被阻止

用户要求“诊断一下这段动作是否合理”。审查者认为角色应当受伤，便直接修改动作结果和N2D-P11-M07伤损状态。

**错误**：诊断请求不是修改授权；伤损/动作结果可能改变正式剧情和世界状态。必须撤回未经授权的写回或停止发布，向用户提交证据与建议。未获裁定前不得把受伤写成正式事实。

### 案例C：共享协议不能取代专业判据

CAM认为机位可达，但BLOCK认为人物路径穿过固定墙体；MARTIAL认为招式表现不符合角色武学设定。

**错误**：由N2D-P11-M09用一份“综合评分”平均三方意见并宣布通过。正确做法是分别由BLOCK、CAM、MARTIAL按各自专业判据判断其责任问题；N2D-P11-M09只协调冲突、证据和处理顺序。若涉及剧本结果或用户冻结决定，提交用户裁定。

### 案例D：`shot-prompt-design` 模型问题不回动作专业包改写

`shot-prompt-design` N2D-P12-M08发现提示词在当前模型/生成段预算下无法表达已批准动作。

正确做法：`shot-prompt-design`先按当前模型契约诊断容量、时间域、生成段和表达问题；必要时提出生成编译方案。若问题只是模型负载，不得让REAL/MARTIAL/FANTASY改写动作机制或删减已验收剧情。只有证据表明上游动作设计本身有问题时，才将具体问题交回相应专业包。

### 案例E：P14发现问题回真实责任阶段

`ai-production-prompt-development`发现执行稿中人物服装与`visual-asset-prompt-design`资产不一致，或提示词中遗漏了`storyboard-development`已批准的动作后态。

正确做法：服装事实回`visual-asset-prompt-design`；动作/状态事实回对应专业包与 N2D-P11-M07；`shot-prompt-design`派生稿由`shot-prompt-design`重新编译并复验。`ai-production-prompt-development`不直接改写资产母版或专业动作设计，也不把执行稿修补当成源头修复。

### 案例F：无证据或依赖不全时不得宣称通过

审查者只看到一段提示词，没有取得实际生成视频；或project affected无法解析部分下游引用。

**错误**：报告“动作连续性已验证”“无下游影响”。正确做法：明确文本检查覆盖了哪些对象，真实媒体尚未验证；依赖覆盖未知的部分单独列明，补齐证据后再复验。

## 10. 与现有资源的引用边界

本契约仅建立跨专业协作接口，以下资源仍是各自正本：

- `storyboard-development`整场审查：storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M09。
- `storyboard-development`状态事实与事件：同文件N2D-P11-M07、N2D-P11-TPL-STATE；世界状态薄契约world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT。
- `storyboard-development`动作通用构思/影视负载：combat-construction-and-load.md。
- 通用摄影核心：cinematography-design/references/camera-core.md#N2D-P11-CAM-M01。
- ACT/CAM/BLOCK/EDIT/REAL/MARTIAL/FANTASY完整专业判据：各自技能入口、对应方法模块及专业审查模块；本契约不复制其全文。
- `shot-prompt-design`提示词审查：shot-prompt-design/references/prompt-quality-review.md#N2D-P12-M08 中N2D-P12-M08。
- `ai-production-prompt-development`跨阶段交付审查：ai-production-prompt-development/references/prompt-assembly-and-review.md#N2D-P14-M04及其引用的`ai-production-prompt-development`模块。

`storyboard-development`跨专业审查、`shot-prompt-design`提示词审查、`ai-production-prompt-development`交付验收可互相提供证据和问题引用，但不得共享/覆盖对方的判据、状态事实或写回权限。

## 11. 使用前自检

- [ ] 已定位被审查对象、实际revision和精确场/镜/相位/事件/段范围。
- [ ] 已读取该专业完整方法与审查模块；跨专业时已识别判据责任方和问题责任源。
- [ ] 已区分上游事实、直接证据、推断和未验证假设。
- [ ] 严重度仅引用项目已有定义，并与验证状态分开。
- [ ] 纯诊断/审查没有写回；建议没有被当成授权。
- [ ] 授权修订只写入责任源及明确范围；用户保留决定已提交裁定。
- [ ] 已用既有project affected/版本依赖核对实际影响；未知覆盖未伪装成无影响。
- [ ] 已恢复原任务和原对象位置，按原专业判据复验。
- [ ] 文本检查与真实媒体检查状态明确区分。
- [ ] 未新建评分器、审查数据库、问题台账、状态机或平行事实源。


## N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE｜12. 独立专业审查证据登记

专业任务中，T02 以 `diagnosis` 模式执行的独立只读诊断，以及 T03 以 `review` 模式执行的专业审查，须在既有 `storyboard-development` 输出路径登记独立 `professional_review` artifact（phase_anchor=`N2D-P11`），每工作线每场使用 reviews/SC000001.md 及独立 JSON 对，同一文件按 instance_id 保存各次正式审查记录。T02 以 `revision` 模式执行获授权修订时，不登记为独立诊断证据；修订及复验沿本契约第7—8节记录。\n\n证据记录包含 id、kind、instance_id、task_id、definition_version、mode、range、locator、script_revision、script_sha256、source_refs（artifact_id/revision/sha256）、findings（每项 locator/criterion/evidence/finding/responsibility，可空列表）、conclusion。项目及工作线由登记提供。使用 `project query --kind professional_review` 查询；完成时提交该证据 artifact 的版本及哈希，必须匹配当前任务及源稿。不得写回被审对象、建立生产构建依赖或将专业结论等同阶段验收。历史证据保留，不阻塞生产索引。
