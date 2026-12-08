# N2D Python 核验工具

仅使用 Python 标准库，要求 Python 3.10+，无需安装第三方依赖。

## 新布局：统一入口

以下命令从技能仓库根目录运行，FILE、ROOT、INPUT均替换为实际路径，不规定配置文件名或目录名。

```bash
python scripts/n2d.py init --config FILE --root ROOT --input INPUT
python scripts/n2d.py init --config FILE --root ROOT --input INPUT --apply
python scripts/n2d.py config --config FILE --part production
python scripts/n2d.py task N2D-P0-T01
python scripts/n2d.py task N2D-P11-T01
python scripts/n2d.py task N2D-P11-T03 --context CONTEXT_JSON
python scripts/n2d.py resource p0-entry
python scripts/n2d.py storyboard validate --input STORYBOARD_JSON
python scripts/n2d.py storyboard apply-events --input STATE_EVENTS_JSON
python scripts/n2d.py project query --config FILE --workline LINE --kind storyboard --id STORYBOARD_ID
python scripts/n2d.py project query --config FILE --workline LINE --kind sound_event --id SOUND_EVENT_ID
python scripts/n2d.py compile package --input PACKAGE_JSON --config FILE --workline LINE
python scripts/n2d.py check --config FILE --part production --phase P10
python scripts/n2d.py check --config FILE --part production --phase P11 --workline LINE
```

当前统一文字编译入口支持 `compile image|preview|video|audio|package`。image复用九个锁定资产模板；preview按已确认面板映射逐页装配。既有template、storyboard及style-library入口保留。实际媒体生成不适用。

统一入口输出JSON；0表示本次机械操作成功，1表示检查失败，2表示未决或无法完成。PARTIAL/UNVERIFIED不是通过；参数解析错误输出INVALID_ARGUMENTS JSON诊断；--help仍输出帮助文本。scope、input_versions及coverage按实际操作返回任务、资源、配置契约版本、剧本版本及检查覆盖计数；未登记版本不推测。当前任务定义已登记P0、P10、P11、P12、P13、P14任务；P11条件资源按复杂空间、动作复杂度和术法/VFX实际需求调用。P13声音记录可通过共享项目查询索引；compile audio已支持基于显式P12/P13引用生成文字声音提示词；compile package已支持基于P10–P13显式来源与目标映射生成P14文字交付视图。不得把机械结果当内容验收或自动推进依据。

## 已退役的旧布局工具（历史留存，不受支持）

以下旧命令仅为历史代码和历史项目结构留档，不属于当前工作流，不得用于新项目、既有项目续作、阶段验收或CI门禁。旧命令不提供兼容保证，不修复其任务范围、上游依赖或验收规则。既有作品的剧本、人物、场景、分镜、提示词及其他已完成资源继续保留，后续工作直接按新版配置和对应专项技能接续；不要求迁移重建，也不要求用旧工具重新验收。

以下命令只用于识别历史工具，不应执行：

历史命令记录（不再作为受支持入口）：

```bash
# 技能开发检查仍属于当前工具链；不属于旧项目核验器
python scripts/validate_skills.py --repo .

# 以下项目级命令已退役，仅保留历史记录：
python scripts/validate_project.py --project /path/to/project --phase P4 --checkpoint entry

# 阶段交付：阶段任务锚点覆盖、任务状态和证据登记
python scripts/validate_project.py --project /path/to/project --phase P4 --checkpoint delivery

# 产物深度检查：文件、阶段标记、来源引用、依赖及版本
python scripts/validate_artifacts.py --project /path/to/project --phase P4

# P0—P14 全阶段核验
python scripts/validate_project.py --project /path/to/project
python scripts/validate_artifacts.py --project /path/to/project
```

`--phase` 可指定 `P0` 至 `P14`。省略时检查全部阶段。未指定阶段时检查项目全局状态，正式交付仍应显式指定阶段。项目报告默认写入 `<project>/.n2d/reports/`；技能核验报告默认写入 `<repo>/.n2d-skill-reports/`。可用 `--report-dir` 覆盖。

## 退出码

- `0`：没有错误级失败；仍可能有警告。
- `1`：存在错误级失败。
- `2`：参数、项目目录或报告输出不可用，无法完成核验。

## 当前检查范围

- 项目清单必需字段、契约版本和相对路径安全（拒绝绝对路径、目录穿越及越出项目根目录的符号链接）。
- `workflow-state.md` 与 `project-manifest.json` 阶段状态同步（若保留状态镜像）。
- 阶段状态、自动核验状态、内容审查状态及 accepted 验收凭据。
- 阶段入口所需的上游产物类型和 accepted 状态门禁；P2 使用已冻结的正式定本。
- P1 按文本包核验正文覆盖、非空、索引、章节顺序及合订本一致性；不要求逐文件重复登记或独立来源登记。
- 上游阶段 accepted 门禁；P5 不得依赖未验收的 P4 故事档案。
- 阶段任务锚点覆盖、唯一性、完成状态和证据登记。
- 产物 ID、必需字段、文件存在、阶段标记路径一致。
- 来源 ID、产物依赖 ID 和依赖版本引用。
- 技能 frontmatter、Markdown 相对引用和技能内任务锚点重复。

