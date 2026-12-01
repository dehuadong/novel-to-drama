# 原著正文文本包模板

<!-- N2D-PHASE: N2D-P1 | artifact: 01-original-research/original-text/README.md | status: draft -->

本目录保存 P1 获取并整理的原著正文。正文文本是 P2 的直接输入，不得只保留网页链接或来源登记。

## 目录约定

按版本隔离；长篇小说一回一个 TXT，故事集一篇一个 TXT：

```text
original-text/
├── README.md
├── edition-a/
│   ├── source-text/
│   │   ├── 卷一/
│   │   │   ├── 第01回.txt
│   │   │   └── 第02回.txt
│   │   └── 卷二/
│   │       └── ...
│   ├── normalized/
│   │   └── ...
│   └── modern-translation/
│       └── ...
└── edition-b/
    └── ...
```

## 文本包登记

P1 的 artifact-manifest.json 中登记一个 original_text_bundle，path 指向本 README，并填写：

- coverage_status：complete 或 partial。
- expected_units：所选工作底本目录/回目/篇目应有的正文单元数。
- transcribed_units：实际交付的**来源转录层正文单元**数，不包括规范阅读文本或现代汉语译文。
- missing_units：未取得或未完成的回目/篇目清单；complete 时为空数组。
- coverage_approval：仅 partial 时填写，包含 approved_by、approved_at、scope，记录用户明确批准的限定研究范围；未获批准不得验收 P1。

来源转录层 TXT 登记为 original_text_chapter，记录来源 ID、版本、章节定位和文件路径。繁简转换、规范阅读文本、标点整理文本、现代汉语译文等派生 TXT 登记为 text_derivative，填写 derivative_kind、源文件路径/产物 ID和处理方法。所有 TXT 都列入本 README，但派生文本不重复计入 transcribed_units。来源转录层不得添加阶段标记或研究说明；校订状态、OCR问题和定位信息写入本 README 或独立核验报告。

## 文件清单

| 版本 | 文本层 | 卷/回/篇 | TXT路径 | 来源ID/源文件 | 文本状态 | 原文定位 | 备注 |
|---|---|---|---|---|---|---|
| 待填写 | 来源转录/规范阅读/现代译文 | 待填写 | 待填写 | 待填写 | OCR待校/已校/整理本/译文待审 | 待填写 | 待填写 |

## 覆盖与缺失说明

- 预期正文单元数：
- 来源转录层实际正文单元数：
- 派生文本 TXT 数（不计入正文覆盖）：
- 已核实范围：
- 缺失/缺叶范围：
- OCR与校订状态：
- 抽检方式及结果：

不得将不同版本的文字静默拼接。补配其他版本缺叶时，必须标注补配来源和边界。


## 编辑工作定本（P1-T06/T07）

来源转录文本包之外，P1还必须交付独立的编辑工作定本。建议放在 `authoritative-text/<edition-id>/`，包含 `README.md`、`chapters/`、`全本.txt`、`校勘凡例.md`、`校勘总表.md`、`未决疑点清单.md` 和 `定稿记录.md`。编辑定本必须说明底稿身份、参校范围、逐回校读状态、未决问题和版本号；不得冒充未经证明的历史刊本定本。合订本必须由分回TXT按顺序生成，并通过逐字一致性核验。P2只读取状态为 `accepted` / `frozen` 的编辑定本。