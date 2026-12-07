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
python scripts/n2d.py legacy --project ROOT --part production
```

init默认预演，明确授权后使用 --apply；增量启用使用 --extend --apply。输入为公共配置JSON，包含 schema_version、project_id、title、root（相对配置文件）、parts（已启用部分及state_path）、inputs。production需要script_ref（path、revision；外部只读路径须明确external_read_only）、scope、production_requirements及authorization。P10不依赖P9或前端JSON。P11–14检查指定工作线的已登记上游产物及版本依赖。P11可用 storyboard validate 检查显式场/节拍/镜/相位/实例/状态事件/面板引用结构，apply-events按事件顺序执行逐事件原子前态检查；未知状态不会被猜测，结构检查不替代专业审查。项目Markdown可登记为kind=storyboard并通过project query按工作线读取。P13声音源稿可登记为artifact kind=audio_editing_plan；其中voice_profile、utterance、sound_event、edit_link四类显式N2D-RECORD可通过project query按kind及可选ID读取，查询返回来源路径、artifact_id、revision和内容摘要；该查询仅提供记录索引，不代表声音专业审查或音频已生成。P12可用 video-check 检查生成段/时间轴/素材计划结构；附加 --config FILE --workline LINE 时，还会从项目索引解析P10资产与P11分镜/状态来源，核对项目/工作线、record_id、revision、镜/相位映射。compile video按N2D-P12-M05唯一七段式编译文字正文；编译结构通过仍标记semantic_status=NEEDS_REVIEW，不代表专业审查或真实媒体就绪。P12–P14任务与模块已登记；当前机械编译入口支持P12 video、P13 audio及P14 package文字汇编。P14 package消费显式source_catalog、baseline_refs、expected_targets与ordered_batches；每条artifact_ref须按scope/artifact_id/revision及可选record_id解析，跨工作线必须显式标记shared。执行正文仅从已核对来源派生传入，不构成第二事实源；缺正文或缺源解析会报告PARTIAL/ERROR，不推断媒体缺失。package仅生成独立文字执行稿及覆盖视图，semantic_status=NEEDS_REVIEW、acceptance_status=NOT_ACCEPTED，不代表专业审查或用户验收。P10图像提示词继续使用既有template/style-library入口；P11文字故事板及按需预演提示词继续使用storyboard/task/resource入口。当前项目以文字提示词和素材规划为交付目标，`compile image`（实际图像编译/生成）与`compile preview`（实际预演媒体编译/生成）明确不适用，不新增伪媒体编译器；这不影响P10/P11文字提示词设计及计划素材占位。screenplay专业检查暂未实现，返回UNVERIFIED。legacy为只读视图，支持 --manifest、--workline、--ownership（显式ID到工作线映射）；未确认归属不自动迁移。

统一入口输出JSON；0表示本次机械操作成功，1表示检查失败，2表示未决或无法完成。PARTIAL/UNVERIFIED不是通过；参数解析错误输出INVALID_ARGUMENTS JSON诊断；--help仍输出帮助文本。scope、input_versions及coverage按实际操作返回任务、资源、配置契约版本、剧本版本及检查覆盖计数；未登记版本不推测。当前任务定义已登记P0、P10、P11、P12、P13、P14任务；P11条件资源按复杂空间、动作复杂度和术法/VFX实际需求调用。P13声音记录可通过共享项目查询索引；compile audio已支持基于显式P12/P13引用生成文字声音提示词；compile package已支持基于P10–P13显式来源与目标映射生成P14文字交付视图。不得把机械结果当内容验收或自动推进依据。

## 旧布局兼容命令

以下命令及后续旧接口说明仅适用于历史项目清单结构，不作为新布局入口要求。

在技能仓库根目录执行：

```bash
# 技能开发侧：Frontmatter、相对 Markdown 引用、任务锚点重复
python scripts/validate_skills.py --repo .

# 阶段开始前：项目状态和上游 accepted 门禁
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
