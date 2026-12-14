# I11-08：P0—P4与共享项目基础测试断言语义审查（D7）

- Issue：[#467](https://github.com/dehuadong/novel-to-drama/issues/467)
- 审查基线：PR #466合并提交 `775c6d9ea9c7ede829be5a3912446f330a0291da`。
- 审查分支：`audit/i11-08-p0-p4-test-semantics`，从上述提交创建。
- 审查范围：`test_n2d_core.py`、`test_n2d_initialization.py`、`test_n2d_configured_validation.py`、`test_n2d_scope.py`及其直接被测实现/契约。
- 审查方式：逐测试函数、逐关键断言静态对照；不修改测试或执行实现。
- 状态：`reviewed_static_partial`。
- 测试运行：未运行。
- CI：未触发。
- 真实项目验证：未执行。

## 1. 总体结论

本批完整读取四个目标测试文件（共23个测试函数）、直接依赖的`n2d_core.py`、`n2d_validation.py`相关函数、`n2d_project.py`共享权限辅助逻辑，以及P0—P4阶段契约、P1/P2与P3/P4技能正文、阶段状态规范和既有D7审查证据。

主要结论：

1. 初始化测试对screenplay-only、production-only、两部分同时启用、增量启用、既有状态不覆盖、失败回滚和初始化锁的覆盖，与P0独立工作线及未启用部分不创建虚假状态的契约总体一致。
2. 核心配置测试对配置路径独立于文件名、项目根路径解析、路径越界/符号链接逃逸、外部剧本只读授权、剧本revision/UTF-8/非空校验、重复JSON键、非有限常量、源文件快照变更及状态路径冲突的断言，均有对应实现依据；未发现旧P1来源登记、冻结编辑版、附属档案或旧`00-project`门槛被这四个测试重新固化。
3. 配置式阶段核验测试正确允许production单独启用、不要求P9或screenplay前端，并通过P10—P14上游产物状态、版本、依赖及工作线检查；测试断言的`PASS`是单项结构/引用检查结果，不是阶段内容验收或用户验收。
4. `test_n2d_scope.py`只验证同线、shared owner、其他工作线排除和未知owner四种结果；未验证显式跨线共享授权的正向/负向组合，存在确定的测试覆盖缺口。
5. `validate_configured()`对`scope`、`production_requirements`、`authorization`采用一般truthiness判定；非空字符串`"false"`也会得到PASS。当前四个测试只提供真值，不覆盖错误类型或false-like字符串。由于配置契约尚未在本批直接读取到这三个字段的正式类型schema，本项登记为probable而非confirmed。

既有`AUD-D7-002`继续`needs_research`。本批完成四个目标测试文件的函数级审查，但不等于31个Python测试文件及全部测试断言的全量审查。

## 2. 当前有效契约基线

### 2.1 P0初始化与工作线

`workflow-anchors.md`的P0定义要求输出实际公共配置路径、已启用部分的最小业务状态及当前入口；退出时根目录、输入、范围与路线明确，已有成果不覆盖，未启用部分不得创建虚假状态。第一部分screenplay（P1—P9）与第二部分production（P10—P14）可独立启用或串接；production入口不要求P9 accepted或第一部分管理文件。未启用部分不创建空目录、空台账或虚假状态。

因此，初始化测试中对screenplay-only不创建production目录、production-only不创建screenplay目录或旧`00-project`目录的断言属于有效边界，不是过时布局门槛。

### 2.2 P1—P4内容验收边界

- P1唯一核心交付是完整、忠实、可读的原著工作正文；不要求来源登记、来源索引、影像页码或版本谱系。P1必须经过实际正文阅读审查和用户验收才可accepted。
- P2以P1已验收正文为主要阅读依据，研究全书结构、人物关系、世界观与文本特色；不要求另建来源登记/文献著录数据库。
- P3识别故事单元、边界与关联；边界不确定时保留候选，不强行拆分或合并。
- P4以P3已确认或明确允许建档的故事索引为输入，建立独立故事档案，完整还原事件链并区分原著事实、版本差异、推断与留白。
- 当前四个目标测试中没有P1来源登记、冻结编辑版、附属文档或旧P1任务范围的断言；历史AUD-D7-011/AUD-D7-012针对的`test_n2d_validation.py`旧Validator测试不在本批目标范围，继续按既有问题登记跟踪，不在此重复扩大。

### 2.3 结构核验与内容验收

`phase-validation-spec.md`明确：项目辅助核验通过不等于内容正确，也不自动等于阶段accepted；只有完成内容审查及必要用户确认才可accepted。项目辅助核验只有实际运行时才记录，且不是CI门禁。P1内容审查不能由文件数、脚本或CI替代。

`validate_configured()`返回逐项checks，不返回阶段accepted状态，也不写回阶段状态。目标测试仅断言这些checks的状态和输入范围，不应解释为P1—P4内容验收或用户验收。

## 3. 测试函数—断言—规则来源矩阵

| 测试文件/函数 | 关键断言实际检查 | 规则/实现依据 | 语义判断 |
|---|---|---|---|
| `test_n2d_core.py::test_explicit_chinese_path_and_part` | 自定义配置文件、中文项目根及state_path可解析；只允许选择实际启用的production部分 | `n2d_core.py::load_config/validate_config/select_part`；P0实际配置路径和已启用部分 | 正确；不依赖固定配置文件名 |
| `::test_escape` | `../outside`及指向根目录外部的符号链接均拒绝 | `inside()`路径解析和根目录包含检查 | 正确；但仅覆盖单层相对逃逸和单个目录符号链接 |
| `::test_config_filename_change_preserves_project_identity` | 配置文件改名后project_id、项目根及状态路径不变 | 配置显式路径与project_id分离 | 正确；没有把文件名当作项目身份 |
| `::test_external_script` | 外部剧本默认拒绝；显式`external_read_only=True`后可读取，原文未被修改 | `script_path()`外部输入授权规则；项目实际剧本可作为只读输入 | 正确；测试只证明读取路径，不证明其他调用方不会写入该文件 |
| `::test_script_revision_and_content_validation` | revision必须为非空字符串；UTF-8解码失败与空白正文分别拒绝；摘要等于原始字节SHA-256 | `script_path()/read_script()` | 正确；缺少path不存在、目录路径、空path及external_read_only非bool值专项负例 |
| `::test_state_collision` | 两个启用部分不能共用同一状态文件路径 | `validate_config()`状态路径唯一性 | 正确；没有覆盖state_path与配置文件路径碰撞的专门测试 |
| `::test_missing_config` | 缺失配置文件转为ConfigError | `read_json()/load_config()`异常封装 | 正确；未断言错误码INVALID_JSON |
| `::test_read_json_rejects_duplicate_keys` | JSON重复键拒绝并返回DUPLICATE_JSON_KEY | `_strict_object()` | 正确 |
| `::test_read_json_rejects_non_finite_constants` | NaN拒绝并返回INVALID_JSON_CONSTANT | `_reject_constant()` | 正确；Infinity/-Infinity走相同解析回调但未逐项测试 |
| `::test_project_source_snapshot_detects_concurrent_change` | 捕获文件摘要后内容改变，guard复核抛PROJECT_SOURCE_CHANGED_DURING_COMPILE | `verify_source_guards()` | 断言正确；名称中的“concurrent”略强，测试实际是顺序模拟快照后变更，并非并发线程/进程竞态 |
| `::test_project_source_snapshot_detects_deleted_source` | 捕获摘要后源文件删除，复核失败 | `verify_source_guards()` | 正确 |
| `::test_boolean_schema_version_is_not_integer_one` | JSON布尔true不能因Python中bool是int子类而被当作schema_version=1 | `validate_config()`显式bool排除 | 正确；缺少其他错误版本值和类型边界矩阵 |
| `test_n2d_initialization.py::test_dry_run_and_screenplay_only` | dry-run不写入；apply后只创建screenplay状态；不创建production目录；重复非extend初始化拒绝 | `initialize/_initialize`；P0独立启用和不创建未启用部分 | 正确；未验证dry-run返回的state_paths/added_parts计划细节 |
| `::test_production_only` | 只启用production时不创建screenplay或旧00-project目录；外部剧本内容保持不变 | P0第二部分独立入口，不要求P9/第一部分管理文件 | 正确；不属于旧00-project强制要求，反而明确验证新版不依赖该目录 |
| `::test_both` | 同时启用两部分后配置保留两个part | P0允许两部分串接/同时启用 | 基本正确；只检查配置parts集合，未断言两个状态文件、路径或初始化内容完整 |
| `::test_extend` | 既有screenplay状态字节不变，增量启用production并创建新状态 | P0续作复用配置、增量启用；`_initialize(extend=True)` | 正确但断言偏窄；未验证旧状态内部内容、既有inputs及project identity在扩展后仍完全一致 |
| `::test_no_overwrite` | 目标状态文件已存在时拒绝初始化，不覆盖其内容，也不写配置 | P0已有成果不覆盖 | 正确 |
| `::test_rollback` | 写入状态期间json.dump失败后清除已创建目录/文件 | `_initialize()`异常回滚逻辑 | 正确；仅覆盖json.dump失败，不覆盖临时文件写入、os.replace及回滚本身失败 |
| `::test_concurrent_writer_lock` | 已存在初始化锁时dry-run仍可计划；apply被INITIALIZATION_LOCKED拒绝且不创建项目根 | `initialize()`写锁 | 正确；测试模拟残留锁，不是真正并发写入竞态 |
| `::test_extension_missing_existing_state` | extend时既有状态缺失，拒绝扩展且旧配置字节不变、新part不创建 | `_initialize()`校验既有状态完整性及失败前置检查 | 正确 |
| `test_n2d_configured_validation.py::test_production_without_frontend` | production-only项目P10检查全部PASS且不要求00-project；P11缺少上游依赖时至少出现FAIL | `validate_configured()`；P10—P14不要求P9/前端工作线 | 正确；PASS仅为单项配置/结构检查，非内容验收；未验证返回checks不改变phase状态 |
| `::test_complete_production_upstream_without_p9` | P10—P13已登记accepted、版本匹配且文件非空时P14 checks全PASS；缺少结构化依赖版本时UNVERIFIED；版本错误时FAIL | `validate_configured()/scoped_artifacts()/dependency_checks()`；生产工作线内部依赖及登记契约 | 正确；没有P9前置门禁；“accepted”来自测试构造的输入记录，不是测试自行完成内容审查 |
| `test_n2d_scope.py::test_explicit_scope_and_dependencies` | 当前工作线纳入shared/current记录、排除other记录、owner缺失记unresolved；依赖状态按PASS/FAIL/UNVERIFIED分类 | `scoped_artifacts()/dependency_checks()`；项目范围与依赖可见性 | 局部正确；只覆盖跨线拒绝/未解析路径，未覆盖显式共享授权的完整正反例（AUD-D7-034） |

## 4. 已确认与待核实发现

### AUD-D7-034：跨工作线共享授权缺少正反向测试（confirmed / S2）

**证据：**
- 目标测试`tests/test_n2d_scope.py::ScopeTests.test_explicit_scope_and_dependencies`只构造一个`shared` owner记录、一个`other` owner记录和一个owner缺失记录。
- 断言验证`other`记录被排除、其依赖失败；owner缺失依赖为UNVERIFIED。
- 当前`scripts/n2d_validation.py::scoped_artifacts()`依据owner、`shared_with(record)`选择记录；`dependency_checks()`对跨工作线依赖同时检查`dep.shared is True`、目标记录存在及源owner包含于目标`shared_with`授权。
- `phase-validation-spec.md`明确要求跨工作线文件所有方通过`shared_with`授权；引用方还必须在构建引用上声明`shared=true`，仅可见不等于允许依赖。

**缺口：** 当前单个scope测试未构造一个获得明确授权且引用方显式声明shared的有效跨线依赖，也未构造“缺少shared标志”“目标未授权源工作线”两种拒绝情形。现有测试即使共享授权校验被删除或放宽，也可能继续通过，因此不能证明关键授权契约被测试守住。

**影响：** 跨工作线引用授权回归可能逃过测试；错误共享或合法共享被拒绝都缺少对应保护。

**建议归属：** D7测试覆盖整改；补充同线、显式授权跨线成功、缺少引用shared标志失败、目标未授权失败、仅可见未授权不传播等最小矩阵。当前批次不修改测试。

### AUD-D7-033：配置授权/范围字段的truthiness判定缺少类型边界测试（probable / S2）

**证据：**
- `scripts/n2d_validation.py::validate_configured()`将`scope`、`production_requirements`、`authorization`三个输入字段统一用Python truthiness判断：值为真即PASS，否则UNVERIFIED。
- `tests/test_n2d_configured_validation.py::test_production_without_frontend`和`test_complete_production_upstream_without_p9`只构造正常非空值及`authorization=True`，未覆盖false、空值、字符串`"false"`、错误类型或缺少明确授权。
- Python中非空字符串`"false"`为真，因此当前实现会将其判为PASS。

**判断边界：** 当前已读取的P0—P4及阶段核验契约明确授权是用户决定，不得从文件存在推断；但本批未发现这三个字段的正式JSON Schema或明确类型契约，无法直接证明所有非空字符串均为非法授权表示。因此先登记probable，不宣称已确认schema违规。

**影响：** 若配置消费者把该PASS当作授权已确认，false-like字符串可能造成误判；至少缺少能防止该风险的测试断言。

**建议归属：** 先由配置契约明确三个字段的数据类型与有效值，再补充类型/false-like负例；如确认authorization必须是布尔true，测试应验证`"false"`、`1`、`[]`均不能PASS。当前批次不修改实现或测试。

## 5. 未登记为问题的观察

1. `test_project_source_snapshot_detects_concurrent_change`的名称将顺序模拟描述为concurrent；其实际断言正确覆盖“编译前快照后源文件被修改”的检测，不应因命名轻微过强而创建独立问题。若后续编辑测试名称，可改为snapshot-change语义。
2. `test_both`、`test_extend`、`test_rollback`和`test_escape`存在可进一步扩充的边界矩阵，但本批未发现现有断言与有效契约相反；除已登记的共享授权缺口外，不把所有未穷举输入都机械升级为问题。
3. `test_production_without_frontend`中的P10 checks全PASS只验证返回的checks，不验证或声称内容审查通过。当前`validate_configured()`不写回阶段状态，故该断言没有把技术核验等同于用户验收。
4. P1—P4的内容质量（正文完整、研究深度、故事边界与事件链质量）不能由这四个共享基础测试证明；阶段规范明确要求内容审查与用户验收。不能把这些测试的PASS作为P1—P4内容验收。
5. AUD-D7-011/AUD-D7-012针对旧`test_n2d_validation.py`中的旧Validator规则，不在本批四个目标文件内；继续保持confirmed，不在本批重复登记或宣称已修复。

## 6. AUD-D7-002与历史问题状态

- `AUD-D7-002`：继续`needs_research / S1`。本批逐项审查23个测试函数，但整个测试集的全量断言语义审查尚未完成。
- `AUD-D7-011`：保持`confirmed / S1`；旧Validator测试P1来源登记等历史门槛不属于本批文件。
- `AUD-D7-012`：保持`confirmed / S2`；旧Validator阶段门禁不属于本批文件。
- `AUD-D7-029`：保持`confirmed / S1`；本批未检查或整改视频模型容量相关测试。
- 新增`AUD-D7-033`（probable / S2）及`AUD-D7-034`（confirmed / S2）。

## 7. 覆盖与限制

**完成：**
- 四个目标测试文件全文及23个测试函数的静态逐项审查；
- `n2d_core.py`完整读取；
- `n2d_validation.py`中`validate_configured`、`scoped_artifacts`、`dependency_checks`及直接调用逻辑读取；
- `n2d_project.py`共享权限辅助函数定位；
- P0—P4阶段映射、初始化/独立工作线、P1正文、P2研究、P3/P4故事档案、阶段状态与内容验收边界核对；
- 既有G01 D7报告01及问题登记对应问题复核。

**未执行：**
- 未运行这四个测试或完整unittest测试集；
- 未运行CLI、项目辅助核验、CI或GitHub Actions；
- 未构造真实项目进行初始化/增量启用/共享权限恢复演练；
- 未审查本批以外的测试文件、fixtures或P5—P14测试；
- 未进行真实作品内容验收。

因此结论为`reviewed_static_partial`。测试语义审查不等于运行通过；本报告也不宣称P0—P4专业内容质量已验收。

## 8. 最终结论

本批四个目标文件的现有主要断言总体与当前P0工作线、配置、初始化及结构核验契约一致，未发现旧P1来源登记或旧项目清单门槛重新混入。确认一项跨工作线共享授权的测试覆盖缺口（AUD-D7-034），另有一项授权/范围字段truthiness语义待schema证据确认（AUD-D7-033）。

AUD-D7-002继续needs_research。仅提交本审查报告、问题登记与索引；不修改技能执行行为、实现、测试、fixture、schema或作品。

**本批状态：** `reviewed_static_partial`。
