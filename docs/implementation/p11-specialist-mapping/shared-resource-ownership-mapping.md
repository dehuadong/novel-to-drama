# I01-D-02 跨专业共享资源责任、路径与必读条件映射

## 1. 批次定位与核验基线

- 父工单：Issue #244；子批次：I01-D-02。
- 目标：核对共享资源候选、既有跨专业资源与B/C已识别共享方法的实际存在状态、唯一责任归属、消费者、触发条件、引用关系、重复/禁止建设边界。
- 当前集成基线：`b268d350e5ff89d6ad122aac62eb362e28521c89`（PR #270合并后）。
- 参考研究固定树：`dehuadong/manju-laoli-skill@5b7befe9d5ecde9ee4e624adf4456d4fe89aca2f`。
- 依据：正式八包实施设计第2—8节、R01—R07、I01-A来源清单、I01-B交叉验收、I01-C-01—C-04映射、I01-D-01导演/故事板核心映射、七维审查框架D1—D7。
- 本批仅做资源责任/路径/触发/依赖映射；不创建共享资源正文，不改技能正文、description、总控路由、task-definitions、resource-registry、机械锚点、schema、校验器或作品产物；不决定I01-F建设先后顺序。

### 1.1 当前项目实际文件与Blob SHA

| 当前项目文件 | Blob SHA | 当前责任/用途 |
|---|---|---|
| `.agents/skills/storyboard-development/references/storyboard-and-state-templates.md` | `ad9adc0037157a3bba3bf6e9bca068771c9b8199` | P11 M07/M08/M09；镜头/状态/面板/故事板/整场审查的现有核心事实源 |
| `.agents/skills/storyboard-development/references/action-and-combat-design.md` | `2f6669aa6db7bd4197ad4822a0c4825206cee823` | 现有P11 M05通用动作构思、动作因果、多人与负载诊断；当前旧入口仍有效 |
| `.agents/skills/storyboard-development/references/blocking-and-spatial-design.md` | `cf7635f6c9c41cc74f282b79815abd9f47933f7e` | 现有P11 M02空间/调度基线；复杂空间复用P10白模 |
| `.agents/skills/storyboard-development/references/cinematic-shot-design.md` | `5506c2e4ba084c770230f152593a128fe33a906a` | 现有P11 M04摄影基线；后续由CAM深化，不建立第二套通用摄影正本 |
| `.agents/skills/storyboard-development/references/director-decision-and-beats.md` | `f140fb6fa7744fe12f3251887180dbff91eb2424` | P11 M01导演节拍及TPL-BEAT |
| `.agents/skills/shot-prompt-design/references/generation-segment-planning.md` | `7d723c18080ac196ef8d72fa5255cafd1cf3634a` | P12 M02生成段/时间域/容量规划及TPL-SEGMENT |
| `.agents/skills/shot-prompt-design/references/segment-continuity-and-editing.md` | `98a030c2c9824a32bb45736b5b6ef02e7169db3d` | P12 M06生成段跨界连续性与模型编译；不取代P11导演切点授权/EDIT剪辑方案 |
| `.agents/skills/shot-prompt-design/references/audio-and-dialogue-sync.md` | `d37c78e7f42746d16c5394fd38922615ec9deb9e` | P12 M07段内对白/声音同步及P12/P13分工 |
| `.agents/skills/audio-editing-design/references/voice-sound-music-editing.md` | `a098062796d772ffd7744f094245c62bbe06305d` | P13 M01—M04声线、配音、环境声、动作音效、音乐Cue、声音剪辑事实 |
| `.agents/skills/visual-asset-prompt-design/references/asset-image-layout-and-purity.md` | `adabf99e686f4bcbebbbe32a05aea7849515fa26` | P10模板唯一事实源，含N2D-P10-TPL-WHITE-BLOCK |
| `.agents/skills/visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md` | `0b1dc15a5f8cc829b35956c7f2504dee9aaa3be7` | P10 M08多视角空间/正交白模方法 |
| `.agents/skills/visual-asset-prompt-design/references/style-library/fit-and-selection.md` | `583a21c405e79fd19503b0212be61af6cc47abcc` | P10共享风格选型/适配 |
| `.agents/skills/visual-asset-prompt-design/references/style-library/translation.md` | `078a0fac7552027d7ac8f3f8d843f4d012871334` | P10风格参数转译及跨阶段编译接口 |
| `.agents/skills/ai-production-prompt-development/references/prompt-assembly-and-review.md` | `5cc2fd9dd9ec0d13e74a6fad2422bd080f7e8198` | P14跨阶段提示词组装/交付审查，不替代P11专业审查 |

上述是当前集成分支中确实存在的项目文件。下表另列的八包目标路径是实施设计中的目标/候选路径；因正式八包技能尚未建设，不能把这些目标路径写成当前已存在文件。

## 2. 状态分类口径

