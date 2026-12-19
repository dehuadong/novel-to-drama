# 视觉风格用户确认回归整改设计

[工单 #710](https://github.com/dehuadong/novel-to-drama/issues/710) · 实际运行样本：`E:\story\story10`（hunu-yonger / 狐女永儿 / EP01试点）

## 已证实的问题

`P10-assets/main/style.md` 写卡52罗杰·狄金斯已是项目基准 confirmed，来源却是 Agent 专业判断、用户未指定风格卡；同项目 `style.json` 写 `confirmation.status=confirmed`、`basis=agent_professional_selection`，`open_questions=[]`，P10 为 ready_for_review。`inventory.json` 的 user_acceptance 仍 pending，说明用户验收没有被当作通过。

根因是 #667/#673 的规则文字：`style-library-fit-and-selection.md` 原第76行要求“用户没有要求参与选型时……继续完成风格基准”“推荐本身不得触发 NEEDS_DECISION”，与第85行 confirmed 必须用户确认的定义冲突。只授权制作全流程、只确认画幅、未回复或没有反对都不是风格确认。

## 修正规则

专业推荐和用户确认分开：Agent 继续独立完成需求画像、候选检索、比较、逐槽取舍、推荐首选及必要备选；推荐完成后必须请用户明确采纳、另选或授权代选。取得决定前只记 recommended／待确认，不能写 confirmed，不能把该推荐作为已确认基准交给下游锁定。已有有效用户确认直接继承，不重复询问。`style recommend` 的 decision_required 只是显式规格冲突标记，不是确认回执。

用户确认需记录可追溯来源和范围；basis 使用 user_confirmed_recommendation、user_selected_card、user_delegated_agent_selection、existing_user_confirmation。agent_professional_selection 只能是推荐依据，不能是 confirmed 依据。

## 同时审计用户裁决边界

用户决定：媒介等制作规格、视觉风格采纳与范围、例外变更、故事板/预演交付范围、平台/预算/授权，以及阶段与最终验收。Agent 专业判断：候选排序与逐槽转译、既定风格下的技术选择、模板固定项、镜头/站位/表演/构图等专业方案。画幅确认也不能推定媒介已确认；production_spec 的确认须能逐字段追溯，不用整块 confirmed_by 替代。

## 机械校验与验收

- style 记录的 confirmation.status=confirmed 时只接受上述用户来源 basis 和非空 source；agent_professional_selection 直接拒绝（STYLE_CONFIRMATION_REQUIRES_USER），缺来源拒绝。recommended 可保留，旧记录没有 confirmation 时不强制迁移。
- 用户只确认画幅、未回复、只授权全流程、Agent 自己选卡四种情形不得写 confirmed；明确采纳、另选、授权代选三种可确认；已有有效确认直接继承。
- 用户确认前不继续 P10→P11；把 story10 的假 confirmed 回正为推荐待确认后才可继续。已生成资产是否复用取决于用户随后选择，不静默重写或默认批准。
