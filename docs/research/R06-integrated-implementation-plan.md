# R06 P10–P14 整体实施方案及测试矩阵 v0.3
<!-- N2D-RESEARCH-R06 -->
基线0e31cd910cdfc00e30f6fb38e7070364d5b654e8；PR73研究分支。待R07用户验收冻结后另开实施PR。本方案不实施代码、不迁移作品。继承R03/R04/R05、ME01–03、ME05–07及用户范围/占位纠正；ME04前端延期。冲突优先级：用户确认>本综合方案>旧研究正文>旧技能。完整专业内容以关联研究正文为迁移清单，不以本摘要替代。
## 1 实施批次及文件清单
路径S=.agents/skills，V=S/visual-asset-prompt-design，B=S/storyboard-development，P=S/shot-prompt-design，A=S/audio-editing-design，F=S/ai-production-prompt-development，C=S/ancient-text-to-drama。新增文件名为本方案拟冻结名称，实施时若已有同职责文件优先复用并在PR说明。
|批次|新增/修改文件|验收出口|
|---|---|---|
|I01共享基础|scripts/n2d.py、scripts/n2d_core.py、scripts/n2d_resources.py；C/references/task-definitions.json、resource-registry.json；C/SKILL.md、references/workflow-anchors.md、phase-validation-spec.md；scripts/n2d_validation.py、scripts/README.md；tests/test_n2d_core.py、test_n2d_resources.py、现有test_n2d_validation.py/test_production_prompt_contract.py/test_ci_scope_policy.py|资源完整提取、作用域、旧CLI兼容、取消错误P9/自动核验门禁；任务注册按批增量，不注册尚不存在资源；I01仅验证当批注册覆盖，24任务全量验收在I06|
|I02 P10与风格|V/SKILL.md及references/asset-image-layout-and-purity.md、asset-sheets-and-isometric-blocking.md、image-prompt-delivery.md、scene-prop-vfx-assets.md、visual-style-and-character-assets.md；V/references/style-library/{catalog.json,style-card.schema.json,fit-rules.json,fit-and-selection.md,translation.md,cards/01.json…76.json排除67/70}；V/scripts/style_library.py；scripts/n2d_project.py、scripts/n2d_compile.py；tests/test_n2d_style.py、test_n2d_assets.py|74卡完整迁移、九模板装配、可用剧本入口、计划素材正常|
|I03 P11|B/SKILL.md；references/director-decision-and-beats.md、blocking-and-spatial-design.md、acting-and-action-design.md、cinematic-shot-design.md、action-and-combat-design.md、spell-and-vfx-design.md、storyboard-and-state-templates.md；共享project/compile扩展；tests/test_n2d_storyboard.py|N2D-P11-M01 至 N2D-P11-M09完整迁移、节拍/镜头/相位/状态/预演、白模唯一模板|
|I04 P12|P/SKILL.md；references/model-adapters.md、generation-segment-planning.md、reference-asset-mapping.md、storyboard-previsualization.md、video-prompt-template.md、segment-continuity-and-editing.md、audio-and-dialogue-sync.md、prompt-quality-review.md、seedance-25-text-video-prompts.md；共享project/compile扩展；tests/test_n2d_video.py|N2D-P12-M01 至 N2D-P12-M08及适配完整、七段式唯一、生成段/局部接线、共享质量控制|
|I05 跨阶段视听/声音研究与分阶段实施|研究阶段：docs/research/I05-cross-stage-audiovisual-sound-research.md、docs/research/I05-B02-module-gap-analysis.md、docs/research/I05-B03-cue-sheet-validation.md、docs/research/I05-B04-implementation-plan-and-acceptance-matrix.md；正式实施候选仅涉及P11 references/storyboard-and-state-templates.md、P13 references/voice-sound-music-editing.md、P14 references/prompt-assembly-and-review.md；P10/P12本轮不修改；共享project/compile及scripts/n2d_checks.py；tests/test_n2d_delivery.py|已完成四批研究设计：跨阶段映射、模块差距、P12/P13去重与Cue Sheet样例、最小技能实施方案及专业验收矩阵；待用户验收后按I05-IMPL-01至I05-IMPL-05分批开技能实施PR；覆盖声音单源、终审复用、独立执行稿及原子发布|
|I06集成|上述文件及README.md、tests/test_n2d_integration.py；必要共享注册/导航同步|端到端、全资源追踪、旧接口回归、用户验收|
I01→I02→I03→I04→I05→I06。各批独立可审查提交，不预建空模块；注册与对应资源同批更新。每批开发测试实际运行并记录，不把研究推演当通过；实施PR按用户批准分批，不自动合并。CI仅开发路径，作品目录不触发；真实作品不作为CI必需输入，使用最小合成夹具及必要脱敏摘录。AGENTS分支纪律不变。
## 2 任务及专业资源迁移
P10保留T01–05：T01调用 N2D-P10-M01、N2D-P10-M06 处理实际剧本及资产；T02调用 N2D-P10-M09、N2D-P10-M03 完成风格选型；T03调用 N2D-P10-M02、N2D-P10-M09、N2D-P10-M03，并按需调用 N2D-P10-M06、N2D-P10-M07，CHAR-4/CHAR-8互斥；T04调用 N2D-P10-M04、N2D-P10-M05、N2D-P10-M06，按需调用 N2D-P10-M08，并调用 N2D-P10-M03、N2D-P10-M09、N2D-P10-M07；T05调用 N2D-P10-M07及对应模板复核。保留 N2D-P10-M01 至 N2D-P10-M09、九固定模板及原版式，纠正SCENE5/WHITE-EMPTY/WHITE-BLOCK/N2D-P10-M07真实图门禁；静态特效按专业资源不造固定模板。作品画幅与板式画幅分开。
P11按R03 §1–3：T01调用 N2D-P11-M01，并复用 N2D-P10-M01、N2D-P10-M09；T02调用 N2D-P11-M02、N2D-P11-M03，并复用 N2D-P10-M04、N2D-P10-M06，按需调用 N2D-P10-M08及WHITE-BLOCK；T03调用 N2D-P11-M04，按需调用 N2D-P11-M05、N2D-P11-M06；T04调用 N2D-P11-M07、N2D-P11-M08；T05调用 N2D-P11-M09。完整模块文件映射见I03顺序（N2D-P11-M07、N2D-P11-M08、N2D-P11-M09为同文件独立锚点）；迁移15情境、三轨、权力几何、群像、表演、九景别、动作动力链、VFX机制、七模板BEAT/SPACE/SHOT/STATE/ACTION/VFX/PANEL及完整候选库。P11研究正文及R03为逐项迁移依据，不只搬索引。N2D-P11-M06开放超常/VFX能力，不按题材路由。P11设计面板，P12编译。
P12按R04 §1–8：T01调用 N2D-P12-M01、N2D-P12-M02；T02调用 N2D-P12-M03并按需调用 N2D-P12-M04；T03调用 N2D-P12-M05、N2D-P12-M06、N2D-P12-M07；T04/T05调用 N2D-P12-M08。完整模块锚点按I04前八份参考文件顺序；模型适配器使用 N2D-P12-ADAPTER-SEEDANCE25。完整迁移职责矩阵、七段式、五类运镜组合、三级转场、六步审查、三步复验、12类诊改及专业方法。实际素材状态旧条款由计划引用规则替换；Seedance 2.5为当前作品已选模式，不是所有未来作品默认模型。通用模板只在 N2D-P12-M05，适配仅模型差异；不默认单镜、首尾帧或固定平台上限。
P13 T01声音基准/T02配音/T03声音与音乐/T04剪辑；在现有参考按四职责设独立锚点N2D-P13-M01、N2D-P13-M02、N2D-P13-M03、N2D-P13-M04，不复制正文。P14 T01覆盖/T02连续性/T03展开/T04审查/T05交付，现有参考按五职责设N2D-P14-M01、N2D-P14-M02、N2D-P14-M03、N2D-P14-M04、N2D-P14-M05，调用P10/P11/P12/P13唯一资源，N2D-P14-M04引用 N2D-P12-M08，不另造质量规则。五阶段入口保留，24任务定义单源；旧编号语义差异建立显式兼容映射，不自动继承历史完成。
R05：完整14卡01/06/07/09/10/12/33/39/52/64/65/66/71/72，60候选由extension-A-34/B-26逐槽迁移；来源类型不混淆，51/75/76不猜名，67/70不补，28/68与38/44作者组保留。每卡11槽及条件例外、完整有效示例；缺独有内容针对性补取，不重研全库。N2D-P10-M09共享入口；N2D-P11-M01/N2D-P11-M04/N2D-P11-M06、N2D-P12-M05按需提取。fit规则JSON仅确定性条件，Markdown专业转译；N2D-STYLE-FIT真实Markdown锚点唯一，JSON用ID字段定位，不重复HTML锚点。
## 3 数据与命令契约（拟冻结）
任务定义JSON {schema_version,tasks:[{id,phase,entry,definition_version,required_resources,conditional_resources,dependencies}]}；条件由显式已确认参数及有限等值/存在/枚举判断，不执行任意表达式；未知条件NEEDS_DECISION。资源注册 {schema_version,resources:[{id,path,kind,version,anchor,ranges?,dependencies?}]}；ranges用稳定起止锚点及包含规则，不硬编码行号；模板槽定义归唯一模板资源。任务调用边只在任务定义，注册不反向手填；导航及索引派生。前端旧任务定义保持兼容，不重构P0–9。
项目源保留Markdown；现有manifest仅旧项目兼容读取；新增可跨引用记录采用Markdown明确锚点+必要JSON围栏，复杂时间轴可独立JSON主源（不得两份可编辑正文）；旧稿只读适配，未索引明确报告。Ref {scope:{project,workline?},artifact_id,revision,record_id?,selector?}；资源独立命名空间。revision绑定版本及实际内容摘要；RecordEnvelope {id,kind,scope,source_locator,version,payload}仅查询返回。Relation {from,to,role,selector?}，role区分uses/derived_from/represents/covers/continues；仅构建边无环。Interval {domain,start_ms,end_ms,status}，整数毫秒半开区间，未知不填假值，story/edit/segment/source域分离。Diagnostic {code,scope,ref,location,impact,detail}。专业payload按ME05 A–D原契约逐批实现，不要求每个字段持久化；资产/变体/目标/实例/表示分离，状态事件原子更新，P12生成段ordered_spans与reference_plan，P13 voice/utterance/sound/edit_link，P14交付视图。源事实归属ME05-E，不增平行台账。
统一CLI：python scripts/n2d.py [--repo PATH] task plan --task ID [--project PATH --workline ID --range RANGE --context FILE]；resource get --id ID / assemble --task ID --context FILE；project query --project PATH --workline ID --kind KIND [--id ID --at VALUE] / context --input FILE / affected --input FILE；compile image|preview|video|audio|package --input FILE [--output PATH]；check --input FILE --rules V01,V02；index build --kind resource|style|project [--project PATH]。FILE支持-为stdin；--format json|text统一选项，默认JSON，编译text只正文。项目命令必须显式scope及P0配置路径，不猜cwd；具体参数以R06-A为准。style代理R05完整list/search/filter/recommend/get/extract/validate/build-index，原V/scripts/style_library.py同接口；--id保留字符串前导零，--phase P10/P11/P12，--media、--tag、--branch按需。recommend只可解释排序，不锁定。
输出 {schema_version,operation,scope,input_versions,status,result,diagnostics,coverage}；OK/PARTIAL/NEEDS_DECISION/ERROR与PASS/FAIL/UNVERIFIED/NOT_APPLICABLE分离。退出0操作成功且请求完整，1已执行明确结构失败，2无法执行/必需未决/不完整请求；旧CLI保持原契约。JSON stdout单对象，stderr日志；默认只读，显式output/index build才写，临时文件验证+源版本复核+失败保护；多文件发布失败恢复原有效成果，不宣称文件系统天然多文件原子。无工具手动完整读取，未验证不假PASS。Python3.10+标准库。
## 4 ME02 G01–19处置矩阵
|差距|本轮处置|
|---|---|
|G01/G03/G04/G10/G16/G17|前端专业整改延期；共享接口回归保护，P10实际剧本入口绕开原著/P9硬依赖，不顺手重写P1/P9|
|G02/G05/G11|I01取消P10硬P9、全工作线门禁及强制auto_validation；支持暂停/恢复及实际范围|
|G06/G07/G08/G09/G12/G13|I01共享诊断/严格解析/锚点/范围/兼容；I03–05按需细化记录、依赖及覆盖；不把旧历史记录自动改写|
|G14|I01/I06开发测试与创作分离，移除真实作品CI依赖及未证平台数字硬锁；前端旧专项测试保留|
|G15|I01–05任务资源单源及完整提取|
|G18|I04–05声音职责/生成段接线|
|G19|I02–05四八格、生成段、计划素材、共享终审及总控同步|
## 5 测试矩阵
ME07九族及165原条目映射为追踪主索引，不复制165条正文；以下具体测试文件/夹具/预期覆盖独有要求。每批验收要求对应工程测试通过、专业迁移逐项审查、无未决Q0；不以测试数量衡量创作质量。
|测试文件/批次|规则族|正反例及预期|
|---|---|---|
|test_n2d_core.py I01|V01/V08/V09|重复键/NaN/Inf/bool数值拒绝；中文路径、穿越/符号链接拒绝；JSON单对象、退出码、空覆盖不PASS；只读无副作用；故障注入及并发版本保护|
|test_n2d_resources.py I01|V01/V02/V09|五入口24任务最终一致；缺/重锚点、嵌套标题、围栏、frontmatter、共同尾节、完整模块；条件未知/互斥/依赖环；派生索引重建一致；旧编号不自动验收|
|现有三个测试 I01/I06|V01/V09|无P9可用剧本、单工作线、暂停、未运行核验可审查；缺实际必需输入失败；旧CLI及P0–9回归；CI仅开发且不读真实作品|
|test_n2d_style.py I02|V02/V07|74唯一/11槽/14+60/67及70缺席；09/47分支、28/68/38/44去重、51/75/76未知、69/71区分；空结果/损坏/缺槽/过期索引；新增卡不改脚本；提取条件完整|
|test_n2d_assets.py I02|V01–04/V07/V08|九模板固定片段/槽位/可选整句/四八互斥/五格计划图/白模材质/组合道具/背面替换；未知题材、二维非真人；转生/伪装/父子空间/补充资产32历史案例；跨工作线隔离、版本变化|
|test_n2d_storyboard.py I03|V03–05/V07/V08|97镜18场样本映射；多对多节拍/相位、镜外在场、世界与画面左右、交接原子事件、凳虎同实例、梦境回切、未知距离、重叠时间；七页旧预演未精确映射不猜；格位/画幅/计划白模|
|test_n2d_video.py I04|V02–07/V08|七节顺序、缺必填、合法空镜、非递归、原对白括号、图1/图10、局部编号、同资产不同表示、多职责、空栏非无资产、单/多镜/镜内拆分、覆盖缺口、并行声音、剪辑余量、未知能力、计划尾帧及净初态；旧稿内部切镜报告而非自动拆|
|test_n2d_delivery.py I05|V06–09|原句定位、跨镜不重复、画外音、声桥、无配乐、6秒并行11.1秒不误加、生成内声/后配；缺批/重复/乱序/旧版本、构建环、局部重编、第二文件失败恢复、源稿单源；无媒体正常交付|
|test_n2d_integration.py I06|V01–09|真实CLI子进程从可用剧本→资产→分镜→生成段→声音→汇编；显式scope、资源完整、版本/选择器、手动降级、无隐式写入/推进、旧接口回归；合成夹具，不运行作品CI|
专业审查矩阵：R03完整候选库、空间/表演/摄影/动作/VFX/预演；R04六步及12诊改/三步复验；R05六例转译及58肖像不改板式、无打斗仙侠文戏、辅助技法冲突、用户选型不覆盖。重写R05 T01为完整七段式合成用例（见§6）；其余五例仍专项片段，不假称完整。P13/14合成夹具；实际配音/成片不验收。ME01–03独有工程要求由ME07 §4及本矩阵共同追踪；具体断言在实施批次落实。
## 6 完整七段式合成验收用例
非作品、非平台能力实测。合成输入：真人写实9:16，6秒，茶室、甲、杯，计划@图1人物、@图2空间；源对白“请坐。”；0–3秒中景放杯，3–6秒近景抬眼说话；环境声持续、杯声同步、无配乐。风格采用低饱和自然侧光候选，不假定具体卡号。预期正文：
【画幅风格】9:16，真人写实，低饱和自然侧光，真实皮肤与木质纹理。
【场景资产】@图2约束茶室固定布局及木桌位置，本段道具为一只素瓷杯，零秒由甲右手持有；窗光从桌左侧照入。
【核心人物】@图1约束甲的外观与服装，保持身份一致；自然低声。
【站位声明】甲坐在木桌后，身体朝桌前，右手持杯，视线落在桌面。
【时间轴分镜】
0–3秒：桌前中景固定机位，甲缓慢将杯放在桌面，手指松开；杯底接触木桌时发出轻响。
3–6秒：切至同轴近景，甲抬眼望向桌前画外听者，平静说“请坐。”，说完保持自然呼吸。
【音效】全段轻微室内环境声，无配乐。
【强制禁止项】不改变人物身份、木桌位置及既定光源方向，不复制瓷杯或使其在放下后无故移位；不增加额外对白或人物。
检查：七节完整、源对白一次、两个区间覆盖6秒、同步杯声不在音效重复、计划图保留、无管理码；专业审查切镜/站位/表演合理性，非真实媒体验证。反例删必需段、图10未定义、重复对白、把杯声时长加到6秒、强制真实图，分别应拒绝结构或判专业/契约缺陷。
## 7 验收与交接
I06最终检查：全部实际资源路径及锚点、R03/R04完整专业内容迁移证据、R05 74卡、ME07测试追踪、旧冲突清除、P10可用剧本、计划素材正常、开放题材、无第三方仓库名/项目污染、无重复台账、无作品改动、CI边界。Q0/Q1/Q2继承R04；用户确认才accepted。研究R07先核PR差异、文档互相引用及本方案完整性，用户批准后合并研究；实施独立分支/PR。此方案拟冻结文件/接口，未实际创建正式文件或运行测试；实施若需变更契约须说明原因并更新追踪，不擅自扩大范围。