| 状态 | 判定 |
|---|---|
| 已存在且可引用 | 当前项目树存在具体文件/锚点，且责任边界明确；本批可直接登记为现有责任源 |
| 现有文件分散覆盖 | 能力分布在多个当前项目文件/阶段资源中；需按职责分别引用，不应假设已有独立共享契约 |
| 来源已映射、项目目标文件尚未建设 | 固定参考仓库来源和B/C映射已存在，但目标八包目录/文件尚不存在；后续技能建设时按映射实施 |
| 候选待决 | 设计列有候选共享文件，但当前项目不存在；是否抽取/新建留I01-F准入决策，不在本批创建 |
| 不应重复建设 | 已有唯一事实源或明确责任包；另建副本会产生竞争规则、状态账、模板或执行入口 |

## 3. 共享资源责任总表

### 3.1 核心共享契约及候选文件

| 资源/候选 | 当前真实项目路径/证据 | 唯一责任归属 | 生产者与消费者 | 必读触发 | 状态与处理 |
|---|---|---|---|---|---|
| 世界状态契约（设计候选 `storyboard-development/references/shared/world-state-contract.md`） | 当前权威基线为 `storyboard-development/references/storyboard-and-state-templates.md` 的N2D-P11-M07 / N2D-P11-TPL-STATE；BLOCK旧模块亦明确引用M07，不另建道具/群像/连续性台账 | P11 M07；未来若抽取共享契约，仍由P11世界状态事实源负责，不能另设控制器 | 生产者：P11整场导演/M07；消费者：ACT、CAM、BLOCK、EDIT、REAL、MARTIAL、FANTASY；P12只引用入口/出口状态和事件范围；P13只引用声音相关范围；P14核验 | 任何会改变人物/道具/场景/位置/朝向/姿态/持有/穿戴/伤损/持续术法等世界事实的设计、诊改、审查，必须读取M07及TPL-STATE；无变化不创建事件 | **候选文件不存在；现有M07已存在且可引用。** 不立即创建第二份world-state-contract；I01-F判断是否有必要抽取薄契约。M07继续唯一事实源 |
| 跨专业专业审查契约（设计候选 `storyboard-development/references/shared/professional-review-contract.md`） | 当前P11 M09位于 `storyboard-and-state-templates.md`；七个专业包各自的模板/审查映射；P12 M08为P12提示词唯一质量审查；P14有跨阶段交付审查 | 分层所有权：P11 M09负责整场专业审查协调；各专业包负责本专业语义标准；P12 M08负责提示词质量；P14负责跨阶段验收 | 生产者：各责任专业包按职责维护审查方法；消费者：P11整场导演、各包T03、P12/P13/P14按各自边界 | 新建/诊改/审查专业交付时读取对应包完整方法与审查资源；整场审查调用M09；P12提示词审查调用P12 M08；跨阶段交付调用P14 | **候选文件不存在；现有审查能力分散覆盖。** 允许共享“证据、授权写回、责任源、影响范围、复验、计划/实际媒体状态”等通用协议，但不得把专业判据压成统一清单，不得复制P12 Q0/Q1/Q2或P14规则，也不得将D1—D7技能开发审查框架混作作品专业审查。是否抽取薄契约留I01-F |
| 通用动作构思与负载（设计候选 `storyboard-development/references/shared/combat-construction-and-load.md`） | 当前项目存在旧P11 M05 `storyboard-development/references/action-and-combat-design.md`；固定来源资源在参考仓库，I01-B已映射combat-construction、combat-intensity-guardrails、combat-rhythm-and-load-guardrails、combat-iron-laws等 | 跨机制通用动作构思/因果/影视负载方法由P11共享资源负责；具体物理格斗/武侠兵器/超自然术法机制分别由REAL/MARTIAL/FANTASY负责 | 生产者：未来共享动作构思资源；消费者：REAL、MARTIAL、FANTASY三包；BLOCK提供空间/路径约束，ACT提供人物反应，CAM提供摄影，P12只负责模型/生成段负载 | 任务包含复杂身体动作、兵器动作、对抗/多人行动或动作结果诊断时，读取通用构思与因果/负载方法；纯文戏、无复杂动作任务不装配 | **候选文件不存在；现有P11 M05分散覆盖，来源方法已映射。** 保留一个共享通用方法入口，三动作包深化机制，不各自复制完整通用流程。P12生成容量/时间预算仍归P12，不与P11动作复杂度混为一谈。新文件及最终路径留I01-F |
| 七维技能系统审查框架 | `docs/standards/skill-system-comprehensive-audit-framework.md` | 技能开发审查标准，不是影视专业审查方法 | 生产者：技能系统标准；消费者：I01及后续技能设计/实施审查 | 技能开发、设计包审查、七维验收时必读 | **已存在且可引用，但严格排除在professional-review-contract的替代/合并之外。** 不移入P11技能正文，不当作场次专业审查清单 |

### 3.2 横向专业共享方法

