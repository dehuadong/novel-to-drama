# N2D-P11-FANTASY-M07｜玄幻专业模板、诊改与审查

## 1. 任务装配
设计交付、诊断、修订和审查必须完整读取本文件、`fantasy-combat-design/references/core.md#N2D-P11-FANTASY-M01`、实际对象及其正式剧本定位、`visual-asset-prompt-design`资产/风格版本和相关`storyboard-development`源稿。三类任务可独立调用，不要求从项目初始阶段重跑。
| 任务 | 执行与权限 |
|---|---|
| `fantasy-combat-design/SKILL.md#N2D-P11-FANTASY-T01` | 设计：先确定戏剧任务与机制，按下述触发读取专业资源，完成现有模板字段；仅写授权的专业设计 |
| N2D-P11-FANTASY-T02 | 诊改：定位证据、责任及影响，提出修复方案；纯诊断不写回，明确授权修订后执行第5节 |
| N2D-P11-FANTASY-T03 | 审查：逐项检查实际交付及证据，报告覆盖范围、问题、建议与未验证项，不写回 |
- 能量、术法、媒介设计或相关问题必读 `fantasy-combat-design/references/spell-and-energy.md#N2D-P11-FANTASY-M02`。
- 玄幻摄影或近身表现必读 `fantasy-combat-design/references/camera-and-close-action.md#N2D-P11-FANTASY-M03` 及 cinematography-design/references/camera-core.md#N2D-P11-CAM-M01（含第10节）。
- 法阵、巨物、领域、群剑必读 N2D-P11-FANTASY-M04 的 scale-and-domains.md ；群剑或常规阵法必读 sword-swarms-and-formations.md，水墨特效必读 ink-vfx.md；大招级剑阵或法相组合必须同时读 ultimate-arrays.md。
- 群战、武器变形与群体压力必读 `fantasy-combat-design/references/battlefield.md#N2D-P11-FANTASY-M05`；群体空间与战线调度必须调用BLOCK完整对应方法；法宝、招式必读 arsenal.md，角色签名、场景或风格预设必读 presets.md，均属 N2D-P11-FANTASY-M06。
- 复杂动作、因果或负载问题必读 storyboard-development/references/combat-construction-and-load.md#N2D-P11-COMBAT-CONSTRUCTION-AND-LOAD，以及独立模板资源 N2D-P11-TPL-ACTION。
- 状态触发必须完整读取 storyboard-development/references/world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT、`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`、`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-STATE`、当前状态源与资产。
- 跨专业审查、授权、回退、影响及复验必读 storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT；整场审查必读 `storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M09`。单一专业审查不得以共享契约代替本文件。

