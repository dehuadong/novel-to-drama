# 技能体系审查记录索引

本目录保存技能体系全量审查的实际工作记录，不定义审查标准。

## 用户确认的体系边界

新项目统一从新版P0初始化，不保留旧布局/旧核验器兼容层；既有完成剧本及制作资源保留并按需作为新版输入。旧脚本与测试仅为历史留档，不属于当前项目入口、续作入口或验收依据。详见[新版唯一执行与旧体系退役决定](new-project-only-no-legacy-compatibility.md)。

## 规范与记录的关系

- **审查规范**：[`docs/standards/skill-system-comprehensive-audit-framework.md`](../../standards/skill-system-comprehensive-audit-framework.md)，规定七个强制审查维度、审查对象、证据要求、执行方法及最终验收范围。
- **问题总登记**：[`issue-register.md`](issue-register.md)，统一管理问题ID、证据索引、状态、严重度和跨批次追踪。
- **批次审查报告**：每个报告只记录对应范围的实际审查过程、覆盖、结论和局限。

## 批次报告

| 批次 | 范围 | 记录 |
|---|---|---|
| 第一批 | P0—P4 | [P0—P4专项审查记录](P0-P4-review.md) |
| 第二批 | P5—P9 | [P5—P9专项审查记录](P5-P9-review.md) |
| 第三批 | P10—P14 | [P10—P14专项审查记录](P10-P14-review.md) |
| 第四批 | P0—P14跨阶段集成 | [跨阶段集成审查记录](P0-P14-integration-review.md) |
| 第五批 | D1/D3/D5/D7收口矩阵 | [P0—P14路由与规则追踪矩阵](P0-P14-routing-and-rule-matrix.md) |
| 第六批 | P11—P14资源装配深度复核 | [P11—P14资源装配审查](P11-P14-resource-deep-review.md) |
| 第七批 | D7测试/Fixture反向审查 | [测试与Fixture反向审查](D7-test-fixture-reverse-review.md) |
| 第八批 | 旧体系退役与CI测试隔离 | [第八批复核报告](D8-legacy-retirement-and-ci-test-isolation-review.md) |
| 第九批 | P0初始化、任务依赖与横向路由测试 | [第九批复核报告](D9-p0-initialization-and-routing-test-review.md) |
| 第十批 | P10资产模板、风格库与条件装配 | [第十批审查报告](D10-p10-asset-template-style-library-assembly-review.md) |
| 第十一批 | P11分镜设计与故事板预演 | [第十一批审查报告](D11-p11-storyboard-and-previsualization-review.md) |
| 第十二批 | P12视频提示词、Seedance适配与时间轴 | [第十二批审查报告](D12-p12-video-prompt-and-seedance-review.md) |
| 第十三批 | P13声音设计、配音与后期剪辑 | [第十三批审查报告](D13-p13-audio-design-and-post-production-review.md) |
| 第十四批 | P14提示词组装与最终验收 | [第十四批审查报告](D14-p14-package-assembly-and-final-acceptance-review.md) |
| 第十五批 | P0—P14全体系集成与七维问题归并 | [第十五批审查报告](D15-p0-p14-integrated-seven-dimension-review.md) |
| I11-06 | P0—P14专业规则跨层一致性审查（D5） | [I11-06专业规则一致性审查](I11-06-professional-rule-consistency-review.md) |
| I11-07 | P0—P14事实源归属与职责边界审查（D6） | [I11-07事实源与职责审查](I11-07-fact-source-and-responsibility-review.md) |
| I11-08 | P0—P4与共享项目基础测试断言语义审查（D7） | [I11-08测试断言语义审查](I11-08-p0-p4-test-assertion-semantic-review.md) |
| I11-09 | P5—P9阶段及共享开发工具测试断言语义审查（D7） | [I11-09 P5—P9与共享工具测试语义审查](I11-09-p5-p9-and-shared-tool-test-semantic-review.md) |
| I11-10 | P10视觉资产任务与资源装配测试断言语义审查（D7） | [I11-10 P10视觉资产测试语义审查](I11-10-p10-visual-asset-test-semantic-review.md) |
| I11-11 | P11故事板结构、状态事件与摄影投影测试断言语义审查（D7） | [I11-11 P11故事板/状态/投影测试语义审查](I11-11-p11-storyboard-state-projection-test-semantic-review.md) |
| I11-12 | P11表演、摄影与场面调度专业方法测试断言语义审查（D7） | [I11-12 ACT/CAM/BLOCK专业方法测试审查](I11-12-p11-acting-camera-blocking-test-semantic-review.md) |
| I11-13 | P11剪辑转场专业方法测试断言语义审查（D7） | [I11-13 EDIT专业方法测试审查](I11-13-p11-edit-test-semantic-review.md) |
| I11-14 | P11 REAL写实动作专业方法测试断言语义审查（D7） | [I11-14 REAL专业方法测试审查](I11-14-p11-real-test-semantic-review.md) |
| I11-15 | P11 MARTIAL武侠动作专业方法测试断言语义审查（D7） | [I11-15 MARTIAL专业方法测试审查](I11-15-p11-martial-test-semantic-review.md) |
| I11-16 | P11 FANTASY玄幻与超自然专业方法测试断言语义审查（D7） | [I11-16 FANTASY专业方法测试审查](I11-16-p11-fantasy-test-semantic-review.md) |
| I11-17 | P12视频生成提示词专业方法测试断言语义审查（D7） | [I11-17 P12专业方法测试审查](I11-17-p12-video-prompt-test-semantic-review.md) |
| I11-18 | P13声音、配音、音乐与声画剪辑专业方法测试断言语义审查（D7） | [I11-18 P13声音专业方法测试审查](I11-18-p13-audio-test-semantic-review.md) |
| I11-19 | P14全量制作提示词审查、引用展开与交付验收测试断言语义审查（D7） | [I11-19 P14交付与专业审查测试语义审查](I11-19-p14-delivery-test-semantic-review.md) |
| I11-20 | D7全局测试断言覆盖收敛、历史问题状态复核与AUD-D7-002闭环审查 | [I11-20 D7全局测试覆盖审查](I11-20-d7-global-test-coverage-review.md) |
| I11-21 | D7共享基础设施测试断言语义补审（CI隔离、CLI、注册共享与资产索引） | [I11-21共享基础设施测试审查](I11-21-shared-infrastructure-test-review.md) |
| I11-22 | P0—P14路由、模块引用、风格任务装配及相关Fixture测试补审（D7） | [I11-22路由/模块/风格任务装配测试审查](I11-22-p0-p14-routing-module-style-test-review.md) |
| I11-23 | P10模板、提示词引用与74张风格卡测试语义补审（D7） | [I11-23 P10模板/引用/风格库审查](I11-23-p10-template-prompt-reference-style-library-review.md) |
| I11-24 | P0—P14资源装配与回退测试逐方法审查（D7） | [I11-24资源装配测试审查](I11-24-n2d-resources-test-review.md) |
| I11-25 | P10—P12工件路由与原任务恢复验收测试逐方法审查（D7） | [I11-25工件路由与恢复验收审查](I11-25-p10-p12-artifact-routing-acceptance-review.md) |
| P11-CLOSE-01 | P11故事板场次/事件引用与状态前态校验收口（Issue #516） | [P11-CLOSE-01验收报告](P11-CLOSE-01-storyboard-state-invariants.md) |
| P11-CLOSE-04 | P11模板条件资源关闭路径负向断言修正（Issue #522） | [P11-CLOSE-04验收报告](P11-CLOSE-04-p11-template-conditional-negative-assertions.md) |
| P11-CLOSE-05 | ACT/CAM/BLOCK/EDIT注册模块源内容等值测试补强（Issue #524） | [P11-CLOSE-05验收报告](P11-CLOSE-05-p11-module-source-equivalence.md) |
| P11-CLOSE-06 | P11-T04 storyboard_artifact 条件资源装配核验（Issue #526） | [P11-CLOSE-06验收报告](P11-CLOSE-06-p11-t04-storyboard-artifact-condition.md) |
| P11-CLOSE-07 | ACT-M01目标—行为因果链方法文本契约回归（Issue #528） | [P11-CLOSE-07验收报告](P11-CLOSE-07-act-m01-objective-action-causality.md) |
| P11-DIR-R01 | P11导演叙事专业能力专项研究与D1—D7全量审计（Issue #561） | [专项研究与设计提案](../../research/p11-director-narrative-capability-research.md)；[D1—D7全量审计报告](P11-director-narrative-seven-dimension-audit.md) |
| P11 横向状态专项研究 | AUD-D2-002（Issue #563）；状态承载、返修与跨会话恢复 | [研究与设计提案](../../research/p11-horizontal-task-state-lifecycle-research.md) |
| P11-CLOSE-03 | P12→P11→P12原任务暂停、回退与恢复闭环（Issue #520） | [P11-CLOSE-03验收报告](P11-CLOSE-03-p12-p11-p12-recovery-acceptance.md)（[PR #521](https://github.com/dehuadong/novel-to-drama/pull/521)） |
| I11-P11-01 | P11导演总包入口诊断与专业审查能力描述收口（Issue #515） | [I11-P11-01整改报告](I11-P11-01-director-entry-capability-remediation.md) |
| D7-PRE-01 | 三个S1事实复核及两个probable定性预研 | [D7-PRE-01独立研究报告](D7-PRE-01-s1-and-probable-issue-triage.md)（[#506](https://github.com/dehuadong/novel-to-drama/issues/506)） |
| D7-A-01 | 旧Validator活动测试退役与现行技能结构测试迁移 | [D7-A-01验收报告](D7-A-01-legacy-validator-test-retirement.md)（[#508](https://github.com/dehuadong/novel-to-drama/issues/508)） |
| D7-A-02 | 历史容量整改（结论已由C01用户决定纠正） | [D7-A-02历史验收报告](D7-A-02-model-text-capacity-remediation.md)（[#510](https://github.com/dehuadong/novel-to-drama/issues/510)） |
| D7-A-02-C01 | 恢复用户确认的Seedance 15000字符上限及无关平台引用清理 | [C01验收报告](D7-A-02-C01-confirmed-seedance-capacity.md)（[#513](https://github.com/dehuadong/novel-to-drama/issues/513)） |
| D7-A-03 | 未扫描状态区分与planned引用排除测试纠偏（AUD-D7-030/031） | [D7-A-03验收报告](D7-A-03-scan-state-and-planned-reference-coverage.md)（[#512](https://github.com/dehuadong/novel-to-drama/issues/512)） |
| G01第三批 | P9编辑、审稿职责与事实源专项审查 | [P9事实源审查报告](G01-P9-editorial-fact-source-review.md) |
| G01第四批（01） | 测试断言语义审查：旧核验器实现与活动测试残留 | [测试语义审查01](G01-D7-test-assertion-semantic-review-01.md) |
| G01第四批（02） | 测试断言语义审查：P10资产与P11分镜 | [测试语义审查02](G01-D7-test-assertion-semantic-review-02.md) |
| G01第四批（03） | 测试断言语义审查：P12模型容量证据 | [测试语义审查03](G01-D7-test-assertion-semantic-review-03.md) |
| G01第四批（04） | 测试断言语义审查：P12/P13/P14声画与交付 | [测试语义审查04](G01-D7-test-assertion-semantic-review-04.md) |
| G01第四批（05） | 测试断言语义审查：共享工具与项目作用域 | [测试语义审查05](G01-D7-test-assertion-semantic-review-05.md) |
| G01第四批（06） | 测试断言语义审查：跨阶段路由与风格库 | [测试语义审查06](G01-D7-test-assertion-semantic-review-06.md) |
| G01第四批（07） | 测试断言语义审查：旧Validator测试契约范围 | [测试语义审查07](G01-D7-test-assertion-semantic-review-07.md) |
| G01第四批（08） | 测试断言语义审查：全部Fixture核对 | [测试语义审查08](G01-D7-test-assertion-semantic-review-08.md) |
| G01第四批（09） | 测试断言语义审查：预演、P12节点、版本锁与集成 | [测试语义审查09](G01-D7-test-assertion-semantic-review-09.md) |
| G01第四批（10） | 测试断言语义审查：P12视频测试全部方法 | [测试语义审查10](G01-D7-test-assertion-semantic-review-10.md) |
| G01第四批（11） | 测试断言语义审查：资源装配与P11故事板 | [测试语义审查11](G01-D7-test-assertion-semantic-review-11.md) |
| G01第四批（12） | 测试断言语义审查：P13声音与P14交付包 | [测试语义审查12](G01-D7-test-assertion-semantic-review-12.md) |
| F包 | 测试有效性、测试隔离与旧专项工具退役、全局集成回归 | [F-04测试质量审查记录](F04-test-quality-review.md)、[F-05全局集成回归](F05-global-integration-review.md)、[F-06最终验收](F06-final-acceptance.md) |

## 整改设计

- **全体系整改方案（历史设计）**：[`comprehensive-remediation-design.md`](comprehensive-remediation-design.md)。该方案基于D1—D15第十五批的56项问题，文档状态为`design_ready_for_user_review`；不得仅凭旧索引文字推断已获用户确认或实施授权。
- **D7全局问题归并与整改设计（I11收口后）**：[`D7-global-remediation-design.md`](D7-global-remediation-design.md)，关联[Issue #504](https://github.com/dehuadong/novel-to-drama/issues/504)。以I11-25合并后的最新D7问题登记为基线，归并65项未关闭问题；设计已由用户批准，PR [#505](https://github.com/dehuadong/novel-to-drama/pull/505) 已合并；不含任何后续实现批次授权。

## 维护规则

1. 不把批次结果追加到审查规范。
2. 每批独立记录；问题统一登记在问题总登记表。
3. 记录审查证据和实际覆盖，不以静态核对冒充全量七维验收。
4. 任何整改实施必须先完成全量审查、形成完整整改设计并经用户审阅。