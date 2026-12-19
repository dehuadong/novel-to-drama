# N2D-P11-FANTASY-M05｜玄幻群战、形态变化与长镜头

## 1. 调用范围与必读
玄幻群战、兽潮、军阵、超自然武器形态变化或一镜到底群战的设计、诊改、审查必须读取 `fantasy-combat-design/references/core.md#N2D-P11-FANTASY-M01` 及本文件对应章节。普通双人对招、文戏、普通多镜剪辑不因题材自动触发本模块；纯物理战场按实际机制交 REAL/MARTIAL 与 BLOCK。群战必须调用 `scene-blocking-design/SKILL.md#N2D-ENTRY-P11-BLOCK` 并读取其群体空间调度资源；复杂动作必须完整读取 storyboard-development/references/combat-construction-and-load.md#N2D-P11-COMBAT-CONSTRUCTION-AND-LOAD 及 N2D-P11-TPL-ACTION。能量与形态表现必读 `fantasy-combat-design/references/spell-and-energy.md#N2D-P11-FANTASY-M02`；摄影必读 `fantasy-combat-design/references/camera-and-close-action.md#N2D-P11-FANTASY-M03` 相关章节及 cinematography-design/references/camera-core.md#N2D-P11-CAM-M01；大尺度、法阵、巨物必读 `fantasy-combat-design/references/scale-and-domains.md#N2D-P11-FANTASY-M04` 对应资源。以正式剧本、`visual-asset-prompt-design`资产和`storyboard-development`现有镜头、空间、状态为依据。不得因本模块改变导演已确定的戏剧任务。

## N2D-P11-FANTASY-BATTLE-COLOR｜2. 阵营色彩与可读性
当设定已有阵营色且群体辨识需要时，建立本场的视觉对应关系：角色本体、武器辉光、术法、残影、弹幕及消散粒子分别继承其来源资产和能量状态。接触处混色属于局部反馈，不等于阵营色互换；已有转化机制时须表现其原因和结果。对照各相位检查无依据的串色，不能以颜色替代身份判断。暖冷对照只是候选；若双方同色，使用已存在的轮廓、纹样、空间分区、动作节奏或光效形态辨识，不擅自改`visual-asset-prompt-design`资产。

## N2D-P11-FANTASY-BATTLE-MOTION｜3. 超自然连续位移
仅当剧本明确存在超高速连续移动时使用。Z形折线是一种候选可见轨迹，不是所有移动的规定。用起点残影、轨迹连线、终点凝实三种证据表达位置变化：残影必须与真实实体区分；连线须对应已确认的运动机制；终点凝实交代角色实际位置及朝向。若机制不产生残影或连线，则用前后位置、环境参照及角色反应证明连续性；瞬移不虚构中间路径。音爆锥、环形气浪仅在世界机制支持时由能量模块设计。BLOCK确认空间可行性，CAM决定是否采用跟随、甩镜回正或高位观察；不强制折返次数、残影时长、运动模糊或镜头角度。

## N2D-P11-FANTASY-BATTLE-SCALE｜4. 群体规模与压力变化
先确定阵营、已知群体规模、层级、空间边界、可见区域及戏剧目标。区分世界实际数量、画内可见数量与遮挡；画外不可见不代表消失。对持续增援或兽潮压境，可使用开场建立规模、中段新增已确认群体或精英层、压力峰值、剧情指定收束的可选结构。增援应有来源与进入空间依据，局部空隙可由已存在群体填补；精英出现须有剧本依据。撤离、停战、数量下降、分流或未决均可成立，不强制单调递增、成片伤损或终局清场。每相位核对群体位置、变化原因、可见证据、实际结果与下一相位承接，BLOCK维护空间关系，N2D-P11-M07负责正式状态写回。

## N2D-P11-FANTASY-BATTLE-CHANGE｜5. 武器形态变化
只有设定明确存在变形才调用。确认原形、目标形、持有者、数量、变形机制、触发与结束状态。五步候选过程：
1. 核心反应：已确认的材质或能量变化提示触发。
2. 结构变化：原形分化、重组或其他设定支持的过程，保留可识别的实体关联。
3. 形态延展：目标轮廓逐步成立，材质和颜色服从资产。
4. 配件变化：仅表现已有配件的展开、收束或位置变化。
5. 成式：目标形态、持有关系及后续动作起始状态清楚。
五步是可选骨架，不强制分裂、器灵、双刀、配件或特写。瞬时变化可用明确触发和结果证明；不以切镜掩盖必要因果，不强制变形次数、时长或冲击帧。变形后的资产身份、持有、数量与形态必须连续，若再次变形须有设定依据。法宝专属表现需读 `fantasy-combat-design/references/arsenal.md#N2D-P11-FANTASY-M06` 对应资源；资产缺失回`visual-asset-prompt-design`责任任务。

