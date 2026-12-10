# 《狐女永儿》第01—03集 P10-T01 资产提取与匹配

<!-- N2D-PHASE: N2D-P10 | artifact: P10-视觉资产/YONGER-E01-03-P10-T01-资产提取与匹配.md | status: in_progress -->
<!-- N2D-P10-T01 -->

- 工作线：yonger
- 范围：第01—03集
- 输入剧本：`05-screenplay-development/狐女永儿/完整剧本.md` v0.31（production-config登记revision 0.31，文件标题亦为v0.31）
- 画幅：剧集9:16竖屏；人物、场景及道具资产板严格采用各自固定模板画幅，不把剧集画幅套用于资产板
- 本批目的：从第01—03集完整场次提取视觉资产，匹配同一实体、空间和视觉变体；只建立实际需要的图像目标
- 资产归档根路径：`P10-视觉资产/`（由P10选择；不沿用P0配置中的旧`output_paths.assets`作为目录决定依据）
- 重要边界：本轮从清理后的项目状态重新执行，不继承已删除的旧P10提示词正文；只以当前获准剧本、当前技能规范及本轮新作出的项目判断为依据

## 一、逐场资产提取

| 场次 | 可见内容与资产需求 | 处理 |
|---|---|---|
| 01-1 永兴山道·暮 | 圣姑、媚儿；山道、老树、林木、枯叶；暮色及枝叶异常倒伏 | 建立唐代永兴山道空间母版；圣姑、媚儿分别建立人物身份母版。枯叶、树木属于场景组成；风与枝叶倒伏为动态过程 |
| 01-2a 永兴山道·夜 | 圣姑、媚儿、两名戎装力士；同一山道夜景；黑风、母女分离 | 复用同一山道空间，建立夜间光照/环境状态变体；两力士仅本段短时出场，不单独建立个人母版或双人资产板；黑风、风幕、离地与分离属于动态表现 |
| 01-2b 幽宫门前·夜 | 圣姑、侍女；唐代宫门、石阶、紫纱灯笼 | 建立幽宫门前独立场景母版；紫纱灯笼是明确可见且承担局部照明的关键道具，独立设计；侍女仅承担引路功能，不单独建板 |
| 01-3a 永兴山道·夜 | 媚儿；同一山道夜景；黑云遮月、枝条摇晃、人物被风带离 | 复用山道夜景变体；黑云、风力、人物离地均为动态效果，不制作静态特效资产 |
| 01-3b 淑景园·夜 | 媚儿；北宋东京园林外部、草地、园路、花木 | 建立宋代淑景园外部场景母版。媚儿身份/肉身连续，但进入北宋现实环境后采用宋代现实服饰变体；不把唐代服饰沿用到本场 |
| 02-1 淑景园·夜 | 张鸾、媚儿；同一园林外部、月夜及草地落点 | 复用01-3b的淑景园外部空间；不新建第二个“淑景园”。黑云遮月、风止及坠地声响属于动态/时间过程 |
| 02-2 园中书房·夜 | 张鸾、媚儿；书房、榻、书案、桌、汤碗 | 建立淑景园书房独立子空间母版。普通家具、汤碗和汤作为场景陈设，不单独资产化 |
| 02-3a 书房·夜 | 张鸾、媚儿；同一书房、榻及小桌 | 复用书房母版；人物腿软、扶坐等动作不做静态资产 |
| 02-3b 后房·夜 | 张鸾、媚儿；书房相邻后房、床榻、灯 | 建立后房独立子空间母版，并在空间关系中记录其与书房相连；普通室内灯具不单独资产化 |
| 02-3c 书房·夜 | 张鸾；书案、求封文书 | 复用书房母版。求封文书是剧情道具，需在文字连续性中与第03集收起文书的状态对应；剧本未给出可读正文或独特外观，不单独制作图像资产 |
| 03-1a 后房·晨 | 媚儿；同一后房、晨光、茶盏 | 复用后房空间，按实际光源制作晨间状态变体；茶盏是普通陈设，不单独资产化 |
| 03-1b 书房·晨 | 媚儿、张鸾；同一书房、书案、收起求封文书 | 复用书房母版，制作晨间光照变体；求封文书保持与02-3c为同一件，不另建第二资产 |
| 03-2 雷府厅堂·日 | 张鸾、雷允恭；厅堂、案几、选妃名册 | 建立雷府厅堂独立场景母版。选妃名册与求封文书是不同文本道具，不合并；均不单独出图，除非后续镜头明确需要可读内容/关键特写 |
| 03-3a 淑景园书房·日 | 媚儿、张鸾、雷允恭、随从；同一书房、日间状态 | 复用淑景园书房母版，建立日间光照变体；随从为背景功能人物，不单独建立身份母版 |
| 03-3b 雷府厅堂·日 | 雷允恭、张鸾；同一厅堂、案几、茶盏 | 复用雷府厅堂母版；茶盏为普通陈设，不独立资产化 |

