# 首次调度返修、回传重绑与人物身份联合专项审查

[整改设计](../../implementation/p10-entry-revision-design.md) · [联合补验 #1016](https://github.com/dehuadong/novel-to-drama/issues/1016) · [第四轮固定报告](https://github.com/dehuadong/novel-to-drama/blob/6586ab58222d8ebe6bb415f92a10acb16614dbbe/docs/audits/skill-system/p10-p14-natural-language-joint-acceptance-1016.md) · [上次审查](p10-first-entry-execution-audit.md)

## 1. 基线与结论

审查基线 [b2e0e28d](https://github.com/dehuadong/novel-to-drama/commit/b2e0e28dd3097a831467d7465a1b00eff3996b42)。[#1032](https://github.com/dehuadong/novel-to-drama/pull/1032) 与 [#1036](https://github.com/dehuadong/novel-to-drama/pull/1036) 已合并，#1028 已关闭。对照[前序设计第 3 节](../../implementation/p10-first-entry-execution-design.md)的返修、失效和回填要求，原实现能登记专业任务、交回当前场、拒绝伪造回执。原专项 84 张图、52 项意见只证明当时的依赖组合。第四轮独立工程 8 场均返回，但只有 47/94 张已登记图稿能在最终原根编译，另 11 项待登记。不能把两批分母相加，也不能把专项成功外推到不同的来源关系。

审查范围为首次受限场稿的创建、返修、回传、资产登记及直接消费。下表三项均为高置信、开放、已复现。没有变更运行时、项目内容或签收状态。

|唯一工单|严重度与性质|首先出错的关系|影响与责任|
|---|---|---|---|
|[#1038](https://github.com/dehuadong/novel-to-drama/issues/1038)|S1，D3/D4/D5/D7，返修调用断链|受权修订可以更新场稿，却不能更新拟落栏的具体字符串|已发布未回传。总控维护实例和证据定位，原专业复核判断，分镜负责正文|
|[#1037](https://github.com/dehuadong/novel-to-drama/issues/1037)|S0，D1/D2/D6/D7，阶段互锁|真实依赖升版使场稿过期。同步场稿又使回执与盘点指向旧版|已回传未签收。总控负责受管恢复和一致发布，资产与导演各自负责实物|
|[#1039](https://github.com/dehuadong/novel-to-drama/issues/1039)|S0，D1/D2/D4/D5/D6/D7，类型冲突|交接接受人物图作身份，白模读者只收资产或变体，逐值匹配又不接受换表示|首次核实与站位落图之间。分镜维护人物事实，资产提供同版映射，总控统一解引用|

## 2. 七维追踪

按[七维框架](../../standards/skill-system-comprehensive-audit-framework.md)及[四层规范](../../standards/skill-gate-method-collaboration.md)逐项回查。方法出处及采用边界见整改设计第 1 节。下文脚本短名除特别标注外均相对 [storyboard-director/scripts](../../../.agents/skills/storyboard-director/scripts)，行号固定在上述基线。

### D1 能力与 D2 纵向流程

按第四轮原始请求，直接路径从 [visual-asset-prompt-design](../../../.agents/skills/visual-asset-prompt-design/SKILL.md) 取得场景与白模任务，总控路径只获制作目标和用户规格，从 [storyboard-director](../../../.agents/skills/storyboard-director/SKILL.md) 路由。两者到达同一首入口交接，均非正式分镜许可。[storyboard-development](../../../.agents/skills/storyboard-development/SKILL.md) 第 37—49 行限定单场、临时准备。[首次交接步骤](../../../.agents/skills/storyboard-director/references/production-cli.md#N2D-FIRST-ENTRY)明确要求回填后同步，而执行入口只覆盖无稿和未核旧稿。没有发现靠换总控即可解决的分支。

|从下游反查|真实来源和消费|可证范围|
|---|---|---|
|图稿编译和资产阶段|production_compile.py 的 compile_registered、production_validation.py 552—575 从库存、风格、场稿及回执回查，production_project.py 的 records、affected 追踪实际引用|乙直接 30 张可编译仍不能证明两场引用有效。甲两路风格另用旧盘点，逐图被阻断|
|段入口与正式分镜|production_records.py 1158—1201、1243—1286、1433—1467 核融合后续入口与分离候选，production_blocking.py 692 起复算首入口。正式升版另需资产签收|第一入口成立不能代替后续重复出现、换手和跨集。不能删除原图号来打断依赖|
|投喂、声音与交付|[shot-prompt-design](../../../.agents/skills/shot-prompt-design/SKILL.md) 逐段读取世界状态、来源和接线，[audio-editing-design](../../../.agents/skills/audio-editing-design/SKILL.md) 对读声线与实际时窗，[ai-production-prompt-development](../../../.agents/skills/ai-production-prompt-development/SKILL.md) 从交付反查依据|仅查消费契约。没有签收的资产、正式场稿或下游实物，不能声称已跑正式投喂、声音、总审或离线交付|

### D3 横向路由与 D4 装配

对照 [任务定义](../../../.agents/skills/storyboard-director/references/task-definitions.json)、[资源注册](../../../.agents/skills/storyboard-director/references/resource-registry.json) 和实际返回。按乙总控 work 中的下列原响应逐条用 production_resources.resource 重新提取，并按 slice_context.py 第 74 行重算正文摘要。72 次资源引用，去重 52 项，路径、锚点、长度与摘要一致。能加载不证明内容已被正确执行。

|实际调用及定义版本|原响应、资源数|反向定位及缺口|
|---|---|---|
|visual-asset-prompt-design/SKILL.md#N2D-P10-T04 v8|outwbj11，22|n2d-first-entry、n2d-p10-white-check、n2d-p10-tpl-white-block 回到入口、触发和站位模板。能读空场和身份，但跨端类型不一致|
|storyboard-development/SKILL.md#N2D-P11-T02 v6|1N2D-P11-T02estout，13|n2d-p11-world-state-contract 与站位触发指向人物和持物写回，未限定何种来源可作人物身份|
|storyboard-development/SKILL.md#N2D-P11-T04 v5|1N2D-P11-T04estout，8|n2d-p11-m07 和板范围可读。受限稿不交正式板，不能拿板范围推导重入权限|
|scene-blocking-design/SKILL.md#N2D-P11-BLOCK-T02 v3|1N2D-P11-BLOCK-T02estout，29|p11-horizontal-call-contract、状态与空间模板及专业复核依据都在。允许同场修订，缺少修订后定位更新|

横向设计先登记，再由导演合稿。甲两路命中五项专业，乙直接两场各七项，乙总控分别八项、七项。武侠与写实避险的边界须按动作事实复读，不把数量差认定为漏调。运行已覆盖自然请求、退修与回传，未验证整改后的自主恢复。

## 3. D5 专业规则与 D6 事实源的实证

复核四份原冻结清单，甲直接 829、甲总控 454、乙直接 923、乙总控 806 个文件逐一验摘要，各自安装与主线一致。用本基线 CLI 在原隔离探针重放 20 次，不带应用开关，每次比较工程树文件摘要，无变化。私有现场以 r4 为根，公开报告只保留相对定位与诊断。下列是旧行为复现，不是修复验收。

### #1038 · 已发布稿的同场修订

[横向调用契约](../../../.agents/skills/storyboard-director/references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT)要求 field 指向具体文字。production_blocking.py 267—289 先要求与父映射相同，再查镜行包含字串。318—352 仅未发布可重交，380—389 返修只清旧证明。乙总控首场 v1 已进入受权调度修订子实例。对 evidence/repair 中 request0—4 和 test0—4 重放实际 v2 候选及四个变体。

|变化|预检退出及定位|专业裁决|
|---|---|---|
|原定位未改，周边动作修订|0|可以进入复读|
|只换等义语序，保留旧定位|1，field|拒绝旧指针合理|
|相同改述并同步 field|1，entry_methods|授权修订无法重建有效定位|
|改站距并同步定位|1，entry_methods|仍无法进入审查。新站距本身尚未核准|
|保留原串后否定，并安排到扫动区|0|必须退回。禁止把包含检查升级为专业判断|

原第一场表演指向另一人物，同镜同相位仍能通过。复读后改到实际人物事件。第二场另有先跪后绷、松镜依据落在先入亭者的问题。说明事件存在与依据成立必须分开。此处不是正式 P14 的 F5 实测。

### #1037 · 已回传稿的升版闭环

- 甲直接、甲总控、乙直接分别见 evidence/probe-ad、probe-ac、probe-bd。三次原号重入均报 PROJECT_INDEX_BLOCKED。三次保留旧回执及三次去回执的单场升版预检均被拒。前者受 production_records.py 916—922 的摘要检查，后者受 production_blocking.py 456—465 的在途父任务限制。production_state.py 818 起禁止普通更新自行换回执。
- 乙直接 evidence/probe-bd0 的空场 F19 记录未变，所属文件 v2 追加站位到 v3。回填前同号重入拒绝已核稿。把盘点、图和两场放在同一预检，旧 director_basis 在 publication 423—455 被拒。该函数会跳过原样保留的检查项，不能据此认定未改行仍有效。
- production_records.py 1751—1814 发布只将部分引用错误升级为拒绝，未普遍拒绝 STALE_REFERENCE。production_blocking.py 552—567 重入又先查索引。仅放开重入仍会在 static_basis 41—124 的静态来源、已登记图编译和资产状态处遇到过期关系。恢复必须能在隔离的完整候选里重算依赖，不能在全局忽略过期。
- director_basis 已使用场稿身份与版次、方法和物理状态摘要，不需要把互相引用的文件摘要写进对方正文。回执与场稿记录摘要的绑定仍须保留。

### #1039 · 身份与图号混用

乙总控原首场 v2、次场 v2 均有回执。evidence/probe-bc 同号重入拒绝已核稿。用 work/wbstate12fix、wbstate12assetfix、wbstate2fix 和同名后缀 wbcandidate 暂存目录复验。完整候选沿用首场人物图报 INVALID_TARGET_REFERENCE，改回同源资产报 WHITE_BLOCK_ENTRY_STATE_MISMATCH，单独次场七项预检为 0。

production_blocking.py 110—124 将图 ref 和 asset 分列，162—169 却允许任取其一。production_records.py 1395—1409、1562—1577 只解资产或变体，1365—1379 与 [入口签名](../../../.agents/skills/storyboard-development/scripts/production_storyboard.py#L658-L669) 保留身份、承托和持有人。原逐值匹配 11/11，统一图只匹配首场 4/11，统一资产只匹配次场 7/11。不得从此推导删去身份比较。原两只同款篓要求保持独立实例。人物可一一归源也不能补足前集未登记的持钩事实。

## 4. D7 测试有效性与剩余风险

- [入口回归](../../../tests/test_entry_recovery.py) 22 项、[白模布局](../../../tests/test_p10_white_layout.py) 5 项通过。test_first_round_trip 到返回原任务即结束。test_entry_method_drift_and_scoped_revision 验授权与越界，未证换正文定位可达。test_scope_and_reentry 的负例应保留。布局渲染输入不能覆盖同场首稿、换版和两集回填。不应删除防伪断言来换取通过。
- 全量引用结构检查通过，基线对比无新增违规。完整运行依赖检查仍报 drama-director/scripts/drama.py 第 64 行动态读取，调用点 77、139、342 指向已有两份 Schema，保留原工具待审结论，本次不改剧本开发体系。
- 预算和任务复验缺口、光路与轮距、铜镜滚动、手物接触、声画时间和跨集持物仍由原专业核查。三项修复不自动解决这些问题。正式链路、受控恢复和合并后复验留在 #1016。各项按照设计第 6 节独立实施和合并。