## R07纠偏
合成杯子初态与禁止项已统一，避免场景栏提前写后态或禁止正常动作。I01不要求尚未迁移的24任务全量注册。实施时保留P14 T01–05原职责，P13 T01–04原职责；计划引用与未填专业变量分离。R05 74卡尚未正式迁移；ME07 165项为追踪而非通过率。R06文件名与契约仍待用户批准，不是现有工具。


## P0公共初始化纠正（用户确认）
<!-- N2D-R06-A-LINK -->
I01纳入R06-A公共P0初始化、配置解析、旧模板整改、test_n2d_initialization.py及16候选测试；I06全量端到端。项目源及CLI §3以R06-A为准，显式--config/--part，旧manifest仅兼容。P1–9专业扩展仍延期。
完整设计：[R06-A](R06-A-project-initialization-design.md)。此节优先于旧冲突表述。


## 模型能力研究结论修订（2026-12-06，优先于旧结论）
此前对参考仓库模型能力的疑问不得直接转化为不采纳结论。依据 P12-video-prompt-design-research.md 第7.4节及末尾官方能力复核记录，Seedance 2.5 的4–30秒、30图/10视频/10音频及多镜头能力作为当前适配设计基线；正式实施时按实际平台接口核对证据及适用范围，保留参考库专业方法，不能以旧技能或旧测试为设计上限。官方证据记录须可追溯，若入口或版本不同则明确差异，不将参考经验误作通用硬限制。500字、3600/4000字及25–30秒建议保留原研究及适用性分析，不直接废弃。计划素材占位合法，当前不要求真实媒体。此次修订影响P10资产规划、P11导演镜头与生成段交接、P12时间轴/素材接线/模型适配、P13声画预算及P14汇编验收；各阶段继承同一能力配置，不重复硬编码。不得将30秒或最大素材数当成每段必须达到的创作指标。I04落实正式能力资源和边界校验，I02/I03先继承能力基线，I05/I06验证跨阶段一致性。未进行实际生成测试。