## 二、资产匹配与分类

### 人物

| 稳定ID | 人物 | 全剧/本批角色判断 | 本批处理 |
|---|---|---|---|
| C-YONGER-MEIER | 胡媚儿／媚儿 | 核心主角；第01—03集为同一可见个体及同一肉身 | 建立一套四格身份母版；唐代首次出场服饰作为基准造型；北宋现实服饰作为同一人物的造型变体，不另建身份 |
| C-YONGER-SHENGGU | 圣姑 | 重要阶段性角色；本批承担核心亲缘关系及剧情转折 | 建立四格身份母版；本批唐代造型 |
| C-YONGER-ZHANGLUAN | 张鸾／冲霄处士 | 常驻重要配角；第02—03集开始与媚儿形成持续关系 | 建立四格身份母版；北宋道士日常造型 |
| C-YONGER-LEIYUNGONG | 雷允恭 | 阶段性重要功能角色；本批第03集两场出现并推动后续冲突 | 建立轻量四格身份母版，以便相邻集连续辨认；不因历史人物身份额外添加未经剧本支持的官阶标识 |
| C-YONGER-GUARDS-PAIR | 两名戎装力士 | 两名无名短时功能角色 | 不建独立个人身份母版；在场景/镜头文字中用两种可区分体态和同制式服装描述，避免复制同一张脸 |
| C-YONGER-ATTENDANT | 幽宫侍女 | 单场次引路功能角色 | 不单独建身份母版；只在相关场景提示词/镜头描述中给出必要可见形态 |
| C-YONGER-RETAINER | 雷府随从 | 背景功能人物 | 不建个人母版或群像板；按实际镜头需要以普通随从文字描述 |

### 场景

| 稳定ID | 场景实体 | 空间关系与本批范围 |
|---|---|---|
| L-YONGER-YONGXING-ROAD | 唐代永兴山道 | 同一自然山道，覆盖01-1、01-2a、01-3a；暮景基准与夜间光照状态属于同一空间的不同视觉状态 |
| L-YONGER-YOUGONG-GATE | 唐代幽宫门前 | 仅覆盖宫门外石阶、入口及门前停步区域；不扩展殿内 |
| L-YONGER-SHUJING-GARDEN | 北宋东京淑景园外部 | 覆盖01-3b、02-1；同一园林外部空间，不因跨集重复出现而另建 |
| L-YONGER-SHUJING-STUDY | 淑景园书房 | 覆盖02-2、02-3a、02-3c、03-1b、03-3a；与后房相连，夜间/晨间/日间为光照状态变体 |
| L-YONGER-SHUJING-REARROOM | 淑景园后房 | 覆盖02-3b、03-1a；与书房相邻并有可通行连接，夜间/晨间为光照状态变体 |
| L-YONGER-LEI-RESIDENCE-HALL | 雷府厅堂 | 覆盖03-2、03-3b；独立厅堂空间。与淑景园同属雷允恭名下园宅的关系不等于同一室内空间，不合并场景实体 |

### 道具、群像与特效

