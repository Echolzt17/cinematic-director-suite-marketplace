# Composition Plan 结构化导演协议

## 原则

Composition Plan 是可检查的导演决定，不是隐藏思维过程，也不是构图术语清单。每个字段必须给出决定和可观察结果；不需要解释全部推理。

## 顺序

1. 从 Director Intent 读取 Primary Goal、Success Evidence 和锁定表。
2. 先确定主体关系与世界空间，再选择摄影机。
3. 先建立物理光场，再判断画面中的明暗关系。
4. 人物行为或反应是关键信息时，先建立 Performance Visibility Contract，再决定景别、景深与遮挡。
5. 把所有新决定写入 VARIABLE 或 DERIVED；不得悄悄改 LOCKED。

## COMPOSITION PLAN

```text
Narrative Purpose：这一画面完成的叙事任务。
Emotional Goal：观众应获得的情绪距离与强度。
Subject Hierarchy：第一主体 / 第二主体 / 环境功能。
Spatial Relationship：世界位置、前后纵深、相邻关系、接触与距离。
Scale Relationship：可见比例、尺度参照、局部出画与物理落点。
Camera Position：世界空间锚点与相对主体距离。
Camera Height：眼平、胸口、腰、地面、肩上、高位等及其结果。
Camera Angle：俯仰、侧向、3/4、背面、越肩等。
Lens / Perspective：焦段感、FOV结果、近远比例与背景压缩/展开。
Frame Balance：视觉重量、边界压力与重心。
Foreground / Midground / Background：各层职责、遮挡和视差。
Negative Space：位置、方向和叙事用途。
Eye Line：谁看谁、视线高度与正反打关系。
Screen Direction：人物/摄影机/路径的屏幕投影与轴线侧。
Blocking：起始站位、动作对象、路径、接触点与终点。
Performance Visibility：Dramatic Action、Beat Trigger、Required Visible Change、Visibility Channel 与 Reaction Priority；无关键表演时 N/A。
Depth：层间距离、空气透视、焦点层次和空间证明。
Light Relationship：物理来源、世界方向、相机侧、受光/暗面、投影和曝光。
Motion Potential：画面内部可自然发展的主体、摄影机与环境运动。
Preserved Fields：从 LOCKED 原样继承的关键字段。
```

## 选择准则

### 主体层级

- 第一主体由叙事功能决定，不由体积自动决定。
- 第二主体必须建立关系、尺度或因果；否则降为环境信息。
- 环境只能承担叙事空间、尺度参照、情绪载体或路径，不同时抢占全部功能。

### 摄影机

- 机位需要一句叙事理由，例如“让人物与巨物共享同一垂直尺度证据”。
- 景别是信息边界：远景不能承担细微表情，特写不能承担完整空间地理。
- 焦段与距离共同控制透视。放大主体不等于自动改长焦或靠近摄影机。

### 空间

- 世界空间锚点优先于画面左右。
- 前景必须证明视点、层次、速度或遮挡，不能只是装饰。
- 接触必须有落点、受力、遮挡和接触阴影。

### 光线

建立 `来源 → 世界方向/高度 → 漫射/反射 → 遮挡/投影 → 材质 → 曝光/空气透视`。用户锁定自然光或光向时，不用补光改变主体权重；改未锁定的站位、机位、景别或曝光基线。

## 单变量检查

当任务只改一个字段时，计划末尾增加：

```text
DELTA CHECK
Changed：
Derived：
Unchanged：camera / lens / horizon / background / perspective / lighting / …
```

如果 Unchanged 中任何字段在方案里出现新值，视为构图漂移。
