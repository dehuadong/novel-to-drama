# P10—P14 全流程交付契约与产物核销现状专项审查

[工单 #952](https://github.com/dehuadong/novel-to-drama/issues/952) · 2026-12-22 · [基线 bac68216](https://github.com/dehuadong/novel-to-drama/commit/bac68216db4b49881de74a868093d1725c404c7b) · [前置研究](../../research/manju-laoli-delivery-contract-and-stage-audit.md)

**结论：能查到已登记资产和文件中的大量问题，但仍可能整场漏做。** 模拟项目从建项起就有第二场、第三名说话者、新道具和交接动作，保留原来的一场产物，P10 至 P14 依次申请 accepted 全部成功。只新增一句原角色对白也能复现。两例均用完整剧本作为输入，范围为 all。这是本次最高优先级的发现。

另一个会直接影响投喂的缺口在 P13。仅把后期配音正文的朗读句改错，记录仍指向原句，编译器会把错误台词交给使用者。P10 也可以直接提取只有姓名的四格母版提示词。下文区分可复现的机械漏检、既有防线和应由专业审查负责的判断。

## 1. 先厘清项目已具备什么

本次承接[既有阶段审查](P10-P14-review.md)与[脚本归属调查](production-script-ownership-and-execution-review.md)，重点验证现行入口对同一份缺陷产物给出的实际结论。历史观察不直接当作现存缺陷。

本仓的 P0-B 负责制作项目初始化，允许获准外部剧本直接进入。分镜的情绪和选镜依据由 P11 的导演叙事及相关专业任务承担。两者不能按上游阶段同名对号。只审制作总控及 P10—P14，不要求剧本开发阶段状态，不检查作品优劣。

| 审查维度 | 当前实现 | 判定 |
| --- | --- | --- |
| 开工契约 | [初始化](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/SKILL.md#L32-L53)登记项目、剧本路径、版本、范围、启用阶段、工作线及授权。[正式文件契约](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/references/p0-production-contract.md#L53-L91)规定目录、记录与多集映射。[P14 说明](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/ai-production-prompt-development/references/prompt-assembly-and-review.md#L35-L51)明确先从剧本列应交对象再反查 | 范围有依据。实测验收仍可缺少从未登记的一整场，见 F1 |
| 前置决定 | [readiness](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production_decisions.py#L232-L251)读适用的 scope、authorization、production_requirements。画幅、表现形式和已登记创作规格须有匹配确认 | 有效决定可继承，缺项待决。局部编译没有阶段授权效力 |
| 权威源 | [task](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production_resources.py#L615-L646)选必读、条件和依赖资源，[实际读取](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production_resources.py#L125-L145)文件并按锚点提取。产物头另有检查 | 已能读取方法。来源与当前产物、正文之间未充分互证，见 F2、F4 |
| 直接入口 | [运行时注册](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production_runtime.py#L11-L26)从阶段技能载入专业模块。统一 CLI 提供任务、提取、编译、阶段检查等不同操作 | 同一个专业模块可以复用，调用参数和检查层级决定覆盖面，见第 4 节 |
| 文件核销 | [逐对读文件](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production_records.py#L647-L700)、[按阶段核必交路径](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production_records.py#L862-L903)、[重算上游](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production_validation.py#L487-L562)、[逐单元对照登记记录](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/ai-production-prompt-development/scripts/production_package.py#L206-L286) | 已登记缺件、失效引用、部分正文缺项能拦。P11、P13、P14 存在不同程度正文漏检，见 F3、F5、F6 |
| 缺项回补 | [总控路由](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/SKILL.md#L82-L104)要求修事实源再复核影响。[专业回退](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/shot-prompt-design/SKILL.md#L84-L91)和特定恢复脚本保存原任务位置 | 有实测恢复路径。不能从个别路径推断所有直接调用都能自动恢复 |

### 决定与专业职责

- [决策解析](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production_decisions.py#L18-L100)按记录来源、适用域和撤回等条件选取。画幅、表现形式分别确认，真人写实为待确认建议。平台和时长等[排除项](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production_decisions.py#L186-L211)不作为此处创作规格补问。
- [模型默认路径](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production_decisions.py#L111-L155)可用 seedance25-v1 绑定当前授权。存在适用显式决定时须处理该决定。对应[默认路径回归](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/tests/test_n2d_p12_integration.py#L864-L941)覆盖复用授权、切换和撤回。无项目、无上下文调用模型任务的 NEEDS_DECISION 不能直接翻译为要求用户重新选模型。
- P10 的模板条件、白模判据由专业方法结合事实决定。P11 是否交故事板有独立[用户决定与面板范围核对](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production_validation.py#L254-L318)，不能拿一个布尔值代替授权。P12 预演文件独立必交。P14 [文本与媒体签收](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production_validation.py#L377-L448)检查工作线、记录集合、复核关联及 DLV-01 至 DLV-09，纯文本签收保留媒体未评状态。

### 实际装配普查

读取任务和资源注册表，逐任务展开 required_resources 的资源依赖，再把该阶段全部条件资源加入做可读性核对。**48 个 P10—P14 任务的必读依赖均包含 production-delivery-contract**，指向同一正式文件契约。无需再发明一份平行清单。P11 含 5 个主任务和 8 个横向包各 3 个任务。

| 阶段 | 任务数 | 直接必读去重 | 条件资源去重 | 合并依赖后实际读取 | 空内容 | 空上下文调用 task 的结果（成功 / 缺上下文 / 待决定） |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| P0-B | 5 | 5 | 0 | 7 | 0 | 5 / 0 / 0 |
| P10 | 5 | 14 | 16 | 30 | 0 | 1 / 4 / 0 |
| P11 | 29 | 62 | 88 | 149 | 0 | 23 / 5 / 1 |
| P12 | 5 | 14 | 6 | 17 | 0 | 0 / 1 / 4 |
| P13 | 4 | 9 | 3 | 12 | 0 | 2 / 2 / 0 |
| P14 | 5 | 14 | 0 | 17 | 0 | 4 / 0 / 1 |

各列按阶段内资源 ID 去重，可重叠。条件并集是静态可达范围，实际任务只取命中项。空上下文使用 production_resources.task(id)，未伪造选择。N2D-P10-T01 提示缺 continuity_review，N2D-P11-T04 提示缺 storyboard_artifact。P14 覆盖任务装配出契约、任务页和方法页。读取成功只证明可提供方法，不能证明 Agent 已理解和应用。计数包含横向资源可读性，不对各专业包的全部创作方法下质量结论。

## 2. 按阶段追踪核销对象

| 阶段 | 应从哪里确定应交对象 | 实际文件和核对路径 | 失败应回哪里 |
| --- | --- | --- | --- |
| P10 | 获准剧本范围内人物、变体、场景、道具、特效与条件白模 | inventory.md、style.md、非零分类、命中时 white-blocks.md。[视觉检查](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production_validation.py#L49-L110)及[母版要求](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/visual-asset-prompt-design/SKILL.md#L45-L51)分别负责实际提取、选型和内容 | 漏人漏物回资产提取，简写回具体图号及模板，重核下游引用 |
| P11 | 剧本逐场、导演节拍、动作、空间及用户选定附加件 | 按 inventory.scene_ids 与 scene_unit_map 核逐场文件。核镜、状态、面板关系与范围。[分镜职责](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-development/SKILL.md#L91-L100)与[结构检查](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-development/scripts/production_storyboard.py#L102-L128)各有适用对象 | 调度、摄影、表演等回对应专业源。不能以附件冒充逐场正式分镜 |
| P12 | 每个 UNIT 下的生成段、镜、素材、声音及预演 | 每单元 video、wiring、previs 三份 Markdown。[登记编译](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production_compile.py#L435-L451)进入[正文核对](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/shot-prompt-design/scripts/production_video.py#L1862-L1938)，按段核时码、投喂、接线及预演 | 镜头事实错回 P11，图号错回 P10，装配错回当前生成段 |
| P13 | 说话身份、P12 留给后期的声音事件、音乐和剪辑计划 | voice-profiles.md 与逐单元 audio.md。[后期六节要求](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/audio-editing-design/SKILL.md#L47-L56)、[登记声音检查](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production_validation.py#L162-L191)及[逐句交接](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/audio-editing-design/scripts/production_audio.py#L404-L447) | 归属或原始事件问题回 P12，后期逐句正文和表演回 P13 |
| P14 | 获准原稿和启用范围、实际登记与引用链，按单元交叉比对 | delivery.md 与 review.md。多单元按映射分目录。[登记目标核对](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/ai-production-prompt-development/scripts/production_package.py#L206-L286)与[六节、九项终审要求](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/ai-production-prompt-development/references/prompt-assembly-and-review.md#L155-L174)分工 | 缺上游事实回对应阶段。缺审查依据回 P14，用户决定待确认不可代填 |

路径核对针对工作线内的登记项，实物存在性由读取配对文件时核验。P12 还会从已登记路径补充单元集合，但从未出现在清单和路径中的末单元仍无从发现。多集正常映射、错误归属和缺单元视图已有[正反测试](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/tests/test_multi_episode_layout_717.py#L78-L166)。本次新增第二场实验使用单工作线，不能把结果扩大为所有多集映射均失效。

## 3. 六项可复现发现

优先级表示交付影响和可复验程度，不是实施排期。以下所有“签收成功”仅指测试项目携带模拟决定后，脚本允许写入状态。没有替用户签收任何作品。

### F1 · 最高优先：剧本应交范围可能在建立清单时丢失

**实测。** 案例 A 在输入原稿末尾新增“第二场 SC000002：天亮，码头。船夫接过林晚的铜钥匙。”及船夫一句“明早开船。”。案例 B 仅新增林晚“快把船票交给我。”。均在首次建项前确定输入，原有一场的清单、资产和下游内容保持不变。两份新项目的 P14 check、视频及交付包编译均返回 0，依次提交 P10、P11、P12、P13、P14 也全部成功。

**定位。** [范围检查](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production_validation.py#L467-L485)核输入非空、范围和决定，[文件检查](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production_validation.py#L358-L375)从 inventory 读取对象，[P14 校验](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/ai-production-prompt-development/scripts/production_package.py#L206-L252)核实际登记与交付引用的差集。登记过的对象从交付目标中同步删掉时，[既有回归](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/tests/test_i03_end_to_end.py#L338-L371)能够拦截。没有进入该集合的第二场和台词不会自然出现在差集中。[P12 原句溯源](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/shot-prompt-design/scripts/production_video.py#L1767-L1782)由[已有声音事件发起](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/shot-prompt-design/scripts/production_video.py#L2117-L2133)，可以查一句话有没有出处，不能据此断言原稿每一句话均有去向。

**复验标准。** 从获准范围独立列出应覆盖的场、角色、必要物件、关键动作和对白。逐项给出落点、经批准的合并或删改依据、待判断项。案例 A 至少定位第二场缺失及相关对象，B 定位未分配原句。另以明确仅授权第一场为对照，不误报范围外内容。剧本自由文本的场次划分和改编取舍由专业判断负责，不能靠硬数标题。

### F2 · 高：P10 已登记出图稿可以缩成姓名

**实测。** 保留图2标题、角色、模板 ID、记录及可复制块，仅把人物四格正文改为“林晚。”。compile image 的 prompt 确实只返回这三个字符。P10、P14 check 及五阶段提交成功。对照组直接调用 compile_template("CHAR-4", {}) 报 INVALID_OR_MISSING_SLOT，不传值查询得到六个槽位。

**定位。** [模板编译](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/visual-asset-prompt-design/scripts/production_templates.py#L205-L231)校验输入槽位；[登记提取](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production_compile.py#L353-L370)核块、图号、残余占位。前者要求的信息没有自动延伸到后一条路径。不能把成功提取等同于履行了[人物母版要求](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/visual-asset-prompt-design/SKILL.md#L45-L51)。

**复验标准。** 同一图号分别用完整母版、仅姓名、缺关键分格、错用其他板式验证。已有专业模板负责内容要求，逐对象识别缺哪项。不能用字符数或全文出现“四格”代替。

### F3 · 高：P13 实际可复制的配音原文与记录相反仍能交付

**实测。** 保持剧本、P12 事件和 P13 的 original_text 都为“账册不能给他看。”。只将 AUD-OS-1 的 Markdown 朗读原文换为“天亮就去码头。”。音频编译实际返回新句，原句不在该 prompt 中。P13、P14 check 和五阶段提交均成功。对照组已有测试[改记录原句](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/tests/test_i03_end_to_end.py#L278-L301)则报 P13_UTTERANCE_TEXT_MISMATCH，恢复原句后可编译。

**定位。** [P13 规范](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/audio-editing-design/SKILL.md#L25-L30)要求正文逐字保留。[声音检查](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production_validation.py#L162-L181)把记录和上游事件交给专业校验器。[交付包](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/ai-production-prompt-development/scripts/production_package.py#L176-L186)会定位表演块。定位成功仍可能读出与记录不同的朗读内容。

**复验标准。** 按声音事件绑定实际朗读块、说话者、上游原句和时间窗。分开测试只改正文、只改记录、正确重复句、同句换人、只调整演法。由 P13 负责正文核对，演法说明不作为新增台词。

### F4 · 高：文档头可能声明不存在的方法文件

**实测。** P11 文档头沿用样例中已注册的 N2D-P12-T05 和 N2D-P12-M05，把方法文件换为 missing-skill/references/no-file.md。P11、P14 check 和五阶段提交仍通过。只把任务 ID 换成不存在的 N2D-P12-T99，P11 报 ARTIFACT_PROVENANCE_HEADER_INVALID，P14 也识别上游失败。

**定位。** [文档头契约](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/references/p0-production-contract.md#L92-L105)要求列实际采用的技能、任务、路径和章节。[头部检查](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production_provenance.py#L70-L124)分开查任务是否存在、锚点集合是否有交集、是否包含 .md。没有把这一行解析成可验证的对应关系。与 task 实际打开资源的行为有差距。

**复验标准。** 逐条核到任务可取用的方法、实际文件和其内锚点。覆盖存在但不相配的路径、合法跨技能依赖、多条引用中一条错误。来源可定位与专业方法已落实要分别报告。

### F5 · 高：P14 审查记录可与人读结论相反

**实测。** 保留登记的九项结果和文本验收决定，只把 review.md 标题下“见 REVIEW。”改为“未执行任何审查。”，再按该样本生成对应的模拟签收。P14 check 和逐阶段提交仍成功。对照组撤去签收决定并保留待审记录，包可编译，P14 check 返回 PARTIAL，提交被拒。

**定位。** [P14 要求](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/ai-production-prompt-development/references/prompt-assembly-and-review.md#L155-L174)在人读稿列对象、版本、定位、实际提取、判断和依据。[签收逻辑](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production_validation.py#L405-L448)核结构化 review 的关联、九项、状态、非空证据和用户决定。现有测试样本[本身就用简短指代代替人读审查](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/tests/test_i03_end_to_end.py#L125-L146)，适合作机械接口测试，不能当专业交付合格样板。

**复验标准。** 打开实际 review.md 逐项找到审查对象和证据，明确区分未审、文本已审、媒体未验。缺正文结论、与记录冲突或引用空段时不能报告已核。证据质量与判断合理性保留人工复核。

### F6 · 中：P11 场文件有标题无正文，到 P14 才拦住

**实测。** 保留场标题、文档头和结构化分镜，清空场标题下的正文。P11 check、分镜和视频编译通过，逐阶段提交到 P13 仍成功。P14 包编译、阶段检查与提交均报 P14_EMPTY_SOURCE_SECTION。

**定位与复验。** [P11 决定与面板检查](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production_validation.py#L254-L318)与[包内空节检查](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/ai-production-prompt-development/scripts/production_package.py#L176-L186)触发时点不同。只交至 P11 也要能定位空场。应再用有场头但缺逐镜人读内容的样例，按[分镜审查要求](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-development/SKILL.md#L74-L87)逐镜核验。不能从晚期拦截推断分镜阶段已完整验收。

## 4. 总控和直接入口各自能证明什么

阶段专用模块位于各自技能包。进入方式包括直接读技能执行专业任务、调用专业函数、通过 production.py 编译登记对象、通过 check 核工作线、通过 update-state 提交。不能把这些方式都称为“跑过脚本”。直接阅读 Markdown 不会触发 Python。P10 [任务步骤](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/visual-asset-prompt-design/SKILL.md#L90-L103)明确指向统一命令，P11 [专业复核与交接](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-development/SKILL.md#L74-L87)要求回查事实源，P12 [要求同时读取 MD 与 JSON](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/shot-prompt-design/SKILL.md#L62-L70)，P13 [要求逐句比对](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/audio-editing-design/SKILL.md#L25-L30)，P14 [要求核实际提取结果](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/ai-production-prompt-development/references/prompt-assembly-and-review.md#L155-L174)。执行者是否照做只能通过实际执行证据确认。下表的编译均为同一模拟项目、同一工作线的登记编译，不是对任意外部 Agent 行为的推测。

| 对照输入 | 单对象或包编译 | 阶段与提交 |
| --- | --- | --- |
| 原样例，补齐模拟决定 | image、storyboard、video、audio、package 均 0 | 五阶段 check 均 0，逐阶段提交均 0 |
| 去掉 authorization，保留测试的显式模型记录 | 上述五种编译均 0 | P10、P12、P14 check 均 2，第一笔 P10 提交失败 |
| P11 使用未知任务 ID | video、package 均 0 | P11 check 失败，P14 报上游失败，P11 提交失败 |
| P12 保留两格预演声明，去掉第 2 格编号 | video 失败，package 为 0 | P12 与 P14 check 失败，P12 提交报 P12_PREVIS_CELL_COUNT |
| 已登记的预演 Markdown 被移走 | 五种编译均报 SOURCE_MISSING | P12、P14 check 失败。全量样例已登记后续文件，重新从 P10 提交时读项目状态即报缺件，不能据此推断新建 P10 要求预先制作 P12 |
| 保留 P14 待审记录，无最终决定 | video、package 均 0 | P14 check 为 2，提交报 P14_SIGNOFF |

[CLI 状态](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production.py#L657-L673)中 FAIL 对应 1，UNVERIFIED 对应 2。读取异常可能直接返回错误，不能只看 checks 数组。[新签收重算](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production_validation.py#L575-L589)要求所有适用检查均 PASS，[普通提交](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production_state.py#L818-L832)与[分阶段发布路径](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production_records.py#L1180-L1189)都调用这一逻辑。本次新增样本逐阶段写入使用普通提交。局部提取成功本来就不授予执行或签收权限，详见[命令边界](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/references/production-cli.md#L40-L50)。应防止把局部成功当作完成结论，同时保留诊断和预览能力。

## 5. 回补和返回原任务

| 情形 | 已有机制与证据 | 核销边界 |
| --- | --- | --- |
| 当前稿件缺项 | [P10 原对象复验](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/visual-asset-prompt-design/SKILL.md#L90-L103)、[P12 正文与记录核对](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/shot-prompt-design/SKILL.md#L62-L70)、P13 原句恢复测试 | 修正后重跑同一对象，再查其工作线与真实下游。只有摘要、没有原文位置时不足以证明恢复 |
| P11 横向任务中断 | [横向状态转换](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production_state.py#L562-L608)与[完成时返回父定位](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production_state.py#L800-L816) | 需实际登记和复核证据。不是每个专业操作都要重开整阶段 |
| P12 摄影问题回 P11 再返回 | [恢复上下文](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production_recovery.py#L14-L19)明确限定 N2D-P12-T03 和 N2D-P11-T03。[恢复](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production_recovery.py#L218-L298)核工作线、源镜、完成边界、实际修订、影响范围，再装配原任务。[回归](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/tests/test_p10_p12_artifact_routing_acceptance.py#L874-L909)核原段和引用 | 这一对任务有可执行恢复。不能外推到任意阶段组合 |
| 授权或保留决定缺失 | [就绪检查](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/scripts/production_decisions.py#L232-L251)返回缺项、阶段、任务和剧本修订 | 重新取用有效决定，不把专业判断误报为用户选择 |
| 清单本身漏项 | F1 中没有任何失败信号 | 现有恢复逻辑没有被触发。需先能独立发现缺口，才能讨论回补 |

## 6. 复核方法与适用边界

所有实验使用临时目录，没有读取作品正文或写入真实项目。测试基线为 [P12 文戏构造器](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/tests/test_p12_deliverable_contract.py#L222-L240)和 [P13/P14 扩展](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/tests/test_i03_end_to_end.py#L64-L146)。使用全阶段、单工作线 line-a、范围 all、一个单元、一个场、两个角色、四个图号、一个生成段、仅文本模拟决定。样本故意精简，不代表合格创作成品。

1. 在仓库根运行 python -B -m unittest discover -s tests -v。1057 项通过。新增隔离实验另计，未将临时样本加入生产测试。资源普查按第 1 节读取 [task-definitions.json](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/references/task-definitions.json#L1-L14) 和 [资源注册表](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/.agents/skills/storyboard-director/references/resource-registry.json#L1-L8)。
2. 每种变化单独新建临时项目。F1 在调用 build 前改测试模块 SCRIPT，script_ref 随新原文生成。F2 在 [protagonist_md](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/tests/test_p12_deliverable_contract.py#L188-L198) 改图2块。F3 在 [audio_md](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/tests/test_i03_end_to_end.py#L20-L40) 只改朗读行。F4 和 F6 在 [board_md](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/tests/test_p12_deliverable_contract.py#L215-L221) 返回值分别换文档头路径、删场头正文。预演反例只改 [previs_md](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/tests/test_p12_deliverable_contract.py#L149-L165)。先生成对应文件再建立引用，防止过期引用干扰。F5 在记录模拟决定前用测试的 [_mutate_pair](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/tests/test_p12_deliverable_contract.py#L907-L922)写入复核稿。
3. 参照[现有验收测试](https://github.com/dehuadong/novel-to-drama/blob/bac68216db4b49881de74a868093d1725c404c7b/tests/test_i03_end_to_end.py#L160-L218)构造授权、范围、规格、模型、故事板决定、图号块定位、九项复核和当前文件对应的 text_only 模拟签收。检查对照使用测试的上游已签收初始条件。另作独立复验，所有阶段初始设为 pending / not_started，完整样本文件已在场，依次仅将下一阶段的 lifecycle 和 review_status 改为 accepted，实际调用 update-state --apply，首个错误即停止。前述签收实验测的是状态准入，未模拟用户真实审批顺序或从空目录分批创作。
4. 阶段检查调用 production.py check --phase 阶段 --config 配置 --workline line-a。登记编译用相同配置与工作线，按下表传入 compile 类型、--artifact 和 --record。判读退出码、诊断和 result.prompt，避免只看日志末行。

| 编译类型 | artifact | record |
| --- | --- | --- |
| image | p10-protagonists | CHAR-1-T |
| storyboard | p11-board | BOARD |
| video | p12-video | SEG000001 |
| audio | p13-audio | AUD-OS-1 |
| package | p14-delivery | DELIVERY |

未验证真实媒体验收、外部 Agent 是否遵循每个手工步骤、所有画幅/类型组合、所有多工作线变体。上述结果证明特定输入下的机械行为。没有根据文档存在便认定执行到位，也没有把缺少自动语义裁判直接判为脚本缺陷。

## 7. 审查后的取舍

建议首先拿 F1 的两个最小反例对照现有 P14 范围反查和 P10 清单来源，确认谁负责在动笔前列出应交对象，哪一步能拿到独立依据，如何区分漏做、获准合并和范围外。与实际投喂直接相关的 F2、F3 应由各自专业方法判定，F4 复用已有资源解析，F5、F6 分别在原阶段核实人读证据和检查时点。保持机器记录与人读正文分工，保留专业判断和用户决定。以上为审查结论，不创建新的执行规则、实施工单或签收历史机制。
