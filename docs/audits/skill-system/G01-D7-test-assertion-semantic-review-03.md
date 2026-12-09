# G01 第四批：测试断言语义审查（03）——P12模型文本容量证据

- 审查维度：D5 / D7
- 范围：模型能力登记、P12模型能力说明、视频编译器容量校验、P12容量测试
- 方法：当前 main 源码、资源登记与测试断言静态对照
- 状态：`reviewed_static`
- 问题总登记：[`issue-register.md`](issue-register.md)
- 强制审查依据：[`skill-system-comprehensive-audit-framework.md`](../../standards/skill-system-comprehensive-audit-framework.md)

## 1. 本批结论

确认P12当前模型能力登记中存在未经模型专属来源支持的文本字符上限，并且测试将其固化为强制拒绝条件。

具体为：

- Seedance 2.5登记`max_text_characters: 15000`，但同一登记项的`source_note`明确说明该数值采用此前核查的Runway API参数作为当前设计预算，不代表所有平台统一限制。该证据不能证明Seedance 2.5本身的文本上限为15000。
- HappyWan登记了`max_text_characters: 25000`、45秒时长及参考数量上限，但`evidence_url`和`verified_on`均为空；`source_note`说明来自用户提供的参数速览，尚未独立核验。
- `model-adapters.md`明确规定：未确认的参数留空并标记待核实。
- `test_n2d_video.py::test_model_text_character_boundary`却将Seedance 2.5的15000字符和HappyWan的25000字符作为固定边界，超出即要求`MODEL_TEXT_LIMIT_EXCEEDED`。

这不是“模型限制未知时不做硬编码”的一般原则测试；它实际把来源不充分的数值变成了当前机械执行门槛。对于Seedance 2.5，可能错误拒绝超过15000字符但平台实际允许的提示词。

本批只记录问题和证据，不修改资源登记、编译器或测试。

## 2. 证据链

### 2.1 专业规则

`.agents/skills/shot-prompt-design/references/model-adapters.md` 的“能力配置”明确要求：

- 从统一模型能力记录读取模型及版本、参考类型、各类型数量上限、单次生成时长上限、综合参考数量上限和文本字符上限；
- 能力依据及核验日期随配置维护；
- 未确认参数留空并标记待核实。

因此，数值字段不是可以任意填入的通用预算；只有模型对应的能力证据足够时才可作为硬性限制。

### 2.2 统一资源登记

`.agents/skills/ancient-text-to-drama/references/resource-registry.json` 当前登记：

| 模型 | 文本字符上限 | 证据状态 | 登记说明 |
|---|---:|---|---|
| Seedance 2.5（seedance25） | 15000 | 有Seedance官方入口及核验日期，但文本上限说明引用Runway API参数 | 明确称该值为当前设计预算，不代表所有平台统一限制 |
| HappyWan（happywan） | 25000 | `evidence_url=null`、`verified_on=null` | 用户提供的参数速览，尚未独立核验 |

Seedance官方入口的存在不能自动证明同一登记项中的每个能力字段均由该官方资料支持；字段级来源必须能对应到具体数值。

### 2.3 编译器执行

`scripts/n2d_video.py::compile_video` 读取`n2d_resources.model_capability(model_key)`返回的`max_text_characters`。只要该值非空，编译器就会按最终提示词字符数强制拒绝超限内容，返回`MODEL_TEXT_LIMIT_EXCEEDED`。

所以这不是仅供显示的参考预算，而是影响提示词是否能编译的实际门槛。

### 2.4 测试固化

`tests/test_n2d_video.py::test_model_text_character_boundary`：

- 对`happywan`断言25000字符可通过，增加1字符必须失败；
- 对`seedance25`断言15000字符可通过，增加1字符必须失败；
- 将Seedance 2.5的上限直接作为当前硬性编译契约。

另有`test_unknown_platform_limits_are_not_hardcoded`验证未指定模型时返回`MODEL_CAPACITY_UNCONFIRMED`，但它没有发现“已注册模型的具体数值本身缺乏对应证据”这一情况。

`tests/test_n2d_resources.py::test_registered_models_share_methods_and_differ_in_capacity`也以HappyWan登记的45秒及参考数量值作为已知能力做正向边界测试。其测试能证明代码按登记值计算，不证明这些未经核验的数值真实有效。

## 3. 问题性质

- **规则层（D5）**：能力配置规则要求未确认字段留空；资源登记却把未经模型专属核验的文本字符数写成数值。
- **机械层（D4）**：编译器把该字段当成强制硬门槛，导致错误能力值会直接影响正式提示词编译。
- **测试层（D7）**：测试把当前登记值固化成边界，不能识别证据来源错配；测试通过只证明实现与登记值一致。
- **影响**：Seedance 2.5长提示词可能被不合理拒绝；HappyWan也可能将未经核实的速览参数当成正式限制。

## 4. 后续整改方向（本批不执行）

1. Seedance 2.5的文本字符上限必须取得Seedance对应官方入口/接口的字段级证据；在未确认前将该字段留空，容量状态标记待核实，不以Runway数值代替。
2. HappyWan未核验字段按模型适配规范留空；用户提供的参数速览可以作为待核验输入，但不能作为硬性容量限制。
3. 测试改为区分“已核实的模型上限”和“未确认能力”：已核实值才测试边界拒绝；未知值应验证不会因臆造上限拒绝编译，并保留PARTIAL/待核验状态。
4. 保留模型注册、模型类型和已确认参考/时长能力的独立测试；不要因文本上限问题删除整套模型能力检查。
5. 不把15000简单替换为另一个猜测数值，也不把字符限制改成所有模型统一上限。

## 5. 问题登记

- 新增`AUD-D5-005`：模型能力登记中的文本字符限制缺少字段级模型证据，违反未确认参数留空原则。
- 新增`AUD-D7-029`：P12视频编译测试把Seedance 2.5的Runway来源设计预算及HappyWan未核验参数固化为强制字符边界。
- 两项均为`confirmed`，严重度S1；D4执行影响已在本报告记录，后续实施时需联动核查编译器是否将未知能力误作强制失败。

## 6. 边界

- 本批为源码/规则/测试静态审查，未运行测试或CI。
- 未联网重新核验Seedance官方页面；不宣称已确认平台真实字符上限。
- 未修改资源登记、P12专业规则、编译器、测试或真实项目。
- `AUD-D7-002`仍保持needs_research；本批只完成P12模型文本容量一项专题断言核查。

**本批结论：** 已确认Seedance 2.5文本字符上限的来源错配，以及HappyWan未核验容量值被测试固化的问题。后续应先补足字段级证据或清空未知值，再调整编译器和测试，不得用猜测数字替换。