| 能力/资源 | 当前路径或已映射来源 | 唯一责任归属 | 生产者与消费者 | 必读触发 | 状态与边界 |
|---|---|---|---|---|---|
| 通用摄影系统 | 当前P11旧基线：`storyboard-development/references/cinematic-shot-design.md`；来源映射：`short-drama-camera-system.md`、`camera-action-specs.md`、`camera-specs-15rules.md`、`camera-specs-15modes.md`等 | CAM（N2D-ENTRY-P11-CAM / N2D-P11-CAM-M01—M07） | 生产者：CAM；消费者：整场导演、ACT、BLOCK、EDIT及REAL/MARTIAL/FANTASY（动作包只提供专项镜头意图） | 需要选择景别/机位/摄影几何/焦段光学/运镜/构图/光影/镜间摄影连续性时，读取CAM对应完整模块；无摄影任务不强制装配所有CAM资源 | 当前旧P11 M04可引用；CAM目标技能文件尚未建设。摄影几何/焦段/运镜不得在动作包内建立第二套通用正本；EDIT只决定剪辑，不替代镜内摄影 |
| 群像行为与群体事务 | 来源 `short-drama-director/references/crowd-behavior-direction.md`（SHA `535afeba88efb6f7d3edc52ad90536fd3d83534d`）；当前项目旧P11 M02/M05及ACT映射中已有共享职责说明 | BLOCK拥有群像启闭、空间区域、群体事务分配及行为组织；ACT拥有有身份角色的个体动机/反应；CAM拥有画框可见性 | 生产者：BLOCK共享群像资源；消费者：ACT、CAM、REAL/MARTIAL/FANTASY群战任务、P11总控；P12仅转译已确定的可见行为 | 场景确有多人互动、围观/旁听/背景事务、群体反应、战线/队列/群战，或用户要求调整群像时，必须读取BLOCK群像资源；按需调用ACT个体表演与CAM可见性。公共空间不自动添加群像 | 来源已映射；目标共享目录 `scene-blocking-design/references/crowd/` 尚不存在。ACT不得复制群像流程；P10群像外观资产与P11群像动态行为分离；不迁移C40/C35等外部机检编号/阈值 |
| 剪辑策略、切点与转场 | 来源 `short-drama-director/references/segment-splicing.md`（SHA `c3e33cd743ec412b16055043c478676f6252f51b`）、`creative-transition-library.md`（`f3571e43e95ac8006df37174357b3b101ca249af`）、`camera-transitions-6types.md`（`c4ce21732ce325f730f4d5bd59a8c2cc507bf2a6`）；项目现有P12 M06负责生成段连续性编译 | EDIT（N2D-ENTRY-P11-EDIT / N2D-P11-EDIT-M01—M06）；P11导演保留切点/禁切授权 | 生产者：P11导演确定叙事切点意图，EDIT生产剪辑方案；CAM提供镜内运动/遮挡素材，BLOCK提供空间状态，P12提供生成段映射，P13提供声音剪辑事实 | 任何切点/禁切区、镜头组接、节奏/省略、跨镜/跨场/跨段剪辑意图、基础/创意转场、J/L切/声桥/静默调整时读取EDIT相应模块；仅模型段长/时间域问题读取P12 M02/M06 | 来源已映射；目标EDIT技能路径尚不存在。P12 M06不等于EDIT：P12管理生成段边界/模型时间，EDIT管理剪辑意图/组接；P13管理声音剪辑/音轨 |
| 镜头经济与表演协同 | 来源 `sd-storyboard-engine/references/shot-economy-and-acting.md`（SHA `3a6dfd37f3806cc83335735f8140b9755a987d30`），水平清单同时指向ACT和EDIT | 分工共享：ACT负责表演是否成立/反应；EDIT/P11导演负责镜头是否冗余、组接是否需要；CAM负责摄影表现 | 生产者：ACT与EDIT各自职责；消费者：整场导演、ACT、EDIT、CAM | 角色反应、长台词镜头经济、非人物镜头用途、镜头冗余或剪辑诊改时按问题调用；不能因资源同时被两包引用就复制整份正本 | 来源已映射；目标方法分别归ACT与EDIT的对应模块/交叉引用，禁止建立第三个“镜头经济共享引擎”；不迁移非人物镜头百分比等固定配额 |
| P10静态空间/白模接口 | `visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md`（SHA `0b1dc15a5f8cc829b35956c7f2504dee9aaa3be7`）；唯一模板位于 `asset-image-layout-and-purity.md`（SHA `adabf99e686f4bcbebbbe32a05aea7849515fa26`，锚点N2D-P10-TPL-WHITE-BLOCK） | P10 N2D-P10-M08及N2D-P10-TPL-WHITE-BLOCK | 生产者：P10；消费者：BLOCK为主要消费者，CAM及复杂空间动作任务按实际需要读取固定空间事实 | 多层/多区/垂直空间关系且文字基准不足，或任务明确需要白模辅助时，完整读取P10 M08及唯一模板；否则明确不调用 | **已存在且可引用。** BLOCK不复制白模模板/几何规则，不新建P11白模目录；没有实际白模仍可用文字/二维描述完成设计 |
| P10风格选型与风格转译 | `style-library/fit-and-selection.md`（SHA `583a21c405e79fd19503b0212be61af6cc47abcc`）、`style-library/translation.md`（SHA `078a0fac7552027d7ac8f3f8d843f4d012871334`） | P10 N2D-STYLE-FIT / N2D-STYLE-TRANSLATE | 生产者：P10；消费者：P11总控、ACT/CAM/BLOCK/REAL/MARTIAL/FANTASY/EDIT按其任务消费已锁定风格 | 需要选择/核对适配或将已确认风格参数转译到专业资产对象时读取对应P10资源；P11专业设计仅继承，不重新选型 | **已存在且可引用。** 不在P11专业包重建风格卡、颜色主档或跨阶段风格转译 |
| P11统一模板族 | `storyboard-and-state-templates.md`、`director-decision-and-beats.md`、`action-and-combat-design.md`、`spell-and-vfx-design.md` | P11现有模板正本：TPL-BEAT/ACTION/SHOT/SPACE/STATE/PANEL/VFX；M07/M08/M09各自管理模板内容 | 生产者：P11；消费者：所有P11专业包；P12按映射消费P11镜/相位/状态/面板引用 | 按交付对象调用：节拍→TPL-BEAT；动作→TPL-ACTION；逐镜→TPL-SHOT；空间→TPL-SPACE；世界状态事件→TPL-STATE；故事板→TPL-PANEL；真实VFX事件→TPL-VFX | **已存在且可引用。** 不在ACT/CAM/BLOCK/EDIT/动作包复制模板全文或建立平行表；现有resource-registry已登记对应锚点 |
| P12生成段与提示词编译 | `shot-prompt-design/references/generation-segment-planning.md`（SHA `7d723c18080ac196ef8d72fa5255cafd1cf3634a`）、`video-prompt-template.md`、`segment-continuity-and-editing.md`、`audio-and-dialogue-sync.md` | P12 M01—M08；尤其M02生成段、M05唯一七段式、M06跨段连续性、M07段内声音同步 | 生产者：P11各专业包提供已批准的导演/动作/摄影/调度/剪辑事实；P12负责编译；消费者：P12生成任务 | P11设计交付后进入P12；若需生成段规划、模型容量/时间域、跨段连续、七段式或段内声音同步，按P12任务触发完整读取 | **已存在且可引用。** P11专业包不得复制七段式、模型参数、生成段规划或P12时间域规则；P12不得反向创建P11剪辑点 |
| P12质量审查 | `shot-prompt-design/references/prompt-quality-review.md`（SHA `6b0f8e4da3c541ec2b7ddb4a75e42b64b5fe5d6f`） | P12 M08，P12唯一提示词质量审查路由；P14复用 | 生产者：P12；消费者：P12 T04/T05及P14交付复核 | P12提示词诊改、审查、交付前检查时必须读取；P11专业审查不得用它替代 | **已存在且可引用。** 不在P11创建第二套提示词质量控制器 |
| P13声音/音乐/后期剪辑 | `audio-editing-design/references/voice-sound-music-editing.md`（SHA `a098062796d772ffd7744f094245c62bbe06305d`） | P13 M01—M04；独立声音、配音、音乐Cue、声音剪辑/混音事实 | 生产者：P13；消费者：ACT/EDIT/P11可引用声音意图；P12 M07与P13通过既有引用协作 | 角色声线/逐句配音/环境声/动作音效/音乐Cue/跨段声桥/混音/版权核验存在时按P13任务触发；单一简单音乐意图不强制建Cue Sheet | **已存在且可引用。** P11只记录声音意图；P12保留段内同步事实；P13独立后期声音事实，不重复建立音轨/Cue/对白台账 |
| P14跨阶段综合审查 | `ai-production-prompt-development/references/prompt-assembly-and-review.md`（SHA `5cc2fd9dd9ec0d13e74a6fad2422bd080f7e8198`） | P14 M01—M05 | 生产者：P14；消费者：跨阶段交付与P14任务 | 进行P14完整交付包、提示词组装、跨阶段声音/连续性/交付审查时调用 | **已存在且可引用。** P11 M09和各专业包不能替代P14；P14也不回写专业包内部方法 |

