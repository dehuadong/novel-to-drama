# 《三遂平妖传》四十回项目编辑工作本（历史待核稿）

<!-- N2D-PHASE: N2D-P1 | artifact: 01-original-research/authoritative-text/san-sui-ping-yao-40-wuguo-v0.1/README.md | status: in_progress -->

- edition_id：`SAN-SUI-PING-YAO-40-WUGUO-EDITED`
- 版本：`0.1.2`
- 状态：`superseded / historical_reference_only`（作者已撤销WUGUO主工作文本规则；不得作为当前正文或下游输入）
- 历史生成底稿：WUGUO四十回数字阅读文本，来源ID `SRC-045`；作者认定其转载不可靠，现降为补充数字见证。当前主要参考依据为CText（SRC-056）与NA11015（SRC-052）。
- 覆盖：40/40回；章节文件与合订本均已生成。
- 版本边界：本文件不是嘉会堂本原刊转录，也不宣称恢复任何历史刊本原貌。

## 本版处理说明

本版从 `digital-witnesses/wuguo/` 的40份独立来源文本生成。为便于连续阅读，仅移除来源元数据行及文件末尾的网页抽取疑字说明；保留正文可见文字、缺字符号、异体字和原有诗词/段落。来源文件有明确回目标题时予以保留；缺少标题时仅补入回次标题作为导航标识。0.1.0初始候选稿除上述版面整理外未做正文改字；0.1.1依据作者裁定在第二十六回作一处明确登记的改字。

来源文件仍完整保存在 `digital-witnesses/wuguo/`，本版不能替代来源快照。各来源文件末尾的疑字说明仍以原始来源文件为准，后续须逐项登记进校勘总表或未决疑点清单。

本历史工作稿曾以WUGUO四十回数字文本为主工作文本；该规则已于2026-12-02被作者明确撤销。其他可访问站点的数字文本（如古诗文网、字典网、Chinese Text Project/中国哲学书电子化计划、识典古籍等）可作为辅助数字见证，用于多方对读、核实故事情节、人物关系、段落覆盖及实质性异文；应按具体页面/版本分别登记，记录覆盖范围、来源关系与证据限制，不因站点数量或相同读法自动视为权威，也不取代WUGUO主工作文本。嘉会堂原叶仍仅作补充参校，不能成为要求WUGUO逐字符合的全书标准。作者于2026-12-02提供WUGUO阅读页第九回全文，确认第一次入白云洞的完整叙事及“回到草棚中坐了一个多时辰，喘息方定”等细节。此前0.1.2曾以嘉会堂局部原叶工作转录替换该段；现已按作者明确的底本层级纠正：第九回恢复采用WUGUO阅读页文本，嘉会堂原叶仅作补充参校，不得以局部、不完整原叶转录作为强制标准。作者提供的阅读页全文单独登记，不覆盖旧WUGUO来源快照。详见P1正式定本验收审查记录、U013对齐表及第九回阅读页补充见证记录。本版仍为 `0.1.2 / in_progress`。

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
| 9 | [chapters/第九回.txt](chapters/第九回.txt) | 已按作者提供的WUGUO阅读页全文恢复主工作文本；嘉会堂原叶仅作补充参校 |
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

## 2026-12-02状态更正：本稿不再是当前候选定本

作者已明确要求直接依据CText与NA11015作为两项主要参考依据，WUGUO只作补充数字见证。因此本目录保留的40回分回文本及合订本仅用于追溯此前工作和发现异文，不得作为正式正文、不得声称其已通过新底本核查、不得作为P2输入。后续需另建以CText与NA11015为主要参考依据的整理工作本；在两项来源的实际文本覆盖、分页连续性及实质性异文完成复核前，不发布新的定本正文。
