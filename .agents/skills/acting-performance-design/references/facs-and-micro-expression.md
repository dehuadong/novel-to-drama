# N2D-P11-ACT-M05｜FACS 与精细微表情

## 何时使用

用户明确要求 FACS、AU、精细表情或微表情，近摄以面部表演为重点，角色口是心非、隐忍或经历关键转折，或跨镜表情不稳时，设 `facs_detail=true`，必读本方法。普通文戏不强制编码，物件特写本身不触发。隐忍可以始终不外露。

先读 `core.md#N2D-P11-ACT-M01`，核获准剧本版本、角色、场镜、已知信息、目标与入口状态。涉及对白或听戏必读 `dialogue-and-reaction.md#N2D-P11-ACT-M03`，涉及情绪递进必读 `emotion-and-choreography.md#N2D-P11-ACT-M04`，设计身体事务必读 `character-performance.md#N2D-P11-ACT-M02`。

## 从意图到可见动作

1. 标出角色何时能感知并理解刺激，说明要表达、掩饰还是保持原态。已有先知须能定位依据，不能把观众已知当成角色已知。不得由表情推断真实心理、诚实程度或补造剧情。
2. 按下表核景别、距离、机位、朝向、遮挡、光线、焦点、景深与清晰度。只写可辨区域。画面资料不够时注明待核，不能假定细节可见。
3. 以日常语言选动作。三个开关独立判断，单查资料不启动整套表演设计。需要选择组合时设 `emotion_recipe_lookup=true`，必读 `facs-emotion-recipes.md#N2D-P11-ACT-EMOTION-RECIPES`。实际用码、遇易混或不确定形态、用户要求查表时设 `au_dictionary_lookup=true`，必读 `facs-au-dictionary.md#N2D-P11-ACT-AU-DICTIONARY`。采用组合前逐码核对部位、方向和兼容性。新命中条件须补装配。定义存疑停用该码，候选与角色习惯、剧情或画面冲突就弃用。
4. 写清相对幅度、起势、峰值和回落或延续，只取实际需要的阶段。与信息到达、原词重音、呼吸和情绪节拍对读，可先后错开。不得用统一秒数、百分比或持续长短判真假。单侧动作标角色左右，再核画面左右与邻镜，切镜不换侧、不重置。相反方向须分侧或分时，不能要求同一部位同时相反运动。
5. 顺读动作和发声，逆查下一镜入口。压唇后开口须先松开，单侧嘴角动作妨碍发音时减弱、错开或省去，保留原词和发声窗。背面隐忍只能写可见肩线、头位或手部状态，不写眼睑。若画面必须看清而现有条件不足，交 `cinematography-design` 核可见性，不自行改机位。

|区域|观察与排除|
|---|---|
|眉额|分内外眉抬升、眉间聚拢与下压。头饰挡住额头就不写额纹。|
|眼睑|分上睑抬升、睑缘收紧、闭合与眨眼。侧脸只写可见侧，墨镜遮眼时可改用头位。|
|鼻与颧颊|分皱鼻、提颊、鼻唇沟加深。泛红和泪光受成像条件影响，不能代替动作。|
|口唇与下颌|分口角方向、唇部收紧或压合、唇分与下颌张合。口型服从原文。|

头位、视线、吞咽、呼吸、出汗、瞳孔变化、声音和身体事务须分别描述，不冒充 AU。远景或焦外改用可辨姿态，允许无明显变化，不为补足四区另加动作。

## 交付与复查

交付、诊改和独审必读 `templates-and-review.md#N2D-P11-ACT-M06`。内部仅在需要时保留角色、定位、意图、字典依据、候选取舍、侧别、强度与时序。`storyboard-development` 场稿写可见部位、方向、幅度和相对时点。`shot-prompt-design` 只转译获准画面，禁止把 AU 编号、强度档、英文短语、质检标记或分析表写入投喂正文。

涉及动态事实必读 `storyboard-development/references/world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT`、`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`、`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-STATE` 和实际状态源。只读不改源。获准修订后复查原镜、邻镜和受影响引用，按原判据回原任务续接。未见媒体只报告设计判断。