## 2. 七类现有模板的玄幻专业映射
以下是现有模板的专业填写方法，不新增字段schema、平行模板或台账。使用某模板时必须读取其完整正本；BEAT、ACTION分别见 storyboard-development/references/director-decision-and-beats.md#N2D-P11-M01、storyboard-development/references/combat-construction-and-load.md#N2D-P11-COMBAT-CONSTRUCTION-AND-LOAD（动作模板资源：N2D-P11-TPL-ACTION）；SHOT、SPACE、STATE、PANEL见 storyboard-and-state-templates.md；VFX见本文件中的 `fantasy-combat-design/references/templates-and-review.md#N2D-P11-TPL-VFX` 正本。
| 模板 | 触发及填写方法 | 验收输出 |
|---|---|---|
| N2D-P11-TPL-BEAT | 场次或节拍设计：定位剧本、角色目标/障碍、术法的叙事作用、情绪与出口 | 不用大招替代剧情转折；非战斗术法也有明确叙事任务 |
| N2D-P11-TPL-ACTION | 动态施法或复杂动作：参与者、媒介、已知前态、触发、传播/作用、反馈、结果、恢复及他人反应 | 可选相位按真实机制组织，无攻击不补目标，无变化不造结果 |
| N2D-P11-TPL-SHOT | 镜头设计：场/节拍/镜ID、预算、目的、机位/方向/景别、构图、运镜、可见术法及表演、原台词、必要声音、状态引用 | 镜头可读且可达；预算非实测；切点由导演/EDIT确定 |
| N2D-P11-TPL-SPACE | 法阵、领域、巨物、群战或空间依赖：固定基准、阵眼/边界/层级、实体位置/朝向、路径、遮挡、参照物、群体区域 | 世界位置与画面位置分离；不虚构地标、数量、尺寸或破坏 |
| N2D-P11-TPL-STATE | 有状态变化或连续性依赖：引用入口、实体、前态、原因、后态、顺序、继承范围 | 仅提议实际变化；正式事件由 N2D-P11-M07 确认维护 |
| N2D-P11-TPL-PANEL | 用户要求预演或复杂空间/动作风险需可视化：记录用途、源版本、格到镜/相位映射、真实参考状态；逐格独立表达 | 不强制格数；不把面板变成切点；未提供图可用文字，不虚称挂载 |
| `fantasy-combat-design/references/templates-and-review.md#N2D-P11-TPL-VFX` | 有明确术法/异象/VFX事件时，读取本文件下方的唯一模板正本；静态VFX资产仍归`visual-asset-prompt-design` | 概念/结构/渲染分离；普通物理动作不强制VFX；未知能力不补数值 |
静态光点、幻象等只填写适用字段；复杂特效才选择多层结构。七态动作相位是候选词汇，不是七镜配额。剧情推演格、人工预演、线稿及动作专项预演均复用现有面板映射；需要这些产物时必读 `storyboard-development/references/storyboard-and-previs.md#N2D-P11-M08` 对应方法。`storyboard-development`不建立`shot-prompt-design`生成段ID或模型时间域。

## 3. 十二项玄幻专业审查
每项按实际对象标记通过、已确认缺陷、待核实疑点、优化建议、用户裁定或不适用，并附证据；不得将未验证当通过。
| 检查项 | 判据与问题归属 |
|---|---|
| 1 事实/机制 | N2D-P11-FANTASY-M01：能力、触发、作用、结果有剧本依据；不推断属性、消耗、冷却、伤亡；剧本缺口交用户 |
| 2 角色/资产 | N2D-P11-FANTASY-M06：法宝实例、持有者、服饰、材质、风格继承`visual-asset-prompt-design`；预设不覆盖资产；静态错误回`visual-asset-prompt-design` |
| 3 能量状态 | N2D-P11-FANTASY-M02：附着/脱体/聚集/气场及非战斗状态的实际起点、作用、持续或结束可推导；不强制四态 |
| 4 空间/尺度 | N2D-P11-FANTASY-M04：阵眼、边界、参照、遮挡、外部召唤与自身巨化可辨；世界位置回BLOCK |
| 5 战场/群战 | N2D-P11-FANTASY-M05：阵营、战线、增援、数量、变形、撤退与结果有依据；不强制递增、Z位移或清场 |
| 6 摄影/画面 | N2D-P11-FANTASY-M03 与CAM：机位可达、主体和作用关系可读、光源/路径连续；摄影问题回CAM，切点回EDIT/导演 |
| 7 VFX/媒介 | N2D-P11-FANTASY-M02：概念结构渲染一致，光柱载体、粒子、笔触、冲击反馈与风格相容；不强制三层或破坏 |
| 8 声音 | 仅记录必要声源、空间、反馈、延续与叙事意图；`shot-prompt-design`同步、`audio-editing-design`后期，不新增混音参数 |
| 9 模型转译 | `shot-prompt-design`按当前核实模型契约检查容量、时间域、参考接线；不迁移来源固定技术栈，不因模型限制擅改剧情 |
| 10 模板映射 | N2D-P11-M07/N2D-P11-M08：场→节拍→镜→相位/面板→`shot-prompt-design`生成段，映射明确，状态进入既有事件；不可见不等于消失 |
| 11 安全/合规 | 现实身体动作交REAL/MARTIAL，保留影视非操作性表达；不提供现实伤害教程；平台要求以已确认规则为准 |
| 12 写回/复验 | 共享审查契约：纯审查不写回，授权修改唯一责任源，project affected及原任务复验有证据 |
结构检查不能代替专业语义审查。实际媒体存在且任务要求时才检查图像/视频/音频；文本或静态预演不能证明真实运动、口型、音质或成片效果。

