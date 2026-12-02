# 《三遂平妖传》四十回项目编辑工作本（候选稿）

<!-- N2D-PHASE: N2D-P1 | artifact: 01-original-research/authoritative-text/san-sui-ping-yao-40-wuguo-v0.1/README.md | status: in_progress -->

- edition_id：`SAN-SUI-PING-YAO-40-WUGUO-EDITED`
- 版本：`0.1.2`
- 状态：`in_progress`（候选整理本，尚未定稿、未冻结）
- 底稿：WUGUO四十回数字阅读文本，来源ID `SRC-045`，版本身份未详。
- 覆盖：40/40回；章节文件与合订本均已生成。
- 版本边界：本文件不是嘉会堂本原刊转录，也不宣称恢复任何历史刊本原貌。

## 本版处理说明

本版从 `digital-witnesses/wuguo/` 的40份独立来源文本生成。为便于连续阅读，仅移除来源元数据行及文件末尾的网页抽取疑字说明；保留正文可见文字、缺字符号、异体字和原有诗词/段落。来源文件有明确回目标题时予以保留；缺少标题时仅补入回次标题作为导航标识。0.1.0初始候选稿除上述版面整理外未做正文改字；0.1.1依据作者裁定在第二十六回作一处明确登记的改字。

来源文件仍完整保存在 `digital-witnesses/wuguo/`，本版不能替代来源快照。各来源文件末尾的疑字说明仍以原始来源文件为准，后续须逐项登记进校勘总表或未决疑点清单。

本候选本最初完成与WUGUO来源快照的40/40回来源转移核验；0.1.2将第九回第一次入白云洞段落改用嘉会堂本第三册第九回原叶工作转录，并保留第九回后续WUGUO正文。该处理在当时按“恢复缺载”登记。2026-12-02正式验收审查发现：仓库保存的WUGUO第九回来源快照确实只作草棚候端午的简略过渡，但《U013嘉会堂原叶与CADAL、WUGUO逐句对齐表.md》又记录后来重新打开的WUGUO现行网页保存了完整第一次入洞叙事；两份证据尚未以同一页面快照核实。故本次不再将该处理视为已确认的“恢复WUGUO缺段”，而列为跨见证文本取舍待裁项。详见《P1正式定本验收审查记录.md》《U013嘉会堂原叶与CADAL、WUGUO逐句对齐表.md》及《第八至十回蛋子和尚盗法故事链核对.md》。来源转移核验通过只说明按登记规则可复现，不证明第九回的见证取舍已获最终裁定；本版仍为 `0.1.2 / in_progress`。

疑似异常字符扫描另见 `../../P1候选全本疑似异常字符清单.md`：当前候选本40回共检出307处待人工判定字符（ASCII问号238、私用区字符69）。该清单不自动改字，所有疑字均须回到独立参校材料或原叶证据处理。

## 文件清单