## 4. 固定参考仓库共享来源逐项归属

本节把I01-A的54项整场导演/共享来源清单、33项横向专业来源清单及37项动作来源清单中已识别的跨包/跨阶段共享条目，映射到上表责任。来源Blob SHA沿固定树，不因参考仓库后续分支变化而漂移。

| 固定来源资源（完整路径） | 固定Blob SHA | 项目责任/消费者 | 触发及处置 |
|---|---|---|---|
| `short-drama-director/references/crowd-behavior-direction.md` | `535afeba88efb6f7d3edc52ad90536fd3d83534d` | BLOCK共享资源；ACT个体行为；CAM画框可见性；REAL/MARTIAL/FANTASY群战按需引用 | 群像实际存在或用户要求时读取；不复制群像流程、不迁移外部C40/C35检查码 |
| `sd-storyboard-engine/references/shot-economy-and-acting.md` | `3a6dfd37f3806cc83335735f8140b9755a987d30` | ACT、EDIT、CAM按各自责任分工 | 表演反应/镜头冗余/剪辑经济问题时按问题调用；不建立第三套镜头经济引擎 |
| `sd-storyboard-engine/references/short-drama-camera-system.md` | `37b7e56142a2b15ed0bb59292a28a8cb8d09e8b8` | CAM正本 | 摄影任务；动作包只交专项镜头需求 |
| `sd-storyboard-engine/references/scene-space-adaptation.md` | `9529a13bb7d1067c11211dde0c60c27c4ca03bbb` | CAM负责机位可行性；BLOCK负责空间事实/路径 | 复杂空间/机位可行性问题；不复制面积阈值/绝对机位禁令 |
| `short-drama-director/references/asset-spatial-ledger.md` | `1e39582c9090228e1da334dda2af559af9368bb1` | BLOCK空间连续性方法；P11 M07状态事实源 | 空间锚点、路径、状态事件、跨镜连续问题；不建立来源台账 |
| `short-drama-director/references/cross-segment-spatial-handoff.md` | `633c232577a4abaab99c0ad84584cc4e0af20ef5` | BLOCK提供空间交接事实；P12 M06负责生成段交接 | 跨生成段空间状态交接时；不迁移固定机位半球/双锚硬锁 |
| `short-drama-director/references/spatial-topview-camera.md` | `cb574a4702440a72437ddc81d4617ca7067fc081` | BLOCK提供空间事实，CAM负责摄影机位/顶视表达 | 复杂空间或用户明确要求顶视图时；不把来源机位编号当项目ID |
| `short-drama-director/references/spatial-reference-system-V3.md` | `1345c928dd5e515a26786f508046e76aae58d0f5` | 仅历史索引，不设执行消费者 | LEGACY，仅在现行方法确有缺口时作为研究参考；不恢复旧系统 |
| `sd-qc-engine/references/continuity-ledger.md` | `f70477bb2d1f6c76699997e69993d02faf8c6dce` | BLOCK提供空间连续性核对；P11 M07为事实源；P14综合验收 | 跨镜/跨场状态审查；不复制人物账/场景账/时间轴账 |
| `sd-asset-engine/references/continuity-and-crowd.md` | `0c94e94ca151952db9a043bfbf72bbfef7f1560a` | P10群像外观/资产事实；BLOCK群像动态/空间；ACT个体行为 | 群像身份、实例、状态、行为或连续性风险时分层引用；不建立P10/P11双份群像账 |
| `sd-qc-engine/references/editing-transition-gate.md` | `f109fe1e8694544889bfd56cc81bac4ad4456110` | EDIT剪辑策略/切点/边界；P12模型段容量和映射 | 剪辑门禁/跨段边界设计时参考；外部旧时长门槛及机检编号不迁移 |
| `short-drama-director/references/segment-splicing.md` | `c3e33cd743ec412b16055043c478676f6252f51b` | EDIT剪辑/转场方法 | 剪辑策略、组接、段缝与转场任务必读；不重复建立P12段规划 |
| `sd-storyboard-engine/references/segment-linkage.md` | `4ea5232bef0fd8aa90f7a4fbc642c3ad277f6c47` | 指针页，转向segment-splicing；无独立规则所有权 | 仅用于来源追踪；不得作为第二份段缝规则装配 |
| `short-drama-director/references/creative-transition-library.md` | `f3571e43e95ac8006df37174357b3b101ca249af` | EDIT | 创意转场确有叙事用途时读取；不为展示技巧而强加 |
| `short-drama-director/references/camera-transitions-6types.md` | `c4ce21732ce325f730f4d5bd59a8c2cc507bf2a6` | EDIT决定转场，CAM提供镜内运动/遮挡素材 | 转场设计时；摄影机运动与剪辑切接分离 |
| `sd-feed-engine/references/segment-continuity-strategy.md` | `080062198c278ee87931a06033f4d73a6695bbff` | 指针/归档策略；实际生成段连续性归P12 M06，剪辑意图归EDIT | 不把指针当作独立规则正文，不创建P11第二套生成段系统 |
| `sd-qc-engine/references/post-music-sound-design.md` | `b8f9c451fd4e26d09b73843a8df1e7e839f73857` | P13 M03/M04 | 音乐Cue、声音桥、静默、授权、后期声音时调用；EDIT只引用关系 |
| `sd-qc-engine/references/sound-design-template.md` | `dd7dc1e80763a78da63db18cc07d96c4cb1ee060` | P13声音设计 | P13声音设计任务；不在EDIT/P11复制声音计划或Cue模板 |
| `sd-qc-engine/references/stage-acceptance-table.md` | `d035cfc0a5d8e46582bff08917b8e6322a2d6f92` | P14跨阶段验收证据分层；机器/语义/真实媒体判断分离 | 仅作为验收证据分层来源；不创建统一替代所有专业审查的表 |
| `sd-combat-engine/references/combat-construction.md` | `186bc3c6ac40c4a10612bdc452e334756a40f0be` | 跨REAL/MARTIAL/FANTASY的通用动作构思候选；专业机制仍各自负责 | 复杂动作设计时；只保留影视化构思/因果层，不移植现实伤害教程 |
| `sd-combat-engine/references/combat-intensity-guardrails.md` | `955b3e2758fe4ecf199fe610aa39e22984d8ad7d` | 通用动作强度分析候选，按戏型/机制由三动作包消费 | 仅在动作强度/节奏需要判断时；来源阈值/配额不作项目硬门禁 |
| `sd-combat-engine/references/combat-rhythm-and-load-guardrails.md` | `879caae35fea5da5c00fbce44ed1fdd0d7a57f31` | P11动作构思/可读性与P12模型负载分工 | 复杂动作节奏与镜内负载诊断时；模型时长/容量归P12，不复制外部阈值 |
| `sd-combat-engine/references/combat-iron-laws.md` | `df6a8d9979ea982c3db4725a7d8865953dfc4984` | B-05动作包规则映射，跨机制原则按项目适配 | 只引用已裁定原则；不得把来源硬律直接升级为全项目强制规则 |
| `sd-combat-engine/references/tier-and-finisher-system.md` | `8d9af23502b6595ad101a7b667fd7c821b850c0e` | 动作包的专项层级/终结案例，CAM/P12提供摄影/生成实现 | 有对应动作层级/终结需求时；不复制成统一终结规则或固定帧数 |
| `sd-combat-engine/references/impact-frame-and-banlist.md` | `aa8630225eaa7ac51d269d3ced68e0d64d1826c3` | 动作表现资源，CAM/P12负责摄影/模型适配 | 冲击表现需求存在时；不强制白闪/定格或固定帧数 |
| `sd-combat-engine/references/vfx-rendering-mandate.md` | `272c8a521f4c4222ad3c931fb94626e76a9fe8d0` | FANTASY专业VFX/媒介方法，P10风格、P12转译 | 明确术法/VFX事件和媒介需求时；不复制到MARTIAL/REAL，也不重建P10风格 |
| `sd-real-engine/references/render-adapters.md` | `6dd49e42f6bc3fe217c4dbb48432b552dfbb7b4a` | REAL专业包与P12转译接口 | REAL任务确需适配时；模型参数和语法仍由P12维护 |
| `short-drama-director/references/style-bible/style-fit-and-combat-matrix.md` | `fdf1ab7453b6b8c86b597893d6b9e3976a4448fb` | P10风格选型/适配，动作包只消费已选结果 | 需要风格适配核对时；不新建P11风格矩阵或覆盖P10风格主档 |

