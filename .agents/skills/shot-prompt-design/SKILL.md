---
name: shot-prompt-design
description: 逐镜图像/故事板预演与 Seedance 2.5 文字视频提示词设计。仅用于已定稿剧本的AI影视制作文本提示词开发。
---

# 逐镜图像与视频提示词设计

<!-- N2D-ENTRY-P12 | skill: shot-prompt-design | phase: N2D-P12 -->

- N2D-P12-T01 读取P11分镜及P10资产，建立镜头与资产版本引用关系。
- N2D-P12-T02 按需编写独立故事板预演提示词，用于审查构图、站位、动作节拍和镜头衔接；详见 `references/storyboard-previsualization.md`。预演画格不是视频首帧/尾帧输入。
- N2D-P12-T03 针对 Seedance 2.5 编写纯文字视频动态提示词，描述主体、场景、连续动作、表演、摄影机、环境反馈及结束状态；遵守 `references/seedance-25-text-video-prompts.md`。不使用首帧/尾帧图片作为视频生成输入。
- N2D-P12-T04 核对跨镜人物面貌、服装、空间轴线、道具、动作接续和提示词可执行性；镜头结束状态以文字描述供后续镜头承接，不依赖尾帧图片。每镜可独立展开为完整文本。未经核实不添加模型专有参数。内容审查及用户验收后进入P13。

本项目视频生成目标为 Seedance 2.5 纯文字提示词，不使用首尾帧图片输入。故事板预演仅作独立导演审查材料。遵守 `references/storyboard-previsualization.md` 与 `references/seedance-25-text-video-prompts.md`。仅登记核心交付及依赖；原位更新，历史由Git保存。禁止实际生成图像、视频、音频或声称成片验证；发现剧本问题须提交用户裁定。
