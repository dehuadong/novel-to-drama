# P11 横向专业调用与事实源路由

<!-- N2D-P11-HORIZONTAL-ROUTING -->

本资源归属 `storyboard-director`，是 P11 七个专业技能的横向分流索引。它不建立新阶段，不改变七个专业包的职责、任务 ID 或专业判据。

### P11横向专业调用

直接指定剧本、场镜或局部问题时，按待改变的事实选行，按用户意图选列。调用该技能，定位入口及任务，执行 [工作流的横向调用契约](references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT)。即使当前在P12、P13或P14，也不要求先运行整场链。整场重做、导演取舍或多镜统一交付由 `storyboard-development` 协调，同样必须逐项调用涉及的专业包。

| 对象与请求示例 | 技能 ID | 入口 | 新建设计 | 诊断与授权修订 | 独立审查 |
|---|---|---|---|---|---|
| 听戏、视线、情绪与反应（她听到名字为什么没有停顿） | `acting-performance-design` | `N2D-ENTRY-P11-ACT` | `N2D-P11-ACT-T01` | `N2D-P11-ACT-T02` | `N2D-P11-ACT-T03` |
| 机位、焦点、构图、运镜（只改跟拍方向或焦点） | `cinematography-design` | `N2D-ENTRY-P11-CAM` | `N2D-P11-CAM-T01` | `N2D-P11-CAM-T02` | `N2D-P11-CAM-T03` |
| 站位、路径、遮挡、群像（安排人群让出通道） | `scene-blocking-design` | `N2D-ENTRY-P11-BLOCK` | `N2D-P11-BLOCK-T01` | `N2D-P11-BLOCK-T02` | `N2D-P11-BLOCK-T03` |
| 切点、组接、转场（检查反应镜是否切早了） | `editing-and-transition-design` | `N2D-ENTRY-P11-EDIT` | `N2D-P11-EDIT-T01` | `N2D-P11-EDIT-T02` | `N2D-P11-EDIT-T03` |
| 写实身体运动与反馈（检查失衡后跨镜姿态） | `realistic-combat-design` | `N2D-ENTRY-P11-REAL` | `N2D-P11-REAL-T01` | `N2D-P11-REAL-T02` | `N2D-P11-REAL-T03` |
| 武侠身法、角色动作签名（设计轻功的银幕节奏） | `martial-combat-design` | `N2D-ENTRY-P11-MARTIAL` | `N2D-P11-MARTIAL-T01` | `N2D-P11-MARTIAL-T02` | `N2D-P11-MARTIAL-T03` |
| 依赖超自然规则的异象（复核护符为何跨镜消失） | `fantasy-combat-design` | `N2D-ENTRY-P11-FANTASY` | `N2D-P11-FANTASY-T01` | `N2D-P11-FANTASY-T02` | `N2D-P11-FANTASY-T03` |

- “只查原因”走诊断，“按判据验收”走审查，两者不写回。“把这段改好”核实授权范围后走诊改。完整重做单个专业对象只重做该对象。缺少关键机制依据时先核对剧本和既定能力，不凭朝代、画风或角色名猜包。
- “人站错了”查调度，“站位正确但画面中方向错了”查摄影，“两个正确镜头接错了”查剪辑。对白文字变更交用户裁定，听者反应归表演，配音归P13。仅调整生成段边界归P12，改变原镜头切点归剪辑。
- 混合场面按事件拆分。例如“诊断落地失衡、轻功转身和法阵持续三处问题”分别调用 `N2D-P11-REAL-T02`、`N2D-P11-MARTIAL-T02`、`N2D-P11-FANTASY-T02`。人物世界位置由调度确认，摄影核对投影，剪辑核对接续。只读取共享方法不等于执行其他包任务。静态角色造型只回P10，普通听戏只调表演，单纯调整焦点只调摄影，均不因画面中有武侠人物而启动动作包。


## 资源装配与授权

必须完整读取 `references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT` 并执行其契约。