## N2D-P11-FANTASY-BATTLE-BACKGROUND｜6. 蓄力、群体背景与收束
若存在蓄力，明确能量来源、汇聚方向、载体、可见聚集及释放或中止条件；涡旋只是可选表现。背景群体按既有行动持续、停顿或撤离，不因突出主角而无依据消失。保持前后空间关系、状态及能量连续，允许剧情所需停顿。
若导演明确选择长镜头，先与BLOCK、CAM检查摄影路径、遮挡、焦点交接、人物和群体空间、事件负载及关键动作可读性；不自动改为一镜到底。镜头运动收束、人物收势、留白与定格是不同表达，按戏剧目标选择。剪辑点和转场由 N2D-ENTRY-P11-EDIT 决定；生成段接口、末帧参考、时间与模型参数由`shot-prompt-design`决定。不得强制整秒定格、固定收束窗、段缝锁或声称无成本完美一致。未发生清场时保留实际群体状态。

## N2D-P11-FANTASY-BATTLE-REVIEW｜7. 条件审查与责任接口
| 审查项 | 触发 | 通过依据 |
|---|---|---|
| 阵营色 | 已有阵营色 | 资产继承、局部混色不误改身份 |
| 连续位移 | 已有超高速机制 | 起点、过程或机制、终点关系可解释 |
| 群体规模 | 群战或增援 | 数量、层级、位置变化有依据 |
| 武器形态 | 已有变形 | 原形、触发、过程、目标形及持有连续 |
| 蓄力背景 | 已有蓄力 | 能量汇聚与背景状态均可解释 |
| 收束/定格 | 已选相关镜头或剪辑方案 | 戏剧结果、运动状态及接口符合责任任务 |
未触发项标记不适用并注明原因，不作为通用CI门禁。状态变化必须完整读取 storyboard-development/references/world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT、`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`、`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-STATE`、当前状态源稿和相关资产；提议记录场镜/相位、实体、前态、可见原因、后态、顺序、影响及依据，正式写回由`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`负责，不建平行台账。空间记录使用 `storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-SPACE`，镜头使用 `storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-SHOT`，复杂预演有需要时读取 `storyboard-development/references/storyboard-and-previs.md#N2D-P11-TPL-PANEL`。
设计、诊改、审查分别使用 `fantasy-combat-design/SKILL.md#N2D-P11-FANTASY-T01`、`fantasy-combat-design/SKILL.md#N2D-P11-FANTASY-T02`、`fantasy-combat-design/SKILL.md#N2D-P11-FANTASY-T03`；审查必读 `fantasy-combat-design/references/templates-and-review.md#N2D-P11-FANTASY-M07`。跨专业审查与回退必读 storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT。CAM负责摄影、BLOCK负责空间、ACT负责表演、EDIT负责切点、`shot-prompt-design`负责生成段、`audio-editing-design`负责声音实现；本模块只提出必要声音意图。纯诊断/审查不写回；授权修订仅改责任源，执行project affected并恢复原任务复验。无真实媒体不得宣称出片验证。

## N2D-P11-FANTASY-BATTLE-EXAMPLES｜8. 虚构案例
- 同色阵营：双方均使用青色术法，借已确认纹样与空间分区辨识，不重设色彩。
- 高速位移：虚构角色沿既定弧线移动，以残影、光轨及终点显形交代连续性，不强制Z形。
- 兽潮撤退：剧本明确群体退去，保留数量下降及撤离方向，不补造增援。
- 法宝变形：已确认单器变为双器，呈现核心亮起、结构分化、轮廓成立、已有配件变化及持有结果；不强制固定时长。
- 长镜头蓄力：主角汇聚能量，背景群体仍按剧情移动；摄影路径由CAM/BLOCK核实，收束时群体仍在，不强制清场或定格。
- 普通双人文戏：无群战、变形或高速机制，不加载本模块。
