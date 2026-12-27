# P12 九标题、条件整句与正式编译边界审查

[工单 #822](https://github.com/dehuadong/novel-to-drama/issues/822) · [总索引 #888](https://github.com/dehuadong/novel-to-drama/issues/888) · [范围 #742](https://github.com/dehuadong/novel-to-drama/issues/742) · [基线 057c3b0e](https://github.com/dehuadong/novel-to-drama/tree/057c3b0ed2605a8bf98eaf60d4ef3f81519d75b7) · 2026-12-27

## 1. 结论和决策

九标题正本唯一。两条路径都检查九标题，项目按登记位置读取已写成的正文。模板方法里出现的开发命令没有自动进入投喂稿。真正的风险是已写入正文的矛盾或内部说明可以原样通过检查。建议优先处理以下前两项，另两项随相应文件维护，不为每项拆单。

|编号与影响|实测结论|最小处置及复验|
|---|---|---|
|01 高，正式正文与项目选择冲突|已核准 Seedance 2.5，画幅风格栏的模型声明改成 `model=other` 或删标识，登记编译和 P14 调用的五项检查仍过。未观察到模型配置被改变。|在 P12 正式正文与有效模型核对处检查指定栏的显式冲突、缺失和重复。按 M01、M05 输出 `model=seedance-2.5`。保留内部键 `seedance25`。旧稿短写应识别并提示规范化，勿静默改源或靠全篇搜索误判原对白。复验见 §5。|
|02 高，正文外信息被写入正文|块外说明隔离有效。块内 `condition_status=exclude`、开发命令片段未被拦截，登记路径不会再执行条件。|复用两路共有的正文检查，限定非原文区域，识别确定的节点字段、赋值和开发命令。复用已核实的原话保护，加入正常同义描述、原话含标记和非对白污染对照。来源归属、泛化宣传和无效指令交专业复读，不做品牌或普通词黑名单。|
|03 中，限纯数据条件节点|无来源引用时，排除句中的现用 `@图片1` 与旧 `@图1` 保护不一致。仅剩一处引用时仍有后置缺锚检查。|在原排除判据补齐现用图片别名，保留旧输入防护，按 §4 分别测唯一和重复引用、已解析来源、合法非计划排除。无需改项目取文。|
|04 低，入口和模板表达|入口第 79 行仍称“七段式正文结构”。M05 第 100 行混写开发调用和项目取文。未发现另一份生效的七标题模板。|入口仅改人读名称，保留条件键及锚点。M05 保留整句、标点、未决、计划素材和项目取文要求，开发调用示例移出专业步骤，沿用已有开发测试。不得删除独立使用所需语义。|

本单仅审查。以上为建议，未修改运行时。无需重做生成段、参考素材、预演、权限或交付体系。没有为中文文件名迁移、P11、动作包或模拟剧本补验增加前置条件。

## 2. 依据、职责与入口（D1、D2）

继承 [批准设计 §2–6](../../implementation/p11-p12-direction-and-generation-plan-design.md#2-从导演源镜到投喂正文)。仅依该设计已核的 [dehuadong/manju-laoli-skill 固定版 P4 编译](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/compile_feed.py)，不扩展来源。采用先规划再编译、全局到局部映射、按实际正文复核容量。保留本仓镜内续接、批准重叠、固定图号与源格，不照搬整镜评分、回签文件或板边界。九标题、正文与记录分离及 15,000 字符为本仓契约。

沿用 #979、#980 的站位与能力读取，#985–#987、#996 的逐格、素材及预演，#991、#966 的终审接缝。#1078 后 P11 提供同版源镜、相位、许可与源格，P12 负责分组、实际出现位置和局部时码。#1082 保留 P11 独立回补。只取上述成果的直接输入输出，不重复验收整包。

按 [入口](../../../.agents/skills/shot-prompt-design/SKILL.md) 分段核对。以下请求是专业判例，装配按任务实调，未把人工判读计成自然语言端到端执行。

|入口位置|请求与输入|返回及边界|
|---|---|---|
|1–35|“帮我看看这段”先核对象、版本、目标与权限。JSON 查结构和定位，MD 读实际文字。|范围不清时先定位，只有审查权限则只读。不得用字段存在代替读取。|
|36–45，T01|“对白在切点被截断”先读源镜、许可、有效模型和对白窗。|先按 P12 实际可用区间调整分组，不改词或压缩演法。需要改变导演事实才回源。|
|46–56，T02|“图2引用错人”核图号、角色、槽位及实际段。|有正确目标只修派生接线。未上传不能推成已挂载或删除计划。|
|57–73，T03|“写这一段视频提示词”取本版计划、场稿、声线、图号和风格。|实写九标题。局部时码与镜行反查源镜，不能从 JSON 拼造专业描述。|
|74–84，T04|“复核成稿，先别改”读终稿、人工预演和命中方法。|固定读 M04，六个条件决定补读。未获修订权只出定位和建议。第 79 行需纠正旧称。|
|85–95，T05|“独审后交给下游”复核同版视频、接线、预演。|独审不改源，不代签收。下游消费指定版本。|
|96 至末尾|查归档、责任源、资源、交付及文档头。|保留正文分区、失败返回和唯一正本。文件查找失败先查登记，禁止另建索引。|

## 3. 资源与条件复测（D3、D4）

Python 3.12.16。用基线 Git 归档只解出 skills，在隔离目录用 python -I 加载制作总控，根指向该目录。模型上下文 model_adapter=seedance25。按 UTF-8 解码、LF、Unicode 码点计数。入口 15,346，M01–M08 物理文件依次 6,818、6,402、8,969、2,283、7,118、4,679、3,120、5,933，九份 Markdown 共 60,668。脚本不计入正文。M05 资源版本 5，独取 7,118，含嵌套 N2D-P12-TPL-VIDEO-7，按锚点 extract 得 808。嵌套段不是独立资源 ID，不重复加总。隔离移走模板后 T03 报 RESOURCE_PATH_INVALID，恢复后回到 52,667。

下表逐行按 task 返回顺序求 content 长度之和，不含序列化包装。简记 C 为 production-delivery-contract，V 为 video-model-reference、video-model-cli、n2d-p12-m01 依次三项，S 为 style-translation，T 为该行任务资源。纯数字为 n2d-p12-m 后两位，跨阶段另写前缀。逐项比对独取版本、正文、依赖在先及 ID 唯一性。

|实际调用|资源顺序|字符|M05 次数|
|---|---|---:|---:|
|P12 T01|C T P11-M07 V 02|38,860|0|
|P12 T02|C T 04 03 06 05 P11-M08 n2d-p10-figure-register V S|57,728|1|
|P12 T03|C T 05 06 07 03 V S|52,667|1|
|P12 T04 全关|C T 08 S 04|24,815|0|
|P12 T04 全开|C T 08 S 04 V 02 03 05 06 07|67,383|1|
|P12 T05|C T 03 06 08 05 V S 04|56,950|1|
|P14 T04|C T P14-M04 08 05 V S P11-M01 P11-M08 04 07 P13-M02 P13-M03 P13-M04|65,281|1|

按 [任务注册](../../../.agents/skills/storyboard-director/references/task-definitions.json#L1250-L1334) 六键顺序 model_capacity、segment_boundaries、reference_mapping、seven_section_body、cross_segment_continuity、audio_dialogue_sync 穷举布尔积。64/64 正常，固定五项各 64 次，V 各项及其他条件资源各 32 次。依次单开总长 37,095、31,217、33,784、31,933、29,494、27,935。全开逐键删项 6/6 CONTEXT_REQUIRED，逐键换成字符串 true 或整数 1 共 12/12 INVALID_CONTEXT。未发现单次装配重复 ID。这里没有附加容量不足等动态诊断。旧基线 M05 的 5,806 字符仅供追溯，装配量既非投喂长度也非可直接精简量。

## 4. 两条路径与条件整句（D3、D5）

[唯一模板](../../../.agents/skills/shot-prompt-design/references/video-prompt-template.md) 第 1–49 行限定独立段标题和一个文本块。50–61 行按顺序保留画幅风格、STYLE、场景资产、核心人物、PERFORMANCE、站位声明、时间轴分镜、音效、强制禁止项。七个主栏加两个扩展栏，不能由锚点尾数推导标题数。63–76 行保留图号与素材别名分工、白模、声线及状态；77–96 行保留从已确认事实转译和遮住源稿复读；98–101 行区分下列入口；102 至末尾保留格到镜的因果、道具转手、合法长镜和声音记号例外。镜行中的构图、机位、动作、声音与适用特效不另造标题。

- 纯数据。以 [payload()](../../../tests/test_n2d_video.py#L29) 为底，改 segment.model_key 为 seedance25，调用 [compile_video](../../../.agents/skills/shot-prompt-design/scripts/production_video.py#L536)。可用 compile video --input FILE 走 CLI。这里的字符串和 ordered_nodes 是已提供内容，运行时不替人判断条件。输出 738 字符，不能据此认定项目来源或模型标识合规。
- 登记项目。独立采用 [P12DeliverableContractTests](../../../tests/test_p12_deliverable_contract.py#L805) 的 setUp，不拿前一路结果生成 MD。以 compile video --config FILE --workline line-a --artifact p12-video --record SEG000001 调 [compile_registered](../../../.agents/skills/storyboard-director/scripts/production_compile.py#L464-L580)。按工作线、产物和记录唯一查找，取已登记的文本块，经正文和配套交付核验。未再次按节点拼装。装配读到 M05 第 100 行并不意味着它成为该块内容。

### 条件对照

在原场景资产字符串后接一个条件节点，文本为换行及“另有窗外人群。”。以下对照每次从原输入重新构造。

|改动|实得与裁决|
|---|---|
|include、exclude、unknown|分别为 746 字符、逐字恢复 738、UNDECIDED_SECTION_CONDITION。换行和句号同删。把句号放在另一个固定节点不属于整句删除保证。|
|音效仅空格、删除音效键|EMPTY_SECTION、MISSING_SECTION。缺栏不能靠留标题交付。|
|重复相同正文节点|不擅自去重。结合 [节点测试](../../../tests/test_n2d_c02_nodes.py#L70) 的重复提示与 CLI 对照。重复 JSON 键另由解析层拒绝，不能把有意复说当作重复键。|
|exclude，句为“甲的造型参考@图片1。”，不附 source_refs，别处仍保留图1|编译成功，返回原 738 字符，追加用途消失。只换成 @图1、@音频1、@视频1 均报 EXCLUDED_PLANNED_REFERENCE。补上计划首项的 ref 后 @图片1 同样被拒。|
|先将原文所有 @图片1 换成“甲的照片”，再排除唯一的 @图片1|后置 P12_ANCHOR_MISSING 拒绝。未证明丢失唯一素材也能发布。|

原因位于 [TOKEN 定义](../../../.agents/skills/shot-prompt-design/scripts/production_video.py#L36) 及 [排除判据](../../../.agents/skills/shot-prompt-design/scripts/production_video.py#L479-L534)。旧正则匹配“图”后接数字，不匹配“图片”。已知计划来源和文本别名是两种保护，二者不能相互替代。专业上若同一张图既控制外观又控制服饰，只剩外观引用不能证明服饰约束仍在。非计划、无必需引用的窗外人群可以排除。

## 5. 正式取文、下游复核与故障恢复（D2、D6）

### 5.1 同版取样清单

临时项目 line-a，所列修订均为 r1。相对项目根按登记 path、record_path 查找，再以 JSON 中的 heading 和 block 打开 MD。以下名称是隔离样本的实际名字，不授权批量改名。

|对象|文件与定位|消费结果|
|---|---|---|
|P10 已确认风格与图号|P10-assets/line-a/ 下 style.md 的 STYLE、scenes.md 的 SCENE-1-T、characters/protagonists.md 的 CHAR-1-T 和 CHAR-2-T、props.md 的 PROP-1-T|图1渡口茶棚、图2林晚、图3周砚、图4油纸账簿。核别名职责、傍晚光源、人物外观与未挂载状态。计划项不等于已上传。|
|P11 场稿|P11-storyboards/line-a/SC000001.md，BOARD，SC000001｜夜渡茶棚，块 0|SC000001-SH0001 的 PH1、PH2 和 SH0002 的 PH3。检查门、桌与持物，避免把悬停改成触碰。样本沿用兼容计划，新源格另由 test_panel_feed 覆盖。|
|视频提示词|P12-video-prompts/line-a/SC000001-video.md ↔ records/line-a/P12/SC000001-video.json|SEG000001，标题 SEG000001｜夜渡茶棚｜10秒，块 1。取九标题，排除文档头和其他事件条目。|
|素材接线|同上两目录，SC000001-wiring.md ↔ SC000001-wiring.json|SEG-PLAN，SEG000001｜夜渡茶棚｜素材接线，块 0。四图控制范围、状态和排除项另验。|
|人工预演|同上两目录，SC000001-previs.md ↔ SC000001-previs.json|SEG000001-PREVIS，SEG000001｜夜渡茶棚，块 0。一页两格，追溯冻结正文摘要、景别与动作落点。|

原块 1,654 字符，UTF-8 SHA-256 前 12 位 2d3ed87ee0c2。9 标题、STYLE 8 项、PERFORMANCE 4 项、两镜、四图、两声线。原样本模型短写有下述偏差，不当作规范范本。

第一镜 00:00–00:05 中景，35mm 固定，林晚在桌西侧抬眼，周砚从北门入画，雨声与脚步落位。SE-S01 的 5 字在 1.8–3.6 秒，2.78 字/秒。第二镜 00:05–00:10 中近景，50mm 同轴侧，周砚避开目光，手悬于账簿上方。SE-S02 的 7 字在 5.6–7.2 秒，4.38 字/秒。7.8–9.6 秒内心声交后期且闭口。画面与说话主体、光源和反应可追，保持手未触册、留白和后期声音分工。若只写“照板生成”便丢失动作结果；等义描述“伸手将触未触”可保留悬停意图。后一句为专业判读，无媒体实测。

### 5.2 对照方法与实得

用上述夹具的 rewrite 同步有意变更的登记摘要。其 [bind_fixture](../../../tests/test_p12_deliverable_contract.py#L150-L165) 会同步预演 feed_sha256，故下表同版反例不等于旧摘要绕过。重复标题用 _mutate_pair 直接改配对文件，避免夹具预绑定先行报错。每次编译前对临时项目已有文件取字节快照，检查编译未改写这些文件，恢复初始文件后回读原段得到相同正文。

|单一变化|结果|
|---|---|
|视频主标题加“甲”、末尾块外增加开发说明、接线表后增加备注，分别测试|三次输出与原块相同。只改原块“禁止换脸换装”为“禁止换脸换装和更换鞋履”，返回 1,659 字符。|
|接线未挂载改为已挂载 @图片1、预演首格中景改近景、删除预演 MD|依次 P12_UNVERIFIED_MOUNT_CLAIM、P12_PREVIS_SHOT_SIZE_MISMATCH、SOURCE_MISSING。块外不投喂，仍有独立核验。|
|改查 SEG000002、line-b、仅给 MD 加换行不更新摘要、重复相同段标题和块|REGISTERED_RECORD_NOT_FOUND、PROJECT_SCOPE_MISMATCH、ARTIFACT_DIGEST_MISMATCH、INVALID_LOCATOR。|
|在末栏分别追加 N2D-P12-T03。、照板生成。|两路分别报 P12_INTERNAL_STAGE_REFERENCE、P12_FEED_PROCESS_LANGUAGE。|
|分别追加 ordered_nodes。、condition_status=exclude。、纯数据开发夹具调用 compile video --input FILE。|纯数据分别 752、763、775 字符，项目分别 1,668、1,679、1,691，均原样放行。只证明被写入的片段可通过，不是程序主动注入。|
|分别追加“参考第三方 ExampleStudio 教程。”“同上。”|两路放行。示例为合成名称，后者附在有效文字之后，不能外推为整节占位也通过。专业复读应删无执行含义的来源和回指。|
|末栏补“字”至实际输出 14,999、15,000、15,001|两路前两档保持对应长度，第三档 MODEL_TEXT_LIMIT_EXCEEDED。基于实际字符而非 JSON 或方法装配量；填充只测容量。|

[正文检查](../../../.agents/skills/shot-prompt-design/scripts/production_video.py#L1328-L1348) 会保护可定位原话并识别部分流程标签。它不负责判断任意自然语言的第三方出处。确定性赋值和命令应与泛化语义分开处理，保留原对白、引号和合法声音记号。容量超限先去冗余，再由 P12 核组段；不截词、不改已确认模型。

### 5.3 模型反例与 P14 直接消费

[M01 第 59 行](../../../.agents/skills/shot-prompt-design/references/model-adapters.md#L59) 与 M05 第 11、51 行要求同一模型写法。仅替换原块的 model=seedance25，依次用 model=seedance-2.5、model=other、空串。登记编译分别返回 1,656、1,649、1,638 字符。原配置未提供受权默认路径时，[video_release_checks](../../../.agents/skills/storyboard-director/scripts/production_validation.py#L116-L205) 的 VIDEO_MODEL_CONFIRMED 失败，不能据此宣称下游放行。

在隔离副本沿用 [既有授权夹具](../../../tests/test_entry_recovery.py#L290-L303)，设置授权说明 approved、项目范围 grant 决定和默认 seedance25-v1，传当前 state、phase=P14。同段按记录重编。规范写法、显式错误、缺失三种情况，VIDEO_MODEL_CONFIRMED、PREVIS-FEED、P12-PANEL-FEED、P12-REFERENCE、VIDEO_CAPACITY 均为 PASS。恢复规范写法后在禁止项前插 `condition_status=exclude。` 仍五项通过；换为“照板生成。”报 P12_FEED_PROCESS_LANGUAGE，删除后恢复五项通过。确认模型配置和核实正文声明是两个不同判断。这里只核 P14 直接消费函数及 T04 方法装配，未执行全片签收。

## 6. 交接、权限和复验（D7）

|责任与失败点|同版证据及恢复|
|---|---|
|P12 本段表达或接线错误|[交付用例](../../../tests/test_p12_deliverable_contract.py#L981-L1077) 中七标题、缺影调、缺光源、跳镜号和缺镜行声音依次报 P12_SECTION_ORDER、P12_STYLE_SLOTS、P12_LIGHTING_MISSING、P12_SHOT_NUMBER_SEQUENCE、P12_TIMELINE_FIELD_MISSING。首句压到 1.8–2.0 秒报 P12_DIALOGUE_BUDGET_EXCEEDED。获准后回本段修正文或时间窗，重核引用、邻段和预演，不把误绑交 P10 新增资产。|
|源版或实际映射不符|[版本和共享](../../../tests/test_n2d_p12_integration.py#L823-L848) 中旧场稿报 STORYBOARD_SOURCE_VERSION_MISMATCH，旧资产报 PROJECT_REFERENCE_STALE，未共享跨线引用报 PROJECT_REFERENCE_NOT_FOUND，授权共享有正例。先核定位，确缺事实再退责任源。按 [源格接线](../../../tests/test_panel_feed.py#L70-L127) 与 [多次出现](../../../tests/test_entry_recovery.py#L290-L362) 区分计划过期、错段、错次，同镜第二次在 3,700 ms、PH2 恢复到原 T03，不改第一次绑定。|
|冻结事实与用户决定|[画幅变更](../../../tests/test_p12_deliverable_contract.py#L818-L857) 后旧段 P12_FRAME_MISMATCH，修复原段并保留人物板。沿用 test_video_decision_consumer_scope_and_recovery、test_video_model_scope_and_config_read_only。缺合法决定、撤回或冲突时保留原断点，不能把默认值当用户确认。|
|审查无写权或无同版实物|test_tasks_exemption_and_read_only 核只读及局部例外。缺同版预演不伪造豁免，恢复原件后重新打开、按摘要和镜行核对。无法取得原件时仅隔离受影响段，记录缺件和责任人，不报告交付成功。|

方法规定可交付的内容，脚本证明所测结构、位置与限制，专业复核判断镜头因果、语句可执行性和来源语义。冻结决定与接受结果归用户。新增反例不因旧测试通过而消失。建议只在用户批准后改 §1 所列直接责任点，复跑同一组正反例和原消费者。若误伤对白、合法引用或旧稿，撤回对应变更，在原输入、工作线、原段复测。无额外状态文件。

### 验证口径

仓库根设置 PYTHONPATH=tests 后执行以下专项，335 项通过。全量 unittest discover 按发现序号模 8 分片，每片 155，1,240 个不同测试均通过，两组不累加。隔离实验和手工单变量对照另列，不计入测试数。

```sh
python -m unittest test_n2d_video test_n2d_c02_nodes test_n2d_p12_integration \
  test_p12_deliverable_contract test_final_previs test_panel_feed test_n2d_resources \
  test_artifact_header_gate_740 test_production_natural_routing_contract
```

没有启动模拟剧本、真实平台投喂、媒体生成或 P14 独立治理。未评真实图面、取声效果、平台是否解读自由文本模型声明、全流程依赖穷尽性。旧路径中文化仅涉及配对查找兼容，现有文件名不决定栏数。验收只覆盖本报告的取证范围。