## I05范围修订：四份视听与声音资源跨阶段研究（用户确认）
<!-- N2D-I05-CROSS-STAGE-AUDIOVISUAL-SOUND -->
本节优先修订§1批次表中“I05 P13/14”的窄化表述。I05研究范围不是仅P13/P14，而是**P10–P14跨阶段视听/声音接口研究与后续分批实施**；方言词典可评估为P1/P2条件性上游参考，但不因此启动P0–P9实施或改变其暂停范围。

四份研究来源及阶段映射见 [I05-cross-stage-audiovisual-sound-research.md](I05-cross-stage-audiovisual-sound-research.md)：
- `sound-design-template.md`：P11镜头声音意图、P12生成内声音事件、P13独立后期声音设计、P14声音覆盖/冲突复核；P10仅可继承高层声景方向。
- `post-music-sound-design.md`：主要归P13后期音乐Cue、原创音乐提示词、静默/混音/来源记录；P11/P12只传递叙事意图与生成内/后期边界，P14检查覆盖与状态。
- `audiovisual-aesthetic-presets.md`：六维视听拆解方法与声景协同由P10风格基准研究吸收，P11/P12/P13按职责展开，P14检查跨阶段漂移；不得新建平行风格库或照搬六个预设。
- `dialect-voice-control-dictionary.md`：作为条件性外挂参考；P1/P2未来可研究人物语言依据，P11/P12/P13按已确认人物设定调用，P14核对一致性；不得把现代方言当古代人物史实或默认口音。

