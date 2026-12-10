# 《狐女永儿》第01—03集 P10-T04 场景、道具及静态特效提示词

<!-- N2D-PHASE: N2D-P10 | artifact: P10-视觉资产/YONGER-E01-03-P10-T04-场景道具与静态特效提示词.md | status: in_progress -->
<!-- N2D-P10-T04 -->

本批包含六个场景空间母版、四个必要的光照状态衍生目标及一件独立道具。场景母版均为空场，不含人物、站位、剧情动作或可移动道具。所有图像目标为planned；实际图像未生成。

## 一、空间实体及图像目标

| 图像目标ID | 实体 | 模板 | 参考职责 | 覆盖场次 |
|---|---|---|---|---|
| L-YONGER-YONGXING-ROAD-DUSK-MASTER | L-YONGER-YONGXING-ROAD | N2D-P10-TPL-SCENE-MASTER | 首次创建，完整描述空间 | 01-1 |
| L-YONGER-YONGXING-ROAD-NIGHT | L-YONGER-YONGXING-ROAD | N2D-P10-TPL-SCENE-MASTER | planned引用暮景母版；继承空间拓扑、道路、老树及林木分布，不继承暮色光照 | 01-2a、01-3a |
| L-YONGER-YOUGONG-GATE-NIGHT-MASTER | L-YONGER-YOUGONG-GATE | N2D-P10-TPL-SCENE-MASTER | 首次创建，完整描述宫门外部 | 01-2b |
| L-YONGER-SHUJING-GARDEN-NIGHT-MASTER | L-YONGER-SHUJING-GARDEN | N2D-P10-TPL-SCENE-MASTER | 首次创建，完整描述园林外部 | 01-3b、02-1 |
| L-YONGER-SHUJING-STUDY-NIGHT-MASTER | L-YONGER-SHUJING-STUDY | N2D-P10-TPL-SCENE-MASTER | 首次创建，完整描述书房空间 | 02-2、02-3a、02-3c |
| L-YONGER-SHUJING-STUDY-MORNING | L-YONGER-SHUJING-STUDY | N2D-P10-TPL-SCENE-MASTER | planned引用书房母版；仅替换自然光状态 | 03-1b |
| L-YONGER-SHUJING-STUDY-DAY | L-YONGER-SHUJING-STUDY | N2D-P10-TPL-SCENE-MASTER | planned引用书房母版；仅替换自然光状态 | 03-3a |
| L-YONGER-SHUJING-REARROOM-NIGHT-MASTER | L-YONGER-SHUJING-REARROOM | N2D-P10-TPL-SCENE-MASTER | 首次创建，完整描述后房空间 | 02-3b |
| L-YONGER-SHUJING-REARROOM-MORNING | L-YONGER-SHUJING-REARROOM | N2D-P10-TPL-SCENE-MASTER | planned引用后房母版；仅替换自然光状态 | 03-1a |
| L-YONGER-LEI-RESIDENCE-HALL-DAY-MASTER | L-YONGER-LEI-RESIDENCE-HALL | N2D-P10-TPL-SCENE-MASTER | 首次创建，完整描述厅堂空间 | 03-2、03-3b |
| P-YONGER-PURPLE-SILK-LANTERN-IMG | P-YONGER-PURPLE-SILK-LANTERN | N2D-P10-TPL-PROP-1 | 首次创建，单体道具 | 01-2b |

## 二、场景空间母版提示词

### L-YONGER-YONGXING-ROAD-DUSK-MASTER｜唐代永兴山道·暮景

```text
生成一张16:9横版单幅无人场景母版，不分格。真人写实古装影视摄影观感，真实山地植被、树皮、泥土与石块材质，空间比例自然，细节清楚但不过度锐化。

唐代永兴山的一段林间山道。道路从画面近处进入，沿山势自然弯折后延伸至林木深处；路面为被行走磨实的土路，局部露出不规则石块，边缘自然过渡至林地。道路一侧有一棵主干清楚、树根自然外露的老树，作为稳定空间地标；两侧林木疏密自然，枝叶形成不规则树冠，不呈人工园林式排列。山道宽度仅容少数行人并行，不出现桥梁、亭台、牌坊、房屋或石砌道路。

从山道入口一侧略高于行人视线的可实现位置，沿道路延伸方向观察。近景可见土路和少量自然散落的枯叶，中景道路微弯并经过老树，远景逐渐被林木遮挡，形成连续的山林纵深。暮色由天空提供柔和自然环境光，天光尚未完全消失，树冠下和道路边缘逐渐变暗；色彩以自然土褐、石灰和暗绿植被为主，枯叶呈自然枯黄与褐色。不添加人为灯光、雾幕或发光效果。

纯场景空镜，不出现人物、人影、动物、灯笼、法器、动态风效、站位标记、机位标记、分格、文字、水印或UI。
```

