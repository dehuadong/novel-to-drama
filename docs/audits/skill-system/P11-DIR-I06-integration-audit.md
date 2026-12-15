# DIR-I06 集成审计（#578）

基线：553ab53cad116fc9a007fb22a1085c6d702a95ca。范围：DIR 十项方法、三任务、直接协调与资源接线、现有测试。依据七维审计框架及前序研究；本报告不等于真实 Harness 验收。

## D1 方法审查

| 模块 | 正文判据与边界 | 静态结论 |
|---|---|---|
| M01 script-interpretation | 原文定位、命题、行动因果、反证；不新增剧情 | 有方法及判据 |
| M02 narrative-perspective | 叙述来源、聚焦、观察位置分离；知识归属 | 有方法及判据 |
| M03 audience-information-and-suspense | 知识命题、证据、揭示与公平性 | 有方法及判据 |
| M04 dramatic-action-and-beats | 目标障碍策略及实质变化；节拍非镜头 | 有方法及判据 |
| M05 audience-emotion-and-tension | 观众关切、代价、张力传播；非人物情绪或分数 | 有方法及判据 |
| M06 narrative-time-and-space | 故事时序、呈现、观众理解；非技术时码或坐标 | 有方法及判据 |
| M07 visual-narrative-and-rhetoric | 既有载体、变奏、回收、字面事实 | 有方法及判据 |
| M08 genre-and-medium-strategy | 委托、类型承诺、媒介尺度；不强制钩子 | 有方法及判据 |
| M09 vo-os-narrative-information | 声部、知情、时刻、可听性；非混音 | 有方法及判据 |
| M10 narrative-review-and-cases | 顺读反读、首因、责任、原判据复验 | 有方法及判据 |

方法正文存在适用条件、操作步骤和判断依据；不据此宣称实际模型判断正确。

## D2—D7

| 维度 | 可复核位置与结论 |
|---|---|
| D2 | task-definitions.json: N2D-P11-T01 必需 DIR-T01 锚点，T05 条件 DIR-T03 锚点；三个 DIR 任务 dependencies=[]。协调锚点不等于完整专业装配。 |
| D3 | director-narrative-design/SKILL.md 专业资源与必读条件；按问题对象分流，七包保持职责。自然语言实际路由未实测。 |
| D4 | task-definitions.json 三个 DIR 定义 version 2，核心资源 M01/M10/模板/两契约齐备；但固定伴随资源存在缺项，见 F01。 |
| D5 | output-templates-and-artifact-mapping.md §§1、2、8、11、12；只读证据自检与正式完成契约不一致，见 F02。 |
| D6 | 同模板 §§2、9、10：同一 storyboard Markdown、现有稳定 ID、P10 静态/P11 动态/P12 技术时间/P13 声音责任分离。独立只读证据持久化仍有前序缺口 F03。 |
| D7 | tests/test_p11_specialist_integration.py::test_dir_all_three_tasks_load_exact_core_and_condition_closure 明确预期 M02/M03 互读、M05/M04、M09/M02/M03；其余方法案例/路由断言不执行模型。tests/test_production_runtime.py 三任务生命周期测试使用预登记证据 fixture，不证明索引。人工矩阵 tests/fixtures/p11-dir-i05-manual-harness-cases.md 未执行。 |

## 问题清单

| ID | 严重性 | 证据/影响 | 责任与复验 |
|---|---|---|---|
| DIR-I06-F01 | 高，待核实实际装配 | 三个 DIR task-definitions.json 的显式 conditional_resources 缺 audience_information→M02、audience_tension→M04、vo_os→M02/M03；SKILL 明确固定伴随。现有测试期望完整闭包，故须追踪装配器是否另行补齐；不能仅凭 JSON 缺项断言运行时失败。 | 资源装配责任方；追踪装配器并运行三个任务单条件测试，核对实际资源 ID。 |
| DIR-I06-F02 | 中，确认文档缺陷 | 模板 §11 要求证据留在任务实例交付记录，§12 明确实例上下文非持久化证据；可能误导完成判断。 | DIR 模板责任方；另行授权修订后核对 §§1/2/8/11/12 一致。 |
| DIR-I06-F03 | 高，前序已知未解决 | #574 记录：production_state.py 只读 complete 要独立 evidence；production_project.py kind allowlist 不支持诊断/审查；状态 fixture 不证明索引。 | 独立通用证据登记整改，非本批运行时范围；以真实独立记录注册、索引、查询、完成和源稿不变复验。 |
| DIR-I06-F04 | 验证限制 | 无真实 Harness trace；方法案例、路由和专业判断未实测。 | 未来独立 Harness 验收，使用 I05 矩阵及实际资源轨迹。 |

本批仅登记发现，不修改运行时或专业方法。前序 548/548 为基线 CI，不能冒充本分支新 CI。最终回归与 F01 实际装配追踪尚待完成。
