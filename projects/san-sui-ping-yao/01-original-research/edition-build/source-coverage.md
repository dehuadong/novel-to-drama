# P1新定本主要来源正文覆盖与组装状态

<!-- N2D-PHASE: N2D-P1 | artifact: 01-original-research/edition-build/source-coverage.md | status: in_progress -->

更新：2026-12-02。此表区分“页面定位/在线核读”“本地连续正文快照”“来源书目归属确认”和“正式正文组装”，不互相替代。

## 一、作者指定CText SRC-056（res=5114991）

- 目录列四十回，但目前可明确确认直接归属的正文页面只有第一回 `chapter=2047074`。
- 第一回页面可见第1—20段及回末分解语；尚未保存本地连续全文。
- 其余回次即使在CText同题名目录、SRC-090覆盖索引或其他CText候选页面中出现，也不计为SRC-056确定覆盖，除非取得res=5114991目录直链或同等直接归属证据。
- 第三回、第四回等既有CText页面已分别登记SRC-090或归属待核，不得因同题名改挂SRC-056。

## 二、NA11015 SRC-052正文覆盖

| 回次 | 页面/数字正文状态 | 本地连续文本状态 | 组装判断 |
|---|---|---|---|
| 1 | 多分页页面已覆盖整回 | 已保存分段文字，第三段曾Cache miss，需确认连接 | partial |
| 2 | 仅首段可见，Next页未取得 | 仅首段片段 | blocked_partial |
| 3 | 连续分页覆盖整回 | 已保存连续分页文字 | source_snapshot_available |
| 4 | 仅首段可见，后续页未取得 | 仅首段片段 | blocked_partial |
| 5 | 未定位NA11015正文页 | 无 | no_page_located |
| 6 | 未定位NA11015正文页 | 无 | no_page_located |
| 7 | 已取得分页片段，整回边界未确认 | 无完整本地文本 | partial |
| 8 | 未定位NA11015正文页 | 无 | no_page_located |
| 9 | 未定位NA11015正文页 | 无 | no_page_located |
| 10 | 分页页面已覆盖整回 | 未保存连续本地正文 | online_read_not_saved |
| 11 | 分页页面已覆盖整回 | 未保存连续本地正文 | online_read_not_saved |
| 12 | 连续分页已覆盖整回 | 未保存连续本地正文 | online_read_not_saved |
| 13 | 单页覆盖整回 | 已保存完整页面文字 | source_snapshot_available |
| 14 | 三页连续分页覆盖整回 | 已保存分页文字，但现存文件末尾看似截断，需核回末 | partial |
| 15 | 六页连续分页覆盖整回 | 已保存连续分页文字 | source_snapshot_available |
| 16 | 单页覆盖整回 | 已保存完整页面文字 | source_snapshot_available |
| 17 | 五页分页链已读，含一页文字层空白 | 未保存连续本地正文 | online_read_with_blank_page |
| 18 | 九页分页链曾确认覆盖整回，部分页面文字层空白/访问不稳 | 未保存连续本地正文 | online_read_not_saved |
| 19 | 页面及后续分页可见 | 未保存连续本地正文 | online_read_not_saved |
| 20 | 正文文字层可见 | 未保存连续本地正文 | online_read_not_saved |
| 21 | 从下一篇进入，回目与回末可见 | 未保存连续本地正文 | online_read_not_saved |
| 22 | 完整单页回文 | 已保存完整页面文字 | source_snapshot_available |
| 23 | 两页连续覆盖整回 | 已保存连续分页文字 | source_snapshot_available |
| 24 | 完整单页回文 | 已保存完整页面文字 | source_snapshot_available |
| 25 | 完整单页回文 | 已保存完整页面文字 | source_snapshot_available |
| 26 | 完整单页回文 | 已保存完整页面文字 | source_snapshot_available |
| 27 | 完整单页页面已读 | 未保存独立连续文本 | online_read_not_saved |
| 28 | 完整单页页面已读 | 未保存独立连续文本 | online_read_not_saved |
| 29 | 完整单页页面已读 | 未保存独立连续文本 | online_read_not_saved |
| 30 | 完整单页页面已读 | 未保存独立连续文本 | online_read_not_saved |
| 31 | 完整单页页面已读 | 未保存独立连续文本 | online_read_not_saved |
| 32 | 完整单页页面已读 | 未保存独立连续文本 | online_read_not_saved |
| 33 | 完整单页页面已读 | 未保存独立连续文本 | online_read_not_saved |
| 34 | 完整单页页面已读 | 未保存独立连续文本 | online_read_not_saved |
| 35 | 完整单页页面已读 | 未保存独立连续文本 | online_read_not_saved |
| 36 | 完整单页页面已读 | 未保存独立连续文本 | online_read_not_saved |
| 37 | 完整单页回文 | 已保存完整页面文字 | source_snapshot_available |
| 38 | 完整单页回文 | 已保存完整页面文字 | source_snapshot_available |
| 39 | 完整单页回文 | 已保存完整页面文字 | source_snapshot_available |
| 40 | 完整单页回文 | 已保存完整页面文字 | source_snapshot_available |