### 永兴山道·夜间状态变体

图像输入侧：planned引用永兴山道暮景母版，继承同一山道的道路走向、老树位置、树根、林木疏密、地形起伏及空间比例；不继承暮色亮度和暮色色彩。

```text
将所附同一段山道从暮色调整为夜间环境，只改变时段及照明状态，不重新设计场景。

天空已完全入夜，夜空提供极微弱的冷灰环境光，林冠遮挡使道路和树木大部分沉入暗部；近处土路、老树主干及少量叶片仍保留最低限度的自然可辨层次，远处林木逐渐融入黑暗。此时不出现可见月面，不添加灯笼、火把或建筑灯光，也不使用无来源的蓝色轮廓光。整体明度明显低于暮景，色彩转为深灰、暗绿和低饱和土褐。

保持参考图中的道路弯折、老树位置、树根、林木分布、地形及空间比例完全不变。只替换夜间环境光；不表现黑风、黑云遮月、枝叶剧烈倒伏、人物离地或坠落过程，不增加雾、粒子、符文、人物或动物。
```

### L-YONGER-YOUGONG-GATE-NIGHT-MASTER｜唐代幽宫门前·夜景

```text
生成一张16:9横版单幅无人场景母版，不分格。真人写实古装影视摄影观感，唐代宫廷建筑的木构、石材和墙体比例可信，装饰克制，材质自然，不做奇幻宫殿式夸张设计。

唐代宫门外部入口空间。前景是一段由画面下方向上延伸的石阶，石阶通向纵深中央偏后的宫门；石阶两侧为连续石质台基及宫墙，门扇厚重、深色木质，门框与墙体结构清楚。宫门前留有一处供人停步和通行的平整石面。空间以石阶至宫门为固定主轴，左右边界稳定；只呈现门外入口，不展示宫殿内部。建筑采用朴素而有等级感的唐代木构比例，不添加无依据的龙纹、神兽、牌匾、复杂彩绘或夸张飞檐。

夜间天空提供微弱冷灰环境光，石阶和墙体呈自然深灰石色，木门沉入暗部但结构仍可辨。场景母版不包含可移动灯笼；紫纱灯笼为独立道具，在具体场次与场景照明组合使用。无源光效、彩色轮廓光和浓雾均不出现。

纯场景空镜，不出现圣姑、侍女、力士、灯笼、动物、站位标记、分格、文字、水印或UI。
```

### L-YONGER-SHUJING-GARDEN-NIGHT-MASTER｜北宋东京淑景园·外部夜景

```text
生成一张16:9横版单幅无人场景母版，不分格。真人写实古装影视摄影观感，北宋东京私家园林的尺度、植被和园路材质自然可信，不做皇家御苑式夸张铺陈。

一处北宋东京私家园林外部空间。近景为自然草地及少量不规则泥土边缘，中景有一条沿草地边缘通过的园路，园路附近分布一簇开花枝条和几株不同高度的花木；远处由较密的树木与园林植被形成空间边界。草地保留自然高低变化，花枝及叶片层次清楚，园路不铺设过度规整的石板。当前只呈现剧本实际可见的园林外部，不添加水池、假山、桥梁、亭台、楼阁、牌匾或未出现的显著建筑标志。

从园路边缘可实现的低中机位朝草地与花枝观察，前景保留少量草叶，中景为草地与花木，远景由夜色中的植被形成纵深。夜空中的月光提供微弱自然照明，草地和花枝可辨认但不明亮，阴影柔和地融入暗部；不设置灯笼或人工照明，不添加彩色光束。整体色彩为深绿、灰褐及低饱和花色，保持真实夜间观感。

纯场景空镜，不出现媚儿、张鸾、人物剪影、动物、灯笼、额外道具、分格、文字、水印或UI。
```

### L-YONGER-SHUJING-STUDY-NIGHT-MASTER｜淑景园书房·夜景