## 5. 共享资源依赖关系（责任方向，不是建设顺序）

| 生产/事实责任方 | 输出/事实 | 消费者 | 依赖触发 |
|---|---|---|---|
| P9正式剧本 | 剧情、人物、对白、动作结果 | P11总控及所有专业包 | 任何直接消费剧本的P11任务 |
| P10资产/风格 | 人物/场景/道具身份、固定拓扑、白模、静态VFX、风格基准 | P11各专业包、P12参考素材映射 | 任务引用或涉及相应资产/风格对象 |
| P11 M01整场导演 | 场次目标、节拍、叙事意图、切点授权 | 所有专业包、EDIT | 整场导演任务或专业任务需要导演意图 |
| P11 M07世界状态 | 场入口、状态事件、出口、镜头/面板引用 | BLOCK/ACT/CAM/REAL/MARTIAL/FANTASY/EDIT、P12 | 实际存在动态状态变化或跨镜/跨段连续性要求 |
| P11共享动作构思（候选） | 通用动作目的/因果/影视负载分析，不包含机制专属招式 | REAL/MARTIAL/FANTASY | 复杂动作/对抗/多人动作设计与诊改 |
| BLOCK群像共享资源（候选目标路径） | 群像启闭、空间区域、群体事务和可见行为分配 | ACT、CAM、动作包、P11总控 | 群像确实存在且需要行为/空间组织 |
| CAM通用摄影 | 摄影几何、光学、运镜、构图、光影 | ACT/BLOCK/EDIT/动作包、P11总控 | 存在摄影机位、镜头或画面表现任务 |
| EDIT剪辑专业 | 切点方案、组接、节奏、转场、剪辑连续性 | P11导演、P12、P13 | 存在剪辑/转场/跨镜组接任务 |
| P12生成编译 | 模型适配、生成段、时间域、七段式、段内声画 | P12制作任务；P13引用声音事实 | P11交付进入生成提示词编译或生成段重组 |
| P13后期声音 | 配音、音效、音乐Cue、声音剪辑、混音、版权事实 | EDIT、P14及P12/P11按引用关系消费 | 声音设计/后期剪辑/授权核验任务 |
| P14综合验收 | 跨阶段交付质量及验收结论 | 总控/交付 | 跨阶段成品/提示词包交付验收 |

