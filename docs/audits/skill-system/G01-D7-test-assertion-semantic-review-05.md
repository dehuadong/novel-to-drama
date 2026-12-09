# G01 第四批：测试断言语义审查（05）——项目配置、初始化与索引作用域

- 审查维度：D4 / D5 / D7
- 范围：配置/初始化/CLI/作用域/依赖图/资产索引相关测试
- 方法：当前main测试源码与新版项目工作模型、CLI调用路径静态对照
- 状态：`reviewed_static_partial`
- 问题总登记：[`issue-register.md`](issue-register.md)
- 强制审查依据：[`skill-system-comprehensive-audit-framework.md`](../../standards/skill-system-comprehensive-audit-framework.md)

## 1. 本批结论

本批抽查共享项目工具与资产索引测试。已检查断言总体符合新版工作模型：配置文件名不固定、剧本与制作部分可独立初始化、默认预演不写入、只有明确apply才写入、外部剧本只读、状态路径隔离、上游依赖按工作线和显式引用判断；项目索引查询不应修改源文件或泄漏其他工作线记录。

本批未发现新的反向固化问题。注意：本批同时核实了旧Validator测试退役后，哪些`n2d_validation.py`符号必须保留，避免删除旧类时误删新版共享功能。

## 2. 配置与初始化

### 2.1 配置身份与路径

`tests/test_n2d_core.py`抽查：

- 支持中文路径和任意配置文件名；改名不改变project_id及项目根路径。
- 项目部分按显式配置选择；未配置的部分不得假设存在。
- 路径穿越和符号链接越界被拒绝。
- 外部剧本只有显式标记`external_read_only`才可作为只读输入。
- 两个项目部分不得共用同一状态文件。
- 重复JSON键、NaN等非标准常量及布尔schema_version均拒绝。
- 编译期间源文件发生变化或被删除时，哈希守卫报告源文件变化。

判断：这些测试没有要求固定`00-project`目录或固定配置文件名，与P0决定目录/配置身份、P10后部分独立的规则一致。

### 2.2 初始化写入边界

`tests/test_n2d_initialization.py`抽查：

- 默认dry-run不创建项目目录；明确`apply=True`才写入。
- 可只初始化screenplay或production，也可两部分并存。
- production-only初始化不创建screenplay目录或旧`00-project`。
- extend只增加缺失的production部分，不重写已存在screenplay状态。
- 不覆盖既有文件；写入中途失败执行回滚。
- 并发写入锁存在时拒绝apply；扩展所需的既有状态缺失时不修改配置。

判断：符合显式写入授权、独立部分初始化、禁止静默覆盖及失败回滚边界。

## 3. 新版项目阶段检查

`tests/test_n2d_configured_validation.py`验证：

- production可独立初始化，P10检查不要求screenplay/P9或旧`00-project`前置目录。
- P11及后续阶段按实际工作线检查已接受上游产物。
- P10—P14上游产物按版本及依赖记录检查；缺少可解析版本时区分UNVERIFIED与FAIL。
- P14完成所需production上游不要求P9 accepted。

判断：符合用户确认的P10之后制作部分可独立开始、按实际工作线依赖继续检查的规则。

## 4. CLI与旧入口测试的矛盾边界

`tests/test_n2d_cli.py`当前验证：

- `init`默认不写入，明确apply后写入；重复初始化拒绝。
- P10按需检查可以通过；缺少P11上游证据时返回PARTIAL或FAIL。
- 任务资源查询、资源缺失和资源元数据有结构化返回。
- 旧legacy子命令、旧包装器脚本及`--project`别名必须拒绝；技能仓库开发侧`validate_skills.py`仍保留。

这与旧`Validator`测试仍在同一CI测试发现范围内形成矛盾，后者已在`AUD-D4-016`、`AUD-D7-011`、`AUD-D7-012`登记。本批不重复创建问题，但后续退役时应保留新版CLI拒绝旧入口的负例，并删除旧实现的活动测试。

## 5. 作用域、依赖图和资产索引

### 5.1 工作线与依赖状态

