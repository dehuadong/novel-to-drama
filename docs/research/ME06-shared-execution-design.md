# ME06 共享机械执行入口设计 v0.1
<!-- N2D-ME06 -->
基线 ca838888791934005fc67fe35554e18714ea6606；PR73 open未合并。继承ME01–03、ME05 v0.9、R03–05；P0–9扩展延期。实际核读AGENTS、scripts/README、validate_skills包装、n2d_validation接口、workflow-anchors、P12 SKILL及五阶段任务锚点扫描。ME01/02已有源码研究不重复。
## 1 架构取舍
|方案|优点|缺点|结论|
|---|---|---|---|
|单一巨型控制器|入口集中|专业流程耦合、变更牵连、易自动越权|不采纳|
|每技能完整独立脚本|可单独复制|重复解析、索引、诊断、版本冲突|不采纳重复底层|
|统一薄CLI+共享纯函数+技能独立专业入口|统一契约、按需调用、局部测试|共享依赖需明确安装及版本|推荐候选|
保留现有五专项SKILL及总控；脚本不调用模型、不自动完成任务、不接管创作授权。技能可单独从其入口执行，仓库内共享底层；单独复制SKILL不等于机械工具已安装，手工按完整资源降级，不复制五份内核。Python 3.10+标准库沿用现有环境；不引入服务、数据库、插件框架。候选 scripts/n2d.py 薄入口，按实际实现量拆分共享读取/资源/项目查询/编译/验证模块，不提前建立空目录；R05 style_library.py保留接口并委托共享读取/诊断，旧三个validate入口保留兼容。P0–9旧逻辑不在本轮重写；共享修复须回归保护旧调用。
## 2 锚点真实差异
临时JS按实际列表/标题提取五SKILL入口和任务ID：P10 5、P11 5、P12 5、P13 4、P14 5，共24；五入口均找到。workflow-anchors表P11/P12/P14仍写T01–04，漏三个T05；P10/P13一致。仅结构扫描，不证明职责正确或全仓唯一。R03/R04重新组织职责时须显式对照旧任务含义，不能仅因同编号继承完成状态。保留阶段ID、入口ID；任务定义唯一维护调用关系，导航表派生或引用，不长期双维护。资源ID与阶段任务ID分离，锚点只是定位，不是工具调用。任务日志按scope及定义版本解释历史记录，未确认语义迁移不自动改写。
## 3 调用链
总控依据实际输入及用户授权选阶段/工作线→加载专项SKILL→定位任务锚点→task plan解析必要资源及条件→模型确认专业选型→resource assemble完整装配→project context查询实际剧本/资产/状态→模型完成专业设计→compile确定性渲染→check按需结构检查→专业审查/用户验收。一次调用只覆盖指定范围，不自动推进下一任务/阶段，不将READY视为accepted。P10可用剧本入口无需虚构P9；后续依赖实际必要产物及范围，不要求暂停作品同时完成。条件未决返回NEEDS_DECISION，允许不依赖部分继续。
## 4 命令收敛（候选，不是已可运行命令）
统一命令族 task plan、resource get/assemble、style list/get/extract、project query/context/affected、compile image/preview/video/audio/package、check、index build。ME05细粒度get-state/get-asset等作为project query的kind或内部函数，不各建CLI。task plan接受task锚点、明确repo/project/workline/range及已确认参数文件；resource get可不带项目；project query必须明确作用域，不能按cwd猜作品。compile输入已确认源稿/版本及模板，默认stdout或dry-run，显式output才写派生稿；不接受任意脚本字符串/eval。check明确scope及规则集合，不默认全阶段CI。index build显式写缓存；普通查询可内存重建。参数名、目录、schema及子命令最终R06冻结；不重复R05已确认风格能力。
示意：python scripts/n2d.py task plan --task N2D-P10-T03 --project PATH --workline ID --context INPUT.json
python scripts/n2d.py resource get --id N2D-P10-TPL-CHAR-8
python scripts/n2d.py project query --project PATH --workline ID --kind asset --id C-ID
python scripts/n2d.py compile video --input SEGMENT.json --format text
上述资源ID需按实际注册核定，示意不冒充已存在。输入文件不要求为每次调用持久化，允许stdin结构数据；同一参数不接受冲突来源。
## 5 输出、失败及兼容
新CLI候选统一schema_version,operation,scope,input_versions,status,result,diagnostics,coverage；status区分OK/NEEDS_DECISION/PARTIAL/ERROR，诊断细码继承ME03/05；检查结果另区分PASS/FAIL/UNVERIFIED/NOT_APPLICABLE。JSON stdout仅一个合法对象，stderr日志；text模式输出完整正文，管理信息不污染投喂稿。候选退出码0操作成功（非验收）、1已执行且明确结构失败、2无法执行/未决必需输入；部分结果标覆盖，不将未验证当通过。旧CLI退出码0/1/2及参数保留，不静默改变旧报告消费者；旧默认报告写入与新只读默认区别明确。共享路径约束、严格JSON、版本校验、稳定诊断ID；无隐式网络/媒体生成/状态写入。实际写入显式授权，临时输出核验、源版本复核及失败保护。错误不自动修剧情或重试覆盖。无工具时按SKILL完整读取资源及人工装配，标manual/未机械验证；不是CI门禁，必要专业资源缺失仍报告，不假称已读取。计划素材占位正常，未知平台限制不硬门化。
## 6 实施与验证传递
先共享读取/资源提取/任务路由及R05协作，再P10–14专业查询和编译，最后共享检查与交付；现有validator的P10–14硬P9门禁、全工作线门禁、旧任务计数及ready_for_review自动核验冲突在R06列整改，前端扩展不搭车。候选测试：ME06-T01五入口24任务真实扫描；T02导航漏项；T03旧编号语义兼容；T04精确资源提取；T05条件未决；T06作用域隔离；T07无P9入口；T08单阶段不越权；T09统一与旧CLI兼容；T10纯JSON/text；T11错误码与未验证；T12无副作用；T13显式写入失败保护；T14风格接口一致；T15缺共享工具手动降级；T16计划素材；T17真实CLI子进程；T18旧前端回归。仅临时锚点扫描已执行，未实现或运行正式CLI。下一任务ME07机械验证与专业验收边界、测试去重及优先级；R06综合实施矩阵，R07研究验收。正式技能及作品不改，不自动合并。


## P0公共初始化纠正（用户确认）
<!-- N2D-R06-A-LINK -->
统一CLI增加P0 init，项目操作显式--config及--part；--project仅旧接口兼容或初始化根。P0共用，P1–9专业延期。参见R06-A，覆盖旧路径及无需P0表述。
完整设计：[R06-A](R06-A-project-initialization-design.md)。此节优先于旧冲突表述。
