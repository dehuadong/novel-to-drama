# Seedance 2.5 全能参考（R2V）适配
<!-- N2D-P12-ADAPTER-SEEDANCE25 -->

本文件只记录Seedance 2.5适配事实及入口差异。通用七段式正文唯一来源为 [N2D-P12-M05](video-prompt-template.md)；生成段规划见 [N2D-P12-M02](generation-segment-planning.md)，参考职责见 [N2D-P12-M03](reference-asset-mapping.md)。

## 当前项目选型
当前项目已选Seedance 2.5全能参考（R2V），无首尾帧作为当前工作路线。R2V不等于纯文字输入，也不等于专用首帧/首尾帧任务。模型具备其他任务能力，不代表本项目自动切换。用户选型优先，已有项目不自动迁移。

## 官方能力及证据边界
|能力|已核实信息|适用边界|
|---|---|---|
|生成时长|4–30秒|BytePlus ModelArk Seedance 2.5文档；具体入口/版本仍需核对|
|参考数量|最多30图、10视频、10音频，合计最多50|Seed官方发布与BytePlus文档；能力上限不是每段目标|
|参考音视频时长|参考视频/音频总时长限制30秒|BytePlus文档，按其输入定义|
|多模态能力|图像、视频、音频组合参考；多主体、多场景、多镜头|按官方文档所述能力使用，仍须明确每项素材职责|
|其他任务|支持首帧/首尾帧、编辑、延长及尾帧返回等能力|当前项目不默认使用这些专用任务模式|
|提示词长度|Runway入口说明15000字符|仅为Runway平台信息，不推广为Seed官方或所有入口限制|
|创作建议|25–30秒|参考创作建议，不是硬下限或每段目标|
|500/3600/4000字|不同来源/入口存在不同说法|未证实统一硬限制，具体入口按需核实|

官方来源：
- Seed官方发布（2026-07-31）：https://seed.bytedance.com/zh/blog/one-take-creation-flexible-referencing-introducing-seedance-2-5
- BytePlus ModelArk： https://docs.byteplus.com/zh-CN/docs/modelark/seedance-2-5
- Runway平台说明：https://help.runwayml.com/hc/en-us/articles/53542207042323-Creating-with-Seedance-2-5

## 使用规则
1. 每次具体投喂前确认实际平台入口、模型版本、任务模式及入口可见参数；将来源证据与适用入口绑定。
2. 不把BytePlus参考音视频时长或Runway字符限制推广到其他入口。
3. 不把参考素材数量上限当作必须配额；按生成段实际需要选择素材。
4. 当前无首尾帧路线不禁止未来按需规划上一段实际尾帧/关键帧作为全能参考；未生成时只登记计划引用，不虚构真实文件、@图号或挂载状态。
5. 模型适配负责入口、模式、能力与格式；通用七段式、叙事意图、空间、表演、连续性和声画规则不在此重复。
6. 未实际生成视频，不报告成片效果、像素连续、真实时长或模型执行成功。
