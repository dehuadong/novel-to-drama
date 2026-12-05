# P12 视频提示词技能研究设计 v0.1

状态：研究中。仅提示词文本交付；不生成视频、图片、音频，不修改作品。继承P10资产职责及P11分镜研究。

## 1. 已有研究依据
参考仓库 dehuadong/manju-laoli-skill V8.2.0-SLIM：README、sd-feed-engine/SKILL.md、sd-qc-engine/SKILL.md 已读入口；short-drama-director/references/wenxi-wuxi-storyboard-logic.md 已完整核读；sd-storyboard-engine/references/shot-economy-and-acting.md 已读主要章节。尚未核读完整投喂模板与模型适配正文。

## 2. 七段式候选结构
画幅风格→场景资产→核心人物→站位声明→时间轴分镜→音效→强制禁止项。该结构来自参考仓库入口，不是本项目已冻结模板。
拟吸收：段级统一风格与光影、参考素材职责、净初始态、时间轴可见行为、声音与台词同步、针对性约束。管理字段、资产ID、质检记录与实际投喂正文分离；真实素材槽位依平台实际输入确定，不虚构已挂载素材。

## 3. 净初始态
段首只描述第0秒实际存在的位置、朝向、姿态、持物、场景状态；段中和段末结果仅写入对应时间轴。例：木门闭合、人物在门内→推门逐渐开启→跨门槛站在门外。不得在段首提前写门外位置或开启结果。
P10提供场景几何和资产状态；P11提供镜级前后态及站位路径；P12取段首状态、实现动作并继承段末状态。无首尾帧不等于无连续性。

## 4. 台词、表演及声音
逐段保留获准剧本台词与说话人，不擅增删改。重音、停顿、呼吸、视线和表情峰值转为可执行行为，避免工程栏位直接进入正文。听者反应与口型正确区分；画外音、环境声、动作音、人声及音桥按时间组织。配乐是否进入生成段待声音专项研究，不先冻结。
段级光影基准统一，逐镜只写实际变化；镜头景别应能容纳动作主体。一镜一个主要动作目标，时长按实际行为及对白容量设计。

## 5. 项目适配与边界
当前项目选择 Seedance 2.5 全能参考、无首尾帧。平台实际支持的时长、素材数量、语法未独立核验，不把参考仓库25–30秒或其他参数当成官方能力。通用技能不锁死单一模型。
不直接移植五道锁、固定镜数、强制跨段硬切、固定运镜比例、原仓库机检码；保留有叙事意义的画外声、音桥、连续动作衔接。P10 M07的参考职责和实际素材状态继续有效，缺图不阻断文本创作。

## 6. 待研究资源（入口索引，路径待核实）
model-adapters.md、prompt-feeding-checklist.md、feed-mode-and-gates.md、asset-mapping-and-rules.md、segment-continuity-strategy.md、segment-linkage.md、segment-splicing.md、engineering-language-cleanup.md、style-prefix-blocks.md、director-to-prompt-protocol.md、sound-design-template.md、post-music-sound-design.md、continuity-ledger.md、editing-transition-gate.md、quality-gate-review.md。
后续逐份核读，形成完整可投喂模板、接线单、分段连续性与声音模板、候选模块和锚点；对照现有P12技能后再确定整改范围。尚未完成设计验收或提示词测试。