```text
生成一张16:9横版单幅无人室内场景母版，不分格。真人写实古装影视摄影观感，北宋日常书房的木构、纸张、织物和陶瓷材质自然可信，空间尺度适中，陈设克制。

北宋东京私家园宅中的一间书房，呈长方形室内空间。以从入口向室内观察的方向作为固定主轴：入口位于近端短墙一侧；书案靠室内远端墙面摆放，桌面留有放置文书的空位；一扇木格窗位于观察方向的左侧长墙，为白日自然光入口；右侧靠墙设一张可供短暂休息的低榻，榻旁有一张小桌。书案、低榻、小桌的数量固定，不增加第二张书案、屏风、博古架或多余家具。室内地面为整洁木地板，墙面为朴素灰米色，木构件呈深棕色，织物为低饱和素色。

夜间环境较暗，木格窗外只有微弱夜空环境光；书房夜景的局部暖光来自一盏可移动的小型油灯，灯具本身不作为本场景固定家具，场景母版不画出灯具实体。近处书案与榻边保留有限可见度，离开灯光范围的墙角自然变暗，不使用无来源的全室补光或蓝色轮廓光。

纯空房，不出现人物、手、茶碗、汤碗、求封文书、选妃名册、灯具实体、书架、额外家具、站位标记、分格、文字、水印或UI。
```

### 淑景园书房·晨间光照变体

图像输入侧：planned引用书房夜景母版，继承入口、木格窗、书案、低榻、小桌、地面、墙体、固定方向及家具数量；不继承夜间照明状态。

```text
将所附同一间书房从夜间调整为清晨自然光状态，只改变时段照明，不重新设计空间或陈设。

清晨天光从固定方向的木格窗斜入室内，在靠窗地面和书案一角形成柔和的浅亮区域；窗边木格投下淡而清晰的格影，远离窗户的墙角仍保持较低亮度。整体光色为清冷但自然的晨间漫射光，室内没有强烈直射光柱，不出现无来源的暖色补光。夜间使用的可移动油灯不再点亮，也不作为固定家具出现。

保持参考书房的入口位置、木格窗位置、书案、低榻、小桌、地面、墙体、空间比例及家具数量完全不变。只替换晨间自然光和相应阴影，不增加屏风、书架、家具、人物、文书、茶具或其他物件。
```

### 淑景园书房·日间光照变体

图像输入侧：planned引用书房夜景母版，继承同一空间拓扑、固定方向、入口、木格窗、书案、低榻、小桌及全部材质；不继承夜间照明状态。

```text
将所附同一间书房从夜间调整为白日自然光状态，只改变时段照明，不重新设计空间或陈设。

白日自然天光从固定方向的木格窗进入，照亮书案桌面、靠窗地面及部分墙面，窗格在地面形成柔和的自然投影。室内亮度明显高于夜景，木材和织物固有色清楚可辨，阴影边缘自然，不使用强烈舞台追光或无来源轮廓光。可移动油灯不点亮、不作为固定陈设出现。

保持参考书房的入口、木格窗、书案、低榻、小桌、地面、墙体、空间比例及家具数量完全不变。只替换日间自然光及相应阴影，不移动、增删或镜像任何固定结构，不增加人物、文书、茶具或其他物件。
```

### L-YONGER-SHUJING-REARROOM-NIGHT-MASTER｜淑景园后房·夜景

```text
生成一张16:9横版单幅无人室内场景母版，不分格。真人写实古装影视摄影观感，北宋园宅后房尺度朴素，木材、织物与纸窗材质真实自然。

一间与淑景园书房相邻的后房，空间明显小于书房，供临时安顿一名年轻女子休息。以从入口向室内观察的方向作为固定主轴：入口位于近端短墙一侧，房间一侧设一扇木格窗；一张低榻沿右侧长墙摆放，榻边有一张小桌，除此之外不增加书案、书架、屏风或多余家具。后房与书房之间有一处内门连接，门的位置固定，门洞比例朴素。墙面为浅灰米色，木构件为深棕色，榻上铺素色被褥，织物整洁、无繁复纹样。

夜间环境光微弱，主要局部照明来自一盏可移动的小型油灯；灯火在榻边和小桌附近形成有限的暖色亮区，房间远端和墙角自然沉入暗部。场景母版不画出灯具实体，灯具作为可移动普通陈设由镜头按实际状态引用；不增加无来源补光。

纯空房，不出现媚儿、张鸾、人物、手、灯具实体、茶盏、额外家具、站位标记、分格、文字、水印或UI。
```

