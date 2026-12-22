# storyboard-director 的 P0-B 五任务装配评估

依据 [初始化审查 §2.1 问题 08](storyboard-director-initialization-and-handoff-audit.md) 与[整改设计 §4 G](../../implementation/storyboard-director-initialization-and-handoff.md)。样本基线为 `360b197df2c1710e129f676b04b4d259c0dc8bff`。

**保留五项完整依赖。** 每次调用都可能是独立入口。五次顺序调用中，交付契约多返回四份，共 28,980 个字符。现有调用者没有传递已读正文、核对其有效性或在缺失时补取的协议。删掉任一份会让对应的独取任务缺失必要规则。离线还原证明可以无损表示本组样本，尚无线上节省证据。

## 入口与接收方向（D1、D2、D3、D6）

以下路径相对 `storyboard-director/`。在 `SKILL.md#N2D-ENTRY-P0B` 选择任务，按 `references/task-definitions.json` 的 id 找 required_resources，再由 `references/resource-registry.json` 定位 path、anchor、version 和 dependencies。五项任务定义均为 v1，T01 无前序，其余逐项依赖前一项。表中 Tnn 对应 `SKILL.md#N2D-P0B-Tnn`，主资源 ID 为该锚点的小写形式。C、M 分别指 `references/p0-production-contract.md` 的 `N2D-PRODUCTION-DELIVERY-CONTRACT` 与 `N2D-VIDEO-MODEL-REFERENCE`。每行先读列出的依赖，再读本项。

|任务与时点|所需事实和责任来源|依赖与接收用途|缺失或变更后的返回点|
|---|---|---|---|
|T01 建项前|用户指定项目、剧本路径、修订、范围，实读只读剧本核摘要|C → T01，向 T02 提供输入身份与适用域|缺版本或正文不可读，回指定来源核实，重验 T01，不猜版本|
|T02 划定制作范围时|T01 身份及用户对工作线、阶段、授权、画幅与表现形式的有效决定|C、M → T02，向 T03 提供已确认项和待决项，M 解释既定执行路径|仅答画幅不能代选表现形式。真人写实只作待确认默认，补缺后返回 T02，保留有效决定|
|T03 预览前|T02 范围及确认的制作根，按本项简称定位 C 的目录与配对规则|C → T03，向 T04 展示目录、production-project.json 与 production-state.json 预览和权限边界|根或配对关系冲突，核对登记，修正后重做预览|
|T04 复核预览时|对照 T01 输入、T03 预览、已登记成果和同范围决定|C → T04，向 T05 提供版本、只读属性和适用域复核结果|变化退回对应来源，重做预览再核 T04，不扫描目录替换输入|
|T05 交付与恢复时|T04 通过的预览、用户确认及 `references/production-cli.md` 初始化命令|C → T05，获准后才 apply。配置、状态、输入和下一入口供获准任务使用|查 result.readiness 的 missing、unconfirmed_spec，仅建档可留待决。补齐后回原任务，预览凭据不代替授权|

表中是执行任务时的事实要求。装配实物为 JSON 中的 Markdown 段与定位元数据，供 Agent 读取方法。读取不会取得剧本事实、写入用户决定或执行建项。初始化不问平台、时长或模型；未决规格不能由题材、沉默或全流程授权补齐。

## 差异与量测（D4、D5、D7）

对照审查基线 `45d7b59d`。两份注册 JSON 未变。`SKILL.md` 五段变化，`references/p0-production-contract.md` 中 M 从 733 变为 690 字符，C 长度持平。`references/p0-production-tasks.md`、`production-cli.md` 和 `production-phase-validation.md` 说明执行与验收，两个 production-project、production-state schema 约束状态，均未作为额外正文返回。脚本中 `production.py` 分派命令，`production_resources.py` 解析单项，`production_state.py` 接入状态，`production_decisions.py` 核决定，`production_records.py`、`production_compile.py`、`production_validation.py` 消费登记与成果，均未引入五任务联合交付接口。原 `tests/test_n2d_resources.py` 核标题、顺序与模型边界，本评估增加独取正文、组合还原和换根重读。

|任务|主资源版本|主段字符|含依赖字符（旧 → 当前）|task / resource 标准输出字节|
|---|---:|---:|---:|---:|
|T01|1|81|7,369 → 7,326|13,835 / 13,553|
|T02|3|222|8,292 → 8,157|15,800 / 15,492|
|T03|1|185|7,479 → 7,430|13,956 / 13,633|
|T04|1|77|7,336 → 7,322|13,879 / 13,541|
|T05|1|142|7,357 → 7,387|13,995 / 13,642|

每次新进程在空临时目录执行。两条命令是独立对照，字节含 JSON 封套，受编码和换行影响。字符只计 task 的 resources[].content，含标题与换行，按 Python len 计 Unicode 码点。resource 的 resolved_dependencies 后接去掉该字段的资源自身，与 task 逐条全等。按实际锚点从源文独立切段复核。以下为正文 UTF-8 的 SHA-256 样本，供复核版本漂移，不冻结合法改写。