实施前必须逐项对照现有N2D-P10-M09、N2D-P11-M01、N2D-P11-M04及N2D-P11-M07、N2D-P11-M08、N2D-P11-M09、N2D-P12-M05、N2D-P12-M06、N2D-P12-M07、N2D-P13-M01、N2D-P13-M02、N2D-P13-M03、N2D-P13-M04、N2D-P14-M01、N2D-P14-M02、N2D-P14-M03、N2D-P14-M04、N2D-P14-M05，确认真实缺口后再决定吸收位置。P12七段式、对白/段内声画事实、P13后期声音事实、P10视觉风格和74组风格库均保持各自唯一事实源；不得复制规则或增加第二套台账。老李固定dB、声音层级数值、Seedance符号、平台限制及六种风格预设均不直接升级为本项目硬规则。未确认平台能力不硬编码；版权核对记录不等于法律保证；不声称实际听审、配音、混音或成片验证。

I05交付分为：①四份资源完整来源/方法/调用关系研究；②P10–P14跨阶段差距与接口映射；③必要时对P1/P2上游条件调用的边界说明；④吸收方式（核心规则/专业模板/外挂参考）及唯一事实源；⑤实施批次与专业验收条件。研究先行，正式技能、任务注册、资源注册及机械代码待研究验收后按独立实施Issue/PR推进。本补充不表示I05实施已完成。


