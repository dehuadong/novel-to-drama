---
name: ai-production-prompt-development
description: 总控、阶段路由及全量提示词验收。仅用于已定稿剧本的AI影视制作文本提示词开发。
---

# 总控、阶段路由及全量提示词验收

<!-- N2D-ENTRY-P14 | skill: ai-production-prompt-development | phase: N2D-P14 -->

P10—P13分别调用 visual-asset-prompt-design、storyboard-development、shot-prompt-design、audio-editing-design 的 N2D-ENTRY-P10—P13；每阶段以上一阶段 accepted 为门禁，P10以P9正式剧本为输入。只生产文本，不绑定模型，不生成媒体，不修改剧本。公共资产以稳定ID和版本复用；镜头以项目/集或场/镜头ID定位。跨作品只共享确实一致的资产，差异建立变体。
- N2D-P14-T01 全量核对剧本、分镜、镜头提示词与声音剪辑覆盖，检查对白、动作、情节和时长预算。
- N2D-P14-T02 检查引用可解析、版本一致、状态连续、故事板预演与动态描述相容，并确认视频提示词不依赖首帧/尾帧图片，逐项消除冲突。
- N2D-P14-T03 将公共资产引用展开为独立可复制的完整提示词，按作品及集/场组织最终包，保留可维护源文件；展开产物由源文件派生，不另行编辑。
- N2D-P14-T04 内容审查并提交用户验收；只验证文本完整性、准确性和可执行性，不声称实测生成或成片通过。

终审遵守 `references/prompt-assembly-and-review.md`。本项目 Seedance 2.5 视频生成采用纯文字提示词，不使用首尾帧图片输入。仅登记核心交付及依赖；原位更新，历史由Git保存。禁止实际生成图像、视频、音频或声称成片验证；发现剧本问题须提交用户裁定。