### 淑景园后房·晨间光照变体

图像输入侧：planned引用后房夜景母版，继承入口、内门、木格窗、低榻、小桌、被褥、墙体及固定家具位置；不继承夜间灯光。

```text
将所附同一间后房从夜间调整为清晨自然光状态，只改变照明和时段，不重新设计房间。

清晨天光从固定位置的木格窗进入，在低榻边缘、素色被褥和小桌表面形成柔和的浅亮区域；窗格投影自然落在地面一侧。室内整体明度由夜间暗部提升为清晨柔和漫射光，色彩保持自然，不出现强烈直射光柱。夜间使用的可移动油灯已经熄灭，不作为固定家具或发光物出现。

保持参考后房的入口、内门、木格窗、低榻、小桌、被褥、墙体、空间比例及家具数量完全不变。只替换晨间自然光，不移动、增删或镜像任何固定结构，不增加人物、茶盏或其他物件。
```

### L-YONGER-LEI-RESIDENCE-HALL-DAY-MASTER｜雷府厅堂·日景

```text
生成一张16:9横版单幅无人室内场景母版，不分格。真人写实古装影视摄影观感，北宋上层园宅厅堂的木构、地面、纸窗和织物质感真实可信，空间开阔但不夸张奢华。

一处北宋权势人物宅邸的正式厅堂。以入口朝向厅堂主位的方向作为固定主轴：入口位于近端，厅堂深处设一张主案，主案后方为主人座位，案前留出访客站立和落座空间；左右两侧设木格窗及少量固定木柱，保持通行区域宽敞。厅堂地面为深色木地板，墙面为灰米色，梁柱及主案为深棕色木材，家具结构简洁、做工精细但不堆砌金饰。主案上留出放置名册的空位；不预先画入具体文字或文书。

白日自然光从两侧木格窗进入，厅堂中央及主案区域明亮、均匀，柱后与远端墙角自然形成柔和阴影。木材表面有真实哑光反射，室内不使用无来源的戏剧追光，不出现现代灯具。

纯空厅，不出现雷允恭、张鸾、随从、人物、手、选妃名册、茶盏、其他道具、站位标记、分格、文字、水印或UI。
```

## 三、道具提示词

### P-YONGER-PURPLE-SILK-LANTERN｜紫纱灯笼

**独立生图投喂正文**

```text
生成一张16:9横版单幅单体道具设定图，不分格。真人写实古装影视静物摄影质感，木材、纱绢及灯火材质真实，结构清晰。

画面中唯一一盏唐代宫廷场景使用的紫纱灯笼。灯笼为竖向圆筒形，细木骨架形成稳定的上下圆框及数根纵向支条，外层覆以半透明紫色纱绢，纱面平整并带有极轻微的自然褶皱；顶部和底部为深色木质收边，顶部连接简洁木质提柄。灯笼内部有一处稳定的小型灯火，暖色光透过紫纱形成柔和的紫暖混合透光效果，纱面靠近灯火处略亮，远离灯火处自然变暗。灯笼结构为唐代视觉语汇的艺术化设计，不添加复杂金属吊坠、流苏、龙凤纹或夸张宫廷装饰。

纯白无接缝背景，柔和均匀中性照明，灯笼完整居中展示，采用略微正面的平视机位，顶部提柄至底部边缘完整入画，保持自然比例。仅此一盏灯笼，不出现侍女、手、人影、其他道具、额外视角、拼格、文字、水印或UI。
```

## 四、连续性与状态说明

1. 永兴山道的暮景与夜景是同一地点；夜间变体只改变环境光，不移动老树、道路、地形或林木。
2. 幽宫门前场景母版不包含紫纱灯笼实体；灯笼作为可移动独立道具，在侍女提灯场次引用。灯笼的局部暖光只影响实际受光区域，不改变场景本身的夜间环境光。
3. 淑景园外部只建立一份空间母版，01-3b和02-1复用同一园林；黑云遮月是动态环境过程，不制作静态云层资产。
4. 淑景园书房与后房是相邻但独立的室内空间；书房与后房之间的连接门在两个空间记录中保持一致，不把两间房合并成一个场景。
5. 书房夜景、晨间和日间状态均继承同一空间布局；后房夜景与晨间状态同理。可移动油灯不固定写入场景母版，不因场景状态变体复制出多盏灯。
6. 雷府厅堂与淑景园书房不是同一室内空间；即使同属雷允恭园宅，也分别建立独立场景实体。
7. 求封文书与选妃名册是两件不同的剧情物件；本批不为其制作独立图像资产，不在场景母版中预画文字。
8. 本批没有独立静态特效图像目标。黑风、风幕、黑云遮月、枝叶摇动、离地、坠落及人物动作均交P11/P12处理；不得把动态过程冻结为静态VFX资产。

