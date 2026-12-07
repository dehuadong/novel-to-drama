# P11/P12 研究覆盖复核与续接计划

当前状态：外部研究覆盖完成；R01章节整合及历史待办清理完成。下列历轮记录仅供追溯，不再作为待办。

## 原计划31份资源复核
按逐项复核口径：完整21、部分2、遗漏6、迁移2。此为历史记录口径，后续以正文核读证据更新，不把入口定位算完成。
- P11遗漏：vfx-rendering-mandate.md；第一批四份导演摄影资源已补全，详见P11研究正文专项补全。
- P12遗漏：prompt-feeding-checklist.md、style-prefix-blocks.md、director-to-prompt-protocol.md、continuity-ledger.md、quality-gate-review.md；部分：feed-mode-and-gates.md、segment-splicing.md。segment-linkage.md、segment-continuity-strategy.md 已迁移，不重复研究。
- 已有动作、空间、故事板、接线、剪辑声音成果继续继承。

## 新增导演风格专项（不得遗漏）
参考库 short-drama-director/references/style-bible/：director-style-catalog-74.md（完整74组目录待逐组核读）、director-param-library.md（14组完整11槽参数，余60组扩展模板）、director-to-prompt-protocol.md、style-prefix-blocks.md（14组成品块）、style-lock-protocol.md、style-bible-spec.md；另研究总控 scripts/style-lock-ladder.py。已初查参数库、协议、成品块、交付规范，尚未完整核读。14组编号01/06/07/09/10/12/33/39/52/64/65/66/71/72。不能将74目录误称74成品。研究完整目录、14组参数和成品、余60组扩展机制、11槽转译、推荐选型、题材承载、冲突验收、P10接口及共享资源锚点。独立研究文档拟为 director-style-library-research.md；不擅自承诺60组均已参数化或已测试。

## 执行顺序
1. 导演决策与摄影补全（四份）：完成，提交459625fda3cae7edb676a4c4fc5767c77999d0c5。
2. 完整74组导演风格专项（上述七项资源）：下一批。
3. VFX特效表现。
4. 投喂与连续性补全（checklist、ledger、两份剩余正文）。
5. quality-gate-review 与成果整理：合并P11重复第10节、P12重复第7节，统一版本及过时待办，汇总完整模板和覆盖矩阵；核实各条研究证据。
6. 对照现有技能，设计模块锚点、调用关系及整改范围，形成v1.0研究和实施交接；验收合并研究PR后再独立技能整改。

## 已确认边界
P10 main 已支持四格16:9与八格3:2，用户选择、互斥使用；撤销重复整改建议，不重制资产。继承P10风格、白模和参考职责。Seedance 2.5 全能参考、无首尾帧强制依赖；仅提示词交付。古装仿古对白按场景和用户文风允许，不默认强制或禁止。正式技能不写第三方库名称，不移植审批门禁、固定镜头/动作配额或未经核验平台限制。研究不修改正式技能和作品，不恢复批量创作。每批先落盘再继续。当前新增计划不是已完成正文研究。

## 导演风格专项续接更新
独立文档 director-style-library-research.md 已创建并更新v0.2（601ee0b、9af6dec）。74组目录、14组参数卡、14组STYLE及14组PERFORMANCE、60组扩展规则正文已核读；60组未独立参数化。转译协议、选型协议、交付规范仍待补读余文；推荐脚本未读。新增依赖 style-archetype-taxonomy.md、style-fit-and-combat-matrix.md 待核。下一轮继续上述协议与推荐机制，核对P10接口。原31份统计中style-prefix-blocks.md已完成，director-to-prompt-protocol.md由遗漏转部分；现完整22、部分3、遗漏4、迁移2。以本节更新为准，不重复前轮正文。

## 导演风格专项 v0.3 续接
提交48ef694：五份协议/分类/矩阵正文及推荐脚本已完整核读，P10 的 N2D-P10-M09 已实核。目录74、推荐记录48、完整卡14；34有推荐无完整卡、26仅目录。缺26编号及源码缺陷详见独立研究文档v0.3。原31资源覆盖更新：完整23、部分2、遗漏4、迁移2（director-to-prompt-protocol已完成）。下一批按34+26分批设计60组完整候选参数卡，明确原创推导与源数据、媒介、适配风险、11槽及转译；不得称源已有60成品或实测。完成后再进入VFX专项及其余原计划缺口。未改正式技能、未运行参考脚本、未生成媒体。

## v0.5 参数覆盖完成
第二批 style-cards/extension-B-26.md 提交206a429；第一批34与第二批26均回读通过11槽、锚点检查，合计60唯一扩展ID，与14源卡合计74唯一ID，01–76排除67/70，无缺号或额外号。74为目录条目非74独立作者。38/44及28/68同人，51/75/76源名待核。60卡为原创候选语义设计，非源完整成品或实测；尚需统一适配风险、媒介、参考职责、STYLE/PERFORMANCE转译及跨卡审查。下一批全库审查与共享资源锚点设计；随后回到VFX及原31资源剩余缺口。不改正式技能或作品。

