# P11–P14 跨镜、跨场、跨集及跨生成段连续性专项审查

[工单 #697](https://github.com/dehuadong/novel-to-drama/issues/697)｜基线 8c35922e｜[参考库段缝规程](https://github.com/dehuadong/manju-laoli-skill/blob/3907f5dec42ab6fff437ce3a710e0064aac3b86c/short-drama-director/references/segment-splicing.md#L37-L100)

能设计怎样接，也能引用分镜和固定资产；不能据此宣称上一段真实尾帧已用于下一段，更不能判断两段成片已顺接。以下为专项代码与文本审查，不是视频实测。

## 入口、装配与执行依据

制作 P0 由 storyboard-director 负责；P1–P9 不参与，P10 仅引用资产与白模，风格库无变更。下表路径相对 .agents/skills。

| 用户任务 | 责任与依据 | 检查结果 |
|---|---|---|
| 跨镜：递出账册切接手特写 | storyboard-development/SKILL.md:35 → editing-and-transition-design 的 N2D-P11-EDIT-T01；摄影核对投影，调度核对手位 | 换景别应匹配动作相位，不锁上一构图。tests/test_n2d_storyboard.py:199 防止面板代替切点 |
| 跨场：出门后到渡口 | editing-and-transition-design/references/continuity-and-boundaries.md:84–96；shot-prompt-design/references/segment-continuity-and-editing.md:14–26 | 重建当地轴线光源，保留账册、伤损；省略须有时间依据 |
| 跨集：先回顾再登船 | 同一剪辑模块第96行 | 从前集有效出口恢复；回顾不重复改变状态。未验证跨集成对产物 |
| 跨生成段：推门动作不中断 | 剪辑模块:60–68；P12 段缝模块:36–39 | 生成段不是新镜头。无素材可文字续接；白模只管初始调度，首帧只约束起幅，视频延长须核实平台与素材 |

横向装配：storyboard-director/references/task-definitions.json:3867；tests/test_n2d_resources.py:1675 起在复合上下文核对三个剪辑任务的连续性模块及段界模板，不能当作三个任务已执行。引用检查通过，不等于正文落位。

## 问题登记与证据边界

1. **高，P12 动态素材来源，待设计。** shot-prompt-design/SKILL.md:47 要求按 P10 目标接线；scripts/production_video.py:667 的参考解析接受 asset、variant、image_target，不能直接将前段生成记录当作该引用。未证实另有可追踪真实帧时间、版本及首帧槽的完整路径。老李规程第98–100行区分首帧与普通参考；这不是平台能力证明。
2. **高，P12→P14 相邻状态证据，待验证。** 同脚本:595–601 在单段内解析两端分镜来源，并非前段实际末态与后段起态比较。计划与实拍分离已有规定；需要验证上段换版、持物手错误时能否阻止错误复用。不能据局部检查推断所有路径都放行。
3. **中，P13→P14 指定声桥完整性，待验证。** audio-editing-design/scripts/production_audio.py:114、162 对 edit_link 检查跨度字符串，声桥缺省可显示未指定；ai-production-prompt-development/scripts/production_package.py:167–176 逐段检查声音引用。两处不足以证明指定的跨段雨声不会重启。无需声桥的硬切不应报错。

## 验证与后续建议

运行 validate_skill_references.py 通过；unittest discover 分别选择 test_n2d_resources.py（105）、test_n2d_storyboard.py（21）、test_p12_deliverable_contract.py（25）、test_n2d_audio.py（20）、test_n2d_package.py（24），195 项通过。未发现上述断言自身错误；不能外推为实际双段端到端通过。未执行平台挂载、成片或听审。

建议先独立设计，再分批验证：

- A：以现有段界和接线为入口。门开三分之一时，同构图续推可用获准实帧，改切手部则只参考持物关系；运动优先评估延长。无素材写明动作进度及未挂载，不伪造绑定。核对来源段、版本、截点、素材角色和平台互斥；错误尾帧退回修正，不覆盖批准事实。不统一要求定格一秒。
- B：按相邻对复核实际正文、接线、声桥及终审。正例含同镜拆段、换场和跨集回顾；反例逐一改变手位、动作进度、版本、声桥终点。区分确定性引用错误、需导演判断的差异和未提供媒体。没有实片时只验计划。

本报告不修改技能、脚本或作品，不授权上述批次。
