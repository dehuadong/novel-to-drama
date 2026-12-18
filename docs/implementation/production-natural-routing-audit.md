# 制作技能自然语言路由与局部修订专项审查
[工单 #704](https://github.com/dehuadong/novel-to-drama/issues/704) · 基线 c0d85be5 · 仅审查

## 入口与事实源

制作总控 storyboard-director 的 SKILL.md:82–92 已区分操作类型及局部回退；references/p11-horizontal-routing.md:9、57 已要求先找事实源并拆分复合问题。问题不在于没有路由表，而在于能否从结果描述走到具体修订方法。以下为入口核对，不代表逐项行为通过。

- visual-asset-prompt-design：N2D-P10-T02 管风格，N2D-P10-T03 管人物，N2D-P10-T04 管场景、道具与静态特效。入口第42行要求八格继承身份母版。只改道具外观不改交接动作；只改一镜侧光不重选画风。
- storyboard-development 第22、28、34、41、43行：先区分世界状态、摄影投影、镜序及附件。director-narrative-design 管观众知情与张力，acting-performance-design 管听戏反应，scene-blocking-design 管站位路径，cinematography-design 管机位和光影，editing-and-transition-design 管切点。情绪弱先核对节拍、表演、可见性和下游遗漏，不同时重做四项。
- realistic-combat-design、martial-combat-design、fantasy-combat-design 按实际机制分工；动作看不清还要排查遮挡和切点，不从题材推断动作问题。
- shot-prompt-design 区分 N2D-P12-T02 预演与 N2D-P12-T04 局部诊改；audio-editing-design 处理后期声桥和配音，不改画面切点；ai-production-prompt-development 检查覆盖、定位并退回源错误，不直接改上游。

## 无答案提示样本

四个独立上下文各一次，要求只读、无项目、不预告技能名。下列为代理自报的首轮选择，不是对写回或完整加载的验证。

- 改一下第三场故事版。 → storyboard-development，N2D-P11-T04；请求定位产物、版本与改动，不默认新建。
- 女主八格图只换发饰，四格脸型别动。 → visual-asset-prompt-design，N2D-P10-T03；保留脸型，待原稿与发饰信息。未证明加载八格模板。
- 刚交付的视频段配套预演故事版第二格漏写侧光，原分镜正确，只补这格。 → 先 storyboard-development 后 shot-prompt-design，定位 N2D-P12-T02；未报告局部诊改入口。
- 这段武侠剑斗看不清，先说可能哪里有问题，不要改。 → martial-combat-design，N2D-P11-MARTIAL-T02；只诊断，待片段。

## 发现与后续判据

1. S2 表述歧义（已观察到绕行，未证实错误写回）：故事板名称跨阶段。指定视频段时仍先入 P11；应根据当前产物和修改层次区分预演漏写与摄影事实变更。新附件授权由 #702 处理，不借修订重新选型。
2. S1 验收盲区：task-definitions.json:1022–1049 对 N2D-P11-T04 按布尔值装配；production_resources.py:533–537 只查上下文。test_n2d_resources.py:594 的真假断言不能验证自然请求如何得到该值。技能引用校验通过、资源套件 105/105 通过，仍不能证明命中具体方法、遵守授权。
3. 待验证：以同一已登记稿分别从总控和专业入口重放，保留实际读取模板、修改前后差异、未改字段及引用复核范围。变异为诊断、仅改表达、修改事实、目标不唯一；只在无法消歧时提问。补测道具与交接、场景与机位、情绪与配音、全局风格与局部光影、动作与剪辑、终审回退。不要把四例换算为全体系命中率。

## 双入口只读对照

每题分别指定制作总控或自选专业入口，八个独立上下文要求提供方法依据。此处测任务与范围，不测自由发现率。

- 四格无发饰，八格服饰细节写木簪，只把木簪改成银簪。 → 均选 N2D-P10-T03。总控建议先确认，直接路径拟换簪并提示冲突。asset-image-layout-and-purity.md:26 约束同一造型，未证明两板同造型前不能断定冲突；先查变体引用。
- 原分镜左侧光，视频段故事版第二格漏了，只补这格。 → 均选 N2D-P12-T04，仅拟第二格补左侧光（storyboard-previsualization.md:15）。与首轮只报模板任务不同，不能认定稳定错路。
- 茶楼布局和画风锁定，镜3人物脸过亮，只诊断。 → 均选 N2D-P11-CAM-T02，按 lighting-color-and-texture.md:57 区分曝光与光比，不改全局风格。
- 终审发现交接时两人同时松手，源分镜也如此，只定位不修改。 → 均由 N2D-P14-T02 回 N2D-P11-BLOCK-T02 查承托；双方松手不排除桌面支撑，不能直接认定悬空。

S2 诊断依据不足：同一任务下仍可能把未说明的事实当作已知。优先加测同造型与独立变体、有无承托的反例，而非扩充关键词。test_p10_p12_artifact_routing_acceptance.py:48 归档查找及恢复测试 1/1 通过，不等于以上模拟已在登记稿执行。