## v0.6 全库交叉审查
提交1f01d46修正28号非视觉禁项；0af3bce新增 style-cards/style-library-audit-and-translation.md，74唯一媒介索引、风险分类、参考职责统一、STYLE/PERFORMANCE共享转译模板、候选调用锚点及逻辑样例。51/75/76源名未外部核实；14源卡未迁移为统一独立卡，60扩展未逐卡生成成品块，推荐索引尚未实施或运行。下一轮以共享模板做代表性文本转译验收及专项交接，避免重复编制74组；随后回原计划VFX及P12缺口。未改正式技能、作品或生成媒体。

## v0.7 风格专项研究收尾
新增 style-cards/style-translation-tests-and-handoff.md（60a7e7d及初态修正），六类代表性人工文本案例及交接。回读修正茶盏初态重复、动作输入与输出不一致。研究设计覆盖完成，未执行自动推荐、媒体生成或正式技能实施；14源卡统一迁移、60候选按需成品转译、名称待核及实现测试保留实施任务。下一轮回原计划 vfx-rendering-mandate.md，之后投喂检查、连续性台账、两份部分正文及质量门。不得重复扩展风格研究。

## VFX专项续接
0785caf 已完整核读 vfx-rendering-mandate.md，P11研究补入概念/结构/渲染三层、五手法媒介适用、可选分层、色彩可辨、冲击帧限制、P10/P11/P12接口及三媒介文本对照。原31资源现完整24、部分2、遗漏3、迁移2；P11原16项覆盖完成（尚待整合验收）。下一轮 prompt-feeding-checklist.md，随后 continuity-ledger.md、feed-mode-and-gates.md及segment-splicing.md剩余正文、quality-gate-review.md。未改正式技能或作品，未生成媒体。

## 投喂检查专项续接
859c37b 完整核读 short-drama-director/references/prompt-feeding-checklist.md（原sd-qc-engine路径404），六步与1–37项及契约已分析，新增六个候选检查锚点、记录模板、8反例设计；未运行源脚本。原31资源完整25、部分2、遗漏2、迁移2。下一轮 continuity-ledger.md（先核实实际路径），随后两份部分正文及quality-gate-review.md。研究成果已落盘，未改正式技能/作品。

## 连续性台账专项续接
 a1c118f 完整核读 sd-qc-engine/references/continuity-ledger.md，P12研究新增最小状态模型、四候选锚点、三账分离、责任路由、证据及文本对照。P11既有动态台账为事实源，P12不重复建库；未改正式技能或作品。原31资源完整26、部分2、遗漏1、迁移2。下一轮补全 feed-mode-and-gates.md 末尾及 segment-splicing.md D2至§8未读区间，随后 quality-gate-review.md，最后整合及实施交接。

## 投喂与分段补读续接
b045294 补读 feed-mode-and-gates.md 7500至末尾、segment-splicing.md 6500至末尾，补齐气口、增强、段缝分流、剪辑余量、小道具信息面/单实例、五运镜组合、六逻辑案例；不采纳截图/首尾帧/固定余量/未经核实删帧及MOV能力。原31资源完整28、部分0、遗漏1、迁移2。下一轮 quality-gate-review.md（核实路径），随后整合去重、现有技能差异及正式实施交接。未改正式技能/作品，未运行媒体或源脚本。

## 质量门专项完成与整合入口
6ab0b8f 完整核读 short-drama-director/references/quality-gate-review.md（原路径404），新增Q0/Q1/Q2候选等级、污染专检、声音优先关系、依赖复验、12类反馈诊改及证据分离。原31项最终覆盖29完整、2迁移指针（正文已并入segment-splicing），部分0、遗漏0。停止扩大外部研究。下一轮整合P11/P12重复章节、版本标题及过时状态，统一31项覆盖表及导演风格专项引用；再对照main现有技能，设计模块/标记锚点/模板归并及实施交接。PR72仍为研究范围，不改正式技能或作品，不执行源脚本或媒体生成。


## R01 统一覆盖矩阵（最终口径）
<!-- N2D-RESEARCH-COVERAGE-FINAL -->
原31项重点资源：29完整、2迁移、0部分、0遗漏。以下P11名单为依据现存研究正文重建的16项索引，尚需与原始计划逐项核对；P12名单来自原第6节。其他已研究动作资源仍保留在P11正文，不计入本表。

