> 将 `<SKILLS_DIR>` 替换为实际技能集合目录（包含各技能 ID 子目录的父目录）。它是文档占位符，不是字面目录名或环境变量；命令路径请整体保留引号。

# drama-director 独立剧本开发命令行

从任意当前目录以脚本的真实路径调用（下列示例从仓库根运行）。配置为剧本项目根下 screenplay-project.json，状态为 screenplay-state.json。INPUT 是用户确认的配置或状态 JSON。

```bash
python "<SKILLS_DIR>/drama-director/scripts/drama.py" init --config FILE --input INPUT
python "<SKILLS_DIR>/drama-director/scripts/drama.py" init --config FILE --input INPUT --apply
python "<SKILLS_DIR>/drama-director/scripts/drama.py" config --config FILE
python "<SKILLS_DIR>/drama-director/scripts/drama.py" state --config FILE
python "<SKILLS_DIR>/drama-director/scripts/drama.py" update-state --config FILE --input INPUT
python "<SKILLS_DIR>/drama-director/scripts/drama.py" update-state --config FILE --input INPUT --apply
python "<SKILLS_DIR>/drama-director/scripts/drama.py" recover --config FILE
```

默认 dry-run，只有 --apply 写入；已有配置、状态与产物不覆盖。成功退出码 0，错误退出码 1，JSON status/result 或 code/message；--help 输出帮助。recover 只读取本总控配置和状态，不自动推进阶段。`original-work-research`—`ai-screenplay-development` 专业任务继续按各阶段技能正文和资源执行，无统一机械任务注册表。
