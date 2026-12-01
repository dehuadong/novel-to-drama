# N2D 项目模板

将本目录内容复制到一个已选定作品的项目根目录。替换项目 ID、作品名称和日期；不要把 `unknown` 改成未经核实的版本。

- `project-manifest.json`：项目身份、阶段状态和登记文件入口。
- `artifact-manifest.json`：项目产物、来源、依赖和版本登记。
- `source-manifest.json`：原文、版本、整理本和研究资料来源登记。
- `task-log.json`：阶段任务锚点执行状态及证据。模板只预置 P0；进入新阶段时按任务锚点补齐。
- `01-original-research/original-text/`：P1 获取的原著正文 TXT 文本包；按版本隔离、按卷/回/篇拆分，README 维护完整文件清单。P2 必须直接使用该文本包。
- `workflow-state.md`：人类可读状态；阶段状态必须与项目清单一致。

首次核验：

```bash
python scripts/validate_project.py --project ./your-project --phase P0 --checkpoint entry
```

模板中的 `not_started` 是初始化状态，交付核验出现任务未完成错误是预期行为。