## I06-02D实施追踪（2026-12-07，分批PR）

- **I06-02D-1 / PR #122：已验收合并。** 项目索引引用解析、剧本/P10资产只读来源接入、Ref/selector/sha256/跨工作线授权及目标—来源显式映射；GitHub Actions #7182，268项测试通过。仅结构覆盖，不代表P11–P13专业端到端接线完成。
- **I06-02D-2 / PR #123：已验收合并（提交 `ab850177`）。** 将既有P12 `compile video` 接入共享项目索引，复用`validate_segment_sources`核验P11故事板边界、P12参考计划及P10资产引用；不复制P10/P11事实源，不改变P12七段式规则。合成CLI测试覆盖两镜/一相位、P11来源、P10资产及版本封套。当前CI #7190通过，269项测试、技能包结构及风格索引只读验证通过。
- **后续独立批次：** P13音频编译接入P11/P12/P13来源与声音覆盖；随后补齐P14目标分类映射、未索引/未提供/不适用区分、并发源版本保护、临时输出/失败保护及完整剧本→资产→分镜→生成段→声音→汇编合成端到端矩阵。各批独立PR、用户验收后合并；不得把单批CI通过写成I06整体通过。


- **I06-02D-3 / PR #124：已验收合并（提交 `f06caf56`）。** 为`compile audio`增加可选项目配置/工作线接线，从索引读取P13角色声音基准、逐句配音、声音事件和剪辑关系记录；核验P12生成段`sound_refs`对P13声音方案的显式引用及revision/sha256，仅编译当前工作线实际被引用的P13记录（无P12引用时允许编译本工作线全部P13记录）。保留独立编译旧接口；不进行实际试听、配音、混音或版权验收。合成CLI测试覆盖artifact级/record级引用、revision失配及P12/P13版本固定；CI #7202通过，272项测试通过。


