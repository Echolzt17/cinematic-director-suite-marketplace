# 导演意图压缩与变量锁定系统

## 目录

- 目的
- Director Intent
- 四态权限
- 字段注册表
- 变量隔离
- 冲突协议
- 输出模板

## 目的

把冗长、重复、互相牵连的自然语言要求压缩成一个可执行的导演意图，并给每个可被改变的字段明确权限。后续模块只消费本协议的结果，不重新解释原始要求。

## Director Intent

使用以下结构；没有证据的字段不要虚构：

```text
DIRECTOR INTENT
Primary Goal：唯一首要目标，写成“建立/揭示/压迫/亲近/疏离/转移……”的导演关系。
Narrative Function：观众在这一镜获得的新信息或关系变化。
Emotional Distance：亲密 / 同行 / 观察 / 疏离 / 压迫 / 敬畏，以及形成方式。
Subject Hierarchy：第一主体、第二主体、环境功能。
Success Evidence：画面中可观察、可检查的成功证据。
Non-Goals：用户没有要求、本镜不应主动追求的视觉结果。
```

Primary Goal 只能有一个。多个要求应压缩为主目标与支撑手段；不能把原始句子重新排成清单冒充压缩。

示例：

```text
输入：羊再大一倍，但不要正侧面，要斜45度；人物更小，伸手摸羊；构图、背景和原光影不变，自然光，不补光。

Primary Goal：建立巨物主体与人物之间亲密而可信的尺度关系。
Success Evidence：羊相对人物的高度至少加倍；羊呈3/4朝向；人物手掌真实接触毛发；原机位、透视、背景与主光世界方向无漂移。
Non-Goals：不重新设计环境，不改变焦段，不增加戏剧性补光。
```

## 四态权限

每个字段只能处于一个状态：

- `LOCKED`：允许读取和继承，禁止改变。保持的对象、未获授权字段、已确认连续性放入此处。
- `VARIABLE`：用户明确允许或要求改变。必须记录目标状态。
- `DERIVED`：只允许因某个 VARIABLE 的明确物理或构图因果而推导；记录 `source → consequence → limit`。
- `FORBIDDEN`：明确禁止出现、改变或污染的结果。它不是待优化字段。

禁止把“不重要”当成 VARIABLE。禁止把“模型通常会一起改变”当成 DERIVED。

## 字段注册表

至少检查以下字段；任务无关时标 `N/A`，不要省略可能造成漂移的字段：

| 组 | 字段 |
|---|---|
| 摄影机 | camera position, height, angle, direction, axis side, lens, FOV, focus, camera motion |
| 画面 | aspect ratio, shot size, horizon, perspective, frame balance, negative space, depth |
| 主体 | position, scale, orientation, gaze, blocking, motion, contact, expression |
| 环境 | background, geometry, landmarks, foreground/midground/background, weather |
| 光线 | source, world direction, height, quality, color temperature, exposure, shadow direction |
| 身份资产 | identity, body, costume, prop, state/version, material |
| 连续性 | screen direction, eyeline, prop hand, action phase, emotional residue, light state |

为每个参考图或资产登记唯一职责：

```text
Asset / Source：
Controls：
Does Not Control：
State：LOCKED / VARIABLE / DERIVED / FORBIDDEN
```

整张参考图没有整体优先权。“只参考草色”不继承人物、构图、天气或光向；“只使用这个空间”默认排除图中临时主体、文字与旧站位。

## 变量隔离

执行单一变量修改时：

1. 把用户点名的字段设为 VARIABLE。
2. 把用户说“其他不变”覆盖到同级与上游字段，并设为 LOCKED。
3. 只允许列出的 DERIVED 后果改变。
4. 生成 `Change Boundary`，说明修改到哪里停止。
5. 质量闸门逐项对比锁定字段。

常见错误推导：

| 允许改变 | 不自动意味着 |
|---|---|
| 人物靠近摄影机 | 摄影机推进、镜头变广、背景景别改变、地平线改变 |
| 主体放大 | 机位降低、焦段改变、环境缩小、主体居中 |
| 改3/4朝向 | 改变身体世界位置、视线对象、主光方向 |
| 换人物身份 | 改动作、站位、景别、服装、光影或环境 |
| 增加运镜 | 改变主体路径、镜头焦段或轴线 |
| 改景别 | 自动改变人物关系或空间几何 |

允许的 DERIVED 必须有因果。例如主体真实放大后，脚下接触面积、接触阴影和局部出画可能随之变化；摄影机、焦段和背景仍可保持锁定。

## 冲突协议

按以下顺序处理：

1. 标出互斥字段，不把冲突藏进措辞。
2. 使用事实优先级选择高优先级要求。
3. 判断低优先级要求能否转译为不触碰锁的结果。
4. 能转译则登记替代；不能则停止该字段并只提出一个决定性问题。

例：`摄影机完全不动` 与 `镜头推进` 冲突。

- 若“推进”指观众更接近主体的视觉结果，可保持摄影机锁定，改为主体向摄影机移动；主体运动必须是 VARIABLE。
- 若主体也锁定，则冲突不可消解，不能同时写静态与推进。

## 输出模板

```text
LOCK MAP
LOCKED：字段 = 当前状态 / 来源
VARIABLE：字段 = 目标状态
DERIVED：字段 = 来源变量 → 合理后果 → 边界
FORBIDDEN：字段 = 禁止结果
CONFLICT：字段A ↔ 字段B｜采用项｜处理理由或待确认项
CHANGE BOUNDARY：本次修改在……停止，不触碰……
```

不要为简单任务输出空表；只保留活跃字段与最容易漂移的相邻字段。
