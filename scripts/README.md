# 技能开发与审计工具

根目录仅保留开发工具，不承载作品运行时。

- `validate_skills.py`：技能结构核验；`skill_validation.py` 是其开发实现。
- `scan_suspect_glyphs.py`：疑难字形扫描辅助审计，不修改作品正文。

```bash
python scripts/validate_skills.py --repo . --report-dir REPORT
python scripts/validate_skill_references.py --repo .
python scripts/scan_suspect_glyphs.py --help
python -m unittest discover -s tests -v
```

作品创作不接入 CI。独立制作、剧本开发命令分别见 [storyboard-director](../.agents/skills/storyboard-director/references/production-cli.md) 与 [drama-director](../.agents/skills/drama-director/references/screenplay-cli.md)。
