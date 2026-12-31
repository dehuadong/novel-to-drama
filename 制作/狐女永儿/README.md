# 狐女永儿｜制作工程

全剧 60 集，当前制作范围第 1—3 集。16:9 横屏，AI 真人写实，风格卡 52 v1。项目 hny-60，制作工作线 main。剧本输入锁定 de0dba782ebd3750f80ab501e66a7a18c2b7c9bd。制作工作线与 Git 分支分别管理。

## 从这里查阅

| 目的 | 入口 |
|---|---|
| 按图号、集场或镜头查找 | [全剧查阅 HTML](查阅/main/index.html) · [全剧资产索引](查阅/main/00_全剧资产索引.md) · [接缝素材单](查阅/main/01_接缝素材单.md) |
| 连读导演分镜和四类预演 | [导演台本 HTML](查阅/狐女永儿-前三集导演查阅.html) · [分镜合读稿](查阅/狐女永儿-前三集导演分镜.md) · [审阅说明](查阅/从这里开始.md) |
| 核对制作范围 | [立项包](交付/00_立项包.md) · [60 集名册](交付/总索引.md) · [跨集共用](交付/main/跨集共用/资产与承接.md) |
| 返回制作正本 | [资产盘点](P10-assets/main/inventory.md) · [风格](P10-assets/main/style.md) · [空场与人物站位白模](P10-assets/main/white-blocks.md) · [声线基准](P13-audio-prompts/main/voice-profiles.md) |

离线查阅请保留目录结构，在浏览器中打开 HTML。查阅件供审阅，复制原文不代表正文合格或获准投喂。修改时返回对应正本。

| 集别 | 分集查阅 | 正本和登记 | 源镜 |
|---|---|---|---:|
| 1 · 母女分途 | [制作导航](查阅/main/分集/EP0001/00_制作导航.md) · [素材接线单](查阅/main/分集/EP0001/01_素材接线单.md) | [场稿与附件](P11-storyboards/main/EP0001/) · [分集登记](交付/main/分集登记/EP0001.md) | 35 |
| 2 · 淑景园 | [制作导航](查阅/main/分集/EP0002/00_制作导航.md) · [素材接线单](查阅/main/分集/EP0002/01_素材接线单.md) | [场稿与附件](P11-storyboards/main/EP0002/) · [分集登记](交付/main/分集登记/EP0002.md) | 33 |
| 3 · 寄身东京 | [制作导航](查阅/main/分集/EP0003/00_制作导航.md) · [素材接线单](查阅/main/分集/EP0003/01_素材接线单.md) | [场稿与附件](P11-storyboards/main/EP0003/) · [分集登记](交付/main/分集登记/EP0003.md) | 37 |

## 恢复与验收边界

从仓库根目录执行以下只读命令。以[配置](production-project.json)、[状态](production-state.json)、[冻结汇编](../../剧本材料-制作只读汇编.md)与[配对记录](records/main/)为准。

```bash
export N2D_REPOSITORY_ROOT="$PWD"
python .agents/skills/storyboard-director/scripts/production.py recover --config 制作/狐女永儿/production-project.json --workline main
python .agents/skills/storyboard-director/scripts/production.py project context --config 制作/狐女永儿/production-project.json --workline main
```

P10、P11 和 P13 前置声线均在制，当前定位 N2D-P11-T05。图1—68均为计划，未生成媒体，未签收。P12、P14 未启动。第4—60集仅保留名册，204 场尚未制作。前三集登记保留早期图1—42的任务依据和专业原文。图43—68、场稿、预演附件与前置声音按正本查阅，待核事项见各集登记。总索引的“已开工”只表示存在任务依据。

[审阅说明](查阅/从这里开始.md)列出本批待核项。后续集的语音抽取有 8 处疑点，见冻结汇编第 417、552、1048、1712、2733、3162、3972、4149 行，分别对应第 4、6、13、22、38、46、56、58 集。涉及动作说明、角色发言、字幕与引语，制作到对应集时再核实，勿直接计为对白。
