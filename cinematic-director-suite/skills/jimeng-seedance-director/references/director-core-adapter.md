# Director Core → Jimeng / Seedance 适配协议

## 角色

本 Skill 是平台适配器，不是 Director Core 的重新导演层。Suite Mode 收到 Director Package 时，先按 [Director Package Contract](../../../shared/director-package/contract.md) 冻结 Director Core、Performance Core、Voice Core 与锁定表，再做模型、素材、绝对时间和格式转译。

## 输入映射

| Director Core | 即梦/Seedance 输出 |
|---|---|
| `director_intent.primary_goal` | 镜头标题与时间轴的唯一导演目的 |
| `success_evidence` | 时间轴与质量限制中的可见验收结果 |
| `constraints.locked` | 原值继承，不得被平台默认改写 |
| `constraints.variable` | 本次必须准确执行的变化 |
| `constraints.derived` | 只写允许的物理后果，不扩展因果 |
| `constraints.forbidden` | 就近写入受保护字段，不生成泛化负向清单 |
| `composition` | 场景、机位、景别、透视、站位、光线与图层融合 |
| `shot_grammar` | 镜头执行、摄影机与主体双轨、切镜/转场 |
| `rhythm` | 绝对时间、高潮、cut/transition point 与尾帧 |
| `spatial_continuity / character_state` | 世界锚点、轴线、道具手、动作阶段、光向与情绪余韵 |
| `quality_status` | 适配前置条件与适配后保真回查 |
| `performance_core` | 可见表演原义与 Performance Micro Timing，只映射绝对时间 |
| `voice_core` | 声音表演与 Voice Pacing，只映射口型和绝对时间 |

## 冻结顺序

1. 冻结 Primary Goal 和不可退让结果。
2. 冻结 LOCKED 与 FORBIDDEN。
3. 冻结 Artistic Core：核心机位/透视、主体关系与尺度、世界站位、物理光场、高潮与结束构图。
4. 只把 `output_target.execution_variables` 交给平台降载。

如果 Director Package 的必要 Quality Status 含 `FAIL/PENDING`，停止适配并返回 `ADAPTER_CONFLICT` 给总导演；不得在平台层静默修复上游核心。

## 允许的适配

- 选择模型与首帧、首尾帧、全能参考等生成模式。
- 把正式资产绑定为用户实际 `@素材`。
- 把相对节拍转成连续、无重叠的绝对时间。
- 合并同义描述，适应 2.0 字数限制。
- 简化次要环境运动幅度和非关键并发。
- 用有理由的硬切替代不可靠连续镜头，或拆分生成单元。

## 禁止的适配

- 把平台 Style Prefix、镜头词库或风格标签写回 Director Core。
- 以稳定性为由改变核心机位、焦段结果、轴线、主体尺度、空间关系或主光方向。
- 把静态摄影机改成推进，或把推进改成变焦。
- 把 VARIABLE 以外字段当作“可优化”。
- 新增用户未要求的人物、道具、特效、天气、色调、光源或叙事动作。

## 适配后差异表

内部记录：

```text
ADAPTER DELTA
Execution changes：只列模式、时间切分、次要动态或拆镜变化。
Preserved artistic core：列出意图、机位、尺度、站位、光场与结束构图。
Lock verification：逐项通过。
Output fidelity：PASS / FAIL。
```

用户要求审计时可展示摘要；默认只输出最终适配结果与必要的实现调整说明。
