# I06 集成交付验收记录（第四批）

依据：cross-stage-artifact-management-design.md 第12、13节。基线为 #215 合并提交 e06d7d5c434cc976ee0b40fae944eb681415b368；本批 PR #216。第四批是实施分批，不是新增技能任务编号。

## 实施及运行证据

最终代码与技能提交 497259941bf309e0c0bce07c52a07e311e4dd31a，CI job 148867904935：434 tests OK，55 skill checks passed，两项检查成功。此前 #213、#214、#215 分别提供产物审计、引用传播、回退恢复证据，参见同目录对应实施记录。

P12提交要求实际索引的生成段及其提交范围内参考方案；P13每个提交来源必须有音频记录。P14正式提交与确认重新解析已登记 JSON 交付请求，核对当前真实来源、已验收上游、覆盖及版本；未提供目标不算完成。独立执行文本仍须专业审查。涉及 N2D-P12-T02、N2D-P12-T03、N2D-P13-T03、N2D-P14-T05 及其正式阶段交接。

tests/test_n2d_p12_integration.py 的 test_full_formal_handoff_with_optional_audio 验证可选P13、P12版本更新、P14失效、旧引用拒绝、重新验收、历史保留，以及异常包和无关工作线隔离。test_p14_package_consumes_all_production_source_families 验证启用P13的正式交接及七类来源。两项均在上述日志通过。

## 原矩阵证据与边界

以下为已有工程证据映射，不另建测试编号，不将技能文本或模拟确认视为专业验收。

| 原编号 | 已有证据 | 尚未证实 |
|---|---|---|
| X01 | test_p0_drops_phase_output_paths_and_creates_workflow_state；test_p10_archive_cli_registers_and_queries_custom_paths | 已核对测试正文，分别验证P0不配置输出目录及P10自定义路径登记查询 |
| X02 | test_full_formal_handoff_with_optional_audio：P11自定义目录迁移后正式P12/P14交接通过 | 未穷尽目录组合 |
| X03 | #215挂起、目标版本、恢复测试 | 人物专业设计实操 |
| X04 | #215回退协议、P10专业路由规范 | 道具与场景专业实操 |
| X05 | 同一集成测试：6秒拆为两个3秒生成段，P11字节不变，P14遗漏拒绝及补齐通过 | 专业镜头表现审查 |
| X06 | 故事板确认规范、版本绑定确认 | 实际用户拒绝及专业处理 |
| X07 | P10回退规范、#215恢复接口 | 服饰及固定结构专业实操 |
| X08 | P11回退规范、#215恢复接口 | 动作、站位、摄影专业实操 |
| X09 | #214共享引用传播；本批交付隔离 | 全部共享组合未穷尽 |
| X10 | #215历史保留；本批完整修订再验收测试通过 | 专业复审仍需实际执行 |
| X11 | test_missing_registered_source_is_not_reported_as_no_match；test_unregistered_sources_do_not_claim_confirmed_no_match | 另有 test_query_distinguishes_unindexed_unreadable_and_confirmed_absence 通过；机械状态区分已覆盖 |
| X12 | test_p10_asset_path_move_preserves_identity_and_accepted_content_version | P11集成测试补充旧路径缺失诊断、重新登记后ID及版本不变 |
| X13 | #215局部版本绑定确认 | 实际用户局部确认 |
| X14 | test_phase_submit_requires_all_registered_tasks_complete | 当前批次完成及验收不产生all验收记录，测试通过；专业整体覆盖仍需审查 |
| X15 | #215持久化挂起及恢复 | 实际跨会话专业执行 |
| X16 | 本批七类真实登记来源集成测试通过 | 无实际作品迁移 |
| X17 | 本批未提供目标、旧引用、遗漏已验收生成段拒绝测试通过 | 实际交付汇报 |
| X18 | 本批两条完整正式交接测试通过 | 专业审查与真实用户确认未执行 |

## 结论及限制

工程回归通过，不宣称原矩阵全部验收通过。模拟确认仅验证接口，不代表用户授权。P14失效依据实际消费引用；不可解析包按受影响范围保守失效。注册包的影响传播已验证，但通用影响查询是否完整返回P14消费者尚未独立验证；独立执行文本与请求的一致性依赖专业审查。未修改真实作品、未生成媒体、未重做专业模板。本批工程实施可提交PR审查；原设计专业验收仍需实际执行并由用户确认。本记录不自动合并PR。
