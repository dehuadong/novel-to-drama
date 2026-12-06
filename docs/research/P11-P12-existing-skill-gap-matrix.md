# P11/P12 现有技能差异矩阵 v0.1
<!-- N2D-RESEARCH-R02-GAP -->
基准：main 59c1617a58d2d5077ee4386fb0b099a15ef912aa。已读P11/P12/P14三个SKILL及其六份references全文。总控、P10、P13接口尚待核读。本文件为研究设计，不是正式技能。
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
|shot-prompt-design/references/storyboard-previsualization.md|高风险按需、多格、图外标签、非首尾帧|§6真人写实硬编码，通用模板仅列首末状态，缺逐格独立摄影及动作、空间检查|增强完整预演模板，继承项目媒介；P11负责设计，P12负责可复制提示词，避免双重维护|
|ai-production-prompt-development/SKILL.md|P14覆盖、连续性、展开、终审|T04笼统禁止多机位剪辑|替换为生成段与分镜映射、时间容量、切点及空间一致性检查|
|ai-production-prompt-development/references/prompt-assembly-and-review.md|源稿派生执行稿、事实、连续性、验收状态|§2单镜限制及重复无人条款；§5逐镜审查；P10人物四/八格选型表述待对齐|替换生成段审查；删除重复条款；继承P10模板选型；质量严重度与交付状态分离|
## 共用接口原则
P11世界状态为事实源；镜头投影与生成/剪辑时间分离。P12不重复建库，生成段映射P11镜号及时间区间，允许一镜或多镜；段首取真实状态，段末交接有效变化。七段式为唯一通用候选正文模板，管理信息图外。P14检查不重复P12逐段检查控制器。导演风格共享资源按需调用，不整库投喂。
## 下一批
核读ancient-text-to-drama、visual-asset-prompt-design及audio-editing-design实际入口和相关资源；核对P10白模唯一模板路径、风格接口、总控任务定义和P13/P14声画责任；再完成R02并进入R03。未修改正式技能或作品，未生成媒体。
