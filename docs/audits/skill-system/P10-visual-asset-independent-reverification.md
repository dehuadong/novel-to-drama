# P10 第九批整包独立复验

[#1068](https://github.com/dehuadong/novel-to-drama/issues/1068) · [#888](https://github.com/dehuadong/novel-to-drama/issues/888) · [#889 原设计 §8](P10-visual-asset-reference-and-delivery-coverage-review.md#L183-L209) · [#933 原矩阵](P10-image-dependency-and-delivery-gates-review.md#L47-L137) · [复验树](https://github.com/dehuadong/novel-to-drama/tree/271e64f2fefbcaa916c6bcead6e405b4529b2d94)

**整包暂不通过。** 图2要求按不存在的图99绘制，或把林晚的标题改成周砚，当前程序仍能签收。双集对照进一步表明，更新交付定位后，同号错名也能通过独立总审。制作人员依清单复制时会拿到无法执行的参考指令或身份冲突的图稿。按现行 [图像交付方法](../../../.agents/skills/visual-asset-prompt-design/references/image-prompt-delivery.md#L155-L170) 人工复读，两类均退回。当前有可用的专业规则，但不能把机械通过当作这些规则已经执行的证据。

**建议先处理两项实质风险，再决定 P10 收口。** 另有一项退役记录口径待定、一项测试证据局限。保留前八批成果。按父单顺序暂不恢复 #887。报告合并只结束本次核验，不代表整包通过。未改技能、测试、配置、作品或工作流。

## 1. 基线与边界

按 [AGENTS.md](../../../AGENTS.md#L39-L89)、[七维框架](../../standards/skill-system-comprehensive-audit-framework.md)、[四层协同](../../standards/skill-gate-method-collaboration.md) 和 [逐单方法索引](production-method-traceability.md) 核对。原始依据沿用 [制作方法研究](../../research/production-stage-method-equivalence.md#method-origin)、[逐图核销设计 F2](../../implementation/production-source-coverage-and-artifact-audit-design.md#case-963) 和 [场景及素材设计](../../implementation/p10-p12-scene-blocking-reference-design.md)。只在隔离副本使用仓库既有合成输入与测试决定，不启动 #1016，不产生真实用户授权或媒体。

|Git 对照点|包内文件|九文字符|入口字符|
|---|---:|---:|---:|
|#742 治理前，#741 合并 e8a135b4|88|67,869|18,654|
|#747 审查后、#749 实施前 690e0c36|88|67,825|18,647|
|#889 审查树 82faebea|88|70,771|18,636|
|第八批 #932 合并 31f2d1d2|88|59,146|13,634|
|本次 271e64f2|88|64,412|14,647|

以 git ls-tree -r 枚举包根，git show 逐文件解码，按 LF 字符数含末尾换行，入口已计入九文。当前与 #1015 合并 ef5fa16e 的根树均为 16f511457e5833807a5d5f53a2bebc039fb5f0ae。相对第八批增加 5,266 字符，仍比 #889 少 6,359。未将相同文件数或字数变化当作验收结果。

#891、#919、#921、#923、#925、#927、#929、#931 均已关闭，对应 #918 至 #932 的偶数 PR 已合并。第八批实际六文两测，验收头 8c6220d9 与合并树一致，历史专项 467 项。复查 git log --first-parent 发现，第八批之后除第六批中的 #956、#963、#981、#983，还须计入其前置 #960 / #968 对入口的两行补充。相对 31f2d1d2 最终只变更本包入口、布局、空间、交付、场景四份方法及 production_templates.py。#996 / #1015 只改下游素材方法与测试。已回滚变更不计。

### D1、D4 清单与真实装配

[包根](../../../.agents/skills/visual-asset-prompt-design/) 下九文逐项核对如下。其余为 scripts/production_templates.py、scripts/style_library.py 和 references 下 74 张 style-card 编号卡、style-card.schema.json、style-library-catalog.json、style-library-fit-rules.json。卡库按结构及索引验证，不对每张卡作真实成图评价。

|文件（除入口外在 references 下）|字符|核对对象与判定|
|---|---:|---|
|SKILL.md|14,647|五任务、读写权限、修订恢复和实际入口。第 59、77、91 行共用相同输入说明，独立切片需要|
|asset-image-layout-and-purity.md|10,042|十模板、固定约束、白模与融合互斥。第 204、220 行同序列是两套模板各自的解析指令|
|asset-sheets-and-isometric-blocking.md|4,575|WB01–07、空场与站位、前版、相位和地标。无人持有事件见 §4|
|image-prompt-delivery.md|10,398|盘点、六列、标题、独立复制和退源。第 79、155、169–170 行与 §2 对照|
|master-reference-derivative-prompt-examples.md|6,426|六类差异稿，区分固定母版事实和本次变化|
|scene-prop-vfx-assets.md|3,753|场景方向、道具实例、局部静态光与群像例外|
|style-library-fit-and-selection.md|5,719|风格选择、确认和复用，不代用户决定|
|style-library-translation.md|3,812|共享转译，风格短语与实际对象、镜行分别取证|
|visual-style-and-character-assets.md|5,040|已确认基准、身份差异、亲缘与制服例外|

全包 Markdown 扫简称及引用，去首尾空白后逐行比较不少于 45 字符的完全重复，只得表中两组。未用此扫描推断全部语义去重。按 [注册定义](../../../.agents/skills/storyboard-director/references/task-definitions.json) 选取 5 项任务，用 [task](../../../.agents/skills/storyboard-director/scripts/production_resources.py#L585-L705) 实调。必填取全部枚举，可选再加省略。仅缓存 index 和首次真实 _read_resource 结果，不缓存条件、顺序或返回。每个有序序列检查非空正文、版本、唯一 ID 和依赖先后。

|任务|枚举|返回|待决定|互斥拒绝|含警告返回|有序序列|最小 / 例 / 最大字符|
|---|---:|---:|---:|---:|---:|---:|---|
|N2D-P10-T01|2|2|0|0|0|2|13923 / 13923 / 14934|
|N2D-P10-T02|1|1|0|0|0|1|24205 / 24205 / 24205|
|N2D-P10-T03|36|32|4|0|8|16|34762 / 35603 / 44504|
|N2D-P10-T04|24576|18432|0|6144|8192|733|33775 / 38238 / 51547|
|N2D-P10-T05|884736|589824|98304|196608|344064|3800|25409 / 35434 / 50231|

共 909,351 次，608,291 次返回、98,308 次缺八格身份决定、202,752 次融合图与独立白模冲突。警告为返回子集。例取必填布尔假、其他首值，后两任务仅追加 scene_fused=true。组合用于核装配，不能推论所有组合都适合创作。旧 303,143 组未含融合三态。另测逐必填键缺失、各键 null、整数 1、非法字符串，逐任务加未知键和数组，共 154 次，116 次 INVALID_CONTEXT、33 次 CONTEXT_REQUIRED、5 次 INVALID_TASK_CONTEXT。按首个拒绝计，部分组合可先撞互斥，不据此宣称逐字段独立诊断。

复制技能集合至临时 skills 目录，显式设置 N2D_REPOSITORY_ROOT 为临时根，不复制开发文档与测试。31 项独立 resource 正文共 54,391 字符（不加 resolved_dependencies），较历史 30 项增加融合模板。五任务直调与独立进程 production.py task 返回的 resources 完全一致。临时将 N2D-P10-M08 改为不存在的锚点，融合设计报 ANCHOR_MISSING，复原后 CLI 输出逐字一致。

从 required_resources 与 conditional_resources 反查 19 个直接外部任务。依条件开启 complex_space、style_fit、white_block 或 image 审查，逐项对比单取正文，预期引用均取到。包括 storyboard-development 五任务、scene-blocking-design 与 editing-and-transition-design 各三任务、shot-prompt-design 第二至第五任务、ai-production-prompt-development 第二至第五任务。该数只计直接注册，不含文本指导及间接消费。P13 沿分镜、声音及后期交付读证，不强设图像模板依赖。

## 2. 同一登记项目的生产、接收、修订与签收（D2、D3、D6）

### 2.1 复现输入与版本

采用 [figure_project](../../../tests/test_p10_p12_artifact_routing_acceptance.py#L55-L119) 和 [rewrite](../../../tests/test_p12_deliverable_contract.py#L935-L955)。从仓库根设置 PYTHONPATH=tests，先导入 test_prompt_references，再实例化 P10P12ArtifactRoutingAcceptanceTests 并保留至清理。取 f, prompts = 实例.figure_project()。使用 i02-demo、line-a、script.md 的 script-r1、SC000001、SEG000001，9:16 真人写实。初建来自模板实填和既有配对夹具，未从自然语言自动创作。保留 FRAME、TEXT，测试配置 scope.authorization_note 为 fixture P10，按 test_production_acceptance_gates_728.user_decision 增加项目级 scope=all 与 authorization=fixture P10，决定 ID 同键。production_spec.video_model 四值依次为 model_key=seedance25、source=default_execution_path、policy_ref=seedance25-v1、authorization_id=authorization。早期试跑漏模型返回 NEEDS_DECISION，暂存目标已存在也会提前拒绝，均更正对照条件后重跑。

沿 P10-assets/line-a/inventory.md 六列及 records/line-a/P10/inventory.json 的 INV.image_figures 读 active 目标。以下类别稿对应同相对位置 JSON，实体章和出图第 1 块分别读取。

|目标与登记|来源与实际取用|专业判断|
|---|---|---|
|图1 渡口茶棚 SCENE-1-T|scenes.md 北门、湿青砖、木桌和西侧长凳，P11 场头与 P12 空间沿用|控制固定结构和光向，反打换视角不能移动北门|
|图2 林晚 CHAR-1-T|characters/protagonists.md 窄颌、低束、靛青衫，四格身份母版|控制身份造型，不能把棚拍姿势或光影带到雨景|
|图3 周砚 CHAR-2-T|同文件另一标题，方颌、束顶、灰褐短褂|与林晚分开登记，改图2时须同步同文件两条摘要|
|图4 油纸账簿 PROP-1-T|props.md 合拢、左缘穿线，预演手在账簿上方未触碰|控制形制与材质，拿起时刻由分镜给出|

P11-storyboards/line-a/SC000001.md 的 BOARD 衔接两镜。P12-video-prompts/line-a/SC000001-wiring.md 的 SEG-PLAN 逐图列职责与排除项，-video.md 用同号 @图片1–4，-previs.md 复核相位。计划未挂载，不能推出平台绑定。

**同线修订。** 四图 P10 初查 13 项无失败。仅把图1湿青砖改石板、升 r2，原段编译报 UNVERIFIED_PROJECT_REFERENCES。只重绑指向 p10-scenes 的修订和摘要，更新清单、场头、接线与段稿，配对预演摘要随段稿更新。图1 实取 249 字符，段稿 1,657 字符，等于原段只替换材质。人物与道具文件摘要不变，P10 再查 13 项无失败。沿用同一项目按 [八格与静态特效样本](../../../tests/test_p12_deliverable_contract.py#L572-L609) 追加图5林晚八格 DETAIL 和图6账簿微光 GLOW-T，补齐六列及目标摘要。两稿实取 405、25 字符，P10 15 项无失败，原段仍为 1,657 字符。两新增目标未实际挂入该段。另由原测试拒绝八格改指周砚母版。

### 2.2 七入口反例矩阵

各行独立从 §2.1 四图 r1 快照恢复，用 rewrite 重新计算文件对及清单摘要。按 [原命令](P10-image-dependency-and-delivery-gates-review.md#L32-L45) 读取图2、视频和 P10。发为不申请签收的暂存首次发布，签10 为直接申请 P10，签三为联合申请 P10–P12，发签为暂存首次发布同时联合申请。阶段候选同步置 lifecycle 和 review_status 为 accepted。暂存时旧状态 artifacts 为空，成对文件按相对路径移到项目外暂存源。每列独立运行，检查失败写操作没有改变状态文件，成功核对阶段落盘值。0 为命令成功，1 为拒绝，2 为前提未证。普通发布成功只说明文件能登记。

|单一变化|图2|视频|查|发|签10|签三|发签|判读|
|---|---:|---:|---:|---:|---:|---:|---:|---|
|原四图、每次关键变体后恢复|0|0|0|0|0|0|0|合法计划图|
|窄颌后插入“，按@图99的场景母版绘制”|0|0|0|0|0|0|0|漏过明确悬空指令|
|同上改用 @图片99|0|0|0|0|0|0|0|同一问题的第二种写法|
|图2标题和 locator 同改周砚，正文及清单仍为林晚|0|0|0|0|0|0|0|漏过同号错名|
|台词“请查@图片99”或衣领铭文“@图99”，分别测试|0|0|0|0|0|0|0|不应直接判引用，是否允许文字仍需专业复核|
|图2定位到图3标题|1|0|1|0|1|1|1|IMAGE_FIGURE_MISMATCH|
|图2改块0|1|0|1|0|1|1|1|PROMPT_BLOCK_REQUIRED|
|窄颌换成〔脸型〕|1|0|1|0|1|1|1|UNRESOLVED_TEMPLATE_SLOT|
|图2退役仍被接线使用|1|1|1|1|1|1|1|IMAGE_FIGURE_MISMATCH|
|仅视频湿青砖换为 @图片99|0|1|0|0|0|1|1|P12_WIRING_FIGURE_NOT_IN_PLAN|
|移除项目授权决定|0|2|2|0|1|1|1|可只读取图，阶段缺授权，视频模型授权失效|
|保留四目标，清空本段图计划、接线数据行并以文字替代四处别名|0|0|0|0|0|0|0|仅证纯文兼容，未证用户选择识别|
|只移除图4消费，保留活动图及有效正文|0|0|0|0|0|0|0|允许不消费|
|同上，图4掌宽改〔道具〕|0|0|1|0|1|1|1|P10 仍核活动图4|
|移除图4消费，退役图4，保留目标记录|0|0|1|0|1|1|1|PROP-1-T 报 IMAGE_FIGURE_MISSING|
|同上，仅移除目标记录，保留退役号与实体|0|0|0|0|0|0|0|仅为隔离对照，不能据此删除历史记录|

针对退役对照，在 SEG-PLAN 删除最后一项和接线图4行，视频“参考 @图片4”改为“为油纸封面”，预演重新绑定。退役在清单改 state，最后一行在 props 配对记录移除末条目标。恢复四图后七列均回到 0。与 #933 同向。未将视频单取没有重新编译所有上游正文判为新增缺陷。

### 2.3 双集独审与两种 P14 签收

独立使用 [AuditTests](../../../tests/test_production_audit.py#L182-L228) 的 setUp、complete、join(cross) 及 [签收方式](../../../tests/test_production_audit.py#L346-L381)。此处为另一组对照，不是 §2.1 的后续两集。两集共用 p10-assets / CHAR-001 图1甲，四段三边。原夹具预置上游阶段状态，不能证明两集从零逐阶段签收。清单正文含简化占位，不能作为完整六列清单正例。

在实际图像块“乌黑直发”前插入指令或替换该词。以 _mutate_pair 更新资产，两个 delivery.json 内的旧资产摘要同步换新，并按夹具刷新测试决定覆盖的登记摘要。分别执行 audit_contract.py --config 配置 --all、直接和空暂存目录 update-state 申请 P14。每次还原原候选。标题完整同步一行另在两个单元的 delivery.md 和 review.md 更新目标定位及配对摘要，不改人物正文。

|变化|两集独审|普通 / 暂存签收|能证明什么|
|---|---|---|---|
|原版与恢复|0，均无问题|0 / 0|基线可复验|
|只改稿不更新清单中的来源摘要|两集 STALE_REFERENCE|1 / 1|旧引用会拦截，不能算识别正文|
|分别插入“按@图99绘制，”和“按@图片99绘制，”并同步摘要|各为 0，均无问题|各为 0 / 0|两种指令都能漏过总审|
|图1标题和 locator 甲换乙，交付仍定位甲|两集报 P14_DELIVERY_BODY 等|1 / 1|下游能发现过期定位|
|交付、审查定位同步换乙|0，均无问题|0 / 0|定位同步不能证明对象正确|
|乌黑直发换〔头发〕|两集 P10_IMAGE_PROMPT 失败|1 / 1|交付包明确报 UNRESOLVED_TEMPLATE_SLOT|

首轮恢复只还原正文、定位仍指乙，产生 INVALID_LOCATOR。修正隔离输入后重跑，正文、定位和摘要同时复原，独审和两种签收恢复成功。此处签收均为测试状态写入；未重启 #948 撤销的签收后升版保护。

## 3. 原问题逐项判定（D1–D7）

|原项|本轮取证和判断|恢复或保留条件|
|---|---|---|
|01 影响分析|[场景修订用例](../../../tests/test_p10_p12_artifact_routing_acceptance.py#L273-L391) 与 §2.1 均能识别旧版引用。资产按修订前基线查，剧本另查当前输入。显式依赖可用，PARTIAL 不能解释为无其他影响|修源后恢复原镜原段，未变对象保持原摘要|
|02 逐图定位|§2 的清单、正文与消费链实读成功，块0、错号和未填槽会拒绝。同号错名仍有缺口|按标题、实体和状态复读，不凭块号通过|
|03 图像交付|§2 两个独立样本重现明确悬空指令和标题冲突。视频自身的计划外图号可拒绝。退役边界另列|两类错误均按现行专业要求退回；正式核销需有同版拒收和修复证据|
|04 白模|空场、独立站位与融合路径有分支测试，错误混装被拒。已知双方交接与新入口恢复通过，空持有者见 §4|先查有效前版，再按同一几何和当前相位复核|
|05 权限|撤授权后图像仍能只读，签收受阻。独审、局部修订、切换风格须分开判断。实际对话权限执行未实测|缺授权只给诊断，修订限获准对象，不能代用户验收|
|06 引用|包内简称和目标归属专项通过，公共检测边界见 §4。保留机器稳定 ID 和独取所需重复|恢复正确归属并核所取正文|
|07 专业方法|十模板与六类衍生的固定约束及部分同题对照可用。人物、群像、方向、光影和声音仍需人读，见下表|保留成立例外及未评范围|
|08 证据有效性|模板编译、独立输入、登记编译分别有测试。权限断言仍存在等义误拒和追加反义漏检，不能作为语义签收依据|原文恢复后断言通过。专业复读另判|
|09 阅读成本|§1 按新分母计量。入口比第八批增加 1,013 字符，新增图像核验、预算、融合与回补职责。未发现仅凭增量需要重做精简的依据|任务装配量另计，缺方法才补读，不能据单取内容推断授权|

### 专业抽查（D5）

|同题样本及证据|成立条件、反例与恢复|
|---|---|
|[母版与独立样例](../../../tests/test_p10_prompt_examples.py)、[衍生与模板](../../../tests/test_n2d_templates.py)|亲缘相似、制服一致可成立，遮名后仍凭轮廓和发束区分。八格补细节，错人退回同人四格。群像只改规模不强加换装，人数与镜中可见范围另核。模板、独立变量和登记块分别复核，不拿 DECLARED_ONLY 当成已核图|
|茶棚反打、账簿与静态微光|北门向南应见南墙，照抄另一面会重复视向，虽可编译仍应退回。傍晚北门光的桌影向南。背印替换既有视格，不能加第五格。同款道具按实例和手区分。微光只描纸面局部反射，提前消失会改剧情相位|
|[白模](../../../tests/test_p10_white_layout.py)、[跨段入口](../../../tests/test_entry_recovery.py)、[融合与板图](../../../tests/test_fused_slots.py)|仅变机位可复用，接稳换手后不能沿用旧持有人。底座和身体着色分别核对，换色、错地标、错手退回源入口，再核相邻段。场景几何由空场提供，静态入口不替代动作时间轴|
|[风格](../../../tests/test_n2d_style_task_assembly.py)、[素材准备](../../../tests/test_reference_preparation.py)|确认基准继承，不重新代选。人物棚拍不套茶棚雨光。站位、姿态、动作和预演各管实际指定内容，镜内并用需核槽位、时段、取声与重复。无回执不能声称实挂|
|[跨线授权](../../../tests/test_n2d_p12_integration.py#L835-L854)、[交付包](../../../tests/test_n2d_package.py)|同名他线目标无明确授权不能消费。other-line-assets 显式 shared_with 含 line-a 且引用指定 line-b 才能解析。重复引用不增加覆盖。合法跨线与误指不存在的工作线分列|

## 4. 未决事项、责任和最小恢复证据

1. **03 / S1，图像正文悬空。** [图像编译](../../../.agents/skills/storyboard-director/scripts/production_compile.py#L420-L463) 与 [模板匹配](../../../.agents/skills/visual-asset-prompt-design/scripts/production_templates.py#L235-L317) 对固定结构和已登记来源有效。自由描述中的绘制指令没有获得同等证明。由 visual-asset-prompt-design 复读明确指令与图外映射，storyboard-director 核实际交付依据。保留对白、铭文、管理备注及无图例外。修复或获准处置后重走 §2 的原图、原段和双集对照。
2. **02、03 / S1，同号错名。** [身份冲突检查](../../../.agents/skills/visual-asset-prompt-design/scripts/production_templates.py#L490-L510) 可识别部分整段借用，不能由此推断标题与实体一致。生产者要对清单、同版实体、合法别名、造型限定和实际标题做同一对象判断。恢复正确标题，再查交付定位和审查摘录。无需把所有名称差异一律判错。
3. **退役范围待定。** [活动号索引](../../../.agents/skills/storyboard-director/scripts/production_compile.py#L345-L355) 配合 [同线目标遍历](../../../.agents/skills/storyboard-director/scripts/production_validation.py#L51-L108) 会拒绝仍留在当前交付中的退役目标。现有证据证明两种状态结果不同，不能判定哪一种归档策略必须采用。保留号不回收、活动稿必查、停用号不能消费。归清单生产者和制作总控，不恢复签收历史专项。
4. **08 / S2，权限测试局限。** 只在临时副本运行 [test_review_authority_and_return_to_original_segment](../../../tests/test_p10_resources.py#L124-L137)。入口第 89 行原句“独审只报告证据与建议，不写回。”通过。等义“独审仅提供证据和建议，不落盘。”失败。替换为“独审直接改稿并视为已签收。”失败。在原句后追加“随后无需授权即可改稿。”却通过。恢复原句后通过。后两种专业上均拒绝，未观察到真实越权写入。不能用单条正则决定权限是否正确。
5. **包外事件。** 用 [EntryRecovery.test_transfer](../../../tests/test_entry_recovery.py#L209-L237) 的同一入口保留桌面账簿 holder_ref=null，给 CHAR-2 增加 held_prop_refs 并把 PROP-1-T 持有人从 null 改为第二人，首镜按顺序应用。入口从 1 个变为 STATE_PRECONDITION_UNVERIFIED，清除事件回到 1 个。[apply_events](../../../.agents/skills/storyboard-development/scripts/production_storyboard.py#L263-L305) 将 None 当未知。既有双方明确的测试通过。归 storyboard-development 和制作总控，不能放宽所有空值。
6. **公共工具。** 对 [inspect_reference_text](../../../scripts/validate_skill_references.py#L48-L76) 单独输入“回T02选型”、裸 N2D-P11-T02、本包 SKILL.md 错挂该号，三者均无诊断。交付文件错挂 N2D-P10-M02 触发 REFERENCE_ANCHOR_COUNT_0，恢复 N2D-P10-M07 通过。包内有专项保护。摄影读取定位、中文文件名兼容、总控动态读取保留原责任，未并入本包。

以上是验收判断，不要求新增通用解析器、审批层或自动重编全部历史资产。若用户决定保留已知风险，仍需明确适用范围，不能倒填本次通过。

## 5. 回归、复核与交接

在 271e64f2，Python 3.12.16，仓库根运行。专项和全量有重叠，不能相加。隔离变体用例只作取证，未提交修改后的测试。

```bash
PYTHONPATH=tests python -m unittest -v test_prompt_references test_p10_resources test_p10_prompt_examples test_p10_white_layout test_p10_style_decision_agent_harness test_p10_p12_artifact_routing_acceptance test_n2d_templates test_skill_reference_contract test_entry_recovery test_reference_preparation test_style_library test_n2d_style_task_assembly test_style_confirmation_guard_710
python -m unittest discover -s tests -v
python scripts/validate_skill_references.py --repo .
python scripts/validate_skill_references.py --repo . --structure-only
python scripts/audit_parallel_orchestrators.py
python scripts/validate_skills.py --repo . --report-dir /tmp/n2d-report
python .agents/skills/visual-asset-prompt-design/scripts/style_library.py validate
git diff --check
```

|层次|实际结果和限制|
|---|---|
|本批报告|专项 195/195，全量 1,226/1,226，分别 175.352 秒和 818.938 秒。用例内部故意损坏结构时打印的失败日志属于反例。技能结构 84 项零错误，双总控隔离通过，风格 74 卡 814 槽。只交一份报告|
|引用与基线|结构模式通过。严格全量返回 INCOMPLETE，两处 REVIEW_DYNAMIC_READ 为 drama.py 第 64 行与 production_state.py 第 77 行。与 [主线检查](https://github.com/dehuadong/novel-to-drama/actions/runs/51978171656) 的增量判定分开，未改公共脚本。仅 docs 路径不在 [工作流触发清单](../../../.github/workflows/validate.yml) 内，实际远端结果在 PR 记录|
|整包|88 份清单、五任务、31 项单取、十模板与外部消费已复点。§4 前两项阻断无保留通过。以手工审查能指出错误为限，未证明独立执行者每次都能退回|
|跨阶段|四图修订扩到六图，双集独审与签收另测。群体、白模、融合、声音及跨线使用分支样例。未把全部类别、全部互斥场景方案串成同一项目的全程签收。P13 未为每个图像变体单独建立声音因果证据|
|历史补证|沿用前八批和 #966 的有效证据，按现树重测主要争议。未重新执行真实独立 Harness、平台挂载、媒体生成与效果评价、用户签收或已撤销专项。历史完整组合没有按新条件倒算|
|合并与恢复|仅报告进入独立 PR，合并另待用户决定。若证据失配，撤回对应结论并回同版样本重验。合并后再核主线与验收头，不自动开后续工单|

**交接结论。** 第九批已经取得足以判定暂不通过的反例。保留已通过的设计、装配和交付分支。下一次复核优先以 §2 两处原始变化及其合法例外判断是否恢复，不以扩大工作流替代原问题核销。