## 4. 诊断及问题交接
先定位项目/工作线、实际对象revision、剧本revision与SHA-256、资产版本、场/节拍/镜/相位/事件、真实源路径。使用共享审查契约最小字段记录具体差异、直接证据、判据责任方、问题责任源、协作方、影响范围、授权状态及恢复定位。区分事实、推断、偏好与用户保留决定；严重度引用项目既有Q0/Q1/Q2定义，与验证状态分开。
| 问题类别 | 回退及修复方向 |
|---|---|
| 剧本事实/能力/结果 | 用户或剧本责任方裁定，不自行新增机制 |
| 术法/能量/法宝/阵相/群战机制 | FANTASY对应专业模块，修正实际机制与可见表达 |
| 固定身份、材质、造型、拓扑、风格 | `visual-asset-prompt-design`责任任务，复核资产版本 |
| 空间/群像/动态状态 | BLOCK处理空间，N2D-P11-M07确认状态 |
| 摄影、表演、剪辑 | 分别交CAM、ACT、EDIT及导演，不能以特效遮盖问题 |
| 模型容量、生成段、声音 | 分别交`shot-prompt-design`、`audio-editing-design`；有上游证据才回对应专业 |
状态提议包含场/镜/相位、实体、前态、可见原因、建议后态、顺序、影响及依据；无变化不登记。明确剧本事件按既有状态规则记录；新增或具体化动态事实由 N2D-P11-M07 确认，无法确认则保留建议和阻塞，不另建状态账。

## 5. 授权修订与复验
1. 纯诊断、审查、建议不写回。涉及剧情、人物关系、对白、能力、伤亡或结果变化提交用户裁定。
2. 授权后读取问题对应完整专业方法，仅修改明确责任源及必要字段；跨专业问题逐项确认授权，不以修复一个问题取得全部写回权。
3. 记录实际新revision，使用既有 project affected、artifact revision、build_dependency及实际消费引用追踪镜/相位/状态/生成段/声音/交付影响。未知依赖明确标记，不宣称无影响。
4. 恢复原任务ID、源稿/版本、对象位置及未完成边界；由判据责任方按原方法及本文件第3节复验，检查实际受影响依赖。
5. 记录新版本、证据、结论及未解决项；只恢复已满足复验条件的下游。保留未受影响成果，不另建平行修订稿或审查数据库。

## 6. 虚构专业文本案例
| 输入/问题 | 预期专业结论 |
|---|---|
| 金环照明后消散，无攻击 | BEAT/SHOT/VFX记录照明与消散，不补目标或伤害；真人/水墨渲染不改机制 |
| 法相遮挡持剑者，下一镜人物不可见 | 保留人物与剑实例状态；摄影可见性不是离场事件 |
| 法阵已确认持续，`shot-prompt-design`段末写消散 | 回`shot-prompt-design`修正派生表达；若上游状态本身矛盾，交 N2D-P11-M07 核实 |
| 三面板表示同一长镜的阵法展开 | PANEL映射三个相位，不自动新增三个镜头或切点 |
| 预设蓝冰覆盖正式红雾风格 | 定位`visual-asset-prompt-design`事实及 N2D-P11-FANTASY-M02 与 N2D-P11-FANTASY-M06，修正表达，不改资产母版 |
| 用户仅要求诊断巨兽尺度 | 依据 N2D-P11-FANTASY-M04 与空间参照提出建议，不写回、不新增建筑 |
| 模型预算不足以呈现已批准群战 | `shot-prompt-design`先诊断编译及容量，不删除剧情；授权修订后按依赖复验 |
| 只有文字稿、无生成视频 | 可核对机制、状态、映射与专业逻辑；真实运动和成片质量标记未验证 |

### N2D-P11-TPL-VFX｜术法与特效设计记录

剧本机制及定位｜施术者/媒介/触发（适用时）｜形态/材质/色彩/尺度｜位置/轨迹/遮挡｜媒介适配渲染｜必要结构层（适用时）｜作用对象与环境光影反馈｜声音｜持续/消散及后态。
