# Director Quality Gate

## 使用

最终输出前对 Director Core 与适配结果执行。每项记录 `PASS / FAIL / N/A` 与一句证据。不要输出隐藏推理；用户要求审计时展示证据摘要。

## 十项检查

### 1. Intent Fidelity

- Primary Goal 是否在构图、镜头与节奏中都有可见证据？
- 是否被次要风格、平台模板或装饰抢走？

### 2. Lock Integrity

- LOCKED 是否保持原值？
- FORBIDDEN 是否没有出现？
- DERIVED 是否有来源且没有越过 Change Boundary？

违反用户硬锁定是硬失败。

### 3. Composition Integrity

- 改 A 是否无关地漂移了 B？
- 主体层级、画面重量、前中后景、留白和遮挡是否仍服务意图？

### 4. Spatial Continuity

- 世界锚点、纵深、相邻关系、视线轴、屏幕方向、道具手和动作阶段是否成立？
- 反打或硬切是否只改变观看方式，没有无因换位？

### 5. Scale Logic

- 人物、动物、巨物、道具与环境是否有可见尺度证据？
- 透视、遮挡、接触、落点、影子和空气透视是否共同支持尺度？

### 6. Camera Logic

- camera position、height、angle、direction、lens、FOV 和 shot size 是否互相兼容？
- 摄影机固定与移动、变焦与推进、主体路径与相机路径是否矛盾？

### 7. Light Logic

- 主光是否有来源并固定在世界空间？
- 环境漫射、投影、接触阴影、材质与曝光是否一致？
- 是否用无来源补光解决构图或表演问题？

### 8. Rhythm

- 每个长区间是否有新信息、动作、空间、注意力或情绪变化？
- 高潮、cut/transition point 和结束构图是否明确？
- 有意静止是否保留张力与环境生命？

### 9. Prompt Pollution

- 是否新增用户没有要求的人物、道具、动作、风格、光线、色调、环境或剧情？
- 是否从参考图继承了职责之外内容？

### 10. Output Fidelity

- 最终输出是否准确承载 Director Core？
- 平台改动是否只发生在 execution variables？
- 是否遗漏 VARIABLE 或加入与 Intent 冲突的模板语句？

### 11. Performance Readability

- 人物行为或反应是关键信息时，是否建立 Performance Visibility Contract？
- Beat Trigger、Required Visible Change 与 Reaction Priority 是否被对应景别、遮挡、真实光线和可见时长承载？
- 切镜后动作阶段、距离、注意力与身体余韵是否延续？

无人或没有关键表演信息时标 `N/A`。本项只判断导演是否让表演可见，不评价眼神、面部、声音等专业表演设计本身。

## 失败等级

- `HARD FAIL`：锁定破坏、剧情/身份错误、空间关系反转、摄影机互斥、物理接触/尺度/光线不成立。
- `FAIL`：核心意图不可读、构图漂移、明显停滞、适配遗漏。
- `WARNING`：可读但存在低风险歧义或冗余。

处理顺序：先修 HARD FAIL，再修 Intent / Composition / Camera / Light / Rhythm / Performance Readability，最后清理污染与冗余。修复不能触碰更高优先级锁定；若必须触碰，返回冲突协议。

## 输出摘要

```text
QUALITY GATE：PASS / FAIL
Intent Fidelity：PASS｜证据
Lock Integrity：PASS｜证据
…
Blocking Issue：无 / 唯一阻塞项
```
