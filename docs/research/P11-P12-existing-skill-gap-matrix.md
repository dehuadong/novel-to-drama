# P11/P12 现有技能差异矩阵 v0.2
<!-- N2D-RESEARCH-R02-GAP -->
基准：main 59c1617a58d2d5077ee4386fb0b099a15ef912aa。已读P11/P12/P14三个SKILL及其六份references全文。已读取总控、P10、P13入口及八份相关资源，完成接口专题核对。本文件为研究设计，不是正式技能。
## 差异与拟改路径
以下路径均相对于 .agents/skills/；保留用户确认的Seedance默认及扩展适配，取消强制一镜一提示词。现有规则不是设计上限。
|现有路径|现有能力|缺口或冲突|处理|
|---|---|---|---|
|storyboard-development/SKILL.md|T01–05剧本、空间、表演、摄影、逐镜|缺导演情境/情绪选择、动作术法专项、完整模板及条件调用|增强并重组任务锚点；不冻结旧编号|
|storyboard-development/references/acting-and-action-design.md|目标障碍策略潜台词、听者、物理反馈|缺文武三轨、三通道表演、气口、动作动力链、术法渲染及专项预演|保留有效原则，增强表演；复杂动作/VFX按需独立资源|
|storyboard-development/references/blocking-and-spatial-design.md|空间锚、轴线、路径、权力、白模|重复P10白模模板；要求复杂场先制图与文字交付边界冲突；缺群像分组、单实例、动态状态最小模型|白模引用P10唯一模板；按需文字/图提示词；增强调度及状态接口|
|storyboard-development/references/cinematic-shot-design.md|景别机位构图焦点运镜光线、经济性|§6硬编码两作品；缺情境库、情绪锚、构图例外、摄影几何、焦段及运动组合|删除项目专名，继承项目画幅；增强摄影选择库，不设配额|
|shot-prompt-design/SKILL.md|T01–05素材、预演、R2V、执行稿|T04强制镜头一一对应；缺生成段预算、段缝、检查路由|替换T04及相关逐镜表述，按生成段组织；保留默认模型并扩展适配|
|shot-prompt-design/references/seedance-25-text-video-prompts.md|§4参考职责、§5–9摄影光线动作声画、§11负项|§2/10/12单镜限制；§10真人写实硬编码；缺七段式、实际接线、时间轴、段缝|替换单镜模板及验收；通用语义与模型适配分离，继承选定媒介；保留有效参考职责|
|shot-prompt-design/references/storyboard-previsualization.md|高风险按需、多格、图外标签；预演不等于专用首尾帧模式，允许按需参考实际视频尾帧|§6真人写实硬编码，通用模板仅列首末状态，缺逐格独立摄影及动作、空间检查|增强完整预演模板，继承项目媒介；P11负责设计，P12负责可复制提示词，避免双重维护|
|ai-production-prompt-development/SKILL.md|P14覆盖、连续性、展开、终审|T04笼统禁止多机位剪辑|替换为生成段与分镜映射、时间容量、切点及空间一致性检查|
|ai-production-prompt-development/references/prompt-assembly-and-review.md|源稿派生执行稿、事实、连续性、验收状态|§2单镜限制及重复无人条款；§5逐镜审查；P10人物四/八格选型表述待对齐|替换生成段审查；删除重复条款；继承P10模板选型；质量严重度与交付状态分离|
## 共用接口原则
P11世界状态为事实源；镜头投影与生成/剪辑时间分离。P12不重复建库，生成段映射P11镜号及时间区间，允许一镜或多镜；段首取真实状态，段末交接有效变化。七段式为唯一通用候选正文模板，管理信息图外。P14检查不重复P12逐段检查控制器。导演风格共享资源按需调用，不整库投喂。
## 总控、P10、P13接口差异
|路径（相对 .agents/skills/）|现有能力或问题|整改决定|
|---|---|---|
|ancient-text-to-drama/SKILL.md|P12两张路由/成果表仍写逐镜图像及视频|替换为按需预演、生成段提示词及参考接线；保留阶段入口和验收机制|
|ancient-text-to-drama/references/workflow-anchors.md|P11/P12/P14任务范围登记T01–04而入口已有T05；P12逐镜输出|按最终任务定义同步，不改变稳定阶段ID；明确P10资产依赖及生成段映射|
|ancient-text-to-drama/references/phase-validation-spec.md|P12逐镜预演及R2V验收|按需预演、生成段覆盖、模型适配、时间轴及状态交接；保留文本验收|
|visual-asset-prompt-design/SKILL.md|已有P11/P12下游接线|继承，不重写；共享风格接口按R05决定最小改动|
|visual-asset-prompt-design/references/asset-image-layout-and-purity.md|唯一 N2D-P10-M03 模板库，四/八格互斥、五格、白模|冻结已确认版式；P11调用TPL-WHITE-BLOCK，不复制|
|visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md|N2D-P10-M08正交白模、双地标、静态时刻、降级|直接复用；动态路径归P11，白模不控制真实成像|
|visual-asset-prompt-design/references/image-prompt-delivery.md|N2D-P10-M01资产匹配、N2D-P10-M07已明确生成段实际槽位|直接复用；P12接线不另造资产登记|
|visual-asset-prompt-design/references/visual-style-and-character-assets.md|N2D-P10-M09八维及按目标展开，N2D-P10-M02身份|共享风格库映射 N2D-P10-M09，不覆盖既有项目风格及模板；具体路径R05决定|
|visual-asset-prompt-design/references/scene-prop-vfx-assets.md|N2D-P10-M04空间、N2D-P10-M05静态VFX、N2D-P10-M06实体群像|复用事实源，P11动态状态增量，P12转译|
|audio-editing-design/SKILL.md|角色声音、逐句配音、音效配乐、剪辑|T01改读生成段映射；P13负责独立音频提示词和整体剪辑方案|
|audio-editing-design/references/voice-sound-music-editing.md|声线、语义气口、声桥、时间预算；§6按镜头绑定音频|按生成段实际接线；P12段内声画及切点，P13跨段整体混音/剪辑设计，避免重复|
## R02结论
现有六技能入口及十四份资源已进行针对性核对。P10已有生成段接线与唯一白模模板，不能反向退化。P11/P12/P14旧单镜规则及总控输出定义同步替换；P13音频绑定同步。保留阶段ID，任务/模块锚点按R03–R06设计后同步检查相关验证脚本和模板，不假定脚本已核读。R02接口差异分析完成，下一步R03；尚未实施或测试正式技能。


## 模型能力研究结论修订（2026-12-06，优先于旧结论）
此前对参考仓库模型能力的疑问不得直接转化为不采纳结论。依据 P12-video-prompt-design-research.md 第7.4节及末尾官方能力复核记录，Seedance 2.5 的4–30秒、30图/10视频/10音频及多镜头能力作为当前适配设计基线；正式实施时按实际平台接口核对证据及适用范围，保留参考库专业方法，不能以旧技能或旧测试为设计上限。官方证据记录须可追溯，若入口或版本不同则明确差异，不将参考经验误作通用硬限制。500字、3600/4000字及25–30秒建议保留原研究及适用性分析，不直接废弃。计划素材占位合法，当前不要求真实媒体。此次修订影响P10资产规划、P11导演镜头与生成段交接、P12时间轴/素材接线/模型适配、P13声画预算及P14汇编验收；各阶段继承同一能力配置，不重复硬编码。不得将30秒或最大素材数当成每段必须达到的创作指标。I04落实正式能力资源和边界校验，I02/I03先继承能力基线，I05/I06验证跨阶段一致性。未进行实际生成测试。
