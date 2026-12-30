# 狐女永儿｜制作工程

全剧 60 集，当前制作范围第 1—3 集。16:9 横屏，AI 真人写实，风格卡 52 v1。项目 hny-60，制作工作线 main。剧本输入锁定 de0dba782ebd3750f80ab501e66a7a18c2b7c9bd。制作工作线与 Git 分支分别管理。

## 从这里查阅

- [立项包](交付/00_立项包.md) · [全剧集目](交付/总索引.md) · [跨集共用](交付/main/跨集共用/资产与承接.md)
- [视觉资产盘点及图号](P10-assets/main/inventory.md) · [全剧风格](P10-assets/main/style.md) · [空场和人物站位](P10-assets/main/white-blocks.md)
- [前三集导演分镜合读](查阅/狐女永儿-前三集导演分镜.md) · [导演查阅 HTML](查阅/狐女永儿-前三集导演查阅.html) · [人物站位白模](查阅/狐女永儿-人物站位白模.md) · [声线基准](P13-audio-prompts/main/voice-profiles.md)

|集|逐场正文、四类预演附件|分集登记|源镜|
|---|---|---|---:|
|1 母女分途|[EP0001](P11-storyboards/main/EP0001/)|[原登记](交付/main/分集登记/EP0001.md)|35|
|2 淑景园|[EP0002](P11-storyboards/main/EP0002/)|[原登记](交付/main/分集登记/EP0002.md)|33|
|3 寄身东京|[EP0003](P11-storyboards/main/EP0003/)|[原登记](交付/main/分集登记/EP0003.md)|37|

HTML 下载后离线打开。查阅目录为只读副本。[历史](查阅/历史/)中的提案及 42 图版仅用于回溯。当前正式图号为图1—68，所有参考均为计划态。第4—60集只有立项目录和登记范围，未制作相应阶段稿。

## 恢复与验收边界

从仓库根目录执行以下只读命令。以[配置](production-project.json)、[状态](production-state.json)、[冻结汇编](../../剧本材料-制作只读汇编.md)与[配对记录](records/main/)为准。原登记和检查中出现的旧工作区绝对路径仅是当时的证据，不用作恢复入口。

```bash
export N2D_REPOSITORY_ROOT="$PWD"
python .agents/skills/storyboard-director/scripts/production.py recover --config 制作/狐女永儿/production-project.json --workline main
python .agents/skills/storyboard-director/scripts/production.py project context --config 制作/狐女永儿/production-project.json --workline main
```

P10、P11 及 P13 前置声线均保留在制状态，当前定位 N2D-P11-T05。P12、P14 待启动。未签收、未生成媒体。立项范围与本批库存范围有差异，整剧检查从 EP0004 起缺 204 场，12 场正文联合检查受影响。原有 [P10 检查](复验/P10-全剧检查.json)、[P11 检查](复验/P11-全剧检查.json)、[25 个白模入口](复验/单镜白模.json)及[首批说明](查阅/从这里开始.md)保留。图47、52、54、55、57、60、61、63、67 须按独立镜头入口核对。恢复成功仅证明原工作现场可重读。
