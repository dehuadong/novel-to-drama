# 第八批审查：旧体系退役边界与CI测试隔离复核

- 批次：第八批
- 审查维度：D4锚点/资源装配与工具入口；D6职责/事实源与当前文档；D7测试有效性与CI边界
- 审查范围：新版CLI、旧布局CLI、混合校验模块、旧项目核验测试、当前CI发现规则、CI隔离策略测试、仓库根README
- 审查方式：源码调用链静态追踪、测试函数审查、真实路径构造检查、文档入口交叉核对
- 状态：`reviewed_static_partial`
- 未运行测试或CI；不声称测试执行通过/失败。
- 用户依据：新项目统一新版体系；不修复旧核验器、不保留双体系兼容；既有完成成果保留并可作为新版输入。

## 1. 核查结论

用户确认旧体系退役后，当前仓库并未完全落实这一决定。新版技能规范和`scripts/README.md`已标记旧布局工具退役，但旧CLI入口、旧测试断言和根README的旧工具推荐仍然存在；当前CI会发现并执行旧测试。

这不是要求修复旧核验器，而是确认“旧体系已退役”目前仍停留在部分文档声明，尚未完成旧入口/测试的隔离。

## 2. 证据链

### 2.1 旧CLI仍是可调用入口

- `scripts/n2d.py`第72—77行仍注册`legacy`子命令及旧项目参数。
- 第527—529行仍调用`n2d_validation.legacy_view`、`scoped_artifacts`、`dependency_checks`。
- `tests/test_n2d_cli.py::test_legacy_read_only`仍执行该旧子命令。
- `tests/test_n2d_cli.py::test_legacy_cli_entrypoints_remain_available`明确要求旧项目验证脚本保留可执行入口。

### 2.2 旧测试仍由当前CI执行

- `.github/workflows/validate.yml`运行`python -m unittest discover -s tests -v`，没有排除旧布局测试。
- `tests/test_n2d_validation.py`测试旧`Validator`、固定`00-project`项目清单、旧阶段门禁及历史P1附属文件要求。
- `tests/test_n2d_configured_validation.py::test_legacy_actual_records`调用`legacy_view`，并直接读取真实作品目录`projects/san-sui-ping-yao/00-project/artifact-manifest.json`。

### 2.3 新旧代码在同一模块混合，不能整文件删除

`scripts/n2d_validation.py`同时承载两类代码：

- 旧布局：`Validator`、`legacy_view`、旧项目`cli`路径。
- 新版继续使用：`validate_configured`、`check_prompt_references`及技能结构检查相关函数。

新版`scripts/n2d.py`第545行调用`validate_configured`，第570行调用`check_prompt_references`。因此，未来退役应按函数/调用路径拆分或移除旧部分，不能因为文件名或模块混合而删除整个`n2d_validation.py`。

### 2.4 CI隔离策略测试存在漏检

`tests/test_ci_scope_policy.py::test_developer_tests_do_not_read_real_project_directories`只匹配：
- `ROOT / "projects/`
- `ROOT / Path("projects/`

但`test_n2d_configured_validation.py`采用`Path(__file__).resolve().parents[1] / "projects/san-sui-ping-yao"`，绕过上述字面检查。故当前隔离测试不能证明测试集不读取真实项目目录。

### 2.5 根README仍推荐旧工具

`README.md`第38行仍写明`validate_project.py`和`validate_artifacts.py`是可按需手动运行的项目辅助工具，并指向核验命令说明。这与新项目唯一新版入口、旧工具不再受支持的决定不一致。

## 3. 问题登记

| 问题ID | 严重度 | 结论 |
|---|---|---|
| AUD-D4-016 | S1 | 旧CLI/旧测试仍在当前支持入口和CI执行链中，退役未落实 |
| AUD-D4-017 | S2 | 根README仍推荐旧项目核验工具 |
| AUD-D7-021 | S2 | CI隔离策略测试漏检真实项目路径访问 |

以上问题均指向停用旧入口、移除旧测试执行和修正文档，不得通过修复旧核验规则来关闭。

## 4. 未来退役实施边界（本批不执行）

1. 移除新版CLI的`legacy`子命令与旧项目读取调用。
2. 从当前测试发现集合中移除旧布局核验测试；旧源码可保留在明确的历史归档位置，或按用户批准删除。
3. 从新版测试中移除读取真实作品目录的legacy测试；新版配置测试只使用临时合成项目。
4. 在保留`validate_configured`、`check_prompt_references`等新版功能的前提下，拆清`n2d_validation.py`中的新旧函数边界。
5. 修正根README，不再把旧项目核验脚本描述为受支持工具。
6. 加强CI隔离策略测试，使其检查真实路径构造和测试数据来源，而非仅检查两种固定字符串。
7. 对退役后的新版CLI/配置校验/技能结构检查运行完整开发测试；创作项目本身仍不接入CI。

## 5. 未覆盖范围

- 未逐行审查全部34个测试文件的每一个断言分支。
- 未运行unittest或GitHub Actions。
- 未审查全部机械脚本的每个函数实现。
- 未作旧脚本物理删除决定。
- 未修改技能执行行为或项目成果。

**本批结论：** 旧体系的文档退役声明已建立，但代码入口、CI测试集合和根README尚未同步。先将这项差异纳入完整整改设计；本批不提前实施。
