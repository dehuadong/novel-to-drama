# D7-A-03：未扫描状态区分与planned引用排除测试纠偏

- 独立工单：[Issue #512](https://github.com/dehuadong/novel-to-drama/issues/512)
- D7设计：[Issue #504](https://github.com/dehuadong/novel-to-drama/issues/504) / [PR #505](https://github.com/dehuadong/novel-to-drama/pull/505)
- 实施分支：`d7-a03-scan-state-planned-reference`
- 目标分支：`implementation/p11-specialist-integration`
- 实施基线：`40c6968163f92f27aab1367c6da21fee32758252`
- 状态：实施与CI验收完成，等待用户确认合并。
- 源码/测试提交：`dc843ffdfa238b48d0e0ee87be0863d89543888d`。
- GitHub Actions：[Run 49235094804](https://github.com/dehuadong/novel-to-drama/actions/runs/49235094804)，结论`success`。

## 1. 范围

本批仅处理AUD-D7-030和AUD-D7-031两个已确认/S2问题。Issue #512属于独立D7-A-03，不是P11八包Issue #244的追加子任务。本批不修改真实作品、原文定本、P1技能流程、P12模型容量、任务门禁、其他AUD或D7其他整改包。

## 2. AUD-D7-030：未扫描与无命中区分

### 原问题
`scan_project()`对不存在的章节目录、空章节目录或仅有非TXT文件的目录执行空glob，统一返回`chapter_files=0`、`occurrence_count=0`、`status=no_hits`，把未执行扫描误报为扫描完成且无命中。

### 修正
- 章节目录不存在：返回`status=not_scanned`、`reason=chapters_directory_missing`；目标路径存在但不是目录时返回`not_scanned`、`reason=chapters_path_not_directory`。
- 章节目录存在但没有TXT文件（包括空目录及仅有非TXT文件）：返回`status=not_scanned`、`reason=no_txt_chapters`。目录遍历或TXT读取发生文件系统错误时保留异常，不伪装为`no_hits`。
- 存在TXT并完成扫描且零命中：仍返回`status=no_hits`。
- 存在TXT并发现疑似字符：仍返回`status=review_required`。
- 未扫描结果保留零文件、零命中及空章节明细，不伪造扫描记录。

CLI退出码：
- `not_scanned`：2，表示没有完成可用的章节扫描。
- `no_hits`：0。
- `review_required`：保持原行为，普通模式0、`--strict`模式1。

只修改独立手动扫描工具，不将其接入P1阶段门禁或其他自动工作流；不对真实项目运行扫描，不改写源文本。

### 测试
- 缺失章节目录；
- 目标路径不是目录；
- 空章节目录；
- 仅有非TXT文件；
- 有TXT且零命中；
- 有TXT且命中；
- CLI未扫描的状态、reason、报告JSON和退出码；
- CLI扫描无命中/有命中及strict退出码；
- 源文件内容不被改写。

## 3. AUD-D7-031：planned引用测试真实覆盖

### 原问题
旧测试只传入正文含`@图1`的exclude节点，没有segment、reference_plan、planned状态或source_refs。正文token检查已足以抛出同一异常，因此不能证明planned状态专属分支有效。

### 修正
仅修改`tests/test_n2d_c02_nodes.py`，不修改生产`render_section()`：
- 正确构造canonical Ref、`segment.reference_plan`中同一Ref及`status=planned`，节点通过`source_refs`引用它，正文不含引用token；精确断言`EXCLUDED_PLANNED_REFERENCE`。
- 保留正文token排除独立负例，确保它不再替代planned分支测试。
- 增加同一结构下`verified`引用对照，证明非planned引用不会误触发planned排除。
- 增加planned include正例，验证正文保留。
- 增加版本不匹配的source_ref负例，精确断言`UNRESOLVED_SECTION_SOURCE`，避免来源解析错误掩盖目标分支。

## 4. 变更文件

- `scripts/scan_suspect_glyphs.py`
- `tests/test_suspect_glyph_scan.py`
- `tests/test_n2d_c02_nodes.py`
- `docs/audits/skill-system/issue-register.md`（仅AUD-D7-030/031）
- `docs/audits/skill-system/README.md`
- `docs/audits/skill-system/D7-A-03-scan-state-and-planned-reference-coverage.md`

未修改`scripts/n2d_video.py`、P1/P12技能正文、任务定义、真实项目文件、CI工作流或其他D7问题。

## 5. 验收边界

- 针对性测试命令：
  - `python -m unittest discover -s tests -p test_suspect_glyph_scan.py -v`
  - `python -m unittest discover -s tests -p test_n2d_c02_nodes.py -v`
- 完整Python开发测试：467/467通过（Run 49235094804，40.936秒）；两个目标测试模块中的全部用例均执行成功。
- 技能结构检查：82项，0错误。
- 风格索引只读检查：74张卡、814个槽位，通过。
- 本次通过GitHub仓库文件接口提交变更，未声称在本地工作树运行测试。
- 不对真实作品章节执行扫描；所有目录/章节均为测试临时合成输入。
- CI通过仅证明代码契约和测试覆盖有效，不表示真实作品文本已完成疑字扫描，也不表示P12生成媒体已通过专业验收。

## 6. 问题状态边界

AUD-D7-030/031已由本批目标测试及完整开发CI实际通过，凭上述证据在候选变更中标记resolved。其他AUD状态保持不变。D7-A-03完成不代表D7全局整改全部完成，也不触发恢复#504其他包或#512以外的新工单。

## 7. 后续收口

PR创建后等待用户第二次明确确认合并。用户确认后合并PR、关闭Issue #512，并更新本批独立记录。按用户最新决定，#512完成后结束本轮工作，不再创建其他D7整改或P11 CLOSE批次。