### 本地来源文字文件映射

以下文件已存在于 `digital-witnesses/shidian-ocr/`，本轮不重新OCR、不重读影像；作为NA11015数字正文来源层的既有快照继续引用：

- 第三回：`第三回连续分页OCR.txt`
- 第十三回：`第十三回完整页面OCR.txt`
- 第十四回：`第十四回连续分页OCR.txt`（文件末尾疑似不完整，先按partial）
- 第十五回：`第十五回连续分页OCR.txt`
- 第十六回：`第十六回完整页面OCR.txt`
- 第二十二回：`第二十二回完整页面OCR.txt`
- 第二十三回：`第二十三回连续分页OCR.txt`
- 第二十四回：`第二十四回完整页面OCR.txt`
- 第二十五回：`第二十五回完整页面OCR.txt`
- 第二十六回：`第二十六回完整页面OCR.txt`
- 第三十七回：`第三十七回完整页面OCR.txt`
- 第三十八回：`第三十八回完整页面OCR.txt`
- 第三十九回：`第三十九回完整页面OCR.txt`
- 第四十回：`第四十回完整页面OCR.txt`

以上14份中，第三、十三、十五、十六、二十二至二十六、三十七至四十回可作为当前来源快照候选；第十四回必须先核定文件尾是否截断。来源快照不等于逐字校勘或正式工作定本。

## 三、组装优先级

1. **先处理已保存的NA11015来源文本**：第三、十三、十五、十六、二十二至二十六、三十七至四十回；第十四回先核定末尾连续性。沿用已完成故事链结论，只定向检查实质差异。
2. **再处理已在线核读但未保存的NA11015正文**：第十至十二、十七至二十一、第二十七至三十六回。按数字正文页面直接保存连续文本，不重新OCR，不读取影像；保存后记录页面链、首尾锚点和回末。
3. **单独处理NA11015缺口**：第二、四回仅补Next分页；第五、六、八、九回先查NA11015目录/页面是否确有正文，找不到则保留缺口，不用其他来源冒充。
4. **第一回**：补足现存分段文字的连接，第三段若仍无法访问则如实标明缺段；CText SRC-056第一回页面可作并列主要依据，但需保存本地连续文字。
5. **SRC-056其余回次**：按作者指定书目入口逐回确认目录直链。不能确认时，明确保留SRC-056覆盖空缺，SRC-090继续只作补充见证。

## 四、组装前不得误报

- NA11015在线核读覆盖不能写成40回本地正文已保存。
- 14份历史文件不能写成14回均已逐字校读；第十四回当前还须核回末。
- SRC-090的39回页面不能写成SRC-056的39回覆盖。
- WUGUO旧候选本40回不能作为新定本正文，只能追溯其来源和辅助见证读法。
- 正式定本层目前为0/40回已组装；本文件是组装台账，不是全本正文。