|阶段|资源（.md）|研究正文位置|状态|
|---|---|---|---|
|P11|context-mapping|§2|完整|
|P11|emotion-anchor-table|导演决策补全|完整|
|P11|forbidden-zone-whitelist|构图例外库|完整|
|P11|shot-economy-and-acting|§3及表演补全|完整|
|P11|wenxi-wuxi-storyboard-logic|§4|完整|
|P11|camera-specs-15rules|§9|完整|
|P11|short-drama-camera-system|§9及摄影补全|完整|
|P11|blocking-direction|§10|完整|
|P11|crowd-behavior-direction|§10|完整|
|P11|scene-space-adaptation|§10|完整|
|P11|storyboard-sheet-template|§11|完整|
|P11|plot-deduction-grid|§11|完整|
|P11|p45-previs-storyboard|§11|完整|
|P11|combat-construction|§12|完整|
|P11|xuanhuan-elements-vfx|§12–13|完整|
|P11|vfx-rendering-mandate|VFX专项|完整|
|P12|model-adapters|§7|完整|
|P12|prompt-feeding-checklist|投喂检查专项|完整|
|P12|feed-mode-and-gates|§7–8及投喂补全|完整|
|P12|asset-mapping-and-rules|§8|完整|
|P12|segment-continuity-strategy|§9及分段补全|迁移|
|P12|segment-linkage|§9及分段补全|迁移|
|P12|segment-splicing|§9及分段补全|完整|
|P12|engineering-language-cleanup|§7|完整|
|P12|style-prefix-blocks|导演风格研究|完整|
|P12|director-to-prompt-protocol|导演风格研究|完整|
|P12|sound-design-template|§10|完整|
|P12|post-music-sound-design|§10|完整|
|P12|continuity-ledger|连续性台账专项|完整|
|P12|editing-transition-gate|§10|完整|
|P12|quality-gate-review|质量门专项|完整|

迁移指针正文归属：short-drama-director/references/segment-splicing.md；两指针分别位于 sd-storyboard-engine/references 与 sd-feed-engine/references。prompt-feeding-checklist.md、quality-gate-review.md 位于 short-drama-director/references；continuity-ledger.md 位于 sd-qc-engine/references。

导演风格专项独立索引：director-style-library-research.md、style-cards/extension-A-34.md、extension-B-26.md、style-library-audit-and-translation.md、style-translation-tests-and-handoff.md。74编号覆盖（14源卡、60候选），非74实测；六组文本案例仅一组完整七段式。正式技能实施、名称核验及媒体实测不属于已完成研究。

R01章节归并（86da784、5b206f3）、覆盖索引（64487fd）、历史待办清理（521215f、b4701f3）均已提交读回。对照交接提交2b79a36：P11表格行49、P12表格行10，原有锚点1及4均保留。最早P11正文71b661b仅列研究方向，未找到独立16项原始清单；因此本表是可追溯的重建索引，不声称原始名单独立验收。保留此证据限制，不重复外部研究；R02可开始现有技能差异分析。


## R02–R06 整改原则（用户确认）
<!-- N2D-RESEARCH-REFORM-PRINCIPLE -->
现有技能是差异分析对象，不是研究成果必须服从的规范。按专业研究成果判断保留、增强、替换、合并或删除；允许调整任务顺序、模块、产物、模板及调用锚点，不为兼容旧设计保留冲突执行路径。P12取消强制一镜一提示词，按生成段组织一个或多个镜头，七段式时间轴承载镜头与动作；P11镜头仍为导演设计单位，P14同步替换禁止多机位剪辑的笼统规则，检查有意剪辑、空间连续性和导演意图。保留Seedance 2.5默认及可扩展模型适配机制。用户已确认的项目约束和P10模板继续有效；本条为研究实施设计原则，不表示正式技能已经修改。


## 模型能力研究结论修订（2026-12-06，优先于旧结论）
此前对参考仓库模型能力的疑问不得直接转化为不采纳结论。依据 P12-video-prompt-design-research.md 第7.4节及末尾官方能力复核记录，Seedance 2.5 的4–30秒、30图/10视频/10音频及多镜头能力作为当前适配设计基线；正式实施时按实际平台接口核对证据及适用范围，保留参考库专业方法，不能以旧技能或旧测试为设计上限。官方证据记录须可追溯，若入口或版本不同则明确差异，不将参考经验误作通用硬限制。500字、3600/4000字及25–30秒建议保留原研究及适用性分析，不直接废弃。计划素材占位合法，当前不要求真实媒体。此次修订影响P10资产规划、P11导演镜头与生成段交接、P12时间轴/素材接线/模型适配、P13声画预算及P14汇编验收；各阶段继承同一能力配置，不重复硬编码。不得将30秒或最大素材数当成每段必须达到的创作指标。I04落实正式能力资源和边界校验，I02/I03先继承能力基线，I05/I06验证跨阶段一致性。未进行实际生成测试。
