# N2D-P11-ACT-M06｜表演交付、诊断与专业审查

## 1. 职责与调用

从 `SKILL.md#N2D-ENTRY-P11-ACT` 进入，通读条件，必读 `core.md#N2D-P11-ACT-M01` 和命中的方法。取到资源不等于已调用责任专业或获准修改。跨专业转交、授权修订、影响分析、复验或跨任务恢复必读 `storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT`。

## 2. 事实与输入

核项目、工作线、实例、范围、模式与授权，保留发起位置、完成边界和原判据。按获准剧本版本、摘要与场段核事件、关系、原词和说话人。初建无镜号先用剧本定位，不虚构版本。已有源稿须核目标场、节拍或镜、实际版本和摘要。核角色标识、资产版本、身体限制、入口余态和镜头可见性。涉及动态事实必读 `storyboard-development/references/world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT` 及入口指定的状态方法、模板和实际源。

## 3. 交付方式

设计写回所属场稿的节拍、动作或逐镜文字。按实际需要交角色与位置、目标或触发、可见行为或保持、发声与听者反应、出入余态及依赖。不建平行台账。内部战术、AU 编号、强度档、诊断和模板不进入投喂正文。

诊断与独审分别说明对象和版本、症状与直接证据、所用方法锚点、候选原因和可信度、责任与影响及最小建议、验证范围和所需授权。另按 `storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE` 登记：

- `diagnosis`、`review` 只读被审稿，不改其内容和版本。按工作线、场和实例追加独立 `professional_review` 到 `reviews/<SC>.md` 和配对 JSON。启用 `scene_unit_map` 时归所属 UNIT。保留历史，同一实例不得重复登记，`uses` 为空数组，不建生产依赖。
- 外层 `locator` 指审查章节，`data.target_locator` 取当前实例的被审位置，`findings[].locator` 指具体问题位置。无问题时 `findings` 可为空数组，目标仍必填。`origin_locator` 仅用于返回发起位置。
- 用 `project query --kind professional_review` 核实例、范围、模式、任务定义版本、剧本和源稿引用及摘要，提交匹配的证据版本与哈希。拒绝错位、过期或以源稿充当证据。`revision` 不作独立诊断登记。

## 4. 诊断与修订

按同版事实复现首个偏差，区分已证缺陷、疑点和偏好。表述或接线错误在现有写权内自修。事实错误回责任源，建议不授写权。改剧情、冻结项或重开已验收范围交用户决定。缺有效源或权限只暂停依赖部分，写明解除条件。

仅明确授权后才修订原表演段。实际修订后更新源版本和登记引用，运行 `project affected`，沿真实依赖核相邻镜头的知情、持物、口型、余态与下游映射。未登记依赖另查，不能推定无影响。

## 5. 审查判据

按触发项逐一核验：

- 表演逻辑。目标、策略与节拍有剧本依据，允许静止。
- 可见呈现。动作、神态、呼吸与身体事务符合镜头条件。
- 对白与反应。保留原词和说话人，反应不早于有据知情。
- 角色连续性。常态与临时变化分开，出口接得上下一镜。
- 精细面部表现。核可见区域、侧别和时序，使用编码才核形态与组合。
- 专业边界。只交表演依据和需求，不代改其他事实源。

## 6. 最小协作路由

|首个偏差|交接对象与证据|
|---|---|
|事件、关系或原词|按获准原文定位冲突，需改变事实交用户裁定。|
|身份与服饰|`visual-asset-prompt-design` 核角色资产及限制。|
|动态状态|`storyboard-development` 核持物、位置与事件，定位 `storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`。|
|叙事与节拍|`director-narrative-design` 核意图，`storyboard-development` 协调整场取舍。|
|空间与群像|`scene-blocking-design` 核站位和信息可达性。|
|画面可见性|`cinematography-design` 核遮挡、焦点和运动。|
|切点与组接|`editing-and-transition-design` 核反应窗口。|
|对抗机制|按写实、武侠、玄幻分别交 `realistic-combat-design`、`martial-combat-design`、`fantasy-combat-design`，只提供可见反应。|
|声音|`visual-asset-prompt-design` 核身份，`audio-editing-design` 核配音制作，表演只给发声意图。|
|生成段转译|`shot-prompt-design` 核批准的可见行为是否漏写。|

## 7. 验证与结论

按对象、版本和范围分列文本、专业逻辑、跨专业依赖、真实媒体和未验证项，给出证据与剩余问题。未查媒体不得宣称效果通过。修后重跑原检查与受影响阶段全套检查，按原判据专业复验。通过后用有效版本重新装配，返回原工作线、实例、对象、位置和完成边界续接。专业结论不替代阶段验收。
