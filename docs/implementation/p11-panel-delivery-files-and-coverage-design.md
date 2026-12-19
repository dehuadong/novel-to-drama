# P11 五类面板分文件交付与覆盖校验设计

[工单 #714](https://github.com/dehuadong/novel-to-drama/issues/714) · [综合实施方案](production-delivery-remediation-implementation-plan.md) · 相关设计：#712 / PR #713（产物溯源与 Markdown 锚点）。本稿于 2026-12-19 经用户确认（“确认，可以执行”）；A 批按本稿实施。

## 已证实的问题

> 本节及[实施改动面／验收](#实施改动面)中的具体场、镜、节拍 ID 与格数，仅来自 `E:\story\story10` 的只读案例，用于说明问题，不是技能方法、默认值或固定验收门槛。技能通用规则只引用范围字段（如 `scope_refs`），不写这些项目编号。

`E:\story\story10\P11-storyboards\main\panels\SC000001.md` 把五类附件全部放在一个文件：

- P01 `production`（生产故事板，仅 SH0012）；
- P02 `story_deduction`（剧情推演格，五格称 B1—B5，但 JSON `source_refs` 只有 B1、B5）；
- P03 `manual_previs`（人工预演附件，仅 SH0003）；
- P04 `line_art`（逐镜线稿卡，仅 SH0001；方法不固定全镜，现有记录也没有确认它只交这一镜的范围与依据）；
- P05 `action_previs`（动作专项预演，标题 SH0010—SH0012，JSON `source_refs` 只有 SH0010、SH0012，漏 SH0011）；
- P02 五格、P05 三格各自只有一条 `panel` 记录，格级来源无法逐格核对。

可以确认的是类型混放、同文件自述引用缺失、格级记录缺失及交付范围没有记录；**不能仅凭 P01、P03、P04 只选了几镜就认定覆盖不足**——没有确认范围之前，选中若干镜本身可以是有效选择。

## 前次目录设计做到什么、没做到什么

这不是目录设计没有落实。设计 #683（`docs/implementation/p10-p14-production-deliverable-contract-remediation.md`）§2.1 已把正式路径固定为 `P11-storyboards/<WL>/panels/<SC>.md` 与 `records/<WL>/P11/panels/<SC>.json`；`storyboard-development/SKILL.md`、`p0-production-contract.md` 和 `production_records.py` 的 `KINDS["P11"]` 都已照此执行，实际文件与设计一致。

但该设计只分类到“阶段／工作线／场”，没有分类到五类 `selection_kind`；因此面板类型、覆盖范围、版本和加载边界全挤在一个文件里。现在需要的是**补上类型这一级**，不是把前次设计重新做一遍。

## 目标文件契约

按 `selection_kind` 分文件，一个类型一场一份 MD/JSON 对：

```text
P11-storyboards/<WL>/panels/<SC>/production.md
P11-storyboards/<WL>/panels/<SC>/story_deduction.md
P11-storyboards/<WL>/panels/<SC>/manual_previs.md
P11-storyboards/<WL>/panels/<SC>/line_art.md
P11-storyboards/<WL>/panels/<SC>/action_previs.md
records/<WL>/P11/panels/<SC>/<同名>.json
```

- 只创建经 T04 确认交付的类型文件，不建空文件；文件名直接使用已有 `selection_kind` 枚举值，不自定义别名、不改枚举。
- 每个 MD/JSON 对仍是同一个 `storyboard_panels` artifact（不新增 artifact kind）；状态登记各给独立 artifact_id、revision、sha256。旧 `panels/<SC>.md` 不再接受为正式或兼容输入；既有 story10 不重写，也不自动迁移。
- 新产物不使用旧的类型混合文件；校验拒绝同一文件混入多个 `selection_kind`。旧路径不再读取；用户已确认无需旧版兼容。
- 每个面板提示词块仍在文件内可复制；标题、来源、计划/绑定状态和覆盖声明在块外。
- 一格一条 `panel` 记录：同一张格图/同一页可只含一个提示词块，但块内每一格都有独立 `panel_id`、`selection_kind`、准确的 `source_refs`（shot／phase／beat 逐项）和自己的摄影/表演/空间事实。`panel_id` 在同一场跨五类不重复；不再以“一个五格图＝一条 panel 记录”代替逐格事实。

## 按类型确认并校验覆盖

“五类全做”只确认类型；T04 在制作前必须逐类确认覆盖范围。每类文件头有“覆盖声明”，同文件 JSON 有且仅有对应的一条 `panel_coverage` 记录（不是新台账，只在既有 records 数组内）。

`panel_coverage.data` 至少含：

- `selection_kind`：必须等于所在文件类型；
- `scope_refs`：本次承诺必须被覆盖的精确目标 `{kind,id}`；不得写区间字符串；
- `basis`：为何选择这一范围及为何不以其他单位衡量（例如剧情推演格按节拍、人工预演按风险）；
- `decision_ref`：该范围在哪份用户确认／任务记录中（没有记录不能宣称已确认）。覆盖范围由用户决定；模型可依据实际剧本、分镜、节拍等提出建议范围，但只有 T04 保存的用户确认或明确授权代选记录才算依据。方案/执行授权（如“确认，可以执行”）不等于本项目某类的具体范围确认；模型自己的推荐不能当作用户确认。

校验以同文件所有 `panel.source_refs` 的并集对照 `scope_refs`：每个目标都要有至少一格准确引用，缺项报错；引用不存在的 ID 也报错。`scope_refs` 是必须被覆盖的范围，不是可选清单。

| 类型 | 覆盖单位与确认要求（不设固定数量／固定全镜） |
|---|---|
| production 生产故事板 | 按确认范围选关键画面/相位；若用户明确要求逐镜核对，把被核对镜头逐项列入 `scope_refs` 并全部覆盖。只选若干镜也可成立，须列明确选中对象及依据，不冒充全镜。 |
| story_deduction 剧情推演格 | 按场/叙事范围中确认的节拍／叙事瞬间，不以镜头数当格数。`scope_refs` 写实际纳入的节拍，逐格引用；不自动要求整场所有节拍，也不以镜号代替节拍。 |
| manual_previs 人工预演附件 | 按具体风险与要核对的问题取相关场/镜/相位；不要求每镜。覆盖声明同时写清要验什么、不能验什么、逐格源引用和未验图状态。 |
| line_art 逐镜线稿卡 | 按确认的镜头范围交卡：可以一镜一卡，也可按明确目的组合；组合后其 `source_refs` 必须覆盖该范围内每一个镜，逐镜身份可查。是否只做几镜、做全场或分组，由 T04 确认，**不以固定镜数或“全场所有镜头”为门槛**。 |
| action_previs 动作专项预演 | 按关键动作相位选格，不要求全镜；`scope_refs` 列清实际纳入的关键相位（可同时列所属 shot），每格逐格引用源相位/镜；不得声称覆盖未列出的动作阶段。 |

这并不要求五类都是“一镜一格”，也不预设任何类型必须覆盖全场：线稿卡的单位是镜，剧情推演格是节拍／叙事瞬间，动作专项预演是关键相位，人工预演是风险，生产故事板按确认的关键画面或逐镜核对范围。**“逐镜线稿卡”约束的是已选范围内的镜级对应，不是固定 12 张、不是默认全镜。** 校验只对 `scope_refs` 声明的范围生效；只做几镜、分几组或覆盖全场，由该场交付确认决定。若用户明确要“每类每个镜头都有”，则须记录各适用类型的覆盖方式，不能把推演格硬改成每镜。

## 流程与机械落点

1. **N2D-P11-T04 交付范围先确认。** 在现有交付决定登记中，除类型、用途外逐类记录 `覆盖单位／scope_refs／basis`；用户只答“都需要”时不能冒充已经确认具体镜头范围，先给出逐类覆盖建议并取得确认，或明确按推荐范围授权代选。模型不得自行确认覆盖范围；`decision_ref` 只指向实际用户决定或明确授权代选的记录。`scope_refs` 与最终 `panel_coverage` 一致。
2. **N2D-P11-M08 制作与自检。** 将分文件路径、逐格记录、覆盖声明写入方法；每类只做确认的范围，图格内容与 `source_refs` 一致。原“全部 source_refs 已在 MD 头部列了”不能替代 JSON `source_refs`；MD 中任何来源声明也必须能从 JSON 精确复现。
3. **N2D-P11-M09/T05 当前版本复核。** 复核必须指向当前 artifact revision；不能审查 v1 后给 v2 放行。逐类核对类型文件存在、覆盖目标满足、`scope_refs` 与用户确认一致、逐格 source_refs 完整，再交由后续 P12。
4. **机械校验。** `production_records.py` 增加分类型路径识别与 `panel_coverage` 记录类型/必填字段；`production_storyboard.py` 拒绝混合 selection_kind、重复 panel_id、缺失/未解析的逐格引用、未覆盖 scope_refs；读取与登记保持一 MD 一 JSON 的现有规则。具体校验位置以现有 `validate-links/storyboard validate/update-state` 分层为准，不新增平行状态机。
5. **既有产物。** 用户确认旧路径无需兼容。新规则只接受按类型的新布局；旧 `panels/<SC>.md` 不再作为正式或兼容输入，不做自动迁移，不改写既有 story10。若以后要重做，须按新布局和已确认范围重新制作。

## 实施改动面

- 技能与参考：`storyboard-development/SKILL.md` 的 N2D-P11-T04/T05；`references/storyboard-and-previs.md` N2D-P11-M08（§2/§4/§5/§6/§7/§8/§10/§11）；必要的 `references/storyboard-and-state-templates.md` N2D-P11-M09；`storyboard-director/references/p0-production-contract.md` 的 P11 固定路径表；`storyboard-director/SKILL.md` 的相关路径提醒。
- 脚本：`storyboard-director/scripts/production_records.py`（KINDS、RECORD_KINDS、REQUIRED、layout/validate）、`storyboard-development/scripts/production_storyboard.py`（panel/source_refs/coverage validate）、`production_project.py`/`production_validation.py`/`production_migration.py` 中确受路径和记录类型影响的部分。先审计真实调用点，再改。
- 测试：现有 `test_n2d_preview.py`、`test_n2d_integration.py`、`test_production_runtime.py` 里单面板文件的夹具要更新为分类型路径；`test_p11_storyboard_delivery_decision.py` 增覆盖确认断言；新增临时合成 fixture（其中的镜数、节拍数、相位数量由夹具自行定义，不是技能配额）覆盖：按类拆文件、一格一记录、逐类 scope 被满足、已确认范围内缺一镜/漏一个节拍/漏一个相位/混入另一类被拒、旧路径拒绝。不得用真实项目做写入测试。

## 验收

- 对一个临时模拟场的新产物，已确认的类型分别落到各自同目录的 MD/JSON 对，每类内容只含本类，旧混合文件不再生成。
- 某个 `scope_refs` 中的镜/节拍/相位未出现在同文件任一面板 `source_refs` 时失败；验证使用夹具自建的任意 ID：不得脱离已确认范围，仅因没有覆盖全场镜头、全部节拍或固定数量就判失败。
- 已确认范围完全覆盖即通过：逐镜线稿卡可一镜一卡或成组（按确认范围，不要求固定数量或全场）；只选关键相位的动作预演、按风险的人工预演、按确认节拍范围的剧情推演格通过。
- 一格一记录、每格 source_refs 精确可解析；MD 头、JSON source_refs、coverage 和用户确认一致。
- 旧 `panels/<SC>.md` 路径不再被接受（新校验报 `INVALID_DELIVERY_PATH`）；`E:\story\story05`、`E:\story\story10` 与本仓库已有作品产物未被修改，只是不能作为新规则输入直接复用。

## 明确不做

- 不在本次修改任何作品文件（包括只读样本的现有面板）。
- 不把五类全部强制成固定镜数或格数，不引入固定格数、版面或镜头配额；B1—B5、SH0001—SH0012 等仅是本案例值。
- 不新增 `selection_kind` 枚举，不重建第二套面板索引或状态机；不为没有触发的类型建空文件。