该图只描述职责和信息流，不规定先行建设顺序；建设依赖排序归I01-F。

## 6. 重复建设、竞争入口与明确排除

1. **不得创建第二套世界状态数据库/状态机/道具账/群像账/连续性账。** P11 M07是唯一动态世界状态事实源；P12只引用并编译，不重新定义状态语义。
2. **不得将专业审查统一压成一个通用清单。** P11 M09、各专业包审查模块、P12 M08、P14各自职责不同；允许必要的通用证据/写回协议强化，但不得复制专业判据、Q0/Q1/Q2体系或D1—D7。
3. **不得在REAL/MARTIAL/FANTASY三包复制完整通用动作构思/负载规则。** 共享方法负责通用影视动作因果与负载诊断；各包负责其机制/媒介专项；P12负责生成模型容量和时间预算。
4. **不得在动作包复制通用摄影引擎。** CAM为摄影几何、光学、运镜、构图及光影唯一责任包；动作包可保留专项镜头意图。
5. **不得在ACT复制群像调度流程。** BLOCK负责群像启闭/空间/事务分配；ACT负责有身份角色的个体行为动机/反应；CAM负责画框可见性。
6. **不得在P11/EDIT复制P12生成段系统。** P12 M02/M06管理模型生成段和时间域；P11/EDIT管理叙事镜头与剪辑切点，生成段边界不自动成为剪辑点。
7. **不得在P11/EDIT复制P13声音Cue/音轨/配音台账。** P12 M07负责段内同步声音，P13负责独立后期声音事实；EDIT只引用声画剪辑关系。
8. **不得在P11专业包复制P10资产/风格/白模/颜色主档。** P10保持固定资产与风格事实源；P11只消费并记录动态变化。
9. `segment-linkage.md`、`segment-continuity-strategy.md`为指针/归档关系，不能作为并列规则正文。
10. `spatial-reference-system-V3.md`为LEGACY索引，不恢复旧版空间系统。
11. 不迁移来源C35/C37/C40、G8、C17、第三方脚本/校验码、固定镜头配额、模型旧参数或未经核实平台能力作为本项目强制门禁。
12. 不创建独立共享技能包；共享资源是责任技能下的可引用方法/模板，不新增阶段或调度器。

