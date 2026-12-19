# 制作脚本机械门全量审查矩阵（#728）

规范设计：[制作全任务门禁与用户决策设计（#728）](production-gates-and-decision-rights-design.md)。本文是依该设计方法形成的只读发现清单，不替代规范设计或修复验收。

只读审查基线：`main` / `d735f322`。覆盖 `.agents/skills/**/scripts/*.py` 18 个脚本及 task-definitions、resource-registry。本文是发现清单，不是已修结果；未修改任何脚本、作品项目或其他仓库。

## 结论摘要

1. **主路径漏校验**：`compile/video-check` 的登记路径未调用 `validate_segment_sources`；`compile audio/package` 的登记路径未调用 `validate_audio_sources` / `validate_package`。同一类校验只出现在 `--input` 夹具路径，正常项目可以错误 PASS。
2. **文档写的条件与门不全部机械成立**：context choices 只有布尔值/type 相等；未提供的 optional 条件等同 false；未注册 key 静默接受；依赖 accepted、accepted 状态、用户决定、授权说明都没有可靠凭证核验。
3. **用户决策与 Agent 专业判断未区分**：同一个 `NEEDS_DECISION` 既表示缺 context 字段，也表示模型未确认；所有 choice 都没有 owner/source 元数据。
4. **输出不够可诊断**：除 capacity_match 外，大多数诊断只有 code/detail；缺 field、实际值、上限、来源、证据、责任方和应读方法。
5. **已出现假 PASS / 假 FAIL 边缘**：语言字速、6 字/秒关键词、相位时码、摄影文本包含、说话人最早名字、style UNRANKED 等。

严重度：P1=阻断交付或会放行错误成品，需优先；P2=高频误导 Agent 或局部错误判定；P3=结构性小缺口。共 30 项：P1 15、P2 14、P3 1。

## A. 任务、状态、决策与前置条件（production_resources / production_validation / production_state / production.py）

| ID | 严重度 | 发现（文件:行） | 对 Agent / 交付的影响 |
|---|---|---|---|
| G-01 | P1 | `production_resources.py:77-81` 提取 N2D-P13-M03 遇无锚点 `## 4. 音乐设计` 截断；T03 必读 M03，两个音乐 choice 没有条件资源。 | task 看似 OK，实际 BGM Cue/检索/原创方法未装配，错误资源 PASS。 |
| G-02 | P1 | `production_resources.py:538-542,556-559` 所有 context choice 与模型缺失共用 `NEEDS_DECISION`。 | Agent 把专业判断字段去问用户，或把用户保留决定当普通参数；无 owner/允许值。 |
| G-03 | P1 | `production_resources.py:543-545,190-195` optional 缺省当 false，未注册 key 静默接受（task P11-T01 实测）。 | 忘传/拼错条件等同明确 false，必读资源静默漏载；未知被当假。 |
| G-04 | P1 | `production_resources.py:301-325,556-560` 带 --config 时调用方自传 context.model_adapter 即可绕过项目 `production_spec.video_model` 未登记。 | #726 的门在 task 层仍可被 task_explicit 绕过；项目级模型确认未真正必填。 |
| G-05 | P1 | `production_validation.py:107-140` check 只信 state 里 accepted 自述；P10 分支跳过 record 诊断/依赖检查，初始化空 state 的 check P10 全 PASS。 | Agent 把 state: OK 当阶段验收；P10 真引用问题在 check P10 不出现。 |
| G-06 | P1 | `storyboard_artifact` 必须参数只认布尔；state 无决策记录；panel_coverage.basis/decision_ref 只查非空字符串（`production_records.py:273-276,682-683`）。 | 无用户决定也可 false 跳过面板，或 true 不交 panel 仍 accepted；该“用户交付范围决定”可编造。 |
| G-07 | P1 | `production_state.py:115-116,213-240`：config.sha256 可选，state 中已记录 sha 从不与实际剧本比较；修改剧本同 revision 仍 PASS。 | 输入版本实质变化无告警，Agent 以为上游版本一致。 |
| G-08 | P1 | `production_state.py:662-665` 只禁止改已 accepted；pending 可被普通 update-state 写成 accepted（无 workline/零 artifact 实测）；accepted 后无合法撤回。 | Agent 可制造虚假验收且无法正规 reopen；drama.py 的 accepted 也有同类问题。 |
| G-09 | P2 | `production_validation.py:214-215` depends_on.historical=true 直接 continue；schema 允许的字符串依赖 207-212/228 永远 UNVERIFIED；historical 文档无定义。 | 加 historical 逃过依赖检查；合法字符串依赖只能部分通过。 |
| G-10 | P2 | `production_validation.py:107-109` SCOPE/PRODUCTION_REQUIREMENTS/AUTHORIZATION 只判非空真值，任意 `{format: short}`、任意 note 得 PASS。 | Agent 自填空壳授权说明就以为用户授权已核验。 |

## B. 记录、视频与容量（production_records / production_compile / production_video）

| ID | 严重度 | 发现（文件:行） | 对 Agent / 交付的影响 |
|---|---|---|---|
| V-01 | P1 | `production.py:186-191` 登记路径走 `compile_registered`；`production_compile.py:285-392` 不调用 `validate_segment_sources`（只在 input 路径 production.py:374,551）。entry/exit state_ref/接续源等只在未走路径检。 | 正常 registration 路径错误 PASS；跨阶段状态/引用/源版本未核；实测把 entry_state_ref 指到 style 仍 OK。 |
| V-02 | P1 | `production_video.py:1561-1575` voice_refs 只验给了的条目，空数组也 OK；锁文本在全文任意位置出现即通过。 | 无固定声线锁/漏角色仍全绿；锁放错角色栏也过。 |
| V-03 | P1 | `production_video.py:168-218,497-498,1023-1082` 不交叉核对 ordered_spans/local_interval/phase_refs 与 shot_map/正文时间轴；改 span 时码仍 OK。 | 提示词时码、源相位、白模入口可能互相矛盾却 PASS。 |
| V-04 | P2 | `production_video.py:51-55,764-765`、`production_records.py:69-70` 诊断无 field/actual/limit/evidence/owner/method，只有 code/detail/severity。 | Agent 只拿到一句错误，不知道去读哪个方法/找谁修。 |
| V-05 | P2 | `production_video.py:385-390,541-547,745-751` 只有 error/warning 二值；`482-486` 与 compile `256-261` 把非 satisfied 全压成 `VIDEO_CAPACITY_NOT_SATISFIED`（detail 仅 status）。 | 分不清超限/能力未知/未评估，选错行动；顶层 PARTIAL 可能被当通过。 |
| V-06 | P2 | `production_video.py:1008-1009,1805-1812` 字速只数 ASCII 字母/CJK 汉字：假名/韩文为 0 字（假 PASS），英文按字母算（假 FAIL）；舞台停顿字计入字数。 | 多语言或带演法提示的原稿错误判定。 |
| V-07 | P2 | `production_video.py:1813-1825` 6 字/秒次要豁免靠任意关键词（包括“不是次要”或角色名含“次要”）。 | 主要长对白加关键词即可绕过硬门，Agent 学会写词而非算时长。 |
| V-08 | P2 | `production_video.py:932-950,1057-1061` 相位时码只统计任意窗口 ≤1；对话发声窗可冒充相位声明，不核对 phase_refs 数量/相位区间。 | 两相位但只有台词时窗也可 PASS。 |
| V-09 | P2 | `production_video.py:1016-1020,1074-1079` 角度/运镜/用途用双向子串包含；写成“平视/固定/交代人物”仍 PASS。 | 已批准摄影事实可被缩写偷换；错误 PASS。 |
| V-10 | P2 | `production_video.py:1446-1476,1708-1709,1793-1795` 对白只查原文 substring；说话人取前缀最早出现中文名。 | 同句错说话人仍可能 PASS；前缀先提A后由B说可误 FAIL；跨行/同名更难。 |

## C. 音频、分镜、资产、模板、包、恢复等（其余脚本）

| ID | 严重度 | 发现（文件:行） | 对 Agent / 交付的影响 |
|---|---|---|---|
| R-01 | P1 | `production.py:186-191,401-444` 的登记路径 compile_audio/package 不调用 `validate_audio_sources` / `validate_package`；只在 --input 路径调用。 | 正常配置路径可带 stale sound_refs / 坏声桥 / 缺 continuity_review 仍 exit 0。 |
| R-02 | P1 | `production_audio.py:304-346,287-301` 结构化声桥只验形状，不把 from_span/to_span 对齐 edit_link、不核 payload workline 与 window.domain；错段/错线仍 OK。 | 声桥看似已解析；P14 才可能发现，Agent 会提前声称通过。 |
| R-03 | P1 | `production_package.py:366-367,82-107,153-157` continuity_review 键可整体删；只信调用方给的 ordered_nodes/pair，不校验覆盖全段/顺序/scope。 | 无边界复核、只审两段、倒序也 PASS。 |
| R-04 | P1 | `drama-director/scripts/drama.py:179-186,214-223` 新输入可把 pending 改 accepted 且 review_status=not_started；只保护已 accepted 不被改。 | 剧本开发总控也可机械写入虚假验收（与 G-08 同型）。 |
| R-05 | P2 | `production_package.py:351-358,370` not_provided 从 applicable 排除不算缺口，全包可 OK 且 diagnostics 空。 | Agent 报无缺失，实际登记目标未交付；当前测试写作 OK 是固化旧口径。 |
| R-06 | P2 | `production_audio.py:365-366,413` P12 无 sound_refs 时取全部 indexed audio_rows 无 workline 过滤，会选到 shared 的别线音频。 | 跨线音频无显式引用被混入本线正文/源版本。 |
| R-07 | P2 | `style_library.py:219-241,316-331` recommend 返回 UNRANKED 但顶层 status OK/exit0/无诊断。 | Agent 以为推荐成功或无候选，不去继续专业检索。 |
| R-08 | P2 | `production_storyboard.py:145,162` 对 state_event_refs=None 或 instance_ref=[] 抛 TypeError，被转 EXECUTION_ERROR。 | 缺具体字段定位，验证器被畸形输入打断；不是可操作诊断。 |
| R-09 | P2 | `production_package.py:141-152` 声桥仅结构检查，不解析三端引用/版本/shot/window（未调 validate_audio_bridges）。 | continuity required=true 的坏桥仍被包检查判 OK。 |
| R-10 | P3 | `production_storyboard.py:77-79` script_refs 只 truthy，[""]/[None] 通过；`production_preview.py:50-51` mapping 漏复制文档要求的 projection_ref。 | 证据可为空；预演映射缺投影依据，下游无法复核。 |

## 建议的实施顺序（待用户确认）

1. **A 批（P1）**：登记路径统一调用源校验（V-01/R-01）、声线覆盖（V-02）、span↔shot_map（V-03）、音频桥/continuity 关系（R-02/R-03）、项目模型确认不能被 task_explicit 绕过（G-04）。
2. **B 批（P1/P2）**：接受状态与用户决策凭证（G-05/G-06/G-07/G-08/R-04）、context choices 分级与未注册/缺省处理（G-02/G-03）、资源锚点（G-01）、依赖门（G-09/G-10）。
3. **C 批（P2/P3）**：统一 diagnostics 契约（V-04/V-05）、语言字速/关键词/相位/摄影/说话人（V-06..V-10）、style UNRANKED、not_provided、workline 泄漏、storyboard/preview 小缺口（R-05..R-10）。

每批修完都要保留旧失败基线并新增：事故反例、两边阈值、伪造/绕过否证、修复后重跑 satisfied 的正例。清单仅是只读审查发现；具体修复方案与验收项需逐项确认，不得把“已列矩阵”当已修复。
