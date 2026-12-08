# R06-A P0公共初始化与双部分独立执行 v0.1
<!-- N2D-R06-A -->
用户确认P0决定项目目录及相关初始文件，无论进入哪部分。覆盖此前P0–9全部延期及P10无需P0的表述：P0公共基础纳入I01，P1–9专业扩展仍延期。P0→P1–9或P10–14，亦可完整串接。保留阶段及任务ID；不虚构未选部分状态。
## 实际核查
总控SKILL P0 T01–05以作品/原文/固定00-project/workflow-state为中心；workflow-anchors与phase-validation-spec沿用全阶段状态。project-template包含00-project五管理文件及01-original-research目录。n2d_validation.py L91固定读取00-project/project-manifest.json，再读取artifact/source/task/workflow。实际项目manifest含P0–14，artifact 145条其中P10–12共46，task 94条；source 5条，approved-text-edits 2条。旧P10 T01依赖两份P9剧本。不能只取消P9门禁而保留这些隐式依赖。
## P0任务调整（实施候选）
T01确认项目身份、已有输入、接手还是新建；T02确认所选部分、目标、范围、必要规格及授权；T03协商实际项目根、目录、文件名及初始文件，生成公共配置和所选部分最小业务数据；T04复用已有成果、核对路径及输入、避免覆盖，确认适用路线；T05交付初始化结果、实际配置路径、当前入口及未决事项，开始获授权任务。原著版本/来源仅第一部分需要时确认。已有项目续作复用P0，不反复初始化；新增第二部分仅增量配置。未选部分不创建空目录/空台账、不标accepted。
## 最小数据设计
推荐新项目仅一个公共配置JSON及每个已启用部分一个业务状态JSON；可按实际规模拆分业务状态，不强制三份物理文件。公共配置仅schema_version,project_id,title,root,parts:{screenplay?:{state_path,output_paths},production?:{state_path,output_paths}},inputs及必要共享要求。root相对配置文件位置解析；output_paths按逻辑用途映射实际路径，不枚举所有未来目录。业务状态按scope/workline保存当前阶段/任务状态、必要核心产物引用、用户验收与未决事项；阶段/任务不重复记录同一事实，当前执行点由明确选择或状态派生。产物ID、路径、版本、依赖唯一登记；专业数据归实际产物，不塞入管理文件。brief可选，若存在配置引用，不复制要求；workflow-state可派生视图，不双写；source/approved edits仅第一部分按实际需要，不默认创建。业务状态允许现有分文件布局适配，不要求物理迁移。无历史日志追加，Git保存历史。
## 路径与调用
P0确认实际配置文件路径（名称任意），后续传递 --config FILE，--part screenplay|production（P0操作不要求part），--workline按实际范围。--project PATH仅兼容旧接口或显式初始化根，不自动猜配置；旧00-project发现仅legacy显式适配，非新项目契约。task/resource/style不涉及项目时无需配置。候选 init --config FILE --root PATH --input FILE 默认dry-run，显式--apply才创建已确认文件；不覆盖已有配置/成果，扩展部分需明确授权。路径相对声明根，规范化及防越界；外部剧本显式授权为只读输入，不能借此写外部路径。配置迁移/目录改名更新定位，不改变稳定产物ID。无配置时新项目回P0，已有项目按实际配置接手，不要求重新做P0。统一CLI不自动推进。
## 部分隔离及交接
第一部分P1–9保持现有专业规则；第二部分P10–14只读取公共配置、production状态及实际输入。交接最小 {script_ref:{path,revision},scope,production_requirements,optional_context_refs}，可用外部剧本直接登记，不需要第一部分manifest、source、approved edits或P9 accepted。内部剧本交接保留原ID/version及必要设定，第二部分不改前端正文或状态。源稿变更仅报告实际受影响后端产物，不自动撤销历史验收。两个部分可在同一根或独立项目；共享资产须明确授权，暂停工作线不阻断其他线。
## 旧项目兼容
先只读legacy适配，将现有P0公共字段、P1–9及P10–14状态按逻辑视图分离；保留145产物及94任务历史、46后端产物ID/版本/依赖、实际路径及验收证据。不得根据阶段号盲拆共享产物或将两作品合并为单工作线；无法确定归属报告歧义。旧P9依赖解析为实际剧本交接引用，不删除原记录。迁移非本轮研究或I01必需动作；未来用户批准后独立迁移，先生成映射/差异并核对覆盖、引用及验收，再原子切换，失败保留旧数据。不直接改现有作品。
## I01/I06实施与验收补充
I01修改总控SKILL、workflow-anchors、phase-validation-spec、project-template/README及现有初始化模板（作为legacy或可选示例，不再默认复制原著目录）；新增或复用scripts/n2d_core.py配置解析、n2d.py init入口及新版配置核验；不实现n2d_validation.py legacy适配，不保留旧项目核验器作为新版回退入口。必要共享项目读取在I01实现，I02扩展专业查询。P0任务定义同批注册；P10–14仍按批注册，I06全量。所有后端技能移除固定目录/前端管理依赖，调用P0配置。测试 test_n2d_initialization.py：A01仅第一部分；A02仅第二部分且无前端JSON；A03完整路线；A04后续启用第二部分；A05任意中文目录及配置名；A06改名稳定ID；A07只读外部剧本；A08路径穿越/符号链接；A09 dry-run无写入及不覆盖；A10失败恢复；A11既有完成剧本/资产可按明确路径作为新版输入而无需重建旧台账；A12工作线/部分隔离；A13缺配置/歧义诊断；A14未选部分无虚假状态；A15旧入口不被新项目自动调用或作为回退；A16完整交接及外部入口等价。I06真实CLI端到端。均候选，未运行正式测试。具体字段与物理拆分为推荐设计，实施前按R06验收；不引入数据库或额外日志。
