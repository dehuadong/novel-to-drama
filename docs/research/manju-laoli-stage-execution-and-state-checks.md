# 老李漫剧的阶段脚本、共享检查与状态台账

[研究工单 #935](https://github.com/dehuadong/novel-to-drama/issues/935) · 2026-12-22 · 制作体系开发参考

**最值得借鉴的是把检查时点写进实际执行任务的子技能。** 用户直接进入资产技能，仍能找到检查命令。用户直接进入投喂技能，子技能还能调用总控的共同检查。统一入口负责组合这些操作，但入口成功不保证所有上游证据已被读取。

如果要判断外部工具改稿后旧签收是否仍有效，先看第 4、5 节。只需定位脚本时看第 2 节及附录。文中 P0、P1、P2、P4、P45 均沿用参考仓库的命令参数，与本仓阶段编号没有一一对应关系。

## 1. 固定版本与取证范围

|快照|用途|技能入口|Python 文件|
|---|---|---:|---:|
|[既有参考 3907f5de](https://github.com/dehuadong/manju-laoli-skill/tree/3907f5dec42ab6fff437ce3a710e0064aac3b86c)|对齐既有 P10 研究，核对旧入口|11|27|
|[上游 V9.0.0 cbc8e437](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/tree/cbc8e437bf3404b8dad4c0694977e1b954f08127)|下文调用路径与行号基准|11|31|

按两棵 Git 树统计所有以 .py 结尾的文件，含测试，不等同于可执行入口数。两版均有一个总控和十个子技能。上游多出的四个路径均在总控 scripts 下，分别为 `board_studio.py`、`compile_episode_brief.py`、`spatial_lock_engine.py`、`wiki_engine.py`。同名脚本也有内容差异。例如旧版 [run_stage.py](https://github.com/dehuadong/manju-laoli-skill/blob/3907f5dec42ab6fff437ce3a710e0064aac3b86c/run_stage.py) 只分发 P0、P2、P4、P45，上游已接入 P1。不能据文件名相同推定行为一致。

本次核对脚本源文、技能入口和契约，未运行外部脚本或导出作品。[board_studio.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/board_studio.py#L1-L12) 为保护封装，仅核外部调用条件，不判断其内部保存、授权或完整性策略。所有“缺失”结论限于已追踪路径。本仓独立实证见 [#933](https://github.com/dehuadong/novel-to-drama/issues/933)，两组证据不可互相替代。

## 2. 从哪条路径进入

[run_stage.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/run_stage.py#L20-L126) 按阶段启动子进程，普通执行成功返回 0、检查失败返回 1、缺参数或输入文件不存在返回 2。其 self-test 只查八个已列脚本是否存在。[run_all_checks.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/run_all_checks.py#L13-L34) 组合包级检查和自测，不能证明一份具体作品已经验收。

|使用场景|统一入口调度|跳过总控 Agent 后仍可用的能力|必须另核|
|---|---|---|---|
|P0 立项|总控 check_locks.py|按台账查用户决定凭证，多段另传 multi-segment|凭证是否适用于当前范围，后续是否撤回|
|P1 剧本|剧本子技能 validate_episode.py|按对应市场执行剧本检查|滚动状态包另有脚本，阶段入口未串行执行全部工具|
|P2 资产|总控 check_asset_blocks.py|资产子技能直接指定同一脚本及稿件|子技能单独安装时该文件是否存在，参考是否实际可取|
|P4 投喂|投喂子技能 gate_check.py 和总控 audit_contract.py|可独立执行投喂检查并有条件调用共享检查器|台词对照、状态台账是否另行执行，详见第 3 节|
|P45 预演|分镜子技能 check_p45.py|可单独检查预演文件|普通分镜稿的逐镜专业判断不能用投喂检查代替|

P4 两项均通过后，默认还会做工作台预检、打包和看板编译。仅研究检查时应辨认 no-bundle、no-board 参数，避免把整条命令误当只读。主档含特定引用、没有资产另册且解析到零项的分支打印 WARN，该提示本身没有令 ok 变为 false。

### 子技能如何落实调用责任

- **主动查共享程序。** [asset-engine/SKILL.md](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-asset-engine/SKILL.md#L99-L108) 直接指定总控下的资产检查器，解释跨条引用、格数和缺项。[check_asset_blocks.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/check_asset_blocks.py#L293-L363) 对错误与警告分别汇总。资产技能没有本地 Python 文件，独立接任务仍依赖总控安装。
- **主动核上游内容。** [feed-engine/SKILL.md](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-feed-engine/SKILL.md#L85-L95) 要求拿上游稿和投喂稿对照。[script_feed_diff.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-feed-engine/scripts/script_feed_diff.py#L153-L162) 有缺句退出 2，仅弱匹配退出 1，否则为 0。统一 P4 路由没有传入上游分镜文件，不能据 P4 返回 0 宣称已做台词对照。
- **保留人工检查。** [storyboard-engine/SKILL.md](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-storyboard-engine/SKILL.md#L153-L158) 指出投喂结构检查不能覆盖分镜稿逐镜字段。[qc-engine/SKILL.md](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-qc-engine/SKILL.md#L19-L31) 要求定位责任阶段处理，质检不直接改写上游专业稿。

## 3. 投喂检查如何调用共享脚本

追踪一份已写好的 Markdown。以下命令只用于辨认上游仓库各入口及需要的参数，不是本仓生产命令。

```bash
python run_stage.py --stage P4 feed.md --no-board --no-bundle
python sd-feed-engine/scripts/gate_check.py feed.md --syntax on
python sd-feed-engine/scripts/script_feed_diff.py --script storyboard.md --feed feed.md
python short-drama-director/scripts/validate_prompt.py feed.md --state project_state.json
```

第一行会经投喂脚本调用共享检查。第二行展示强制依赖的独立入口，不能替代第一行另做的交付契约核销。第三、四行分别额外提供上游分镜和状态台账。若要合并结果，先确认四次输入对应同一版本。

|投喂脚本的 syntax 模式|找到共享检查器|未找到共享检查器|
|---|---|---|
|auto，默认|调用并汇总|报告未执行的检查，该分支计零项失败，局部成功仍可能返回 0|
|on|调用并汇总|计失败|
|off|跳过并说明|跳过并说明|

依据为 [gate_check.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-feed-engine/scripts/gate_check.py#L448-L472) 和 [gate_check.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-feed-engine/scripts/gate_check.py#L527-L557)。执行异常或共享检查器判定输入不适用时计失败。子进程退出 0 或 1 时，调用方从输出行统计 FAIL 和 WARN，若输出格式变化需单独验证。共享检查命令只转发稿件路径、模型及可选画幅，**没有转发 --state**。强制找到共享脚本也不等于强制执行上游对账。

## 4. 三种证据不能混用

|证据|实现与能证明的事实|无法单独证明的事实|
|---|---|---|
|用户决定凭证|[director/SKILL.md](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/SKILL.md#L139-L145) 要求立项包保存一份锁台账，其他文件引用。[check_locks.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/check_locks.py#L55-L114) 查凭证标志及以推断充当决定的情况|当前文件正是用户签收时的版本|
|跨阶段内容台账|[sd_core.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/sd_core.py#L256-L310) 用当前文本对照当前台账。[validate_prompt.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/validate_prompt.py#L6291-L6298) 按参数读取，[validate_prompt.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/validate_prompt.py#L3880-L3893) 有数据才进入对账|两份文件同时改变后仍与过去的签收一致|
|文件写入保护|[project_bundle.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/project_bundle.py#L208-L227) 校验后暂存输出，目标已存在时拒绝，最后改名|其他编辑器、编译器、再次导入或所有写入路径都受同一保护|

### 状态台账的实际判定强度

|返回列表|项目|判据边界|
|---|---|---|
|issues|STATE-1 画幅、STATE-4 禁用时代元素、STATE-9 有故事板但未解析到镜行|按给定台账和当前文本检查，不能推定时空、镜头或表演已专业合格|
|warns|STATE-2 素材形态、STATE-3 年代、STATE-5 声线、STATE-6 无图模式年龄、STATE-7 状态覆盖声明、STATE-8 核心机位组合|只在各自条件命中时提示，不能把六项都算硬拒绝|

另有两个容易误读的路径。[compile_feed.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/compile_feed.py#L332-L354) 在自测中对生成稿运行对账，但其[普通编译分支](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/compile_feed.py#L393-L406) 读入台账后生成正文，指定输出时以写入模式打开文件。[sd_core.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/sd_core.py#L335-L347) 初始化台账亦使用写入模式。项目包导出的拒绝覆盖逻辑不能外推到这两个入口。[project-bundle-contract.md](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/references/project-bundle-contract.md#L23-L43) 也限定了单份项目内身份检查与语义待审的边界。

## 5. 生产环境没有经过总控时，如何使用这些证据

|实际路径|参考实现可依赖的事实|本仓后续应验证的动作|
|---|---|---|
|直接要求阶段技能制作|入口可以明确调用本地或共享检查器|直接进入阶段和总控分发应以同一工作线、同版输入返回相同专业诊断|
|只装子技能|部分技能有独立工具，部分必须依赖总控|列出已跑和未跑项目。共享能力缺失时可保留候选，禁止将局部结果登记为正式通过|
|脚本只读取当前稿|有条件核对结构和台账|缺台账、错版、撤权分别测试。补齐后回原镜段重跑，不能只看退出值|
|外部手改正式文件|未执行的程序不能主动拦截写入|下游接收前重新核对受保护的签收证据。若正文、记录和当前摘要都被同步修改，仍须能发现旧签收失效|
|签收后重新编译|部分导出工具避免覆盖|核用户重开决定、旧版身份、影响范围、候选复验和整笔失败回滚。不能只比较阶段状态字段|

### 本仓设计取舍，尚未实施

1. **借鉴执行时点。** 在阶段入口写清触发事实、必读文件、调用参数、失败责任人、复验和恢复位置。共享契约只维护一份。独立进入技能不要求重复启动总控 Agent。
2. **保留现有脚本归属原则。** 跨阶段的项目定位、授权、签收证据、版本和发布事务归 storyboard-director。资产、分镜、视频、声音及交付包的专业判据归各阶段目录。参考库把资产检查放在总控，不能直接作为本仓迁移依据。继续按技能 ID 定位，不照搬固定相对路径。
3. **按实际消费复核。** 直接调用与总控调用复用同一专业实现。区分局部检查、可提交候选、正式签收和下游可用。必需检查没跑时保留未验证状态，允许专业分析和回源，不发放正式资格。
4. **签收基线另行设计。** 台账说明当前需求，签收证据要回答谁在何范围确认了哪个版本。应分别验证仅改正文、同步更新配对、同步更新全部当前摘要、授权升版、撤权、无关工作线及恢复。若同一写入方能任意替换基线，仍需讨论受控存储和写权限边界。当前静态证据不足以认定参考库具备或完全缺少此保护。

## 附录：上游脚本定位

### 根目录（2）

- [run_all_checks.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/run_all_checks.py)
- [run_stage.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/run_stage.py)

### short-drama-director（21）

- [audit_contract.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/audit_contract.py)
- [board_studio.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/board_studio.py)
- [build_board_lite.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/build_board_lite.py)
- [check_asset_blocks.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/check_asset_blocks.py)
- [check_locks.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/check_locks.py)
- [check_package.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/check_package.py)
- [compile_episode_brief.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/compile_episode_brief.py)
- [compile_feed.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/compile_feed.py)
- [generate_emotion_curve.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/generate_emotion_curve.py)
- [project_bundle.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/project_bundle.py)
- [sd_core.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/sd_core.py)
- [slice_context.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/slice_context.py)
- [spatial_lock_engine.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/spatial_lock_engine.py)
- [style-lock-ladder.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/style-lock-ladder.py)
- [style-lock-recommend.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/style-lock-recommend.py)
- [test_p12_regression.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/test_p12_regression.py)
- [test_project_bundle.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/test_project_bundle.py)
- [test_slice_stability.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/test_slice_stability.py)
- [test_validator_stability.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/test_validator_stability.py)
- [validate_prompt.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/validate_prompt.py)
- [wiki_engine.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/wiki_engine.py)

### sd-script-engine（2）

- [rolling_checkpoint.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-script-engine/scripts/rolling_checkpoint.py)
- [validate_episode.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-script-engine/scripts/validate_episode.py)

### sd-storyboard-engine（1）

- [check_p45.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-storyboard-engine/scripts/check_p45.py)

### sd-feed-engine（4）

- [autofix_feed.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-feed-engine/scripts/autofix_feed.py)
- [export_feed_bundle.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-feed-engine/scripts/export_feed_bundle.py)
- [gate_check.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-feed-engine/scripts/gate_check.py)
- [script_feed_diff.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-feed-engine/scripts/script_feed_diff.py)

### sd-qc-engine（1）

- [validate_seedance_segment_map.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-qc-engine/scripts/validate_seedance_segment_map.py)

其余六个技能目录在该快照下没有 Python 文件，包括 sd-asset-engine、sd-decision-engine、sd-recon-engine、sd-combat-engine、sd-real-engine、sd-xuanhuan-engine。目录清单只说明物理归属，不表示每个脚本都是生产 CLI。