**I06-02D-3验收准备记录（CI #7202）**：P13项目索引音频编译与P12 `sound_refs`接线已完成首批实现。CI #7202通过：272项测试通过，技能包结构验证通过，风格索引只读验证通过。编译封套同时固定P12声音引用来源和被消费的P13声音记录revision/sha256；单条record引用只编译该记录，artifact级引用编译该来源内匹配记录。旧的无项目参数音频编译入口保留。PR #124已合并；不代表P13全部专业模板已迁移，也不代表I06整体验收完成。


- **I06-02D-4 / PR #125：已验收合并（提交 `ec5fb2af`）。** P14新增`not_provided`与`not_applicable`独立状态；项目索引未登记来源与损坏记录分别报告PARTIAL/ERROR，且与未提供执行正文分开。项目配置模式下汇编前后复核项目配置、生产状态、已索引来源及剧本SHA256；禁止输出覆盖项目源，源文件变更/删除则失败并保留原输出，临时文件清理。CI #7221通过，279项测试、技能包结构及风格索引只读验证通过。

**I06-02D-5 / PR #127：已验收合并（提交 `b54940c8`）。** 新增`tests/test_n2d_integration.py`，通过真实Python CLI子进程及合成项目目录串联剧本输入、P10资产、P11故事板、P12七段式生成段、P13角色声音基准/逐句配音/声音事件/剪辑关系、P14八个交付目标及最终汇编。验证P12解析P10/P11索引来源，P13仅消费P12显式`sound_refs`，P14逐项解析Ref/selector/revision/sha256，实际消费版本清单排除未引用目录记录。最终交付仍标记`NEEDS_REVIEW`/`NOT_ACCEPTED`，不自动验收或推进阶段。最新main基线CI #7231通过：280项测试、技能包结构及风格索引只读验证通过。原堆叠PR #126因PR #125 squash合并后基线历史分叉而关闭，由基于main的PR #127替代并已合并。