`tests/test_n2d_scope.py`验证共享产物可见、其他工作线产物被排除、未解析依赖为UNVERIFIED；已接受状态、排除和未解析不能混成一个结果。

`tests/test_n2d_build_relations.py`验证：

- 只有`build_dependency`传播构建影响；`fact_reference`和`review_baseline`不自动变成构建依赖。
- 构建循环拒绝；缺失构建目标给出未解析诊断。
- selector按字段路径保守匹配；未知/空selector扩大影响范围，不误判为无影响。
- CLI受影响查询按selector返回对应下游产物。

判断：与事实引用、审查基线和实际构建依赖分离的关系模型一致。

### 5.2 资产索引与跨工作线引用

`tests/test_n2d_assets.py`抽查：

- 查询受当前工作线限制；其他工作线资产不会因为别名相同而泄漏。
- 显式shared_with及规范Ref决定可见的共享引用；缺少范围、错误artifact_id、外部项目、歧义record_id和未核实selector均报告诊断。
- 查询与context读取不改写项目文件；资产变更按引用和selector追踪受影响变体。
- 未索引来源、格式损坏记录和嵌套代码围栏伪造的记录标记为异常，不误收为有效资产。
- P10综合案例验证已登记人物/场景/道具/变体/身份母版记录可通过项目索引解析；CHAR-8身份引用需匹配CHAR-4母版及身份ID，引用版本陈旧时拒绝编译。

判断：索引测试覆盖了项目隔离、共享授权、来源版本及身份引用等重要边界，未发现用文件名/别名代替规范引用的反向断言。

## 6. 旧核验器退役时必须保留的共享功能

对照`scripts/n2d.py`、`scripts/validate_skills.py`、`scripts/n2d_validation.py`及当前测试调用：

- 新版`n2d.py`调用`validate_configured`、`check_prompt_references`；它们继续使用`PROMPT_OUTPUTS`、`scoped_artifacts`和`dependency_checks`。
- `scripts/validate_skills.py`调用`skills_cli()`；它继续依赖`validate_skills`、`Report`、`save_report`及其所需的数据结构。
- `tests/test_n2d_scope.py`也直接测试`scoped_artifacts`与`dependency_checks`。
- 因此后续退役不能整文件删除`n2d_validation.py`，也不能把`PROMPT_OUTPUTS`、作用域依赖检查或技能仓库校验一并误删。应只移除旧`Validator`项目核验实现、旧项目`cli(mode, argv)`及确属旧实现专用的常量/方法；共享符号按实际调用保留或迁移到明确的新模块，并修复导入。

这一点是对G01第四批（01）报告中“旧常量/数据模型退役”表述的精确限定：不能将其解释为删除所有同文件常量和通用报告工具。

## 7. 模型容量问题的测试覆盖补充

另复核`tests/test_n2d_resources.py::test_registered_models_share_methods_and_differ_in_capacity`：

- 除`test_n2d_video.py`固定Seedance 2.5 15000字符和HappyWan 25000字符外，该测试还将HappyWan 45秒、各类型参考数量及总量作为正向能力边界。
- HappyWan对应登记的`evidence_url`与`verified_on`为空，资源说明仍标记未独立核验。
- 该测试只能证明编译器按登记数值运行，不能证明这些能力值真实有效。

该证据补充到既有`AUD-D5-005`与`AUD-D7-029`，不新增重复问题ID。后续测试应区分已核实能力与未核实的用户速览参数。

## 8. 本批问题判断与边界

- 未发现新版配置/初始化/范围/依赖图测试与当前用户规则直接相反的断言。
- 旧核验器测试仍在CI的矛盾由既有AUD-D4-016/D7-011/D7-012处理。
- 模型能力值被测试固化的问题由AUD-D5-005/D7-029处理。
- 本批静态审查，未运行测试/CI；没有修改技能、脚本、测试或真实作品。
- `AUD-D7-002`继续`needs_research`；剩余跨阶段测试、风格库测试、全部fixture和历史规则反向审查仍需继续。

**本批结论：** 新版配置、初始化、项目隔离、资产索引和依赖图测试抽样符合现行工作模型；旧核验器清理必须精确保留新版共享符号，模型能力测试必须以字段级证据为准。