## 五、空间布局中的设计补充（不作为剧本明示事实）

以下细节用于让场景母版具有稳定、可复用的空间结构，均为本批视觉设计补充，不代表剧本提供了精确建筑图或固定家具数量：

- 永兴山道的弯折方向、老树位置及道路宽度；幽宫门前石阶、门扇、墙体及入口比例。
- 淑景园外部的园路走向、花木分布及观察机位；不添加剧本未出现的亭台、水池、假山或建筑。
- 书房的入口方向、木格窗位置、书案/低榻/小桌的相对位置；后房与书房之间的门洞及其具体位置。
- 书房夜间使用可移动小型油灯作为局部照明来源；后房的灯具类型按小型油灯作视觉补充，灯具不固化为场景结构，不重复制作成多盏资产。
- 雷府厅堂的主案、主人座位、访客落座位置及侧窗布局；窗光方向是空间设计选择，不是剧本明示方位。
- 场景中出现的普通茶盏、汤碗、文书、名册及家具只按实际镜头需要作为陈设，不因场景母版出现而转成独立资产。

若后续用户提供明确的建筑/服饰/器物参考，或P11空间审查发现空间设计与已确认资料冲突，应只修正受影响的场景母版及其状态变体。

## 六、结构化图像目标记录

<!-- N2D-RECORD: L-YONGER-YONGXING-ROAD-DUSK-MASTER -->
```json
{"id":"L-YONGER-YONGXING-ROAD-DUSK-MASTER","kind":"image_target","asset_ref":"L-YONGER-YONGXING-ROAD","template_id":"N2D-P10-TPL-SCENE-MASTER","status":"planned","references":[],"uses":[{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"01-03"},"artifact_id":"A-P10-YONGER-E01-03-INVENTORY","revision":"0.1","sha256":"2e68bc4e10a5051e9ffb947632fbf6860cae150c09c62a62044f660a315a0ad7","record_id":"L-YONGER-YONGXING-ROAD"},{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"all"},"artifact_id":"A-P10-YONGER-E01-03-STYLE","revision":"0.1","sha256":"2fd0ed6993078cb54b5e21e01df93186b4a37dc5be5ed7261ee183362c5d4275"}]}
```

<!-- N2D-RECORD: L-YONGER-YONGXING-ROAD-NIGHT -->
```json
{"id":"L-YONGER-YONGXING-ROAD-NIGHT","kind":"image_target","asset_ref":"L-YONGER-YONGXING-ROAD","template_id":"N2D-P10-TPL-SCENE-MASTER","status":"planned","references":[{"asset":"L-YONGER-YONGXING-ROAD-DUSK-MASTER","template_id":"N2D-P10-TPL-SCENE-MASTER","role":"继承同一山道的道路走向、老树、林木、地形及空间比例；不继承暮色光照","status":"planned"}],"uses":[{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"01-03"},"artifact_id":"A-P10-YONGER-E01-03-INVENTORY","revision":"0.1","sha256":"2e68bc4e10a5051e9ffb947632fbf6860cae150c09c62a62044f660a315a0ad7","record_id":"L-YONGER-YONGXING-ROAD"},{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"all"},"artifact_id":"A-P10-YONGER-E01-03-STYLE","revision":"0.1","sha256":"2fd0ed6993078cb54b5e21e01df93186b4a37dc5be5ed7261ee183362c5d4275"}]}
```

<!-- N2D-RECORD: L-YONGER-YOUGONG-GATE-NIGHT-MASTER -->
```json
{"id":"L-YONGER-YOUGONG-GATE-NIGHT-MASTER","kind":"image_target","asset_ref":"L-YONGER-YOUGONG-GATE","template_id":"N2D-P10-TPL-SCENE-MASTER","status":"planned","references":[],"uses":[{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"01-03"},"artifact_id":"A-P10-YONGER-E01-03-INVENTORY","revision":"0.1","sha256":"2e68bc4e10a5051e9ffb947632fbf6860cae150c09c62a62044f660a315a0ad7","record_id":"L-YONGER-YOUGONG-GATE"},{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"all"},"artifact_id":"A-P10-YONGER-E01-03-STYLE","revision":"0.1","sha256":"2fd0ed6993078cb54b5e21e01df93186b4a37dc5be5ed7261ee183362c5d4275"}]}
```

