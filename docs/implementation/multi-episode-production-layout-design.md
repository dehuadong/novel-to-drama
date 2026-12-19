# 多集制作的分集工作区与跨集资产复用设计（已确认）

[工单 #717](https://github.com/dehuadong/novel-to-drama/issues/717) · 关联 [#714](https://github.com/dehuadong/novel-to-drama/issues/714) / [#712](https://github.com/dehuadong/novel-to-drama/issues/712)。本稿经用户确认，作为 #717 实施与验收依据；不改作品项目。

## 设计前边界

- 现行 `P10-assets/<WL>/` 是**整条工作线**一个范围：`characters/`、`scenes.md`、`props.md`、`static-vfx.md`、`white-blocks.md`、`inventory.md`、`style.md` 都按类别汇总在各工作线目录下，没有 episode 层。多集确实会继续汇总到同一个 `main` 下。
- `P11-storyboards/<WL>/<SC>.md` 与 `panels/<SC>/<selection_kind>.md` 按场号平铺，`SC` 是工作线稳定场号，不是集号；没有按集分目录。
- `P12/P13` 的 `<UNIT>-video.md`、`<UNIT>-wiring.md`、`<UNIT>-previs.md`、`<UNIT>-audio.md` 已以 UNIT 分集（分集剧本的 UNIT 为 EP0001 等）；`P14-delivery/<WL>/delivery.md`、`review.md` 仍每工作线一份，没有分集视图。
- P10 inventory 有 `unit_ids`、`scene_ids`，但各资产主记录没有形成“属于哪集、被哪些集复用、是哪集新增的变体”的可核对范围。此前初步路由文档提过“跨集复用资产按类别维护”，但 #683 的最终固定布局没有把它实现为分集规则。

结论：**跨集复用有“保留在 P10 类别内、不按集重复生成”的方向，但没有完成分集工作区设计。当前界面是缺的。**

## 核心原则

1. **工作线与集分开。** `<WL>` 是制作工作线（可为全剧一个 `main`），`<UNIT>` 是集（如 EP0001）；不把 `workline` 当集号，也不靠每集另建工作线来复用资产。
2. **资产身份与使用范围分开。** 人物身份母版、全剧风格、基准四格/母版和稳定图号是工作线共享，只定义一次；不在每集重新写提示词、重新扣图号。每集记录的是使用哪些资产及版本、本集新增什么变体/状态/道具/场景/白模，而不是复制一份母版。
3. **按集的归集只归“集内单位”，不复制跨集事实。** 新增造型变体、场景状态、白模入口状态、场次分镜、面板等可归属某 UNIT；若同一实体/场景/道具在后续集复用，引用它的稳定 asset ID 和原图号，不新建同形目标。变体若跨集复用，也复用同一个变体目标。
4. **编号不按集重排。** P10 图号仍是工作线稳定编号；SC/SEG 等既有稳定性继续保留；分集只是分组，不重置编号。

## 确认方案

- P10 共享层保持人物身份母版、风格等跨集资产（`P10-assets/<WL>/characters/...` 等）。按集的资产归属只放在明确的分集工作区或范围字段中，避免出现同一角色每集一份母版。
- P10 按集可拆的是：**集内新增/首次使用的造型变体、场景状态、道具、静态特效、白模入口状态**；每项有稳定资产 ID、所属 UNIT、首次场镜/入口状态及引用关系，后续集直接引用，不复制。
- P11 场分镜、五类面板与审查按 UNIT 归入集目录：`P11-storyboards/<WL>/<UNIT>/SCxxxxxx.md`、`<UNIT>/panels/<SC>/<selection_kind>.md`、`<UNIT>/reviews/<SC>.md`；机器记录在 `records/<WL>/P11/<UNIT>/` 同相对路径。`inventory.scene_unit_map` 是显式 SC→UNIT 映射，键恰为 `scene_ids`、值属于 `unit_ids` 且覆盖全部 `unit_ids`；多个 UNIT 时必填，不从文件名反推。
- P12/P13 已具备 UNIT 级文件，保留现行命名；P14 确认采用**每 UNIT 一份交付视图**：`P14-delivery/<WL>/<UNIT>/delivery.md`、`review.md` 与 `records/<WL>/P14/<UNIT>/` 同名 JSON，manifest 的 `unit_ids` 恰为该 UNIT。不另建工作线总册。
- `unit_ids`/`scene_ids` 等范围信息与分集工作区实际文件、资产图号必须相互一致；不新建平行台账。

## 实施约束与验收

1. 采用“全局资产母版仅一份 + 集内范围字段 + 集内新增变体/状态/白模”的分层，不接受每集复制全部道具/场景/母版。P10 的 `asset`/`variant`/`image_target` 可选 `unit_ids` 标识集内归属或本集新增；省略即工作线共享，`unit_ids` 必须属于 inventory 的 `unit_ids`。
2. 启用 `scene_unit_map` 后，P11 与 P14 必须走上述 UNIT 路径，不得混用工作线平铺路径；无映射的既有单 UNIT 布局（含只有一个 EP 的旧项目）沿用现行路径。P12/P13 保持 `<UNIT>-...` 命名。
3. 图号、asset ID、变体 ID 及 SC/SEG 等稳定编号不得按集重排；跨集复用引用原记录、原图号及版本。
4. 验收：正例同时包含至少两个 EP UNIT、共享母版与一个有 `unit_ids` 的集内资产、显式 SC→UNIT 映射、P11 UNIT 目录、P12/P13 UNIT 文件与 P14 每 UNIT 交付视图；反例拒绝缺映射、错集 P11 路径、未知资产 UNIT 范围、跨集复用重编号或混用平铺路径。
5. 本次不改 `E:\story\story05` / `E:\story\story10` 或任何作品项目；不并入 A 批 #716，不提供旧混合路径兼容。