| 回次 | 文件 | 校读状态 |
|---:|---|---|
| 1 | [chapters/第一回.txt](chapters/第一回.txt) | 已有局部对读，未完成逐字校勘 |
| 2 | [chapters/第二回.txt](chapters/第二回.txt) | 已有局部对读，未完成逐字校勘 |
| 3 | [chapters/第三回.txt](chapters/第三回.txt) | 待逐回校读 |
| 4 | [chapters/第四回.txt](chapters/第四回.txt) | 待逐回校读 |
| 5 | [chapters/第五回.txt](chapters/第五回.txt) | 待逐回校读 |
| 6 | [chapters/第六回.txt](chapters/第六回.txt) | 待逐回校读 |
| 7 | [chapters/第七回.txt](chapters/第七回.txt) | 待逐回校读 |
| 8 | [chapters/第八回.txt](chapters/第八回.txt) | 待逐回校读 |
| 9 | [chapters/第九回.txt](chapters/第九回.txt) | 已采用嘉会堂本工作转录呈现第一次入洞故事；与WUGUO现行网页/来源快照差异待裁定 |
| 10 | [chapters/第十回.txt](chapters/第十回.txt) | 已发现第二次入洞叙事详略差异及孕月/姓名OCR疑点；逐字校读未完成 |
| 11 | [chapters/第十一回.txt](chapters/第十一回.txt) | 9处问号已有CADAL OCR候选，另有戍/戌/戊疑点；逐字校读未完成 |
| 12 | [chapters/第十二回.txt](chapters/第十二回.txt) | 两处问号已有参校候选，5个私用区字符未恢复；逐字校读未完成 |
| 13 | [chapters/第十三回.txt](chapters/第十三回.txt) | 待逐回校读 |
| 14 | [chapters/第十四回.txt](chapters/第十四回.txt) | 待逐回校读 |
| 15 | [chapters/第十五回.txt](chapters/第十五回.txt) | 待逐回校读 |
| 16 | [chapters/第十六回.txt](chapters/第十六回.txt) | 待逐回校读 |
| 17 | [chapters/第十七回.txt](chapters/第十七回.txt) | 待逐回校读 |
| 18 | [chapters/第十八回.txt](chapters/第十八回.txt) | 待逐回校读 |
| 19 | [chapters/第十九回.txt](chapters/第十九回.txt) | 待逐回校读 |
| 20 | [chapters/第二十回.txt](chapters/第二十回.txt) | 待逐回校读 |
| 21 | [chapters/第二十一回.txt](chapters/第二十一回.txt) | 待逐回校读 |
| 22 | [chapters/第二十二回.txt](chapters/第二十二回.txt) | 已有局部对读，未完成逐字校勘 |
| 23 | [chapters/第二十三回.txt](chapters/第二十三回.txt) | 已有局部对读，未完成逐字校勘 |
| 24 | [chapters/第二十四回.txt](chapters/第二十四回.txt) | 待逐回校读 |
| 25 | [chapters/第二十五回.txt](chapters/第二十五回.txt) | 待逐回校读 |
| 26 | [chapters/第二十六回.txt](chapters/第二十六回.txt) | 待逐回校读 |
| 27 | [chapters/第二十七回.txt](chapters/第二十七回.txt) | 待逐回校读 |
| 28 | [chapters/第二十八回.txt](chapters/第二十八回.txt) | 待逐回校读 |
| 29 | [chapters/第二十九回.txt](chapters/第二十九回.txt) | 待逐回校读 |
| 30 | [chapters/第三十回.txt](chapters/第三十回.txt) | 待逐回校读 |
| 31 | [chapters/第三十一回.txt](chapters/第三十一回.txt) | 待逐回校读 |
| 32 | [chapters/第三十二回.txt](chapters/第三十二回.txt) | 待逐回校读 |
| 33 | [chapters/第三十三回.txt](chapters/第三十三回.txt) | 待逐回校读 |
| 34 | [chapters/第三十四回.txt](chapters/第三十四回.txt) | 待逐回校读 |
| 35 | [chapters/第三十五回.txt](chapters/第三十五回.txt) | 待逐回校读 |
| 36 | [chapters/第三十六回.txt](chapters/第三十六回.txt) | 待逐回校读 |
| 37 | [chapters/第三十七回.txt](chapters/第三十七回.txt) | 已有局部对读，未完成逐字校勘 |
| 38 | [chapters/第三十八回.txt](chapters/第三十八回.txt) | 已有局部对读，未完成逐字校勘 |
| 39 | [chapters/第三十九回.txt](chapters/第三十九回.txt) | 已有局部对读，未完成逐字校勘 |
| 40 | [chapters/第四十回.txt](chapters/第四十回.txt) | 已有局部对读，未完成逐字校勘 |

- 合订本：[全本.txt](全本.txt)
- [版本说明.md](版本说明.md)
- [校勘凡例.md](校勘凡例.md)
- [校勘总表.md](校勘总表.md)
- [未决疑点清单.md](未决疑点清单.md)
- [逐回校读状态表.md](逐回校读状态表.md)
- [定稿记录.md](定稿记录.md)

## 合订本生成规则

`全本.txt`按第一回至第四十回顺序，将 `chapters/` 对应文件以两个换行符连接生成。自动核验要求合订本与分回TXT逐字一致。

## 三层文本成果定位

1. **来源转录层（Source Text）**：`digital-witnesses/`下的WUGUO及其他来源快照，保留原始可见字面、缺字符号和采集注记，不覆盖。
2. **校勘记录层（Critical Apparatus）**：本包的校勘总表、未决疑点、逐回校读状态，以及项目目录下各版本对读和逐项裁定记录；每项正文改动必须能回链到该层。
3. **正式工作定本层（Edited Reading Text）**：本包的`chapters/`和`全本.txt`。当前仍为候选稿，只有通过P1正式定本验收并冻结后才成为下游主文本。

## 下游使用规则

本版目前是候选整理本，不是冻结定本。P1必须分别通过研究基线验收和正式定本验收；只有两门均通过、manifest标记`accepted`且`frozen: true`后，P1才可accepted。当前V0.1.2只可用于内部校勘与检查，P2不得将本版作为唯一正式输入。正式下游引用必须注明edition_id、版本号、回次和段落锚点，并引用相关校勘ID。

## 来源与证据

- 主工作文本：WUGUO数字见证 `SRC-045`，原始文件位于 `digital-witnesses/wuguo/`。
- 嘉会堂本、天许斋本、二十回本和其他数字见证均作为独立参校材料，不能拼接。
- 已有局部对读报告及其证据边界见本项目 `01-original-research/` 下对应文件。