<!-- N2D-RECORD: L-YONGER-SHUJING-GARDEN-NIGHT-MASTER -->
```json
{"id":"L-YONGER-SHUJING-GARDEN-NIGHT-MASTER","kind":"image_target","asset_ref":"L-YONGER-SHUJING-GARDEN","template_id":"N2D-P10-TPL-SCENE-MASTER","status":"planned","references":[],"uses":[{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"01-03"},"artifact_id":"A-P10-YONGER-E01-03-INVENTORY","revision":"0.1","sha256":"2e68bc4e10a5051e9ffb947632fbf6860cae150c09c62a62044f660a315a0ad7","record_id":"L-YONGER-SHUJING-GARDEN"},{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"all"},"artifact_id":"A-P10-YONGER-E01-03-STYLE","revision":"0.1","sha256":"2fd0ed6993078cb54b5e21e01df93186b4a37dc5be5ed7261ee183362c5d4275"}]}
```

<!-- N2D-RECORD: L-YONGER-SHUJING-STUDY-NIGHT-MASTER -->
```json
{"id":"L-YONGER-SHUJING-STUDY-NIGHT-MASTER","kind":"image_target","asset_ref":"L-YONGER-SHUJING-STUDY","template_id":"N2D-P10-TPL-SCENE-MASTER","status":"planned","references":[],"uses":[{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"01-03"},"artifact_id":"A-P10-YONGER-E01-03-INVENTORY","revision":"0.1","sha256":"2e68bc4e10a5051e9ffb947632fbf6860cae150c09c62a62044f660a315a0ad7","record_id":"L-YONGER-SHUJING-STUDY"},{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"all"},"artifact_id":"A-P10-YONGER-E01-03-STYLE","revision":"0.1","sha256":"2fd0ed6993078cb54b5e21e01df93186b4a37dc5be5ed7261ee183362c5d4275"}]}
```

<!-- N2D-RECORD: L-YONGER-SHUJING-STUDY-MORNING -->
```json
{"id":"L-YONGER-SHUJING-STUDY-MORNING","kind":"image_target","asset_ref":"L-YONGER-SHUJING-STUDY","template_id":"N2D-P10-TPL-SCENE-MASTER","status":"planned","references":[{"asset":"L-YONGER-SHUJING-STUDY-NIGHT-MASTER","template_id":"N2D-P10-TPL-SCENE-MASTER","role":"继承同一书房的入口、窗户、书案、榻、小桌、墙体及空间比例；只替换清晨自然光","status":"planned"}],"uses":[{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"01-03"},"artifact_id":"A-P10-YONGER-E01-03-INVENTORY","revision":"0.1","sha256":"2e68bc4e10a5051e9ffb947632fbf6860cae150c09c62a62044f660a315a0ad7","record_id":"L-YONGER-SHUJING-STUDY"},{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"all"},"artifact_id":"A-P10-YONGER-E01-03-STYLE","revision":"0.1","sha256":"2fd0ed6993078cb54b5e21e01df93186b4a37dc5be5ed7261ee183362c5d4275"}]}
```

<!-- N2D-RECORD: L-YONGER-SHUJING-STUDY-DAY -->
```json
{"id":"L-YONGER-SHUJING-STUDY-DAY","kind":"image_target","asset_ref":"L-YONGER-SHUJING-STUDY","template_id":"N2D-P10-TPL-SCENE-MASTER","status":"planned","references":[{"asset":"L-YONGER-SHUJING-STUDY-NIGHT-MASTER","template_id":"N2D-P10-TPL-SCENE-MASTER","role":"继承同一书房的入口、窗户、书案、榻、小桌、墙体及空间比例；只替换白日自然光","status":"planned"}],"uses":[{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"01-03"},"artifact_id":"A-P10-YONGER-E01-03-INVENTORY","revision":"0.1","sha256":"2e68bc4e10a5051e9ffb947632fbf6860cae150c09c62a62044f660a315a0ad7","record_id":"L-YONGER-SHUJING-STUDY"},{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"all"},"artifact_id":"A-P10-YONGER-E01-03-STYLE","revision":"0.1","sha256":"2fd0ed6993078cb54b5e21e01df93186b4a37dc5be5ed7261ee183362c5d4275"}]}
```