**I06-02D当前批次完成，不等于I06整体验收完成。** 尚需按§5矩阵核对ME07九族/165项映射、各阶段专业资源迁移证据、P10–P14跨阶段接口及剩余旧接口/兼容性边界；尤其不得将280项工程测试通过误写为真实媒体生成、专业语义审查或成片验收。下一批应以R06 §7的最终检查清单为依据，先做差距盘点，再逐项补齐并形成独立验收证据。


## I06-04历史命令边界误判（已撤销，见末尾纠正）
对照R06 §3、P10/P11正式入口及项目已确认的提示词交付边界：
- `compile image`不作为当前机械编译命令：P10交付是图像生成提示词、资产模板与计划素材引用；使用既有`template`、style-library及任务/资源提取入口。当前不生成/编译实际图像文件。
- `compile preview`不作为当前机械编译命令：P11交付是文字分镜、状态结构及按需故事板/预演提示词；使用既有`storyboard validate`、task/resource入口。当前不生成/编译实际故事板图或预演视频。
- 这两项是当前项目提示词生产范围内的明确`NOT_APPLICABLE`，不是遗漏的伪实现；计划素材占位合法，未来若新增实际媒体生成阶段，须另行研究授权和工具接口。
- 当前统一编译实际支持：P12 `compile video`（文字视频提示词）、P13 `compile audio`（文字声音提示词）、P14 `compile package`（文字交付汇编）。screenplay专业检查仍返回UNVERIFIED，属于独立未实现能力，不与P10–P14混淆。
上述历史裁定已撤销，不再覆盖§3。


## I06-04最终回归审查（PR #128已合并）
详见 [I06-04-final-integration-acceptance-audit.md](I06-04-final-integration-acceptance-audit.md)。本轮核对29任务、90资源、33个资源文件路径、88个唯一锚点；发现并修复旧legacy CLI测试直接读取真实`projects/san-sui-ping-yao`的CI隔离违规，改为临时合成manifest并增加防回归策略测试。另修复README中P14 package已实现/未实现的自相矛盾，明确P10 image媒体编译及P11 preview媒体编译在当前提示词交付范围内为NOT_APPLICABLE，保留P10 template/style-library与P11 storyboard/task/resource入口；并将P0 CLI init纳入P10–P14真实CLI合成链。GitHub Actions #7237已通过：281项测试、技能结构53 checks/0 errors、风格索引74 cards/814 slots只读验证通过。PR #128已合并，主分支CI #7239通过；I06整体验收仍未完成。


## I06最终验收追踪
PR #129已合并（e5d21d2a），CI #7241通过281项测试，恢复§6完整合成提示词。见 [I06-final-acceptance-record.md](I06-final-acceptance-record.md) 的七项基线差距处置及剩余验收证据；未核销条目不得自动通过，Issue #121保持开放。


## I06命令边界纠正（PR #136、#137已合并）
§3五类compile均为文字装配接口，不是实际媒体生成。#136恢复image，CI #7281实际290 tests OK，合并8196cf68；#137恢复preview，CI #7294实际294 tests OK，合并b674d04c。计划素材正常，实际媒体仍不适用。预演当前逐页规则矩形装配，非规则布局人工降级；不宣称全部ME05候选通过。详见I06最终验收记录，Issue #121保持开放。
