# N2D 旧布局兼容模板

本目录保留既有项目布局的兼容示例，不是新项目必须复制的目录树。

新项目由公共P0确认项目身份、实际根目录、配置文件名、启用部分及必要输入。公共配置登记 schema_version、project_id、title、root、parts、inputs；root相对于配置所在目录解析，各已启用部分登记 state_path 和必要 output_paths。第一部分 screenplay 对应P1—P9，第二部分 production 对应P10—P14。仅初始化已授权部分；第二部分可直接使用明确路径、版本和范围的可用剧本，不创建原著目录或第一部分台账。外部剧本只读，已有文件不覆盖。初始化脚本由I01-B实现，当前旧模板不提供新接口。

以下说明仅适用于主动选择旧布局或维护既有项目的情形。替换项目 ID、作品名称和日期；不要把 `unknown` 改成未经核实的版本。

- `project-manifest.json`：项目身份、阶段状态和登记文件入口。
- `artifact-manifest.json`：项目产物、来源、依赖和版本登记。
- `source-manifest.json`：原文、版本、整理本和研究资料来源登记。
- `task-log.json`：阶段任务锚点执行状态及证据。模板只预置 P0；进入新阶段时按任务锚点补齐。
- `01-original-research/original-text/`：P1 获取的原著正文 TXT 文本包；按版本隔离、按卷/回/篇拆分，README 维护完整文件清单。P2 必须直接使用该文本包。
- `workflow-state.md`：人类可读状态；阶段状态必须与项目清单一致。

旧布局首次核验：

```bash
python scripts/validate_project.py --project ./your-project --phase P0 --checkpoint entry
```

模板中的 `not_started` 是初始化状态，交付核验出现任务未完成错误是预期行为。
