# 原著正文文本包模板

<!-- N2D-PHASE: N2D-P1 | artifact: 01-original-research/original-text/README.md | status: draft -->

本目录保存 P1 获取并整理的原著正文。正文文本是 P2 的直接输入，不得只保留网页链接或来源登记。

## 目录约定

按版本隔离；长篇小说一回一个 TXT，故事集一篇一个 TXT：

```text
original-text/
├── README.md
├── edition-a/
│   ├── 卷一/
│   │   ├── 第01回.txt
│   │   └── 第02回.txt
│   └── 卷二/
│       └── ...
└── edition-b/
    └── ...
```

## 文本包登记

P1 的 artifact-manifest.json 中登记一个 original_text_bundle，path 指向本 README，并填写：

- coverage_status：complete 或 partial。
- expected_units：所选工作底本目录/回目/篇目应有的正文单元数。
- transcribed_units：实际交付的 TXT 文件数。
- missing_units：未取得或未完成的回目/篇目清单；complete 时为空数组。
- coverage_approval：仅 partial 时填写，包含 approved_by、approved_at、scope，记录用户明确批准的限定研究范围；未获批准不得验收 P1。

每份 TXT 另登记为 original_text_chapter，记录来源 ID、版本、章节定位和文件路径。TXT 文件保持原文，不添加阶段标记或研究说明；校订状态、OCR问题和定位信息写入本 README 或独立核验报告。

## 文件清单

| 版本 | 卷/回/篇 | TXT路径 | 来源ID | 文本状态 | 原文定位 | 备注 |
|---|---|---|---|---|---|---|
| 待填写 | 待填写 | 待填写 | 待填写 | OCR待校/已校/整理本 | 待填写 | 待填写 |

## 覆盖与缺失说明

- 预期正文单元数：
- 实际 TXT 文件数：
- 已核实范围：
- 缺失/缺叶范围：
- OCR与校订状态：
- 抽检方式及结果：

不得将不同版本的文字静默拼接。补配其他版本缺叶时，必须标注补配来源和边界。