## 7. 当前路径与注册状态核验

### 7.1 目标路径存在性

在当前集成基线递归树中，以下设计候选文件均不存在：
- `.agents/skills/storyboard-development/references/shared/world-state-contract.md`
- `.agents/skills/storyboard-development/references/shared/professional-review-contract.md`
- `.agents/skills/storyboard-development/references/shared/combat-construction-and-load.md`

以下新专业包目录/目标共享目录当前也尚未创建（因此只能记录为后续目标路径，不能声称已可引用）：
- `.agents/skills/acting-performance-design/`
- `.agents/skills/cinematography-design/`
- `.agents/skills/scene-blocking-design/references/crowd/`
- `.agents/skills/editing-and-transition-design/`
- `.agents/skills/realistic-combat-design/`
- `.agents/skills/martial-combat-design/`
- `.agents/skills/fantasy-combat-design/`

### 7.2 当前资源注册与任务注册

已读取当前集成分支：
- `.agents/skills/ancient-text-to-drama/references/resource-registry.json` SHA `6e937d4bc1a06d3e343181b75fb0614785ead28e`；
- `.agents/skills/ancient-text-to-drama/references/task-definitions.json` SHA `97930832480d769a4d120708c8773cb0337f823d`。

当前注册仍包含旧P11入口/任务T01—T05、M01—M09及TPL-BEAT/ACTION/SHOT/SPACE/STATE/PANEL/VFX；P12 M01—M08、P13 M01—M04及P10白模/风格资源亦有实际登记。未发现新ACT/CAM/BLOCK/EDIT/REAL/MARTIAL/FANTASY技能入口、模块或共享候选文件的注册条目。

**处理：** 这是当前旧技能仍可用、正式八包尚未建设/接线的状态，不是本批要修复的问题。I01-E负责注册、锚点、条件装配和task-definitions映射；本批不修改这两个JSON，不预先添加不存在的资源ID或虚构锚点。

## 8. 必读触发与条件装配映射摘要