| 稳定ID/对象 | 类型 | 处理理由 |
|---|---|---|
| P-YONGER-PURPLE-SILK-LANTERN | 道具 | 唐代幽宫侍女手提的紫纱灯笼，外观及局部照明作用明确，独立制作单体道具图 |
| 求封文书 | 剧情道具 | 与第02集折叠、第03集收起为同一件；无独特形制/可读内容要求，不独立出图，连续性文字管理 |
| 选妃名册 | 剧情道具 | 与求封文书为不同物件；仅按普通册页描述，不合并、不虚构名册文字 |
| 汤碗、茶盏、普通灯具、书案、榻、案几 | 普通陈设 | 由场景及镜头描述承载；没有独立资产必要 |
| 两名戎装力士、幽宫侍女、雷府随从 | 功能人物/背景人物 | 不满足建立稳定群像板或个人身份母版的必要条件 |
| 黑风、风幕、枝叶倒伏、黑云遮月、离地与坠落 | 动态表现 | 具有时间过程，交P11/P12；不制作静态特效母版 |
| 神语 | 非视觉内容 | 不建立图像资产；声音设计属于后续P13 |
| 无静态特效资产 | — | 本批没有需要单独冻结为静态图像的特效瞬间 |

## 三、时间、身份与造型连续性

1. **唐代段落**：第01集永兴山道及幽宫门前。剧本明确出现“大唐武则天娘娘”，人物服饰、宫门及力士制式按唐代视觉环境设计。
2. **北宋现实段落**：第01集淑景园起至第03集，地点为东京。人物、园林、书房及雷府厅堂按北宋现实环境设计。
3. **媚儿身份连续**：第01—03集中的媚儿始终是同一名十六岁少女、同一肉身；本批不建立“唐代媚儿”和“宋代媚儿”两个人物实体，不把穿越误作转世。
4. **媚儿造型变化**：唐代段落使用唐代少女服饰；进入北宋现实世界后切换为北宋民间少女常服。该变化是同一人物的服饰造型变体，保持面貌、骨相、年龄感与体态连续。
5. **狐类特征**：第01—03集没有要求媚儿显露狐耳、狐尾、狐形或妖魂外观；人物资产不得擅加这些特征。
6. **圣姑、张鸾、雷允恭**：各自按实际画面时代、身份和场景设计，不将历史身份解释、内心动机或未出现在画面中的背景写入图像提示词。
7. **场景昼夜**：山道、淑景园书房及后房的昼夜变化均只改变有依据的光源、明暗和环境状态，不改变空间拓扑、门窗、家具数量和固定位置。
8. **动态边界**：风、黑云、离地、坠落、人物扶持、端茶、开合文书等动作交P11/P12，不在静态资产母版中表现。

## 四、事实与设计补充分离

- 剧本明确事实：人物称谓与对白、媚儿十六岁、唐代武则天召见、北宋东京、雷允恭园宅关系、具体场次地点与行动、求封文书/选妃名册分别出现。
- 设计补充：人物具体骨相、五官、发式、衣料颜色与工艺；山道弯折及地标；幽宫门与石阶的木石结构；淑景园外部花木与园路布局；书房、后房和雷府厅堂的空间比例、家具细节；紫纱灯笼的骨架及纱面结构。
- 设计补充不得冒充原著考据结论；历史形制以“符合时代的艺术化设计”表达，不虚构精确尺寸、年代考据或史料出处。

## 五、待核及输入一致性

- 当前P10输入以`production-config.json`登记的完整剧本路径及revision 0.31为准；实际读取文件标题为v0.31。
- 发现`00-project/artifact-manifest.json`中`A-P9-YONGER-COMPLETE`旧登记版本仍显示0.29，与实际完整剧本文件标题及production-config的0.31不一致。本轮不修改P9事实源或历史manifest；本批资产设计明确引用实际读取的v0.31。该登记差异需在项目后续状态核对时单独处理。
- 本轮使用GitHub读取的剧本正文进行逐场判断；当前执行环境无法运行仓库本地`python scripts/n2d.py task/project query`，因此不将机械查询标记为已通过。后续T05须保留此验证边界。

## 六、结构化资产记录

<!-- N2D-RECORD: C-YONGER-MEIER -->
```json
{"id":"C-YONGER-MEIER","kind":"asset","aliases":["胡媚儿","媚儿"],"scene_refs":["01-1","01-2a","01-3a","01-3b","02-1","02-2","02-3a","02-3b","03-1a","03-1b","03-3a"],"uses":[{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"all"},"artifact_id":"A-P9-YONGER-COMPLETE","revision":"0.31","sha256":"933e4a633a6a37106eb1d879b82e5c9b007cff8ed155cae49569b4bee02aa19c"}]}
```

