# P11-T01A《狐女永儿》60集分镜叙事节拍图 v0.1

<!-- N2D-PHASE: N2D-P11 | artifact: 07-storyboards/P11-T01A-狐女永儿60集分镜节拍图.md | status: completed -->

## 1. 输入与边界

- 输入剧本：P9正式定稿《狐女永儿》完整剧本 v0.29，60集；9:16竖屏；各集秒数以剧本标题标注为准。
- 输入资产：P10人物、场景、道具、特效资产提示词库；统一真人写实古装历史奇幻基准。
- 本文件只拆解剧本既有叙事节拍、镜头对应位置和资产调用，不增写剧情，不修改对白，不补原著留白。
- P11逐镜时长是文本估算；实际朗读、配音、生成片段长度和剪辑节奏留待AI制作阶段验证。
- 镜头拆分应服务信息、动作因果、表演和空间理解；不是把每句台词机械切成一个镜头。

## 2. 镜头与剧本定位编号

- 集编号：Y01—Y60，对应剧本第01—60集。
- 场编号：Y01-S01、Y01-S02……，按剧本每个三级场景标题顺序编号；原剧本中的子场（如01-2a/01-2b）保留为场内子节拍，不另造主场。
- 镜头编号：Y01-S01-001、Y01-S01-002……；每场从001顺序递增，后续新增镜头只在对应场内追加，不重排其他场镜头。
- 资产引用：使用P10-T01—T04中的C人物、G群体、L场景、P道具、V特效、M坐骑/变形实体ID；下表列关键资产，非关键群演由G类调用。
- 时间：每集预算来自P9；场景秒数合计如有分秒误差，以剧本总集时长为准，不擅自延长或压缩剧情。

## 3. 60集叙事节拍与场景映射