- 所有专业任务：必读本专业包入口、核心方法及该任务的诊改/审查模块；共享资源只有触发事实成立才条件装配。
- 世界状态：任何动态实体/场景/道具状态变化及跨镜继承，必读P11 M07/TPL-STATE；无变化不创建状态事件。
- 群像：只有群像真实存在或任务明确要求时，必读BLOCK群像资源；若需个体角色反应再读ACT；若需画框人数/可见性再读CAM。
- 摄影：只有存在摄影机位/构图/运镜/光学/光影任务时读CAM对应M02—M06；不因动作包被调用就强制读取全部摄影专题。
- 剪辑：只有涉及切点、镜头组接、跨镜/跨场/跨段剪辑、转场或声桥时读EDIT对应M01—M05；纯生成段重排读P12 M02/M06，不假设产生切点。
- 通用动作构思/负载：存在复杂身体动作、兵器动作、多人动作或动作因果诊断时，三动作包共享读取；简单静态文戏不装配。
- 白模：复杂空间文字基准不足或用户/任务明确要求白模时，必读P10 M08及唯一TPL-WHITE-BLOCK；否则明确不调用。
- 风格：P10已选风格/资产基准为输入；涉及风格适配或专业转译时读N2D-STYLE-FIT/TRANSLATE，不重新选风格。
- 声音：P11只写必要声音意图；P12段内同步对象读P12 M07；P13独立配音/音效/音乐/声桥对象读P13对应模块；不存在时不装配。
- 审查：专业审查按被审查对象读取责任包完整方法；P11整场审查读M09；P12提示词审查读P12 M08；跨阶段交付读P14。不得用“共享审查”名义跳过专业资源。

## 9. 七维审查结果（D-02映射层）

| 维度 | 本批证据/结论 | 状态 |
|---|---|---|
| D1 能力定义 | 每类共享资源均有唯一责任包/事实源，消费者不等于所有权；候选文件与实际文件分开标识 | 通过 |
| D2 纵向流程 | P9剧本→P10资产→P11导演/专业方法→P12编译→P13声音→P14验收职责分离；反馈按责任源回退 | 通过（映射层） |
| D3 横向路由 | ACT/CAM/BLOCK/EDIT及REAL/MARTIAL/FANTASY按实际问题条件协作；群像、摄影、剪辑、动作负载触发明确 | 通过（映射层） |
| D4 锚点与资源装配 | 已记录当前P11/P12/P13/P10注册条目；新技能/候选共享文件尚未注册，具体资源ID、锚点嵌套及布尔条件留I01-E | 本批映射通过；机械装配未验收 |
| D5 专业规则一致性 | 世界状态、摄影、群像、剪辑、动作构思、风格、声音、模板和审查无重复正本；来源旧规则与模型参数不直接升级 | 通过 |
| D6 职责与事实源 | P10资产/风格、P11状态/导演、P12生成段/提示词、P13声音、P14综合验收各有责任方 | 通过 |
| D7 测试有效性 | 已给出共享资源正反触发条件与禁止重复建设断言；实际资源装配、条件真/假、无依赖串读和注册测试留I01-E及I01-I11 | 未完成（非D-02映射交付范围） |

## 10. 未决事项与后续归属

1. 三个共享契约候选是否分别抽取为独立文件，还是保留现有M07/M09/M05分布式权威并只强化引用，留I01-F结合全量依赖图决策；本批不提前决定建设顺序。
2. 通用动作构思与负载方法是否从旧M05抽取薄共享资源、哪些通用条款进入共享资源、哪些留各动作包深化，D-03须结合旧模块迁移矩阵逐条复核。
3. 群像共享目录的最终文件拆分/路径与ACT/BLOCK资源装配字段，留D-03及I01-E核对；当前目标路径尚不存在。
4. 通用摄影、EDIT剪辑、P10风格、P12生成段、P13声音资源已明确责任归属；后续专业包建设不得以共享名义复制正文。
5. 现有注册表和任务定义仍是旧P11执行路径；正式八包注册及锚点装配归I01-E，不能在D-02预先写入未存在的资源。
6. 共享资源建设依赖顺序、动作包开始前的先行资源清单和I01-A—E总体验收归I01-F。

## 本批结论

I01-D-02已完成共享资源责任、真实路径/候选路径、生产者/消费者、必读触发、引用关系、重复建设与跨阶段边界映射。三个设计候选共享文件经当前集成树核验均不存在；现有P11 M07/M09/M05及P10/P12/P13/P14资源已经分散覆盖部分职责，不能把“设计候选路径”误报为“已有文件”。群像由BLOCK承担共享调度资源、ACT承担个体表演、CAM承担画框可见性；通用摄影归CAM；剪辑/转场归EDIT；生成段归P12；声音事实归P12/P13分层；风格/静态资产/白模归P10；跨阶段验收归P14。

本批没有创建共享资源正文、修改注册表或建立新技能。是否抽取三个共享契约及依赖建设顺序明确留I01-F；旧模块逐项迁移和路径落点留D-03；机械注册/锚点/条件装配留I01-E。此报告不代表I01-D或I01整体验收通过。