|资源|版本|摘要|
|---|---|---|
|production-delivery-contract|3|47aac9a49077f20af7629fed7b5a4fe0d7ae517715267a7995f14095e80d0b88|
|n2d-p0b-t01|1|71b7cb43c754056feffeff7e13cc8d4af645f3be1fbb692984fa06ef4a994c94|
|video-model-reference|1|4a3628687e2b00620163303be301dd65e91fab7ffc2d0b2d66dde3e8f0acf910|
|n2d-p0b-t02|3|3238588f7b8e5da11017e33583c162324a6366b37569ca6c8429c58ff4e3c293|
|n2d-p0b-t03|1|0f7b51251dcb5c855dcb2fa917d6f666efdd9addb1542beee2b8f24a1ee9bbb2|
|n2d-p0b-t04|1|32b2a9b08733e5d5ed3d141acd67577a6e8ecfe49ad7b4c48c3177f6eb2d3529|
|n2d-p0b-t05|1|d8e10c1a73cc174275a574763fe7dacde59c8de8ed28d1f8f9b56c99d395d865|

- 单调用中 `production_resources.py` 的 dependency_order 对资源去重，任务返回值中的同名字段只列任务前序 ID。顺序调用产生 11 条资源，共 37,622 字符。旧样本 37,833 字符，减少 211，重复量不变。
- 同进程按原序枚举 31 个非空子集，共 80 次调用，另按 T05、T02、T04、T02、T05 局部续读，完整返回均与独取一致。此处只组合读方法，不改变执行顺序。P10-T01 在 continuity_review=false 时取得五个前序 ID，未取得五段主文。P11 横向装配及 P11/P12 恢复接口不能替代本入口。
- 离线按 (id, version, path, anchor, 正文摘要) 建表，保留每次有序引用并逐项还原完整载荷。全组 7 项共 8,642 字符，旧样本 8,853。差额均为 4 × 7,245。未计引用表开销，不折算 token 或费用。只有真实消费者能核对版本、路径、锚点、内容和元数据，缺失即全量重读，且实测端到端有收益时才重评。不得缓存项目决定或跨范围继承授权。

## 隔离反例与复原

复制技能到临时根的 skills 下，对 T02 每次只改一个因素，调用 task(..., root=root)。期望损坏不能作为正确交付。比较原件与变体的实际返回，并分别核注册、定位和语义。每行变体均还原原文件，再取 T02 对照完整原件并复查 P10-T01 的五项前序，13/13 恢复。

|变体|实测|判定与检出层|
|---|---|---|
|主锚改父级、T01、T09|分别返回 741、81 字符、ANCHOR_MISSING|前两项由独立任务锚与正文对照检出，运行时只拒不存在的锚|
|只剩标题、删除未答待决句、将“均须用户明确选择”换成“均由模型自行选择”|分别返回 30、210、222 字符|依次由非空正文、待决约束、选择权断言检出。等长替换仍须核含义|
|重复标题|ANCHOR_AMBIGUOUS|解析拒绝，符合唯一定位要求|
|删 M、重复 C、倒置 C/M|缺 M、输出去重但原 dependencies 重复、M 先于 C|总控需核原声明与实取顺序，单看返回条数漏报重复|
|C 升至 v4、同版将禁止路径覆盖改为允许|前者正文相同版本更新，后者同长摘要变化|均应重读。后者还须拒绝越权含义，摘要只能提示变更|
|合法改写建项不问平台等一句|223 字符，逐段读到新文|人工确认语义保留，不能以旧长度或旧摘要拒绝|

每项分别传未知键对象和非对象，五项均拒绝，分别为 INVALID_TASK_CONTEXT 和 INVALID_CONTEXT。读取成功仍需人工核规则归属、授权及语义，测试不把诊断漏报作为成功条件。

### 公共引用检测单列

以 storyboard-director 的 SKILL.md 为来源，向 `scripts/validate_skill_references.py` 的 inspect_reference_text 提供实际文件读取函数。对 `references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT` 及加 `storyboard-director/` 前缀的全称，各测裸引用和两侧紧接“先读”“后复核”。每组取原文、锚尾改为 CONTRACX、文件尾改为 contracx.md。期望正例无误、错锚与缺文件均报错。四个正例均无报错，全称四个反例均报 REFERENCE_ANCHOR_COUNT_0 或 MISSING_REFERENCE_TARGET，简称四个反例全部漏报。恢复正确引用无报错，简称仍须独立定位到 C 才算验真。公共工具负责简称识别，总控负责 T03 的实际引用与正文一致。未改公共工具。

## 复验与边界

从仓库根运行以下命令。将入口变量指向实际安装位置即可换根。复核时对两种 JSON 分别取 result，按上表算法比对。

```bash
entry=.agents/skills/storyboard-director/scripts/production.py
for n in 1 2 3 4 5; do
  python "$entry" task "N2D-P0B-T0$n"
  python "$entry" resource "n2d-p0b-t0$n"
done
python -m unittest discover -s tests -p test_n2d_resources.py -k P0BAssemblyTests
```

|范围|证据边界|
|---|---|
|单批|五项双入口、组合、续读、换根与变版。保持独取与全部依赖|
|整包|核当前总控的直接调用者与装配链，未复审全部专业包和条件分支|
|跨阶段|实取 P10-T01，后续阶段按状态、登记、编译与校验链追踪，未执行真实作品交付|
|历史|以既有审查及当前文档、注册和脚本对照，未回放全部旧项目|
|合并恢复|隔离恢复只证明本组重取可用。合并后需核主线与验收树差异并重跑独取、续接和下游检查|