| 集 | 集名 / 预算 | 场景映射与核心节拍 | 本集视觉主任务 / 资产锚点 |
|---|---|---|---|
| 01 | 母女分途 / 105s | Y01-S01 山道暮色：母女谈哥哥、赴西岳及相依关系；Y01-S02 夜山道：黑风截断母女，力士奉武后之命带走圣姑；Y01-S03 山道至淑景园：神语预言，媚儿被风掳至东京。 | 先建立母女亲密，再以风幕制造分离；C-SHENGGU、C-MEI、L-YONGXING-ROAD、L-YOUGONG、V-DARK-WIND。 |
| 02 | 淑景园 / 105s | Y02-S01 张鸾发现昏迷媚儿；Y02-S02 媚儿醒来追问母亲、说明来历；Y02-S03 张鸾收她为侄女并暗自盘算“冲霄处士”预言。 | 救助表象与私欲并置；C-ZHANGLUAN、C-MEI、L-SHUJING-GARDEN。 |
| 03 | 寄身东京 / 105s | Y03-S01 媚儿希望外出寻母，张鸾转谈选妃；Y03-S02 张鸾向雷允恭推荐“侄女”；Y03-S03 雷允恭见媚儿、拒绝选妃年龄条件并提出自己迎娶。 | 张鸾选择权力机会、媚儿被当作筹码；C-ZHANGLUAN、C-MEI、C-LEIYUNGONG、L-LEI-MANSION。 |
| 04 | 强娶 / 105s | Y04-S01 雷允恭明确求娶并压迫张鸾；Y04-S02 媚儿质问张鸾、提出逃走；Y04-S03 张鸾给锁身咒衣及口诀；Y04-S04 雷府新房试图强脱衣物失败。 | 强迫婚姻的权力差与锁身咒第一次可视化；P-LOCK-CLOTHES、V-LOCK-SPELL。 |
| 05 | 锁身 / 95s | Y05-S01 雷允恭要求张鸾解咒，张鸾借缘分未到劝退；Y05-S02 媚儿被转移别房并限制出入；Y05-S03 张鸾因求封受阻，决定绘制媚儿画像。 | 被困状态、张鸾的利益计算；L-LEI-MANSION、L-SHUJING-GARDEN、P-PAINTING。 |
| 06 | 画中魂 / 105s | Y06-S01 张鸾在旧房设坛召画仙；Y06-S02 媚儿魂影离体、画像轮廓生成；Y06-S03 张鸾取画并确认“僧繇笔”；Y06-S04 媚儿醒来虚弱，张鸾悬画。 | 肉身与画像两地交叉，确立媚儿妖魂/画像视觉规则；C-MEI、V-SOUL-SEPARATION、P-PAINTING。 |
| 07 | 妲己旧事 / 105s | Y07-S01 瞿瞎子讲妲己入宫与狐妖覆亡，媚儿反问自由；Y07-S02 梦中媚儿着冠服、圣姑与左黜出现，神语再现；Y07-S03 媚儿借众人外出机会准备伪装。 | 以故事与梦境推动媚儿对“王后”命运的误解；C-MEI、C-SHENGGU、C-ZUOCHU。 |
| 08 | 选妃 / 105s | Y08-S01 媚儿乔装越墙；Y08-S02 礼部选妃现场呈现候选女子与家人；Y08-S03 媚儿在土地堂犹豫后继续；Y08-S04 夜探皇城与御花园。 | 竖屏以高墙和纵向宫苑制造迷路感；C-MEI、G-COURT、L-PALACE、L-EARTH-GOD-SHRINE。 |
| 09 | 东宫 / 115s | Y09-S01 媚儿在御花园发现重重宫墙；Y09-S02 化宫娥进入资善堂后堂，以狐涎伪茶接近太子；Y09-S03 关圣神影显现、幻术被破。 | 宫墙空间建立失败路径；法术被识破以反应和幻光消散呈现；C-MEI、C-GUANSHENG、L-PALACE、V-ILLUSION-ARMY（仅对应本场实际幻术，不混用实体法术）。 |
| 10 | 魂归画 / 105s | Y10-S01 雷允恭发现媚儿失踪；Y10-S02 雷府官身来淑景园问人，张鸾焚符；Y10-S03 媚儿从画像显形，讲述东宫被关圣识破。 | 画轴显魂与张鸾藏匿形成因果闭环；C-MEI、C-ZHANGLUAN、P-PAINTING、V-SOUL-SEPARATION。 |
| 11 | 五十两 / 105s | Y11-S01 张鸾将画卖给胡家解库；Y11-S02 胡浩借口理账避开张氏；Y11-S03 胡浩夜召画中媚儿，媚儿显形；Y11-S04 张氏带人靠近书院。 | 画像从张鸾手中转入胡家，建立胡宅空间关系；C-HUHAO、C-ZHANGSHI、C-MEI、L-HU-ESTATE、P-PAINTING。 |
| 12 | 画灰 / 105s | Y12-S01 张氏发现画中女子与胡浩隐瞒；Y12-S02 数月后张氏有孕；Y12-S03 约一年后张鸾来访、稳婆临产；Y12-S04 张氏服红药后生下女婴，画中媚儿转生因果进入永儿线。 | 以时间跳切清楚标记孕期与出生；不把转生表现为同一肉身；C-HUHAO、C-ZHANGSHI、C-MEI、C-YONGER-INFANT、P-PAINTING、V-PAPER-ASH-SWIRL。 |
| 13 | 七岁 / 95s | Y13-S01 七岁永儿学习算账；Y13-S02 回叙雷允恭获罪、淑景园没官；Y13-S03 张鸾在茅庵告知圣姑媚儿转生，圣姑确认女儿下落。 | 年龄跳跃与前史信息清楚区分；C-YONGER-7、C-ZHANGLUAN、C-SHENGGU、C-ZUOCHU、C-DANZI、L-BO-PING-HERMITAGE、V-SHENGGU-MANIFEST。 |
| 14 | 寻女 / 95s | Y14-S01 回忆幽宫圣姑与武后旧事；Y14-S02 左黜说明离剑门经历、蛋子与预言；Y14-S03 十三岁永儿在胡家长大、媒人来议亲；Y14-S04 圣姑远望胡宅，判断女儿生活优渥难以求法。 | 圣姑寻女与永儿现实生活形成距离；C-SHENGGU、C-YONGER-13-14、C-WUHOU、C-ZUOCHU、C-DANZI、L-YOUGONG、L-HU-ESTATE。 |
| 15 | 天火 / 105s | Y15-S01 中秋家庭团聚；Y15-S02 夜间胡宅起火，圣姑暗中施法取走财物；Y15-S03 胡浩在废墟寻找财物却只见灰烬；Y15-S04 胡家搬入不厮求院，生活骤贫。 | 火灾前后同一宅院状态对照，财物“消失”不表现为圣姑公开抢夺；V-ASH-OBJECT-RETRIEVAL、L-HU-ESTATE。 |
| 16 | 雪中饼 / 105s | Y16-S01 不厮求院米缸见底，永儿被派买饼；Y16-S02 永儿雪泥中捡回散落铜钱；Y16-S03 屋檐下分饼给乞婆；Y16-S04 乞婆还原破钱并问永儿是否想学法。 | 贫困与善意先于授法；C-YONGER-13-14、C-SHENGGU-BEGGAR、L-HU-ESTATE、G-SONG-CIVILIANS。 |
| 17 | 如意宝册 / 105s | Y17-S01 乞婆交付紫罗袋和如意宝册后消失；Y17-S02 胡浩向糜必达追债无果；Y17-S03 留义证明曾代还银两；Y17-S04 夜里永儿打开紫罗袋。 | 以现实困境推动永儿第一次主动用法；C-YONGER-13-14、C-SHENGGU-BEGGAR、C-HUHAO、C-MIBIDA、C-LIUYI、P-PURPLE-BAG、P-RUYI-BOOK。 |
| 18 | 救家 / 105s | Y18-S01 永儿照册变出铜钱；Y18-S02 变米失控、米桶箍断，张氏赶到后停止；Y18-S03 胡浩检查后门与地面，未见外人痕迹。 | 法术成功与失控后果同场呈现；钱米有重量和容器反馈；V-COIN-RICE-MANIFEST、P-MONEY-RICE。 |
| 19 | 焚册 / 105s | Y19-S01 胡浩发现变钱米，担心官府捉妖而责打女儿（不展示伤口）；Y19-S02 张氏安慰永儿；Y19-S03 永儿求圣姑，圣姑交还完整紫罗袋。 | 父女冲突落在保护与恐惧，不将胡浩脸谱化；C-HUHAO、C-ZHANGSHI、C-YONGER-13-14、C-SHENGGU、P-PURPLE-BAG。 |
| 20 | 竹杖替身 / 105s | Y20-S01 圣姑向永儿说明前世母女关系，永儿无法接受；Y20-S02 夜间竹杖化永儿替身，真身离床；Y20-S03 圣姑带永儿登大相国寺浮图，仙鹤化纸片收回。 | 替身与真身的身体连续性必须清楚；C-YONGER-13-14、C-SHENGGU、P-BAMBOO-STAFF、M-WHITE-CRANE、V-DOUBLE-TRANSFORM。 |
| 21 | 昼夜 / 95s | Y21-S01 数日夜间练藏形；Y21-S02 白日胡浩向女儿道歉并询问变钱米；Y21-S03 板凳腾空，胡浩惊慌抱住凳面，永儿令其落地。 | 训练时间跳切与家庭关系缓和并行；C-YONGER-13-14、C-HUHAO、C-ZHANGSHI、C-SHENGGU、P-WOODEN-STOOL。 |
| 22 | 复业 / 105s | Y22-S01 永儿分配钱米并建议租铺复业；Y22-S02 平安街彩帛铺开张、顾客询价；Y22-S03 胡家团聚，胡浩要求永儿停用法术；Y22-S04 胡浩在柴房外听见兵马声。 | 复业建立生活恢复，但兵马声埋下法术训练风险；C-HUHAO、C-ZHANGSHI、C-YONGER-19、L-HU-ESTATE、L-BEIZHOU-MARKET。 |
| 23 | 豆人纸马 / 105s | Y23-S01 永儿练豆草微缩军阵、军马实景与金篦化剑，第一次收法不顺；Y23-S02 胡浩隔门窥见兵阵，联想到捉妖榜；Y23-S03 胡浩持刀进入柴房，父女冲突升级。 | 微缩/实体军阵转换遵守比例与媒介连续；C-YONGER-19、C-HUHAO、P-RED-WHITE-BEANS、P-BEAN-GRASS、P-GOLD-COMB、V-BEAN-ARMY。 |
| 24 | 笤帚 / 115s | Y24-S01 胡浩误以为砍死永儿替身，遮盖后锁门；Y24-S02 胡浩酒后向张氏承认误杀女儿；Y24-S03 次晨掀开布只见断笤帚；Y24-S04 胡浩提出把永儿嫁出去。 | 不展示血腥，不让真永儿与替身同框混淆；C-HUHAO、C-ZHANGSHI、C-YONGER-19、P-BROOM-DOUBLE、V-DOUBLE-TRANSFORM。 |
| 25 | 择婿 / 105s | Y25-S01 媒人推荐人选，胡浩推回帖子；Y25-S02 焦家养娘整理憨哥，焦玉确认胡家知情；Y25-S03 张氏询问永儿对焦家婚事的看法。 | 婚姻安排中的信息不对称与父母分歧；C-HUHAO、C-ZHANGSHI、C-HANGE、C-ZHANGSANSAO、C-LISISSAO、C-JIAOYU、C-JIAO-NURSE、L-JIAO-HOUSE。 |
| 26 | 成婚 / 105s | Y26-S01 婚礼上憨哥表现出理解障碍，张氏发现被隐瞒；Y26-S02 新房中养娘安顿两人；Y26-S03 婚夜胡浩与张氏争执，揭示嫁女动机。 | 婚礼喜庆与母亲震惊形成反差；不以嘲弄方式表现憨哥；C-YONGER-19、C-HANGE、C-ZHANGSHI、C-HUHAO、C-JIAO-NURSE、G-JIAO-HOUSEHOLD、L-JIAO-HOUSE。 |
| 27 | 宿债梦 / 105s | Y27-S01 永儿婚夜独坐、思念圣姑；Y27-S02 梦中圣姑说明憨哥前世为贾清风；Y27-S03 晨起永儿帮憨哥整理衣带，开始接受现实。 | 梦境信息与现实关系变化清楚；不增加贾清风前世实体回忆镜头；C-YONGER-19、C-SHENGGU、C-HANGE、M-WHITE-CRANE。 |
| 28 | 三年 / 95s | Y28-S01 永儿在焦家照料公婆与憨哥；Y28-S02 四季跳切表现三年相处；Y28-S03 夏夜永儿提出换处乘凉。 | 用重复动作和季节变化交代时间，不重复拍完整日常；C-YONGER-22、C-HANGE、C-JIAO-MOTHER、G-HOUSEHOLD、L-JIAO-HOUSE。 |
| 29 | 城楼虎 / 115s | Y29-S01 板凳化白额虎，夫妻乘虎腾空；Y29-S02 数夜登城楼乘凉，巡军脚步接近；Y29-S03 城下张千、李万发现屋脊有人。 | 空间由焦家天井过渡到城楼屋脊，白额虎实体重量与高空移动可信；C-YONGER-ADULT、C-HANGE、C-ZHANGCHENG（此处不调用）、G-PATROL、P-WOODEN-STOOL、V-BENCH-TIGER。 |
| 30 | 被捕 / 105s | Y30-S01 憨哥中箭坠落被巡军拘住，永儿脱身；Y30-S02 永儿回房，黎明离开；Y30-S03 开封府公堂问讯并引出两家。 | 坠落以反应、远景和拘捕结果交代，不展示伤口；C-YONGER-ADULT、C-HANGE、C-ZHANGDE（官员按剧本称谓）、G-PATROL。 |
| 31 | 两家受累 / 105s | Y31-S01 焦玉受审并被问永儿去向；Y31-S02 胡浩被传讯、焦玉提出三千贯寻人；Y31-S03 憨哥开枷离开，焦玉与胡浩隔街相望。 | 公堂空间和两家人的无力感；不展示刑伤；C-HUHAO、C-HANGE、C-ZHANGCHENG（无关角色不调用）、G-LOCAL-OFFICIALS。 |
| 32 | 托枕 / 105s | Y32-S01 永儿在城外遇陈善；Y32-S02 陈善把枕交给旧学生保管；Y32-S03 次日陈善取枕，转向郑州行程。 | 通过枕头与人物行动连接逃亡路线，不虚构额外传送特效；C-YONGER-ADULT、C-CHENSHAN、L-ZHENGZHOU-EMPTY（后续）。 |
| 33 | 车钱 / 95s | Y33-S01 永儿遇推空车的卜吉；Y33-S02 二人同行至郑州东门，卜吉不追问；Y33-S03 永儿指向刁通判空宅，卜吉等候。 | 以人物距离和对话建立信任/误会；C-YONGER-ADULT、C-BUJI-MERCHANT、L-ZHENGZHOU-EMPTY。 |
| 34 | 跳井 / 115s | Y34-S01 卜吉与老院子争辩空宅有人；Y34-S02 穿过后厅到井边，永儿现身并坠井；Y34-S03 老院子阻拦卜吉离开并呼救。 | 井口、后厅和入口空间连续，永儿行动原因不补写；C-BUJI-MERCHANT、C-YUANLAO、C-YONGER-ADULT、L-ZHENGZHOU-EMPTY。 |
| 35 | 公堂 / 105s | Y35-S01 郑州知州审问卜吉与老院子；Y35-S02 委官安排井下搜寻器具并系铃；Y35-S03 水手下井失联，卜吉被迫承担责任。 | 井箩、铃、绳索和辘轳的受力关系清楚；C-BUJI、G-WELL-STAFF、L-ZHENGZHOU-YAMEN、P-WELL-BASKET。 |
| 36 | 井下无人 / 115s | Y36-S01 井箩升起，水手已无生息；Y36-S02 卜吉被命下井；Y36-S03 卜吉落入干燥异境，发现石虎洞门。 | 不展示尸体细节；从井下黑暗到干燥异境建立空间转换；C-BUJI-PRISONER、G-WELL-STAFF、L-WELL-OTHERWORLD、V-OTHERWORLD。 |
| 37 | 石虎 / 105s | Y37-S01 卜吉试探石虎并确认其为石像；Y37-S02 沿松径走向宫府；Y37-S03 圣姑与永儿接待，卜吉质问其遭遇。 | 石虎必须保持实体石材，宫府是独立异境而非井水洞穴；C-BUJI、C-SHENGGU、C-YONGER-ADULT、L-WELL-OTHERWORLD。 |
| 38 | 金鼎 / 105s | Y38-S01 圣姑解除禁法，卜吉拒绝学法；Y38-S02 圣姑交付黄罗包裹金鼎并嘱咐交知州；Y38-S03 卜吉乘竹箩返回井沿。 | 金鼎交接和封包状态连续；C-BUJI、C-SHENGGU、P-GOLDEN-TRIPOD、P-GOLDEN-TRIPOD-WRAP、P-WELL-BASKET。 |
| 39 | 贪鼎 / 105s | Y39-S01 卜吉在公堂呈报井下经历，知州私藏金鼎；Y39-S02 卜吉被判杖责、刺配密州；Y39-S03 亲随报告卜吉扬言告状。 | 金鼎由卜吉交知州、由知州转入后堂，不能无故消失；C-BUJI、C-LEADER-WANGJIANG（仅对应官员资产按实际角色使用）、G-LOCAL-OFFICIALS、P-GOLDEN-TRIPOD。 |
| 40 | 途中 / 105s | Y40-S01 回叙押解差役索钱；Y40-S02 林中差役欲杀卜吉；Y40-S03 张鸾现身追问圣姑与金鼎案。 | 押解路线、人物位置和刀具状态连续；C-BUJI-PRISONER、C-ZHANGLUAN、C-DONGCHAO、C-XUEBA。 |
| 41 | 反击 / 115s | Y41-S01 张鸾以银两支开差役；Y41-S02 差役醒来发现身处山神庙，张鸾与卜吉消失；Y41-S03 张鸾进入公堂质问知州私藏金鼎。 | 纸钱与幻境结果通过场景切换呈现，不增加法术机制；C-ZHANGLUAN、C-BUJI、G-LOCAL-OFFICIALS。 |
| 42 | 离去 / 115s | Y42-S01 卜吉从金鼎中现身，知州惊惧；Y42-S02 同知接管州务、知州死亡并奏报；Y42-S03 张鸾与卜吉离开郑州。 | 卜吉由鼎中现身是关键因果镜头；C-BUJI、C-ZHANGLUAN、G-LOCAL-OFFICIALS、P-GOLDEN-TRIPOD。 |
| 43 | 焦黑炊饼 / 95s | Y43-S01 左黜在东京饼摊用法环戏弄任迁；Y43-S02 连续交换食物并刁难；Y43-S03 饼架全部焦黑。 | 法环声音与食物结果分镜，避免无理由跳变；C-ZUOCHU、C-RENQIAN、P-MAGIC-RING、L-TOKYO-MARKET、V-RING-ILLUSION。 |
| 44 | 猪头与冷炉 / 105s | Y44-S01 张琪讲述猪头异动伤人事件；Y44-S02 吴旺素面店炉火熄灭；Y44-S03 三人追随法环声出城。 | 用短回叙说明既发事件，不重复重拍；C-ZHANGQI、C-WUWANG、C-RENQIAN、C-ZUOCHU、P-MAGIC-RING。 |
| 45 | 佛肚 / 105s | Y45-S01 三人围堵莫坡寺佛殿，左黜攀上佛像；Y45-S02 任迁、张琪被佛身异境吞入；Y45-S03 吴旺找到同伴并摸索通道出口。 | 佛身异境入口与井下宫府区分；C-RENQIAN、C-ZHANGQI、C-WUWANG、C-ZUOCHU、L-MOPO-TEMPLE、V-OTHERWORLD。 |
| 46 | 异境 / 105s | Y46-S01 三人走出异境山径到庄院；Y46-S02 圣姑招待，左黜进门被认出；Y46-S03 圣姑要求左黜向三人赔礼。 | 庄院空间与三人由戒备转缓和；C-SHENGGU、C-ZUOCHU、C-RENQIAN、C-ZHANGQI、C-WUWANG、L-HERMITAGE。 |
| 47 | 葫芦纸马 / 105s | Y47-S01 左黜展示水火葫芦；Y47-S02 纸马化白马并腾空后复原；Y47-S03 圣姑提醒任迁尚未得法。 | 水火与纸马两种独立法术，法器持有者连续；C-ZUOCHU、C-ZHANGQI、C-WUWANG、C-RENQIAN、P-GOURD、P-PAPER-HORSE、V-GOURD-WATER-FIRE、V-PAPER-HORSE。 |
| 48 | 板凳虎 / 115s | Y48-S01 永儿演示板凳化白额虎；Y48-S02 任迁试法受惊，永儿指导收回；Y48-S03 圣姑说明需要众人相助。 | 板凳实体与白额虎的变形链连续；C-YONGER-ADULT、C-RENQIAN、C-SHENGGU、P-WOODEN-STOOL、V-BENCH-TIGER。 |
| 49 | 约定 / 95s | Y49-S01 三人承诺日后相助并请求返回；Y49-S02 三人在莫坡寺醒来，法器各自出现；Y49-S03 左黜现身提醒次日再来。 | 异境与现实醒转的同一身体位置对应，法器归属清楚；C-RENQIAN、C-ZHANGQI、C-WUWANG、C-ZUOCHU、L-MOPO-TEMPLE。 |
| 50 | 复验 / 105s | Y50-S01 三人次日等候圣姑，圣姑现身；Y50-S02 蛋子和尚从廊下出现并询问学法；Y50-S03 张鸾骑虎入殿，卜吉现身，圣姑认出他。 | 群像关系重新汇合，人物入场方向清楚；C-DANZI、C-SHENGGU、C-ZHANGLUAN、C-BUJI、M-TIGER-MOUNT。 |
| 51 | 泥蜡烛 / 105s | Y51-S01 永儿戴孝在贝州街市捏泥烛；Y51-S02 王则买下十枝并请她演示；Y51-S03 王则跟随永儿出城。 | 先建立贝州百姓与市集，再把王则引向山路；C-YONGER-ADULT、C-WANGZE-SOLDIER、L-BEIZHOU-MARKET、P-MUD-CANDLE。 |
| 52 | 庄院 / 105s | Y52-S01 永儿拦住王则回程并引他入庄；Y52-S02 圣姑说王则有独霸一方命数，永儿可助其成事；Y52-S03 永儿展示豆草军阵。 | 从街市现实切入异境庄院，军阵规模与微缩媒介对应；C-WANGZE、C-YONGER、C-SHENGGU、L-HERMITAGE、P-BEAN-GRASS、V-BEAN-ARMY。 |
| 53 | 冠服 / 105s | Y53-S01 张鸾、卜吉、左黜相继到庄院；Y53-S02 左黜拿冠服引王则去池边；Y53-S03 三生池倒影显帝王冠服，王则说出二十八岁预言。 | 冠服倒影与王则实际衣着严格区分；C-WANGZE、C-ZHANGLUAN、C-BUJI、C-ZUOCHU、P-ROYAL-ROBE、L-HERMITAGE。 |
| 54 | 成婚 / 105s | Y54-S01 王则与永儿在庄院成婚；Y54-S02 圣姑催王则返州；Y54-S03 张德以十三疋彩帛短五尺为由勒令更换。 | 婚礼后迅速切回贝州权力现实；C-WANGZE、C-YONGER、C-SHENGGU、C-ZHANGDE、P-THIRTEEN-SILKS。 |
| 55 | 欠饷 / 105s | Y55-S01 王则说明彩帛短少；Y55-S02 酒楼见两营军士欠饷；Y55-S03 左黜提出替王则发放钱米以收军心。 | 由私人受辱转向军政冲突；C-WANGZE、C-ZUOCHU、C-ZHANGLUAN、C-BUJI、G-MILITARY、L-BEIZHOU-STORE。 |
| 56 | 州仓 / 115s | Y56-S01 钱米从王则住处发出，军士搬运而米堆不减；Y56-S02 张鸾说明取回城隍寄存钱财的来历；Y56-S03 王则宣布按人头发钱。 | 钱米显现与交付的因果、数量感和持有人连续；C-WANGZE、C-ZUOCHU、C-ZHANGLUAN、C-BUJI、V-COIN-RICE-MANIFEST、P-MONEY-RICE。 |
| 57 | 追查 / 95s | Y57-S01 仓库亏空被发现；Y57-S02 张德审问王则，王则称有人借屋发钱米；Y57-S03 王浆命人带王则入司理院。 | 官府追查线与王则受压形成下一集转折；C-WANGZE、C-ZHANGDE、C-LEADER-WANGJIANG、L-BEIZHOU-YAMEN。 |
| 58 | 勘问 / 105s | Y58-S01 司理院以门外声音和王则疲惫反应表现拷问；Y58-S02 左黜游说军士救王则；Y58-S03 张成、窦文玉表态起兵。 | 不展示刑伤；军士从观望到行动；C-WANGZE、C-ZUOCHU、C-ZHANGCHENG、C-DOUWENYU、G-MILITARY。 |
| 59 | 兵变 / 115s | Y59-S01 张德命左黜去司理院对质；Y59-S02 张德被张鸾/卜吉制服并死亡，以帽落地等结果表现；王则提出清算欠饷与铺户账；Y59-S03 军士涌入州衙。 | 关键死亡不展示过程，政权转折以军士行动和账册/财物表达；C-ZHANGDE、C-WANGZE、C-ZHANGLUAN、C-BUJI、C-ZUOCHU、G-MILITARY。 |
| 60 | 夺州 / 95s | Y60-S01 搜出十三疋彩帛布头并核对铺户旧账；Y60-S02 安民榜张贴、街坊反应分化；Y60-S03 永儿走到州衙门前，神语回响，短剧以不安的预言式停顿结束。 | 以街市欢呼/关门的反差收束，不提前进入电影战事；C-YONGER、C-WANGZE、C-HUHAO（仅若剧本画面有对应）、P-THIRTEEN-SILKS、P-ROYAL-DECREE、L-BEIZHOU-MARKET。 |