## 检查点

- `entry`：开始阶段前运行，检查上游阶段和对应登记产物是否 accepted，不要求本阶段任务已完成。
- `delivery`：阶段交付时运行（默认），要求本阶段任务完成或逐项说明不适用。

P10—P14 增加已验收输入、核心交付类型、非空文件、上游版本依赖及任务完成检查；不检查生成效果。核心产物类型依次为 `visual_asset_prompt_library`、`storyboard`、`shot_prompt_library`、`audio_editing_plan`、`production_prompt_package`。同一检查点及模式报告原位覆盖。

## 边界

脚本不判断原文解释、故事边界是否合理、人物动机是否准确、事件链是否完整或改编是否优秀。任务日志和阶段状态是执行记录，不是内容真实性证明。阶段必须另行完成专项内容审查及必要的用户验收。

### 初始化异常保护
同一实际配置路径的写入使用系统临时目录中的独占锁；预演不加锁、不写文件。INITIALIZATION_LOCKED 返回锁路径，可能为正在执行或异常中断的初始化。确认无活动写入者后，人工核对配置及状态文件是否完整，再清理残留锁；不得自动删除已有产物或强行覆盖。普通异常回滚本次创建文件；进程强制终止、断电及不同主机并发不保证自动恢复。增量启用先核对既有状态身份及可读性。


P14项目索引解析（I06-02D）：`compile package --input PACKAGE_JSON --config PROJECT_CONFIG --workline WORKLINE`会读取已登记的生产阶段结构记录及配置指定剧本，校验Ref、JSON Pointer selector、版本摘要和跨工作线共享授权。未登记内容保持未索引诊断；不会自动从自由文本猜测资产或分镜关系。

P14 package的每条artifact_ref须填写`covers_target_ids`，逐项映射到所属batch的目标；未映射目标不计入覆盖。明确`not_applicable`的目标独立统计，不强制创建媒体或提示词。

P12跨阶段编译：`python scripts/n2d.py compile video --input SEGMENT.json --config PROJECT.json --workline LINE`会复用项目索引及既有P12来源验证器，核对P11故事板边界、P10资产引用和P12参考计划。未提供项目参数时保留原独立编译行为；该检查不等同于语义审查或实际媒体验收。

P13项目索引编译：`python scripts/n2d.py compile audio --input AUDIO_REQUEST.json --config PROJECT.json --workline LINE`读取已登记的P13声音记录，并校验P12生成段对P13声音方案的显式引用；不修改声音事实源，不执行实际音频制作。

P14安全汇编：项目配置模式的package编译在输出前复核项目状态、已索引源及剧本SHA256；不得覆盖项目源。not_provided、not_applicable、unindexed source与execution text unavailable分别报告，不混为同一种缺失。

P14项目索引汇编：`input_versions.resolved`只列交付批次实际引用并唯一解析的来源，不把未消费的索引目录记录记为实际输入。I06端到端验收使用合成项目和真实CLI子进程，不读取或修改真实作品。


统一编译示例：`python scripts/n2d.py compile image --input FILE`；`python scripts/n2d.py compile preview --input FILE`。项目模式显式传入 `--config CONFIG --workline LINE`；预演非规则布局可按正式模板人工装配。文字编译成功不代表专业验收。

### project affected 局部影响（ME05-E-T14/T15）
变化输入可附加 `selector: {"kind":"field","path":["appearance","face"]}`；构建引用的 Ref.selector 使用同一结构。仅明确不相交的字段路径可排除直接构建边；父子路径、缺失或未知选择器保守纳入。选择器由调用者声明，不代表已核实实际差异；传递构建边仍保守传播，不自动重编或撤销验收。旧输入不变。

### 编译资源版本（ME05-E-T16）
`compile image` 可指定 `template_sha256`（锁定模板正文摘要）；图像、预演、视频、声音编译可声明 `style_ref: {"id":"01","version":"实际卡版本","sha256":"可选内容摘要"}`。风格摘要按完整卡 JSON 的 UTF-8、键排序、紧凑分隔符计算。版本不符拒绝编译；JSON 输出的 `input_versions.resources` 记录解析身份。未声明风格不推断，声明身份不证明专业参数已正确使用。当前编译入口不提供旧接口兼容；不自动迁移或撤销既有历史成果，纯文本输出不包含管理封套。
