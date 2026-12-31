# Novel to Drama Skills

支持原创、改编、续作和外部剧本。按目标分别使用两个独立入口。

## 两个平行总控入口

- [screenplay-engine](.agents/skills/screenplay-engine/SKILL.md) 是唯一编剧入口。复制完整目录即可独立使用。按需选择来源开发、外稿审读、人物、全剧、分集、正式写作、独立审稿或定稿交付。可从一条创意、已有大纲、消息、分集或合集直接开始。按指定范围只读原件，润色与改词先确认权限。草稿经明确选版后才成为有效定稿，按请求交付。
- `storyboard-director` 独立管理制作 P0-B 与 P10—P14。可直接接收用户指定的外部剧本文件。两端不互调、不共享配置与状态，不自动推进。

## 技能调用与资源引用

跨技能调用使用规范技能 ID；跨技能资源使用 `skill-id/references/filename.md#anchor` 逻辑定位，不绑定安装目录。具体规则见 [AGENTS.md](AGENTS.md) 与[目标架构设计](docs/implementation/screenplay-engine-replacement-design.md)。

## 阶段、技能与交付

当前仓库检出默认将技能安装在 `.agents/skills/`；这是本仓库的物理布局，不是技能运行时的固定要求。运行时通过技能自身位置发现 `SKILL_ROOT` 与 `SKILLS_DIR`。编剧命令见[编剧入口](.agents/skills/screenplay-engine/SKILL.md)，制作命令见[制作提示词](.agents/skills/storyboard-director/references/production-cli.md)。

| 阶段 | 平行总控 | 阶段技能 | 核心交付 |
|---|---|---|---|
| P0-B | `storyboard-director` | 总控自身初始化 | 制作范围、规格、剧本输入与独立状态 |
| P10 | `storyboard-director` | `visual-asset-prompt-design` | 视觉风格及资产提示词库 |
| P11 | `storyboard-director` | `storyboard-development` 及七个横向专业技能（ACT/CAM/BLOCK/EDIT/FIGHT/VFX/DIR） | 导演分镜与专业镜头设计 |
| P12 | `storyboard-director` | `shot-prompt-design` | 逐镜图像及视频提示词 |
| P13 | `storyboard-director` | `audio-editing-design` | 声音提示词及剪辑方案 |
| P14 | `storyboard-director` | `ai-production-prompt-development` | 完整制作提示词包的覆盖审查与交付验收 |

## 执行与验收

编剧侧按[替换设计](docs/implementation/screenplay-engine-replacement-design.md)核对材料、版本、依赖和用户决定。旧研究和作品保留原位，按需只读使用。制作任务和资源注册表归 `storyboard-director`。

制作各阶段核心产物使用稳定标记，例如：

`<!-- N2D-PHASE: N2D-P10 | artifact: 06-production-prompts/视觉资产库.md | status: ready_for_review -->`

项目状态、任务和核心产物按既有清单原位维护，不追加过程日志；历史由 Git 保存。上游变化时只复核受影响下游。

CI 仅用于技能包、开发脚本、测试和工作流的开发维护；作品创作阶段不接入 CI。GitHub Actions 只在技能/工具相关文件变更时运行单元测试与技能结构检查。制作侧通过独立 `production.py check` 手动核验；剧本开发侧通过`screenplay.py recover` 核对有效版本。检查结果不替代内容审查或用户验收。命令现状见 [scripts/README.md](scripts/README.md)。

## 工作边界

- 原著事实、研究推断、改编创意分开；正文以实际正确、完整、可读为目标，不要求独立来源登记。
- 故事不按章节机械拆分；不预设影视规格，不擅自改变已验收剧本。
- P10—P14 采用公共资产引用及逐镜提示词，最终展开为可复制文本；当前项目视频生成目标为 Seedance 2.5，指定采用全能参考（R2V）模式，以文字提示词结合图片、视频、音频等参考素材；首帧/首尾帧、文生视频、视频编辑或延长是独立模式，仅在用户明确要求时切换。参考素材可包括人物/场景/道具图片、动作/运镜/白模视频、音色/对白/音乐音频及故事板等，不要求在本技能阶段实际生成媒体。故事板既用于导演审查，也可在用户提供实际图像素材时规划为全能参考。技能包不实际生成图像、视频或音频，不以成片或实测时长作为验收条件。

### 动作和视觉特效的独立使用

单独安装 `fight-scene-director` 或 `visual-effects-design` 时，从当前技能集合复制相应的完整目录，保留随附许可。完整交锋含动作特效由动作导演设计，仅修改效果或设计独立异象时使用视觉特效技能。两者均可直接接收场面描述。

写实动作 `realistic-combat-design`、武侠动作 `martial-combat-design`、玄幻与超自然表现 `fantasy-combat-design` 均在 `.agents/skills/`。可从完整技能集合按名称直接调用，也可单独复制所需技能的完整目录使用。三个独立包仅在用户明确点名时使用。P11 的动作与视觉特效仍由 `fight-scene-director` 和 `visual-effects-design` 分工，七个横向专业的调度不变。

查阅旧稿保留原任务、版本与定位。复算使用与原记录匹配的历史提交和完整安装集，在隔离副本操作。缺少版本时标记未核。在制稿经授权后按同版事实重新判型、执行并核对邻镜，不能替换旧编号或沿用签收。