<!-- N2D-RECORD: C-YONGER-SHENGGU -->
```json
{"id":"C-YONGER-SHENGGU","kind":"asset","aliases":["圣姑"],"scene_refs":["01-1","01-2a","01-2b"],"uses":[{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"all"},"artifact_id":"A-P9-YONGER-COMPLETE","revision":"0.31","sha256":"933e4a633a6a37106eb1d879b82e5c9b007cff8ed155cae49569b4bee02aa19c"}]}
```

<!-- N2D-RECORD: C-YONGER-ZHANGLUAN -->
```json
{"id":"C-YONGER-ZHANGLUAN","kind":"asset","aliases":["张鸾","冲霄处士"],"scene_refs":["02-1","02-2","02-3a","02-3b","02-3c","03-1b","03-2","03-3a","03-3b"],"uses":[{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"all"},"artifact_id":"A-P9-YONGER-COMPLETE","revision":"0.31","sha256":"933e4a633a6a37106eb1d879b82e5c9b007cff8ed155cae49569b4bee02aa19c"}]}
```

<!-- N2D-RECORD: C-YONGER-LEIYUNGONG -->
```json
{"id":"C-YONGER-LEIYUNGONG","kind":"asset","aliases":["雷允恭","雷太尉","太尉"],"scene_refs":["03-2","03-3a","03-3b"],"uses":[{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"all"},"artifact_id":"A-P9-YONGER-COMPLETE","revision":"0.31","sha256":"933e4a633a6a37106eb1d879b82e5c9b007cff8ed155cae49569b4bee02aa19c"}]}
```

<!-- N2D-RECORD: L-YONGER-YONGXING-ROAD -->
```json
{"id":"L-YONGER-YONGXING-ROAD","kind":"asset","aliases":["永兴山道","山道"],"scene_refs":["01-1","01-2a","01-3a"],"uses":[{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"all"},"artifact_id":"A-P9-YONGER-COMPLETE","revision":"0.31","sha256":"933e4a633a6a37106eb1d879b82e5c9b007cff8ed155cae49569b4bee02aa19c"}]}
```

<!-- N2D-RECORD: L-YONGER-YOUGONG-GATE -->
```json
{"id":"L-YONGER-YOUGONG-GATE","kind":"asset","aliases":["幽宫门前","幽宫门外"],"scene_refs":["01-2b"],"uses":[{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"all"},"artifact_id":"A-P9-YONGER-COMPLETE","revision":"0.31","sha256":"933e4a633a6a37106eb1d879b82e5c9b007cff8ed155cae49569b4bee02aa19c"}]}
```

<!-- N2D-RECORD: L-YONGER-SHUJING-GARDEN -->
```json
{"id":"L-YONGER-SHUJING-GARDEN","kind":"asset","aliases":["淑景园","淑景园外部"],"scene_refs":["01-3b","02-1"],"uses":[{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"all"},"artifact_id":"A-P9-YONGER-COMPLETE","revision":"0.31","sha256":"933e4a633a6a37106eb1d879b82e5c9b007cff8ed155cae49569b4bee02aa19c"}]}
```

<!-- N2D-RECORD: L-YONGER-SHUJING-STUDY -->
```json
{"id":"L-YONGER-SHUJING-STUDY","kind":"asset","aliases":["园中书房","淑景园书房","书房"],"scene_refs":["02-2","02-3a","02-3c","03-1b","03-3a"],"uses":[{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"all"},"artifact_id":"A-P9-YONGER-COMPLETE","revision":"0.31","sha256":"933e4a633a6a37106eb1d879b82e5c9b007cff8ed155cae49569b4bee02aa19c"}]}
```

<!-- N2D-RECORD: L-YONGER-SHUJING-REARROOM -->
```json
{"id":"L-YONGER-SHUJING-REARROOM","kind":"asset","aliases":["淑景园后房","后房"],"scene_refs":["02-3b","03-1a"],"uses":[{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"all"},"artifact_id":"A-P9-YONGER-COMPLETE","revision":"0.31","sha256":"933e4a633a6a37106eb1d879b82e5c9b007cff8ed155cae49569b4bee02aa19c"}]}
```

