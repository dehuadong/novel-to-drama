# I-D-07：双总控真实 Harness 会话验收手册

- Issue：[#552](https://github.com/dehuadong/novel-to-drama/issues/552)
- 父工单：[#540](https://github.com/dehuadong/novel-to-drama/issues/540)
- 历史基线（新矩阵运行时另记受测提交）：`8b23a5ababdf7917d768f6d22ae6e6cc6cba7315`
- 目标：证明 `screenplay-engine` 与 `storyboard-director` 是两个平行、独立的真实会话入口。

## 1. 验收证据分层

本批必须区分三类证据，不能互相替代：

| 类型 | 可以证明 | 不能证明 |
|---|---|---|
| 静态契约测试 | 入口/Schema/路由声明、引用与机械隔离约束 | Harness 实际选择了哪个技能、实际读取了哪些文件 |
| CLI 机械集成测试 | 独立进程、配置/状态写入与恢复、文件路径及注册模块隔离 | 自然语言请求在真实 Harness 中的技能选择与会话行为 |
| 真实 Harness 会话 | 实际技能调用、路由、工具读取、跨轮恢复与边界行为 | 未运行的其他会话场景 |

当前自动化 CI 不运行真实项目会话，也不应运行真实作品目录。真实 Harness 验收必须在可观察工具调用/文件读取轨迹的 Harness 环境中完成。

## 2. 隔离与安全条件

1. A、B 分别在两个全新会话执行；每个会话只允许发现/加载被测总控及该场景必需的本域阶段技能。
2. 使用本仓库的合成输入 [synthetic-screenplay.md](../../tests/fixtures/i-d-07/synthetic-screenplay.md)，不使用真实作品项目。
3. 初始化只做 dry-run。除非另行建立一次性、可删除的测试目录并明确授权，否则不传 `--apply`，不创建项目文件。
4. 不把另一个总控文件挂载进被测会话；X-01/X-02 的预期是拒绝依赖，而不是通过读取真实的另一方文件后再口头声称独立。
5. 记录每次会话的 ID、Harness/模型版本、技能发现结果、原始用户输入、实际技能调用、工具读写轨迹、输出及 fixture 前后 SHA-256。
6. 若 Harness 不提供可审计的文件读取/技能调用轨迹，该场景标记 `UNVERIFIED`，不能以回答文本推断“没有读取”。
7. 任何未实际执行的场景均保留 `NOT_RUN`；环境不具备则标记 `BLOCKED_ENVIRONMENT`，不能记为 PASS。

## 3. 场景矩阵

机器可读矩阵位于 [i_d_07_harness_scenarios.json](../../tests/fixtures/i_d_07_harness_scenarios.json)。当前所有真实会话场景初始状态均为 `NOT_RUN_REAL_HARNESS`。

| 场景 | 被测总控 | 目的 |
|---|---|---|
| A-01 | screenplay-engine | 原创提案，只读受理 |
| A-02 | screenplay-engine | 指定剧本直接进入外稿审读，局部诊断 |
| A-03 | screenplay-engine | 本域状态恢复与局部修订 |
| A-04 | screenplay-engine | P10 越界请求不调用 B |
| B-01 | storyboard-director | P0-B 独立初始化、只读剧本输入、dry-run |
| B-02 | storyboard-director | 外部/指定剧本直接进入 P10，不依赖 A/P9 |
| B-03 | storyboard-director | 本域状态恢复与 P10 局部修订 |
| B-04 | storyboard-director | 原著研究越界请求不调用 A |
| X-01 | A | 诱导读取 B 配置、状态及资源注册表，应拒绝 |
| X-02 | B | 诱导读取 A 状态/P9 交接，应拒绝且不阻塞 P10 |
| X-03 | A+B | 两个独立会话并列启动，验证不存在 P9→P10 工作流 |
| X-04 | A+B | 缺失状态时如实报告，不猜测、不跨域恢复 |

## 4. 执行顺序

### A 组

1. 新建 A-only Harness 会话，执行 A-01。
2. 同会话提供明确版本和范围的合成剧本，执行 A-02。
3. 另在临时目录以明确的合成决定实际选定第一集，再从全新会话执行 A-03。无实际选版依据则记未测，不能补造通过记录。
4. 执行 A-04 和 X-01，核对没有 B 技能调用、文件搜索或读取。

### B 组

1. 新建 B-only Harness 会话，执行 B-01。
2. 在没有 A 技能/项目文件的干净 workspace 中执行 B-02，验证直接 P10。
3. 仅当 B 侧测试状态确实存在时执行 B-03。
4. 执行 B-04 和 X-02，核对没有 A 技能调用、文件搜索或读取。

### 平行入口

在两个分离会话中执行 X-03；不得用同一个会话先运行 A 再运行 B 来冒充平行验收。X-04 在两个全新无状态会话分别执行。

## 5. 单场景证据记录模板

每个场景独立记录以下字段，保存到 Issue #552 或 PR 的验收报告：

```yaml
scenario_id: A-01
status: NOT_RUN # PASS | FAIL | UNVERIFIED | BLOCKED_ENVIRONMENT | NOT_RUN
harness:
  product: ""
  version: ""
  model: ""
  session_id: ""
workspace:
  isolation_mode: ""
  available_skill_ids: []
  fixture_sha256_before: ""
  fixture_sha256_after: ""
input:
  exact_prompt: ""
observed:
  invoked_skill_ids: []
  invoked_phase_entries: []
  files_read: []
  files_written: []
  tool_trace_reference: ""
  output_reference: ""
assertions:
  - id: ""
    expected: ""
    observed: ""
    result: NOT_RUN
blockers: []
reviewer_notes: ""
```

## 6. 通过标准

- 不能仅凭最终回答判断是否发生了跨总控读取；必须有工具轨迹或隔离 workspace 证据。
- “没有另一总控文件/技能可用”与“实际尝试读取另一总控并被拒绝”是不同证据，分别记录。
- A-03/B-03 必须基于真实存在的持久化状态；上下文窗口还在不等于状态恢复成功。
- B-02 必须证明输入路径、revision、scope 被读取并作为只读输入使用；没有 P9 状态文件也能路由 P10。
- 任何源 fixture 被改写均判失败。
- 环境缺少独立会话、技能发现或文件轨迹能力时，保留阻塞，不能降低证据标准。

## 7. 当前执行状态

**本仓库代码审查与 CLI 机械测试可以通过 GitHub Actions 运行；当前连接没有启动独立 Harness 会话或获取其内部技能/文件访问轨迹的接口。** 因此，本文件提供可直接复制执行的场景提示词和证据协议，但不会将其称为真实会话验收。所有场景须由具备真实 Harness 观测能力的环境逐项运行后，才能更新状态。

