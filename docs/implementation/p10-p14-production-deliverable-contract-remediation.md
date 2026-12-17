# P10—P14 制作专业交付契约整改设计

对应工单：[Issue #683](https://github.com/dehuadong/novel-to-drama/issues/683)

## 1. 目标、范围与设计依据

P10—P14 以最终可直接复制的视频、图像、声音提示词及可读制作交付物为目标。P12 是视频提示词最终专业表达的责任方；P10、P11 的专业成果必须进入 P12 实际正文，而不仅出现在资源调用、链接、记录或检查结果中。

本设计替代与下列目标冲突的现行契约：P12 七栏自由文字、预演条件省略、风格只登记不落实正文、P11 仅按适用性提供不足以编译的分镜字段、Markdown 内嵌机器 JSON、任意配置路径与默认路径并存。设计通过后以本设计确定的实施验收项协调各现行权威源；实施不得将旧冲突规则保留为另外一种正常路径。

依据：
- 当前 main 基线 `77b811419902540ee6d548f37e019adf368cd361`；P12 N2D-P12-M05 样例无镜号及规范声音/台词位；N2D-P12-T02 将预演默认判定为 false；P11 N2D-P11-T04 将预演绑定交付范围；P10/P11 入口及 production_project.py 明确在 Markdown 内保存、解析 N2D-RECORD JSON。
- 历史真实交付 [PR #64](https://github.com/dehuadong/novel-to-drama/pull/64)：《狐女永儿》首集重新试制的 16 条可复制视频提示词，七栏完整、正文内镜号、STYLE/PERFORMANCE 全部为 0；还为一镜一条规则替换 P11 既定反打。该证据属于历史旧版作品，不能当成当前版本重新生成的交付。
- 老李参考库固定审阅版本 [d8a14da81277e163c2879b9f8d68d1680f01f4c8](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/tree/d8a14da81277e163c2879b9f8d68d1680f01f4c8)：[七段式主规范](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/d8a14da81277e163c2879b9f8d68d1680f01f4c8/short-drama-director/references/model-adapters.md#L257-L328)、[STYLE/PERFORMANCE 落位](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/d8a14da81277e163c2879b9f8d68d1680f01f4c8/short-drama-director/references/style-bible/style-prefix-blocks.md)、[预演默认交付](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/d8a14da81277e163c2879b9f8d68d1680f01f4c8/sd-storyboard-engine/references/p45-previs-storyboard.md)、[文字分镜规范](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/d8a14da81277e163c2879b9f8d68d1680f01f4c8/sd-storyboard-engine/SKILL.md)、[故事板与镜头的区别](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/d8a14da81277e163c2879b9f8d68d1680f01f4c8/sd-storyboard-engine/references/storyboard-sheet-template.md)。以主规范而非旧示例解决参考库内的版本差异。

非目标：不改 P1—P9、独立制作总控的职责、剧本只读输入、既有用户确认的制作规格、P10 四格人物身份母版/八格补充及现有场景/道具模板，不重做八个 P11 专业方法库、不引入新专业技能、不生成实际媒体、不增加后台流程节点。Seedance 2.5 全能参考、15000 字符上限及不强制首尾帧保持既定规则；不移植参考库与本项目已确认规格冲突的固定时长、剪辑配额、强制定格或首尾帧规则。

## 2. 固定制作根、工作线及目录契约

### 2.1 唯一布局

`<ROOT>` 是 P0-B 经用户确认的独立制作项目根；`<WL>` 是配置中已经确定的工作线 ID。二者是项目身份变量，不是目录布局选项。工作线 ID 匹配 `[A-Za-z0-9][A-Za-z0-9_-]*`，不得等于 shared；不存在真实工作线时先由 P0-B 确认工作线，不取历史默认或按目录猜测。

下列相对路径是唯一正式布局。所有路径从 ROOT 解析，禁止配置重命名、目录别名、阶段平行目录、自动回落路径、跨工作线按同名匹配。仅创建已启用阶段及实际有交付的文件。目录/文件名使用规定的 ASCII 名称；中文剧名和人名写在正文。

```text
<ROOT>/
  production-project.json
  production-state.json
  P10-assets/<WL>/
    inventory.md
    style.md
    characters/
      protagonists.md
      recurring-supporting.md
      episodic-characters.md
      ensembles.md
      extras.md
    scenes.md
    props.md
    static-vfx.md
    white-blocks.md
  P11-storyboards/<WL>/
    SC000001.md
    SC000002.md
    ...
    panels/SC000001.md
    reviews/SC000001.md
  P12-video-prompts/<WL>/
    <UNIT>-video.md
    <UNIT>-wiring.md
    <UNIT>-previs.md
  P13-audio-prompts/<WL>/
    voice-profiles.md
    <UNIT>-audio.md
  P14-delivery/<WL>/
    delivery.md
    review.md
  records/<WL>/
    P10/inventory.json
    P10/style.json
    P10/characters/protagonists.json
    P10/characters/recurring-supporting.json
    P10/characters/episodic-characters.json
    P10/characters/ensembles.json
    P10/characters/extras.json
    P10/scenes.json
    P10/props.json
    P10/static-vfx.json
    P10/white-blocks.json
    P11/SC000001.json
    P11/SC000002.json
    ...
    P11/panels/SC000001.json
    P11/reviews/SC000001.json
    P12/<UNIT>-video.json
    P12/<UNIT>-wiring.json
    P12/<UNIT>-previs.json
    P13/voice-profiles.json
    P13/<UNIT>-audio.json
    P14/delivery.json
    P14/review.json
```

确定性命名：
- 场 ID 为 `SC` + 六位正整数，按确认剧本顺序首次分配、持久化，增补不得重排已分配 ID；镜 ID 为 `SC000001-SH0001` 形式，剪辑顺序另行记录，不用重编号处理插镜。
- UNIT：明确分集的剧本以 `EP` + 四位正整数标识分集；没有分集的剧本以 SC 场 ID 为 UNIT。不得另创“批次编号”“随机分段名”用于产物路径。生成段 ID 在工作线内为 `SEG` + 六位正整数，不因重排改 ID。跨场生成段归起始镜所属 UNIT，但完整映射全部场镜；不得跨分集生成段。场、分集、镜头、生成段 ID 的分配和顺序是机器事实，标题使用真实剧情名称，非文件名决定内容。
- 每一 Markdown 文件有且仅有一个对应同名 JSON，机器记录在 records/WL/阶段/同相对路径.json。不得创建全项目第二份记录库，也不得把 JSON 放进人读目录。文件同名 JSON 不属于第二份提示词稿。
- P10 inventory/style 必建。实际存在的资产类别必须建固定文件，零资产类别不建文件，inventory 中该类数量明确为 0；需要空间白模设计时创建 white-blocks.md，需求判据为多层、多区或垂直空间的站位关系无法由既有几何说明清晰确定，或用户明确要求白模。既有白模复用，不另建文件。独立 P11 专业只读诊断/审查写相应场 reviews 文件，每次正式审查以独立标题及既有专业 instance_id 标识，记录定位到对应章节，不覆盖其他专业或其他有效审查；逐镜分镜一场一文件，制作故事板/动作板/线稿在确有模型视觉参考需求或用户要求时写 panels/场文件；P12 默认人工预演不属于此类可选附件，必须另在 P12 交付。
- 每个完成 P12 的 UNIT 三个文件及对应 JSON 必须齐全；不把预演或接线放进 video 文件。P13 启用且进入交付时必须有 voice-profiles.md 与每 UNIT audio.md；无新增配音、音乐或音效的类别仍在 audio.md 对应小节明确无后期任务，不能因此省略文档。P14 启用且进入验收时必须有 delivery.md/review.md。P14 delivery.md 是人读交付索引，链接相应阶段完整提示词与预演/接线文件；不手工复制或重写上游提示词，不制造第二份可编辑投喂正文。
- 用户只请求某个阶段局部修订时只写该范围对应正式文件，不额外完成未授权阶段；阶段未完整交付状态不得标为 ready_for_review/accepted。完整交付不能借局部任务判定绕过文件要求。

### 2.2 配置与已有项目迁移

制作配置 Schema 升为 2，`output_paths` 是固定对象，五个键及值恰为 assets=P10-assets、storyboards=P11-storyboards、video_prompts=P12-video-prompts、audio_prompts=P13-audio-prompts、delivery=P14-delivery；records_root 等于 records。状态文件仍为 production-state.json。项目根确定后禁止通过配置改写上述相对目录，禁止额外 output_paths 键。不得再引用旧 `parts.production.output_paths` 或使用“未声明则回落”。
状态 Schema 升为 2。保留既有 workline、revision、artifact_id、kind、phase_anchor、shared_with、depends_on 及记录中的 canonical uses 等业务身份及回退机制；不新增第二个状态文件。每份产物登记一条，phase_anchor、kind、workline、artifact_id、revision、path、record_path、sha256、record_sha256 均必填，同时保存 `path`（人读 MD）、`record_path`（对应 JSON）、`revision` 及两文件 sha256（`sha256` 为人读文件摘要、`record_sha256` 为机器文件摘要）；不得登记两条平行产物。已确认的跨线共享引用使用现有 shared_with 和原所属工作线记录，不生成复制件。

旧版本配置不能正常进入写入、查询、compile、affected 或 accepted 路径。唯一迁移入口设计为 `production.py project migrate-layout --config FILE`，默认 dry-run：读取旧配置和已登记文件，列出唯一新路径、拆分记录和正文、冲突、未知工作线/源位置与待裁定项；明确授权后加 `--apply`。先建立临时目录和完整迁移结果，验证每一原记录的 ID/版本/引用/正文内容不丢失，再一次发布；失败保留原项目完整有效状态。冲突、缺失事实或无法唯一映射时阻断对应项目迁移，请用户确认具体事实，不保留旧规则兜底。迁移成功后旧运行路径停止使用，保留原文件 Git 历史或项目备份供追溯，正常运行不再解析旧 Markdown JSON；本次技能实施只用受控迁移夹具验证，不直接迁移用户未授权的作品项目。

## 3. 人读、机器接线、模型执行正文的强制分离协议

### 3.1 人读 MD

MD 存放可读标题、导演设计、专业说明、独立提示词、接线表、验收报告。任何阶段的 MD 禁止 N2D-RECORD、JSON 围栏、机器序列化对象、source_ref、sha256 等内部字段清单；正常的专业编号（人物/场/镜/段/参考图号）不属于内部垃圾字段。
每个专业对象以稳定 ID 为标题的一部分，提示词以独立纯文本代码块封装；同一标题下多条提示词以唯一子标题标识（模板要求的一条提示词一个代码块）。提示词代码块内不得出现目录、后台 ID、接线说明、JSON、同上、见前文、未展开模板槽或 Markdown 管理标题。素材真实引用标记见第 6 节。只有代码块内容用于模型投喂，禁止复制整个 Markdown 的管理说明作为投喂词。P11 分镜为可读专业文字，不是贴给视频模型的提示词，不要求用提示词代码块。

### 3.2 机器 records JSON

每文件是一个 UTF-8 JSON 对象（无 Markdown），顶层字段固定为下表。对象 schema_version=2，禁止未注册顶层字段、重复键、非标准数字和路径穿越。

| 字段 | 规则 |
|---|---|
| schema_version | 整数 2 |
| artifact_id | 复用产物稳定标识，每份正式 MD/JSON 对唯一 |
| workline | 所属真实 WL |
| phase | P10/P11/P12/P13/P14 |
| kind | 对应已有产物分类；预演和终审使用独立 kind：previs_prompt、delivery_review；P14 清单为 delivery_manifest |
| revision | 与 production-state 相同，修订整对文件 |
| document | 对象，path、sha256，指向唯一 MD |
| records | 数组；每记录 id、kind、locator、uses、data 均必需 |

locator 固定为 `{heading: 完整 Markdown 标题文字, block: 正整数代码块序号或 0}`；heading 必须在该 MD 内唯一，block=0 代表标题对应章节，正数代表其下第 N 个纯文本提示词代码块。机器检查定位存在、唯一以及文档摘要一致，正文与机器状态不同步不得通过。uses 保留现行 canonical Ref 契约（scope、artifact_id、record_id、revision；外部只读剧本按现行 sha256 规则）。data 为以下阶段所需的结构化事实，不放完整长文本提示词、整份 Markdown、导演说明副本。已有 Ref 依赖指向同一记录，不用路径猜测或二次文本搜索替代。

| 阶段 | data 记录类型与必需语义 |
|---|---|
| P10 | inventory：类别、覆盖 UNIT/场、目标 ID；style：确认来源、媒介分支、库卡 ID/版本或用户确认的自定义基准 ID/版本、全部槽采用/不适用及正文定位；asset/variant/image_target：身份、类别、变体关系、模板、资产目标、参考职责、版本、来源 |
| P11 | storyboard：场/节拍/镜/相位 ID、剪辑 order、时长预算、已选风格 Ref、实体与资产 Ref、入口/状态事件/出口、摄影投影、专业结果正文定位；panel：唯一面板 ID、镜或相位关联、用途；professional_review：审查范围、专业责任方、问题/处置及证据位置 |
| P12 | generation_segment：段 ID、映射镜/相位、连续性/切点、局部时间区间、能力引用、风格与专业结果 Ref、声音事件定位；reference_plan：段/素材身份、参考类型、逻辑槽/实际挂载状态、职责；previs_prompt：段 ID、格号、唯一对应镜号、景别与正文位置 |
| P13 | voice_profile、utterance、sound_event、edit_link、bgm_cue：角色 Ref、原对白定位及必要原文（逐句身份核验所需）、声线、段镜/声源 Ref、时间域及声音事件、剪辑关系、正文定位 |
| P14 | delivery_manifest：工作线、范围、上游版本化 Ref、交付类型和覆盖；delivery_review：上游 Ref、审查结果、问题精确位置和未验证事项 |

data 的强制属性按以下表定义，类型为 string 的 ID/Ref 不能空，数组仅在事实为零时允许空，Ref 对象沿用原 canonical Ref 校验和工作线授权；在原专业 payload 进入 data 时移除外层 id/kind/uses，不把旧 locator 复制为第二份定位。现有较细专业 payload 字段仍按原 Schema 校验，不新增第二份专业模型；下表规定新增/明确的公共读取接口。

| record.kind | data 必填属性 |
|---|---|
| inventory | unit_ids、scene_ids、category_counts（protagonists/recurring-supporting/episodic-characters/ensembles/extras/scenes/props/static-vfx/white-blocks 的非负整数）、asset_ids |
| style | style_ref（id, version, sha256, branch, hybrid_roles, confirmation_source；沿用既有卡 version/branch 与确认来源）、slot_decisions（逐项含 slot、decision=adopted/inapplicable、locator、reason；不适用必须有替代执行技法所在 locator） |
| asset / variant / image_target | 复用原专业 payload；另必有 asset_id、category、template_id、reference_roles、source_refs；variant 必有 parent_asset_ref，image_target 必有 asset_ref |
| storyboard | scene_id、ordered_shots（按顺序含 shot_id、duration_budget_ms、phase_ids、locator、professional_refs、camera、sound_refs）、entry_state、state_events、exit_state、style_ref；camera 保留摄影几何/原摄影字段并含 shot_size、equivalent_focal_mm、angle、movement、purpose |
| panel | panel_id、shot_ref、phase_refs、purpose、shot_size |
| professional_review | 现有 instance_id、task_id、definition_version、mode、range、script_revision、script_sha256、conclusion、source_refs 保留；正文 locator 使用外层唯一定位 |
| generation_segment | 复用实际 segment 结构：id 取外层 id（不再复制）、model_key、planned_generation_duration_ms、entry_state_ref、exit_state_ref、reference_plan_ref、ordered_spans、sound_refs；新增 style_ref、shot_map（数组每项含 local_shot_number、shot_ref、local_interval、phase_refs、professional_refs） |
| reference_plan | segment_ref、reference_plan（旧 logical_id/ref/representation/media_type/necessity/roles/status 结构）、reference_bindings（旧 segment_id/logical_id/local_token/order 结构，实际挂载时补真实绑定证据） |
| previs_prompt | segment_ref、panels（按顺序含 panel_number、local_shot_number、shot_ref、shot_size、page_number）、style_ref |
| voice_profile / utterance / sound_event / edit_link / bgm_cue | 保留原专业数据协议与验证，将原定位移至外层 locator；声音事件与跨阶段关系使用 canonical uses，不增加另一本声音台账 |
| delivery_manifest | unit_ids、artifact_refs、coverage、unverified_items |
| delivery_review | manifest_ref、items（每项 criterion_id、status=passed/failed/unverified、source_ref、证据 locator、问题责任阶段） |

P11、P12 若一个章节下有多个子对象，子对象 locator 使用其独立标题/提示词位置，单个镜头或面板不是另外一个 artifact。JSON 时间统一使用现有 domain/start_ms/end_ms 毫秒区间语义；段内镜号为正整数。style_ref 中的确认来源与候选舍弃理由只留机器记录或人读风格方案，不进模型代码块。
阶段文件级 kind 固定：P10 inventory=asset_inventory，资产类=asset_supplement、style=style_baseline；P11 场=storyboard、panels=storyboard_panels、reviews=professional_review；P12 video=generation_segments、wiring=reference_plan、previs=previs_prompt；P13 两种文件均=audio_editing_plan；P14 delivery=delivery_manifest、review=delivery_review。查询读取上述明确 kind 集合；不得因过去只支持六种 kind 而忽略新增文件。机器结构化事实（ID、顺序、时间域、状态变化、引用）以 JSON 为机器唯一事实源；人读专业表达以 MD 为唯一文本事实源。两者可显示同一事实供人核对，但正文不由模型独立维护两套；文本内容只从 MD 定位取用。机器侧不能靠一条 metadata 证明专业文案充分，P14 必须检查正文。
更新/发布顺序：生成候选 MD 与 JSON→在临时输出解析、验证定位/引用/格式/摘要→冻结二者并计算摘要→同时更新 production-state 单条登记。失败不覆盖任何现有有效文件；恢复不读取未登记生成物。局部修改仅更新真实受影响的对及引用。

### 3.3 P13/P14 及机械接口

P13 audio.md 固定小节：逐句后期配音提示词、环境/动作与特殊声音提示词、音乐提示词与 Cue、声音剪辑和声桥。每个需要模型执行的声音目标独立纯文本块。生成段内对白/声音由 P12 决定；已要求模型生成的声音不默认二次配音，明确后期任务才在 P13 提供对应提示词。没有后期任务的小节写“本范围无后期任务”，不编造。音乐预算区分估算和实际测量。
P14 delivery.md 固定小节：覆盖范围、P10 资产与风格、P11 导演分镜、P12 视频/接线/预演、P13 声音、实际缺失/未验证项。未启用阶段明确标示未授权，不列为已完成。review.md 固定小节：逐项验收结果、问题与责任源、用户验收待确认状态。终审只引用冻结的人读文件；独立执行稿直接使用 P10/P12/P13 中可复制的正文块，不再制造第二份手工正文。
统一在 storyboard-director 的现有 CLI 内调整 project query/context/affected、compile image/storyboard/video/audio/package、recover/validation/update；读取显式 record_path 及对应 MD，不从 Markdown 提取 JSON。正常作品项目编译入口统一传 `--config FILE --workline WL --artifact ARTIFACT_ID --record RECORD_ID`（package 对应 P14 delivery_manifest 记录），按登记读取唯一 JSON 和 MD 正文块/章节。查询返回真实 document.path、record_path、record_id、locator 和版本，恢复/affected 使用 canonical uses；项目编译不得要求把完整提示词复制进另外的 input.json，也不得绕开登记直接选任意文件。既有纯数据单元测试的输入形态只用于开发验证，不属于项目产物载体或正常发布入口。不增加第二套 CLI。不以扫描目录代替登记；没有登记/文件/定位/有效版本报告明确错误；跨线需原有明确授权。旧 JSON 围栏解析只存在于一次性迁移，不用于正常查询、恢复和编译。

## 4. P10 视觉风格交付契约

N2D-P10-T02 确定风格后，必须形成 style.md 的三部分：确认风格来源与适用媒介、视觉执行基准、表演与动作执行基准。选卡机制沿用现有真实剧本适配和用户确认；选定的卡不因下游简写或资源未读取而失效。

视觉部分必须有八项：成像/人物形体、影调、色彩、空气介质、光学与构图、材质、特效语言、真实视觉例外。表演部分必须有四项：表演幅度和细节、动作动势与物理反馈、节奏与运动表现、表演和摄影配合。八/四项必须给出针对该作品的可执行画面或动作语言；静场可明确为自然静止/微动作，非特效作品写“整体维持真实物理，特效仅按批准剧情出现”，不得以一句“沿用风格”或卡片名称交付。不把库中不适配媒介/题材的数值和场景当剧情事实；记录每个已选卡候选槽的采用结果和正文定位，只有与已确认媒介、剧情、实体、表现条件不相容者作不适用标记并写具体理由和替代技法；不能将所有槽排除，也不能按方便程度排除。
P11/P12 逐段实际使用同一份已确认 style；风格改变必须经用户确认并回写 P10 责任源。所有 P12 段均有 STYLE 和 PERFORMANCE 扩展正文（连自定义风格也必须有实际文字，不存在“未选导演卡便省略”出口）。P10 资产按已经确认的身份/造型、场景、道具、静态特效及白模模板生成。静态人物板的纯背景、棚光和版式不得被剧情光影或电影构图污染。

## 5. P11 人读导演分镜及上游专业落位

### 5.1 场头与镜头的唯一格式

每一场 MD 固定为：场标题（SC ID、剧情标题）、导演意图与节拍、空间与初始站位、场景光影基准、连续编号逐镜分镜、场出口与衔接。机器 ID 映射/事件/引用在 JSON，正文呈现导演所需的可见事实，详细调度图只在第 2 节规定条件下独立交付。
每镜以下字段均必须存在，顺序固定：

```text
## SC000001-SH0001｜镜头 01
时间预算：X 秒（估算）
叙事任务：
摄影：景别｜等效焦段｜机位与角度｜运镜及其用途
构图：起幅、终幅、可见主体、背景与空间层次
调度：起始位置、朝向、视线、位移及终态
表演与动作：可见行为、神态、动作因果/接触/反馈
光影：继承场基准的具体可见表现及该镜真实变化
声音：环境、拟音、画外声及实际叙事作用
台词：说话者、原文、语气、语速、气口与反应
剪辑：与上镜关系、本镜出口与下一镜关系
```

必须作导演决定并写可执行内容；焦段不是一律某数值，而是 CAM 确定的等效焦段；固定镜写固定，静态写原位，空镜写环境主体与无人物，无台词写“无”，无动作写自然静止状态，无光变写明确继承光源与可见影调，不得删栏目、不捏造动作或光变。不得以“按需”“自由发挥”“见专业包”“同上”代替决定。镜头时长是预算，未朗读/制作不得称实测。分集分场是剧本输入，不强制每镜或每集固定秒数及镜数。

### 5.2 八包调用与交付关系

| 专业 | 固定输入/调用条件 | 必须产生的导演结果及 P12 落位 |
|---|---|---|
| DIR | 每场必调用 | 视角/信息焦点、导演节拍、镜头目的 → 画面主体、运镜用途、镜序、VO/OS 策略 |
| CAM | 每镜必调用 | 景别、焦段、机位、构图、运镜、光影（含场光影基准）→ 场景资产与镜行头/正文 |
| BLOCK | 每个有人物/群像/可移动物件的场必调用；纯环境空场由 CAM 承接 | 空间锚、朝向、位移、遮挡、群像与道具状态 → 站位、镜行、状态连续 |
| ACT | 每具名角色或叙事性群体表演段必调用 | 神态、视线、身体行为、对白演法、反应 → 人物/时间轴/声音 |
| EDIT | 每场及每相邻镜关系必调用（单镜明确连续且无段内切点） | 镜序、切点、声画关系、转场 → 镜行时码、段内/段间剪辑 |
| REAL | 出现真实搏斗、碰撞或专门身体动作机制必调用 | 动力链、接触、受力、结果 → 逐镜动作与反馈 |
| MARTIAL | 出现武侠身法/兵器攻防机制必调用 | 身法、路径、兵器、攻防因果 → 逐镜动作、空间与摄影 |
| FANTASY | 出现超自然作用/术法机制必调用 | 发生条件、作用对象、过程、环境/人物反馈 → 逐镜特效及光变 |

混合动作按实际段/相位同时调用命中的包；不因题材互斥，也不给普通举手等非动作专项行为强行套打戏引擎。必须读取现有专业任务规定的完整资源。所有必调用专业成果应在场头或镜头正文有定位；JSON 记录专业来源引用和具体正文定位，而不是只记录“已调用”。P11 不编写最终 P12 模型语法；P12 不能替换 P11 已确认的表演、摄影、剪辑、动作或剧情因果；需要真正改导演决定时回 P11 局部修正、复验并恢复原 P12 生成段。

## 6. P12 最终投喂正文：唯一七段式与镜行语法

### 6.1 固定栏目及扩展块

每个生成段在 UNIT-video.md 独立标题 `## SEG000001｜剧情名称｜目标时长`，其下恰一个纯文本代码块。以下是唯一语法定义（渲染后不得保留占位说明）。七主栏顺序固定，STYLE 与 PERFORMANCE 是固定扩展槽，紧跟指定栏目；每一完成的段实际包含九个标题，称为七段式，不允许省略扩展槽、重排或另创七栏空壳：

```text
【画幅风格】
画幅、已确认媒介及全局美学。Seedance 2.5 写 model=seedance-2.5。
【STYLE｜视觉风格 · 全片锁死】
成像与形体：具体描述。
影调：具体描述。
色彩：具体描述。
空气介质：具体描述。
光学与构图：具体描述。
材质：具体描述。
特效语言：具体描述。
视觉例外：实际场景特性及正向执行要求。
【场景资产】
场景参考；关键道具参考；必要状态。
时段光影：主光方向 · 光质 · 光色冷暖 · 时段/天空或室内真实光源 · 暗部补色。
【核心人物】
逐角色身份参考、当前造型偏离、适用声线。
【PERFORMANCE｜表演与动作 · 全片锁死】
表演幅度与细节：具体描述。
动作动势与反馈：具体描述。
节奏与运动表现：具体描述。
摄影与表演配合：具体描述。
【站位声明】
每人位置、依托物、朝向、姿态、手头事务；轴线与实际位移关系。
【时间轴分镜】
00:00-00:04 [镜头1] 景别 · 等效焦段 · 机位角度 · 运镜（用途）。画面主体：实际画面、动作、表演、环境、光影增量。声音：同步声音及画外音。台词：说话者（情绪·语速·表演意图）：“原文”。
00:04-00:08 [镜头2] 对应下一镜的完整表达。
【音效】
全段真实声学环境及段内声音生成要求。
【强制禁止项】
仅集中写针对该段的必要负向项。
```

风格块必须从 P10 已确认基准转译为具体可执行正文；不能临时重新选卡。八项视觉字段和四项表演字段全部展开；无对应特殊技法的字段按 P10 已确认的普通自然表现或真实场景例外表达，不留空、不省略，约束每镜内容；不得凭参数名、风格 ID 或“同上”应付。禁止项归末栏；场景、STYLE、PERFORMANCE、镜行等前置栏目使用正向执行描述。保持剧本合法场内文字、静止、旁白等真实需求，不照搬参考库的无条件禁令。其他已确认视频模型也用同一主格式；模型参数用该已确认注册标识，未确认能力不得凭示例捏造，不改变已确认工作线模型。

### 6.2 光影与站位

场景光影五要素每生成段必须出现；跨多个真实场景时在同一场景资产栏逐场建立光影基准（镜行明确承接对应场），不新增栏。主光有实际方向，光质软/硬/散射有依据，冷热有清晰关系，时段/天空或真实室内光源明确，暗部有可见反射/层次；不能虚构晴天、月光、灯烛或光源变化。常规镜继承光源，仍在画面主体写可见光影或短背景锚；特写必写实际眼神光或遮光条件下真实无高光的眼部状态；逆光镜必写实际轮廓与背景分离；情绪转折/夜景/动作高燃及真实光变镜必须表达该镜具体光影表现/增量。特效光说明来源、作用对象和反馈，不给无发光属性道具附加魔幻发光。切镜不能丢失既定场景背景和光线；同场时段不发生无因光变。光比数值仅在已确认风格确有该约束时置 STYLE，不把未测量光比塞入镜行正文。
人物站位必有位置/依托物/朝向/姿态/手头事务；无人物写“本段无人入画”并说明环境主体和机位关系，不虚构角色。段首初态与实际位移路径区分；镜行写实际动作位移而非重复冲突的绝对方位、世界坐标或 ASCII 图。已获准反打/越轴重建须按 P11 新视点真实描述，不能用全段禁止越轴一条消除 P11 设计。

### 6.3 镜行、时间、声音与资产

- 每段本地时轴从 00:00 起，连续覆盖至目标时长。分钟/秒各两位；非整秒写三位小数（例 00:01.500），整数不补 .000。每个真实连续镜头用连续序号 `[镜头1]`、`[镜头2]`；镜内相位标记在同一镜行的正文中以具体局部时码展开，不另编号为镜头、不暗示切点。真实剪切必须新镜行；跨生成段的同一 P11 长镜在各段各有局部镜号，机器记录源镜及相位，明确连续运动承接。
- 镜行头五项：景别、等效焦段、机位角度、运镜、用途；固定镜写固定，均由 P11 提供。画面主体写具名主体可见行为、反应、必要背景和光影；不写摄影机理论推演或后台卡 ID。
- 每镜强制显式 `声音：`、`台词：`。无台词写“无”；无实声写真实静默/环境剩余声，不编拟音。画内开口台词保持已确认原文、说话者、情绪、语速、表演意图（可含停顿和气口）；画外 VO/OS 进入“声音”并注明画外身份和实际声音表现，画面写闭口证据（确有可见人物时），不要把画外声音转成无依据口型。声音的段内生成/后期归属必须明确，P13 不重复同一事件。时间容量按获准模型能力及表演/动作预算核验，不通过删对白或替换镜序解决容量问题。
- 段内参考素材使用自然名称和明确的参考图/视频/音频编号、引用职责；关键道具在场景资产栏，与场景并列。UNIT-wiring.md 按段列素材类型、来源名称、用途、实际逻辑编号、状态、绑定位置。计划态正文可使用“角色名（参考图1）”等逻辑引用并在接线单明确“待制作/尚未挂载”，不得伪称平台已上传或写未经确认的挂载语法。实际挂载后在接线单登记真实绑定并更新正文为平台已核实的对应引用语法。无图参考的实体仅当本段明确为文本设计且无该素材计划时以完整可见文字描述；尚未生成图不构成省去计划引用的理由。场景/人物/道具参考只锁其实际职责，禁止重复扩写与参考相矛盾的外观，同时保持计划待绑定状态可读。预演并非自动首尾帧/视频输入。
- 审查缺漏必须先补原专业源或 P12 转译，再重编译。编译器禁止自动生成“默认摄影/光色”或删专业信息，超限时先收敛无关重复、再评估生成段重组并保留 P11 剪辑意图；不机械截断或格式合规但内容空泛。真实平台能力未知不伪造限制。

### 6.4 P12 预演故事板：完整交付必出

N2D-P12-T02、T04、T05 及任务装配固定必读取 N2D-P12-M04 和人读预演模板；删除 `storyboard_previsualization=false` 跳过完整交付的条件及同义逻辑。N2D-P11-T04 在 P11 完成交付前必须形成逐镜关键帧/面板所需的主体、景别、机位、空间、动作相位和光影事实；不得将 P12 默认人工预演依赖于可选 P11 制作故事板。P12 从已批准镜头/相位直接编写人工预演，不新增导演决定。
每 UNIT-previs.md 对每生成段必有对应标题、核验重点、预演纯文本提示词块。每段 N 镜严格 N 格，一镜也出一格；人工预演逐镜对应，不合并不同镜、不因固定版式砍镜、不为动作相位另增人工预演格。镜内相位的详细生产故事板归 P11 panels 独立输出，不替代本附件。版式确定性（行×列，非矩形列数按各行说明）：1、2、3 单行；4 为2×2；5 上3下2；6 为2×3；7 上4下3；8 为2×4；9 为3×3；10 为2×5；11 依次4、4、3格；12 为3×4；>12 按连续镜序每12格拆页，末页按上述 N 规则。图画中的格数必须等于实际镜数。每格提示词正文格式 `第1格：〔镜1 景别〕……`；说明谁在哪、朝向、视线、做什么、机位与角度、光线来源、背景及关键道具/状态；格内画面不渲染镜号或文字（镜号是提示词定位）。风格、角色及空间按已确认实际设计保持一致。
机器标明格与镜/相位、景别、覆盖及页序，与 UNIT-video.md 的真实镜行交叉校验；禁止独立模板假分镜。即使纯空镜也提供对应环境构图和光线预演。用户明确只要求一种局部稿时允许仅交付该任务范围，但不能将 P12 完整交付标记为完成，不能静默省掉预演。人工预演提示词不实际生成图、默认不加入视频模型素材接线。

## 7. 验收与失败处理（专业内容优先）

完整交付要求：
1. P10 确认风格与每个已涉及资产已形成对应可读正文和机器记录；实际影调/色彩/表演等进入 P11 和 P12，不以 style_ref 匹配替代内容。
2. P11 每场、每镜人读格式完整，每个真实触发的八包专业成果定位到可见导演决定；摄影/光影/表演/动作/剪辑的实际决定在 P12 对应位置出现且一致；不能只有调用轨迹。
3. P12 每生成段唯一七栏+两个必出扩展块，光影五要素、站位、时码/镜序/五个镜行头字段、画面主体/声音/台词、参考职责、完整禁项栏均落实。具体文字是否专业由阅读实际稿件判定；结构检查不能代替专业验收。
4. P12 三种人读交付覆盖全部生成段，预演镜号/景别/格/相位全部闭合；素材计划与实际挂载状态不混淆。P13 背景声/配音/音效/音乐和剪辑安排明确且无重复。P14 只汇总真实已冻结文件和审查证据。
5. P10—P14 每人读文件恰一份独立记录，路径及工作线严格一致；没有 Markdown JSON 围栏；没有 records 内完整投喂稿副本；没有未登记/旧布局的运行时回退；查询、受影响查询、回退、编译、交付索引能正确定位并更新对应源。
6. 使用原创受控短剧文戏（多人对白、空间反打、明确风格及光影连续）、复杂动作/术法与群像（明确机制、位移/特效反馈、跨镜、跨生成段）各执行一次 P10→P11→P12→P13→P14 自然语言专业制作并交付完整人读文件/独立机器记录。验证一镜一段、同段多镜、镜内相位、跨场及实际对白预算；使用计划态参考不声称媒体生成。比较 P12 实际完整正文与第 6 节及参考规范；逐镜核对上游专业事实是否真正落实、是否有丢失与擅改。机器测试使用正反例，包括缺扩展块、只有泛泛风格词、缺光影、镜号跳号、缺声音/台词、漏预演格、错误景别、混存 JSON、路径漂移、错版本/定位、越权跨线、迁移冲突及失败不覆盖。旧的自由散文/空栏/可省略预演夹具必须失效，不能只新增正例掩盖旧分支。不能实际证明自然语言技能运行时标记未验证并请求裁定，不得宣布全部完成；不要求视频/图像/音频实测。

复核遵守仓库七维框架，仅追踪本设计涉及的具体链路：能力定义(D1)、纵向交付(D2)、跨阶段返修归位(D3)、必读资源装配(D4)、规则与模板/代码/测试一致(D5)、专业事实源(D6)、正反例及实际正文有效性(D7)。内容失败回责任源修订并恢复原任务；不增加重复审查台账、不扩大到其他阶段或无关能力。

## 8. 实施边界与批次

一项总整改，按三批提交，不另拆研究与审查子批；各批均在用户明确“执行实现”后启动并在独立 PR 完成验收后等待合并确认。先完成文件分离底座，再落地 P12 专业正文，最后贯通 P10/P11 与完整端到端交付；避免在已决定淘汰的混存格式上再实现新模板。

| 批次 | 文件/职责范围 | 退出证据 |
|---|---|---|
| I01 | storyboard-director P0-B 配置/状态 schema、production_project/compile/recovery/validation 等实际读写；五阶段入口归档及对应交付路径、P13/P14 输出、任务注册和测试。完成第2—3节的固定布局与独立文件接口，关闭旧运行路径 | 固定目录、独立记录、迁移夹具、查询/恢复/汇编真实证据；不存在混存与目录覆盖机制；未重建 P12 专业模板，不能宣称专业交付已完成 |
| I02 | shot-prompt-design SKILL、M01—M08 直接涉投喂格式/时轴/素材/预演/声画/质量条款；production.py/production_video.py 等 P12 机械输出、P12 任务/资源装配、相关测试。以第6节为唯一输出契约 | 基于 I01 固定路径交付真实完整段正文和三种文件样例，与参考镜行、风格、光影、站位、接线、预演逐项对照；旧七栏自由文字失败；输入使用明确的已确定专业事实 |
| I03 | visual-asset-prompt-design 风格选型/转译、style 输出；storyboard-development 入口、M07/M08/M09 及实际冲突的八包方法/接口；P11、风格资源装配与 P12 调用接线、P13/P14 最终内容复核，针对性测试。不重写八包无关方法 | 选定具体风格贯穿；真实文戏/动作分镜到 P12 逐镜正文的专业落位；镜序、对白、风格无无故降级；默认预演不依赖可选面板；第7节两组自然语言端到端交付并逐条核对成品 |

I01 仅证明物理分离和读取闭合，I02 仅证明实际 P12 输出契约，I03 必须完成上游专业转译和最终统一交付验证才关闭总工单。所有临时验证材料留在测试或审查证据中，不写入正式作品目录或通用技能正文。