<!-- N2D-RECORD: L-YONGER-LEI-RESIDENCE-HALL -->
```json
{"id":"L-YONGER-LEI-RESIDENCE-HALL","kind":"asset","aliases":["雷府厅堂"],"scene_refs":["03-2","03-3b"],"uses":[{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"all"},"artifact_id":"A-P9-YONGER-COMPLETE","revision":"0.31","sha256":"933e4a633a6a37106eb1d879b82e5c9b007cff8ed155cae49569b4bee02aa19c"}]}
```

<!-- N2D-RECORD: P-YONGER-PURPLE-SILK-LANTERN -->
```json
{"id":"P-YONGER-PURPLE-SILK-LANTERN","kind":"asset","aliases":["紫纱灯笼"],"scene_refs":["01-2b"],"uses":[{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"all"},"artifact_id":"A-P9-YONGER-COMPLETE","revision":"0.31","sha256":"933e4a633a6a37106eb1d879b82e5c9b007cff8ed155cae49569b4bee02aa19c"}]}
```

<!-- N2D-RECORD: V-YONGER-MEIER-SONG-ATTIRE -->
```json
{"id":"V-YONGER-MEIER-SONG-ATTIRE","kind":"variant","asset_ref":"C-YONGER-MEIER","notes":"同一媚儿进入北宋东京现实世界后的服饰造型变体；保持身份/肉身连续，仅替换时代服饰及必要发式细节","uses":[{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"all"},"artifact_id":"A-P9-YONGER-COMPLETE","revision":"0.31","sha256":"933e4a633a6a37106eb1d879b82e5c9b007cff8ed155cae49569b4bee02aa19c"}]}
```

<!-- N2D-RECORD: V-YONGER-YONGXING-ROAD-NIGHT -->
```json
{"id":"V-YONGER-YONGXING-ROAD-NIGHT","kind":"variant","asset_ref":"L-YONGER-YONGXING-ROAD","notes":"同一山道夜间光照/环境状态；继承空间拓扑及固定地标，不继承暮色光照","uses":[{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"all"},"artifact_id":"A-P9-YONGER-COMPLETE","revision":"0.31","sha256":"933e4a633a6a37106eb1d879b82e5c9b007cff8ed155cae49569b4bee02aa19c"}]}
```


<!-- N2D-RECORD: V-YONGER-SHUJING-STUDY-MORNING -->
```json
{"id":"V-YONGER-SHUJING-STUDY-MORNING","kind":"variant","asset_ref":"L-YONGER-SHUJING-STUDY","notes":"同一书房晨间自然光状态；不改变空间布局及固定陈设","uses":[{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"all"},"artifact_id":"A-P9-YONGER-COMPLETE","revision":"0.31","sha256":"933e4a633a6a37106eb1d879b82e5c9b007cff8ed155cae49569b4bee02aa19c"}]}
```

<!-- N2D-RECORD: V-YONGER-SHUJING-STUDY-DAY -->
```json
{"id":"V-YONGER-SHUJING-STUDY-DAY","kind":"variant","asset_ref":"L-YONGER-SHUJING-STUDY","notes":"同一书房日间自然光状态；不改变空间布局及固定陈设","uses":[{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"all"},"artifact_id":"A-P9-YONGER-COMPLETE","revision":"0.31","sha256":"933e4a633a6a37106eb1d879b82e5c9b007cff8ed155cae49569b4bee02aa19c"}]}
```

<!-- N2D-RECORD: V-YONGER-SHUJING-REARROOM-MORNING -->
```json
{"id":"V-YONGER-SHUJING-REARROOM-MORNING","kind":"variant","asset_ref":"L-YONGER-SHUJING-REARROOM","notes":"同一后房晨间自然光状态；不改变空间布局及固定陈设","uses":[{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"all"},"artifact_id":"A-P9-YONGER-COMPLETE","revision":"0.31","sha256":"933e4a633a6a37106eb1d879b82e5c9b007cff8ed155cae49569b4bee02aa19c"}]}
```



