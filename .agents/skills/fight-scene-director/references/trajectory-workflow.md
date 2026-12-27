# N2D-P11-FIGHT-M04｜Trajectory control

## Prepare only when requested

Use the supplied assets and terrain. With text alone, describe the whole setting in the first prompt. Return all three Chinese prompts together, each a compact paragraph in its own code block. Personalize the following frames with actual names, weapon hands, feasible routes, landmarks and concrete seconds. Supply the first even if only useful for remaking an existing base. Ask for the base and either control map, never both controls as a requirement. Do not generate images or finalize shots during preparation.

### Prompt One: Initial-position Wide View

```text
结合当前人物、武器、画风和场景参考，生成一张用于规划打斗路线的初始站位全景图。具体写清双方外形、服装、武器、体型和身体结构，并根据武器距离、打斗关系和真实地形安排双方的起点、距离、朝向、高低关系与动态准备姿势。双方全身入画，清楚保留主要地形、纵深、可利用结构和充分运动空间，避免正面并排摆拍。画面不出现轨迹线、箭头、文字、编号和图例。这张图是空间规划底图，不自动等同于首镜起幅；如果同时用作首镜起幅，让至少一方已经出现明确的起步、前冲或攻击预备方向。
```

### Prompt Two: Character Trajectory Map

```text
本段时长为具体秒数。以当前双方同框的初始站位全景图为底图，保留原有人物、武器、场景、构图、光线和初始位置，只增加双人打斗轨迹。为两名具体角色分别指定与背景反差明显的颜色，在空白处放置简洁图例；用带箭头实线表示移动路线，用同色短虚线箭头表示攻击方向。结合双方武器距离、移动特点、打斗要求和真实地形，具体写清两条路线怎样接近、拦截、交汇、闪避、换位、追击或分离；沿时间顺序用数字标记关键节点，每个节点只配一个简短动作标签。复杂度与目标时长匹配，交汇点清楚，路线连续并贴合地形，不穿过实体障碍，避免频繁折返、过度交叉和文字遮挡人物。
```

### Prompt Three: Character-and-camera Dual Trajectory Map

```text
本段时长为具体秒数。以当前双方同框的初始站位全景图为底图，保留原有人物、武器、场景、构图、光线和初始位置，只增加人物动作轨迹与摄影机运动轨迹。为两名具体角色分别指定红色与橙色，用带箭头实线表示移动路线、同色短虚线箭头表示攻击方向；用蓝色带箭头曲线表示摄影机推进、横移、环绕、拉远和重新构图，并在空白处放置简洁图例。结合双方武器距离、移动特点、打斗要求和真实地形，具体写清人物如何接近、交汇、换位、追击或分离，并让摄影机观察位置对应关键交锋节点；沿时间顺序标记人物节点和必要机位，每个节点只配一个简短动作或机位标签。人物路线、攻击方向和摄影机路线分层清楚，复杂度与时长匹配，线路连续并贴合地形，不穿过实体障碍，避免反复绕行、过度交叉和文字遮挡人物。
```

## Read an existing route

Skip preparation. Separate starting facts from subsequent paths. Read the actual legend, line types, owners, arrows, sequence, crossings and endpoints. Check facing, weapon reach, obstacles and camera access. If two maps conflict or control is unclear ask only which map governs or what the ambiguous mark means. Resume on clarification. Detour minimally around solids only if intent, crossings and outcome survive. Otherwise identify the specific conflict.

Put the initial geometry in the opening composition and staging. A planning view does not dictate the first camera view. Translate routes into 调度 and 表演与动作, preserving response, contact or miss, displacement and inherited state. Design the camera freely on a character map. On a dual map also translate the ordered viewpoints, speed changes, sightlines and destination into 摄影. Do not turn nodes into compulsory cuts, recite every waypoint or draw control graphics in the scene.
