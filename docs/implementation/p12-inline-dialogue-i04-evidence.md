# P12 内联对白 I4 验收证据（#694）

[设计](p12-inline-dialogue-and-model-audio-design.md) · [原交付契约](p10-p14-production-deliverable-contract-remediation.md) · [工单 #694](https://github.com/dehuadong/novel-to-drama/issues/694)

本文件记录 #694 的 I4 文本验收证据。两组输入均为受控测试夹具，不是作品目录；所有时间只是文本估算，没有生成或实测媒体。两组文本均从登记后的正式入口 `compile video --config production-project.json --workline line-a --artifact p12-video --record SEG000001` 编译，实际正文由 `tests/test_p12_inline_dialogue.py` 的 I4 用例经该入口取得。

## 逐拍复核

### A｜多人文戏（`test_i4_multiperson_drama_through_normal_entry`）

| 段/镜 | 时段 | 事件 | 说话人→对象 | 原文 | 表演、动作与听者 | 归属与判断 |
|---|---|---|---|---|---|---|
| SEG000001/镜头1 | 1.8–3.6s | SE-S01 | 林晚→周砚 | 你总算来了。 | 克制而急切；周砚由门内侧走到桌边站定，林晚抬眼看向他 | generation；正文发声拍与事件时段一致，5 字/1.8s=2.78 字/秒；声音栏未复述原文；P13 固定声线锁在【核心人物】 |
| SEG000001/镜头2 | 5.6–7.2s | SE-S02 | 周砚→林晚 | 船家说今晚有雨。 | 压下声音，沉稳；右手悬在账簿上方，目光垂向桌面 | generation；7 字/1.6s=4.38 字/秒；时段在镜 5–10s 内，未越过切点 |
| SEG000001/镜头2 | 7.8–9.6s | SE-S03 | 周砚内心声→自己 | 账册不能给他看。 | 后期内心声，周砚画内保持闭口 | post；声音栏仅留时窗与“本段不生成该内心人声”，原文不在投喂正文，P13 逐句执行 |

### B｜持续动作中喊话（`test_i4_continuous_action_with_shout_through_normal_entry`）

| 段/镜 | 时段 | 事件 | 说话人→对象 | 原文 | 表演、动作与听者 | 归属与判断 |
|---|---|---|---|---|---|---|
| SEG000001/镜头1 | 1.8–3.6s | SE-S01 | 林晚→周砚 | 等等我！ | 林晚伸手去拉周砚，急声朝他喊；周砚从北门沿桌东侧持续快步走向东通道口，脚步不停，没有回头 | generation；3 字/1.8s=1.67 字/秒；发声窗 1.8–3.6s 与持续动作 00:00.500–00:04.500 重叠仍可并行，不误判为对白冲突 |
| SEG000001/镜头2 | 5.6–7.2s | SE-S02 | 周砚→林晚 | 船家说今晚有雨。 | 压低声音，沉稳；右手指向账簿但悬停 | generation；7 字/1.6s=4.38 字/秒，与 A 相同，未因上一镜持续动作而串位 |
| SEG000001/镜头2 | 7.8–9.6s | SE-S03 | 周砚内心声→自己 | 账册不能给他看。 | 后期内心声，周砚保持闭口 | post；声音栏只留时窗与“本段不生成该内心人声”，原文不在投喂正文 |

## 实际投喂片段

A 的【时间轴分镜】实际编译正文：

~~~text
00:00-00:05 [镜头1] 中景 · 35mm等效 · 南侧略低平视 · 固定（同时保留门口与林晚的等待）。画面主体：@林晚坐在木桌西侧抬眼看向门口，双手轻收；@周砚从北侧门口走进，沿桌东侧在桌前停住。门外细雨斜落，暖灰天光从门口透入，林晚脸侧有柔和天光。镜内相位 00:01.500–00:03.500：@周砚由门内侧走到桌边；00:03.500–00:05：@林晚抬眼看向@周砚。1.8–3.6s @林晚克制而急切，朝周砚说（4.5字/秒初估）：“你总算来了。”@周砚在桌前站定。声音：茶棚外细雨底声连续，两下脚步与衣料摩擦随动作同步。
00:05-00:10 [镜头2] 中近景 · 50mm等效 · 南侧轴内略低视点 · 固定（观察周砚的回避与克制）。画面主体：@周砚站在木桌东侧，目光避开@林晚，右手伸向桌上的@油纸账簿又停在半空；@林晚的肩部在左前景虚化。门口天光映亮周砚脸侧，眼睑低垂令眼神光较弱。镜内相位 00:07.000–00:09.600：@周砚右手悬停在账簿上方，目光垂向桌面。5.6–7.2s @周砚压下声音，沉稳地对林晚说（4.5字/秒初估）：“船家说今晚有雨。”声音：衣料轻响随右手动作，茶棚雨声底声持续；7.8–9.6秒周砚内心声由后期加入，本段不生成该内心人声，周砚保持闭口。
~~~

B 的【时间轴分镜】实际编译正文：

~~~text
00:00-00:05 [镜头1] 中景 · 35mm等效 · 南侧略低平视 · 固定（同时保留门口与林晚的等待）。画面主体：@林晚坐在木桌西侧，伸手朝@周砚的方向急招；@周砚从北门跨进茶棚后一路快步沿桌东侧向东通道口穿行，衣摆随步幅摆动，脚步不停；@林晚随即起身伸手去拉他。门外细雨斜落，暖灰天光从门口透入，林晚脸侧有柔和天光。镜内相位 00:00.500–00:04.500：@周砚从北门沿桌东侧持续快步走向东通道口，脚步不停；@林晚伸手去拉他，手停在半空。1.8–3.6s @林晚伸手去拉周砚，急声朝他喊（4.5字/秒初估）：“等等我！”周砚没有回头，脚步仍不停。声音：茶棚外细雨底声连续，两下脚步与衣料摩擦随动作同步。
00:05-00:10 [镜头2] 中近景 · 50mm等效 · 南侧轴内略低视点 · 固定（观察周砚的回避与克制）。画面主体：@周砚站在木桌东侧，目光避开@林晚，右手伸向桌上的@油纸账簿又停在半空；@林晚的肩部在左前景虚化。门口天光映亮周砚脸侧，眼睑低垂令眼神光较弱。镜内相位 00:07.000–00:09.600：@周砚右手悬停在账簿上方，目光垂向桌面。5.6–7.2s @周砚压下声音，沉稳地对林晚说（4.5字/秒初估）：“船家说今晚有雨。”声音：衣料轻响随右手动作，茶棚雨声底声持续；7.8–9.6秒周砚内心声由后期加入，本段不生成该内心人声，周砚保持闭口。
~~~

## 诊断结果

A：

~~~json
{"status":"OK","sections":9,"style_slots":8,"performance_slots":4,"lighting_baselines":1,"shots":2,"anchors":4,"figure_numbers":[1,2,3,4],"voice_locks":2,"wiring_rows":4,"previs":{"pages":1,"cells":2},"dialogue":[{"shot":1,"event":"SE-S01","characters":5,"window_ms":[1800,3600],"seconds":1.8,"rate":2.78},{"shot":2,"event":"SE-S02","characters":7,"window_ms":[5600,7200],"seconds":1.6,"rate":4.38}],"sound":{"events":3,"dialogue_events":3,"generation_dialogue":2,"post_dialogue":1}}
~~~

B：

~~~json
{"status":"OK","sections":9,"style_slots":8,"performance_slots":4,"lighting_baselines":1,"shots":2,"anchors":4,"figure_numbers":[1,2,3,4],"voice_locks":2,"wiring_rows":4,"previs":{"pages":1,"cells":2},"dialogue":[{"shot":1,"event":"SE-S01","characters":3,"window_ms":[1800,3600],"seconds":1.8,"rate":1.67},{"shot":2,"event":"SE-S02","characters":7,"window_ms":[5600,7200],"seconds":1.6,"rate":4.38}],"sound":{"events":3,"dialogue_events":3,"generation_dialogue":2,"post_dialogue":1}}
~~~

## 检查命令

- 针对性：`python -m unittest discover -s tests -p "test_p12_inline_dialogue.py"`；`python -m unittest discover -s tests -p "test_p12_deliverable_contract.py"`。
- 全量：`python -m unittest discover -s tests`（本地 Windows 有 8 项既有的符号链接/路径大小写相关基线失败，非本批引入；以 Ubuntu CI 结果为准）。
- 引用与结构：`python scripts/validate_skill_references.py --repo .`；`python scripts/audit_parallel_orchestrators.py`；`python scripts/validate_skills.py --repo . --report-dir ...`；`python .agents/skills/visual-asset-prompt-design/scripts/style_library.py validate`；`git diff --check`。
