# 技能目录位置解耦设计

关联工单：[Issue #558](https://github.com/dehuadong/novel-to-drama/issues/558)

## 1. 问题定义

当前仓库的实际安装目录是 .agents/skills/，但这一事实被误写成运行时协议。至少存在三种不同路径语义：

1. **仓库根目录**：项目配置、项目状态及作品文件等路径的基准。
2. **技能根目录**：某个规范技能 ID 对应的目录，包含 SKILL.md、references/ 和 scripts/。
3. **技能集合目录（SKILLS_DIR）**：多个同级技能根目录的父目录。

三者不能互相替代。技能 ID 是逻辑身份；.agents/skills 只是当前仓库的物理安装布局。

## 2. 目标与非目标

### 目标

- 当前技能能从自身运行脚本位置确定技能根目录。
- 以规范 skill ID 在同一技能集合目录中发现兄弟技能。
- 注册表资源路径按 skill ID 解析，不绑定仓库物理目录名。
- 仓库根目录独立定位，项目配置/状态仍按项目根语义解析。
- 文档示例使用 <SKILLS_DIR>，明确它是需替换的占位符。
- 检查器和测试支持非默认技能目录布局。

### 非目标

- 不迁移当前 .agents/skills 目录。
- 不改变 drama-director 与 storyboard-director 的平行独立关系。
- 不改变 P0—P14 的专业规则、任务语义、状态 Schema 或作品文件。
- 不重写历史审计/研究记录中的历史路径证据。
- 不借机重构与技能目录定位无关的机械模块。

## 3. 统一路径模型

定义以下解析概念：

| 概念 | 语义 | 解析方式 |
|---|---|---|
| SKILL_ROOT | 当前技能自身根目录 | 从当前脚本的真实文件位置向上定位，并校验 SKILL.md frontmatter 的 name |
| SKILLS_DIR | 当前技能及其兄弟技能的集合目录 | SKILL_ROOT.parent；跨技能模块只在此目录下按 skill ID 定位 |
| REPOSITORY_ROOT | 仓库根目录 | 从技能安装位置向上独立发现仓库标记；必要时允许显式配置，不从 SKILLS_DIR 名称反推 |

运行时不得通过字符串拼接 .agents/skills/<id> 构造技能路径。所有解析出的技能目录必须校验：
- 目录存在且包含 SKILL.md；
- frontmatter 的规范 name 与请求的 skill ID 完全一致；
- 解析后的路径位于 SKILLS_DIR 内；
- 缺失、重复/歧义或越界时明确失败，不回退到固定目录。

### 3.1 当前技能定位

production_runtime.py 位于 <SKILLS_DIR>/storyboard-director/scripts/。当前技能根可由脚本文件的父级结构定位，而不是由仓库根目录加固定字符串定位。定位后校验技能 ID 为 storyboard-director。

production_resources.py 的注册表位置应由当前技能根解析为 SKILL_ROOT/references/resource-registry.json，不再维护 REGISTRY = ".agents/skills/storyboard-director/references"。

### 3.2 跨技能模块定位

_REGISTERED_MODULES 继续使用明确的 (skill_id, filename) 注册，不改变模块白名单与加载顺序。物理定位改为：

    SKILLS_DIR / skill_id / scripts / filename

定位后校验技能身份、目录 containment 和目标文件存在性。不得扫描全仓库搜索同名脚本，也不得从工作目录推断技能目录。

### 3.3 仓库根目录

项目配置、状态及作品路径继续以仓库/项目根为基准；它们不应因技能目录迁移而被解释为相对 SKILL_ROOT。

优先从当前技能位置向上寻找明确仓库标记（Git worktree 的 .git 文件或目录）；若技能包脱离仓库安装，必须通过明确配置提供项目根，不能静默把技能目录当作仓库根。具体配置名和优先级在实施前以现有 CLI/config 契约核对后确定。

## 4. 资源注册表路径协议

现有 resource-registry.json 的 path 值把 .agents/skills/<skill-id>/... 作为路径前缀，造成注册表内容与安装布局耦合。

建议将其规范为逻辑技能引用：

    <skill-id>/references/<filename>

解析过程：
1. 将首段解析为规范 skill ID；
2. 在已发现的 SKILLS_DIR 下定位该技能根；
3. 将剩余路径解析到该技能根内；
4. 执行 containment 校验后读取文件；
5. 原有资源 ID、anchor、dependencies、condition、include_nested_anchors 等字段保持不变。

迁移时只转换注册表中符合已知 .agents/skills/<skill-id>/... 模式的 path 字段；其他路径必须先盘点并分类，不能用全局文本替换。对当前技能自身的资源也使用同一协议，避免两套解析语义。

若研究发现现有注册表还包含非技能资源路径，则为其定义明确、独立的仓库相对路径语法；不得猜测或混合解析。

## 5. 文档与命令示例

所有面向使用者的技能脚本示例统一写为：

    # 将 <SKILLS_DIR> 替换为实际技能集合目录
    python "<SKILLS_DIR>/storyboard-director/scripts/production.py" compile package --input package.json --config production-project.json --workline <实际工作线> --output delivery.json

说明：
- <SKILLS_DIR> 是文档占位符，不是字面路径、环境变量名或 Python 常量。
- 调用者需按技能实际安装位置替换；若使用 PowerShell/CMD，路径整体加引号。
- 技能 ID 保持稳定，只有安装目录变化。
- README/AGENTS 中关于技能发现的规范不得把当前仓库布局提升为唯一合法布局。
- 仓库内 Markdown 链接若用于导航当前已提交文件，可继续使用真实相对链接；它们不是运行时路径协议。

## 6. 检查器设计

根级技能检查器应接受显式 --skills-dir 参数，并提供当前仓库默认值以保持 CI 现状。涉及仓库相对目标文件的检查另行接收/发现 repository root，不能把 skills dir 当作 repo root。

跨技能引用检查：
- 从给定 SKILLS_DIR 枚举一级技能目录并读取 frontmatter ID；
- 逻辑引用按 skill ID 解析；
- 不再通过拼接 .agents/skills/<id>/... 检查目标；
- 历史材料的路径扫描与现行可执行资源解析分开，避免误把审计证据当作运行时依赖。

## 7. 测试设计

测试必须构造至少两种物理布局，使用同一组技能内容和资源数据：

- 默认布局：.agents/skills/
- 自定义布局：临时目录下的 skills/（或其他非固定目录名）

核心测试矩阵：

| 测试对象 | 默认布局 | 自定义布局 |
|---|---:|---:|
| 当前技能根与注册表定位 | ✓ | ✓ |
| 兄弟技能 ID 解析 | ✓ | ✓ |
| 白名单模块加载及模块身份冲突 | ✓ | ✓ |
| resource/task/index 资源读取 | ✓ | ✓ |
| 跨技能资源、anchor 与依赖顺序 | ✓ | ✓ |
| CLI 入口与配置根分离 | ✓ | ✓ |
| 路径穿越、缺失 ID、身份不匹配 | ✓ | ✓ |
| 两总控互不加载对方总控运行时 | ✓ | ✓ |

自定义布局测试应真正从复制/构造后的技能目录运行代码，而不是只对字符串做断言。测试还需验证默认布局与自定义布局解析出的资源内容/顺序一致。

## 8. 实施顺序

1. 盘点所有现行运行时路径消费者、注册表 path 值类型、检查器入口及文档命令示例。
2. 固化路径解析 API：当前技能根、技能集合目录、仓库根、按 skill ID 解析技能/资源。
3. 改造 storyboard-director runtime 与 resources resolver，先建立自定义布局测试。
4. 迁移资源注册表路径语法，并同步校验器及相关测试。
5. 更新 CLI 文档、README、AGENTS 与开发脚本说明。
6. 扩展根级检查器参数与默认 CI 验证。
7. 运行定向测试、完整相关测试、静态残留扫描；检查 diff 确保无专业规则/项目文件变化。

每一步只在当前 Issue 范围内实施；如发现其他总控运行时或阶段技能存在同类硬编码，先判断是否是本路径协议的必要依赖，不以“全仓库替换”扩大任务。

## 9. 验收门槛

除 Issue #558 中全部验收项外，特别要求：
- 自定义目录测试必须执行真实 Python 模块加载及资源读取；
- 默认目录和自定义目录得到等价的资源内容、锚点截取和依赖顺序；
- 任何跨技能路径都由 skill ID 解析，不允许从工作目录或固定 .agents/skills 回退；
- 仓库根、技能根、技能集合目录的路径语义有单独测试；
- 文档中的 <SKILLS_DIR> 仅作为占位符，不出现可误执行的虚构命令。