## 4. P11补充资产调用

- P10基准资产保持已验收状态；P11-T03B新增C-YONGER-INFANT、C-YONGER-7，分别用于周岁与七岁阶段，不把婴幼儿/七岁造型与13—14岁脸模混用。
- P11-T03B新增L-BO-PING-HERMITAGE、L-THREE-LIFE-POOL、L-EARTH-GOD-SHRINE、L-TIANTAI-GOLDEN-PINE，分别用于博平茅庵、三生池、土地堂及天台金松，不跨地点复用。
- P11-T03B新增P-PAPER-CRANE作为仙鹤纸片道具；新增V-SHENGGU-MANIFEST、V-PAPER-ASH-SWIRL、V-ASH-OBJECT-RETRIEVAL、V-COIN-RESTORATION、V-PAPER-CRANE、V-CONCEALMENT、V-STOOL-LEVITATION，分别对应圣姑现身、画灰异象、火灾废墟器物消失、破钱复原、仙鹤化纸片、人物藏形及板凳浮起；不得互相替代。
- P10人物资产的王浆ID为C-LEADER-WANGJIANG，短剧郑州公堂相关镜头统一使用该ID。
- 群体百姓统一调用G-SONG-CIVILIANS。

## 5. 跨集连续性检查点

1. 媚儿画像与妖魂在第06—11集保持画轴、肉身和出入画关系；第12集转生为永儿，不复用同一肉身。
2. 永儿年龄阶段依P9：婴儿、七岁、十三/十四岁、十九岁、成年；年龄造型不可简单用同一成人脸模缩放。
3. 胡家宅院第15集火灾后转贫困状态，第22集复业；焦家、郑州空宅、莫坡寺等空间不得混景。
4. 如意宝册假本焚毁、圣姑交付的完整紫罗袋继续存在；竹杖替身与笤帚替身分属不同事件。
5. 豆草军阵、板凳虎、纸马白马、葫芦水火分别管理实体/幻象/变形逻辑；不得合并为通用能量特效。
6. 卜吉井案中金鼎从异境交付、知州私藏、鼎中显人、张鸾召回的交接连续；卜吉不是在井下被救后立即无罪。
7. 王则自第51集出现后，服装由普通都排逐渐转为首领/王者身份；永儿、圣姑、左黜、张鸾、卜吉延续各自P10主身份。
8. 第60集是短剧终点：只呈现贝州起事与安民榜，不将电影后续官军反攻、赵无瑕、文彦博线提前加入。

## 6. 画幅与节奏原则

- 9:16竖屏：人物面部、手部、门窗/城墙垂直关系、单人/双人表演优先；高墙、塔楼、城楼等用纵深和仰俯关系表达，避免简单裁切横屏构图。
- 竖屏群体戏通过前景主角、中景对手、背景人群分层，必要时使用高机位或场景全景建立空间，不以密集近景取代空间交代。
- 单集预算沿用P9，镜头节奏不机械平均分配；情绪停顿、法术建立、动作结果和集尾钩子应获得足够时间。
- 逐镜时长与实际口播字数、配音速度需在AI制作阶段复测，本阶段不宣称完成实测。

## 7. T01A完成状态

60集、全部剧本场次已完成节拍与编号映射；本文件是后续逐镜设计的结构底图，不是已完成的逐镜分镜。

<!-- N2D-TASK: N2D-P11-YONGER-T01 | status: completed -->
