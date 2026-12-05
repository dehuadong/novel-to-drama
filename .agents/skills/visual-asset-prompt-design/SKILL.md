---
name: visual-asset-prompt-design
description: 为已定稿剧本设计可直接用于图像生成的真人写实视觉资产提示词及参考素材规格。
---

# 视觉资产与图像生成提示词设计

<!-- N2D-ENTRY-P10 | skill: visual-asset-prompt-design | phase: N2D-P10 -->

P10交付的是可直接复制到图像生成模型的完整提示词，不是资产名单、剧情说明或仅供内部识别的状态标签。只编写文本，不实际生成图片。

- N2D-P10-T01 依据已验收剧本盘点角色、造型、场景、道具和特效；将剧情身份事实与可见视觉事实分开。
- N2D-P10-T02 为每部作品建立视觉风格基准，写明真人写实基线、时代与地域依据、色彩、光线、材质、摄影观感和负向约束。
- N2D-P10-T03 为角色建立稳定视觉身份，并为每个确需单独生成的年龄、服装或特殊形态分别编写完整提示词；按需要提供单张肖像、四视图/多视图角色设定板等图像方案。
- N2D-P10-T04 为核心场景编写无人环境母版提示词；按空间复杂度提供场景多视图宫格、空间白模参考的提示词方案。道具按复杂度提供单体图或多视图宫格；人物站位和剧情调度另归P11/P12。
- N2D-P10-T05 按 `references/image-prompt-delivery.md` 和 `references/asset-sheets-and-isometric-blocking.md` 检查每条提示词能否独立复制执行；按另外两份参考文件审查人物、场景和风格。用户验收后进入P11。

必须遵守：
- `references/asset-image-layout-and-purity.md`（最高优先级：固定资产图版式、背景与纯净纪律）
- `references/visual-style-and-character-assets.md`
- `references/scene-prop-vfx-assets.md`
- `references/image-prompt-delivery.md`
- `references/asset-sheets-and-isometric-blocking.md`

提示词正文只写模型需要看见和生成的内容。人物关系、前世今生、剧情因果、资产ID、镜头编号、制作说明等内部信息放在提示词块之外。每条提示词只对应一个明确图像交付目标；状态变体必须各自完整。场景母版默认无人。宫格图是按资产类型选择的正式交付形式，不得遗漏其设计选项，也不得无差别强制所有资产使用同一种宫格。禁止实际生成图像、视频、音频或声称已经验证生成效果；发现剧本问题须提交用户裁定。