<!-- N2D-RECORD: L-YONGER-SHUJING-REARROOM-NIGHT-MASTER -->
```json
{"id":"L-YONGER-SHUJING-REARROOM-NIGHT-MASTER","kind":"image_target","asset_ref":"L-YONGER-SHUJING-REARROOM","template_id":"N2D-P10-TPL-SCENE-MASTER","status":"planned","references":[],"uses":[{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"01-03"},"artifact_id":"A-P10-YONGER-E01-03-INVENTORY","revision":"0.1","sha256":"2e68bc4e10a5051e9ffb947632fbf6860cae150c09c62a62044f660a315a0ad7","record_id":"L-YONGER-SHUJING-REARROOM"},{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"all"},"artifact_id":"A-P10-YONGER-E01-03-STYLE","revision":"0.1","sha256":"2fd0ed6993078cb54b5e21e01df93186b4a37dc5be5ed7261ee183362c5d4275"}]}
```

<!-- N2D-RECORD: L-YONGER-SHUJING-REARROOM-MORNING -->
```json
{"id":"L-YONGER-SHUJING-REARROOM-MORNING","kind":"image_target","asset_ref":"L-YONGER-SHUJING-REARROOM","template_id":"N2D-P10-TPL-SCENE-MASTER","status":"planned","references":[{"asset":"L-YONGER-SHUJING-REARROOM-NIGHT-MASTER","template_id":"N2D-P10-TPL-SCENE-MASTER","role":"继承同一后房的入口、内门、窗户、低榻、小桌、墙体及空间比例；只替换清晨自然光","status":"planned"}],"uses":[{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"01-03"},"artifact_id":"A-P10-YONGER-E01-03-INVENTORY","revision":"0.1","sha256":"2e68bc4e10a5051e9ffb947632fbf6860cae150c09c62a62044f660a315a0ad7","record_id":"L-YONGER-SHUJING-REARROOM"},{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"all"},"artifact_id":"A-P10-YONGER-E01-03-STYLE","revision":"0.1","sha256":"2fd0ed6993078cb54b5e21e01df93186b4a37dc5be5ed7261ee183362c5d4275"}]}
```

<!-- N2D-RECORD: L-YONGER-LEI-RESIDENCE-HALL-DAY-MASTER -->
```json
{"id":"L-YONGER-LEI-RESIDENCE-HALL-DAY-MASTER","kind":"image_target","asset_ref":"L-YONGER-LEI-RESIDENCE-HALL","template_id":"N2D-P10-TPL-SCENE-MASTER","status":"planned","references":[],"uses":[{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"01-03"},"artifact_id":"A-P10-YONGER-E01-03-INVENTORY","revision":"0.1","sha256":"2e68bc4e10a5051e9ffb947632fbf6860cae150c09c62a62044f660a315a0ad7","record_id":"L-YONGER-LEI-RESIDENCE-HALL"},{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"all"},"artifact_id":"A-P10-YONGER-E01-03-STYLE","revision":"0.1","sha256":"2fd0ed6993078cb54b5e21e01df93186b4a37dc5be5ed7261ee183362c5d4275"}]}
```

<!-- N2D-RECORD: P-YONGER-PURPLE-SILK-LANTERN-IMG -->
```json
{"id":"P-YONGER-PURPLE-SILK-LANTERN-IMG","kind":"image_target","asset_ref":"P-YONGER-PURPLE-SILK-LANTERN","template_id":"N2D-P10-TPL-PROP-1","status":"planned","references":[],"design":"唐代宫廷场景中侍女提用的单盏紫纱灯笼；竖向圆筒形木骨架、半透明紫纱、深色木质上下框及提柄，内部灯火作为实际照明来源","uses":[{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"01-03"},"artifact_id":"A-P10-YONGER-E01-03-INVENTORY","revision":"0.1","sha256":"2e68bc4e10a5051e9ffb947632fbf6860cae150c09c62a62044f660a315a0ad7","record_id":"P-YONGER-PURPLE-SILK-LANTERN"},{"scope":{"project":"SAN-SUI-PING-YAO-40","workline":"yonger","range":"all"},"artifact_id":"A-P10-YONGER-E01-03-STYLE","revision":"0.1","sha256":"2fd0ed6993078cb54b5e21e01df93186b4a37dc5be5ed7261ee183362c5d4275"}]}
```

