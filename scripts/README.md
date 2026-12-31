> 技能脚本示例中的 `<SKILLS_DIR>` 是技能集合目录占位符，使用前须替换为实际安装目录；它不是字面路径或环境变量。

# 技能开发与审计工具

根目录仅保留开发工具，不承载作品运行时。

- `validate_skills.py`：技能结构核验；`skill_validation.py` 是其开发实现。
- `validate_skill_references.py`：检查现行技能 frontmatter ID、跨技能逻辑资源引用、目标文件与锚点、旧总控目录及运行时引用（必须不存在），以及 A/B 运行时相互依赖和全局 `sys.path` 注入。
- `scan_suspect_glyphs.py`：疑难字形扫描辅助审计，不修改作品正文。

## 本地执行

```bash
python scripts/validate_skills.py --repo . --report-dir REPORT
python scripts/validate_skill_references.py --repo .
python -m unittest discover -s tests -v
python scripts/scan_suspect_glyphs.py --help
```

## 测试覆盖矩阵

| 检查对象 | 测试/执行入口 | 主要断言 | CI |
|---|---|---|---|
| 技能 frontmatter ID 与目录身份 | `test_skill_reference_contract.py` / `validate_skill_references.py` | 规范 ID 存在且与技能目录一致 | 必需 |
| 跨技能逻辑资源引用 | 同上 | 使用 `skill-id/references/file.md#anchor`；目标文件存在，锚点唯一 | 必需 |
| 相对/物理跨技能路径 | 负向 fixtures | 分别报告 `CROSS_SKILL_RELATIVE_PATH` / `CROSS_SKILL_PHYSICAL_PATH` | 必需 |
| 同技能引用、作品产物、机械注册表路径 | 正向 fixtures、`test_flat_reference_layout.py` | 不误判合法本地路径、项目产物路径及注册表物理路径 | 必需 |
| 旧总控退役与 A/B 隔离 | `test_skill_reference_contract.py`、`test_parallel_orchestrators.py` | 旧技能目录/注册路径不存在；A/B 运行时不互相依赖 | 必需 |
| 模块/任务锚点完整性 | `test_module_reference_policy.py` | 阶段标识完整、唯一且注册资源可定位 | 必需 |
| P11 专业技能引用与装配 | `test_p11_cross_skill_reference_policy.py` | 逻辑引用、专业资源、任务和锚点可解析 | 必需 |
| I-D-05 机械模块定位 | `test_production_runtime_reference.py` | 无全局路径污染、拒绝未知/缺失/越界/身份冲突模块 | 必需 |
| CI 工作范围 | `test_ci_scope_policy.py` | push/PR 接入引用检查；创作项目目录不纳入 CI | 必需 |
| 作品真实 Harness 会话 | I-D-07 | 本批不做，不以机械测试代替真实会话验收 | 不适用 |
| 旧总控目录删除/退役 | `test_skill_reference_contract.py`、`validate_skill_references.py` | 旧目录不存在，活动技能/资源注册无旧运行时引用 | 必需 |

## CI 门禁

`.github/workflows/validate.yml` 在 push 与 pull_request 中，对技能、开发脚本、测试、工作流及 README 变更执行同一必需 job，顺序为：

1. `python scripts/validate_skill_references.py --repo .`
2. `python -m unittest discover -s tests -v`
3. `python scripts/validate_skills.py --repo . --report-dir "$RUNNER_TEMP/n2d-skill-report"`
4. `python "<SKILLS_DIR>/visual-asset-prompt-design/scripts/style_library.py" validate`

引用检查失败时输出源文件、行号和规则代码。CI 仅验证技能包与开发工具，不验证 P0—P14 作品内容或真实对话执行。

作品创作不接入 CI。独立制作、剧本开发命令分别见 [storyboard-director](../.agents/skills/storyboard-director/references/production-cli.md) 与 [drama-director](../.agents/skills/drama-director/references/screenplay-cli.md)。
