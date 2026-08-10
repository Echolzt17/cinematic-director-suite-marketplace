# Director Package Contract 1.0

## 目录

- 目的
- 顶层字段
- 阶段状态
- 字段语义
- Change Log
- 模块交接
- 不变量

## 目的

`DIRECTOR_PACKAGE` 是 Cinematic Director Suite 的内部单一事实载体。专业 Skill 不以自由自然语言覆盖其他模块结果；它读取获授权字段，写入自己的字段，并返回标准状态。用户输出可以是自然语言，但内部 Package 必须可验证。

正式机器结构见 [director-package.schema.json](../schemas/director-package.schema.json)，确定性校验使用 [validate_director_package.py](../schemas/validate_director_package.py)。

## 顶层字段

```text
schema_version / package_id / revision
project / scene / shot
director_intent / narrative_function / success_evidence
constraints.locked / variable / derived / forbidden
assets
composition / shot_grammar / rhythm / lighting
spatial_continuity / blocking
character_state.spatial / character_state.performance
performance_core
dialogue
voice_core
platform_constraints
output_target
adapter_output
conflicts
module_results
change_log
quality_status
trace
```

所有字段即使当前不适用也保持稳定类型：对象使用 `{}`，数组使用 `[]`，阶段模块使用明确 `status: N/A / PENDING / READY / CONFLICT`。不要用同一字段在不同阶段时而为字符串、时而为对象。

## 阶段状态

- `PENDING`：该模块需要但尚未执行。
- `READY`：模块结果完整，可交给下一阶段。
- `N/A`：路由确认本任务不需要该模块。
- `CONFLICT`：模块不能在不越权或不破坏锁的情况下完成。

`CONFLICT` 不允许被后续模块当成 READY。总导演只能选择修改未锁定实现、拆镜、改变执行方式，或把唯一冲突提交用户；不得把冲突对象静默删除。

## 字段语义

- `project / scene / shot`：项目、场次、镜头身份与时长事实；由用户输入或总导演登记。
- `director_intent`：唯一 Primary Goal、Narrative Function、情绪距离与非目标；Owner 为构图导演。
- `narrative_function`：为兼容路由和外部消费者保留的镜头叙事功能镜像；必须与 `director_intent.narrative_function` 一致。
- `success_evidence`：可观察、可检查的成功证据；不得退化为“更电影感”。
- `constraints`：四态权限表。每个完整字段路径只能属于一种状态。
- `assets`：资产身份、职责、不得控制字段与引用标识。
- `composition / shot_grammar / rhythm / lighting / spatial_continuity / blocking`：Director Core。
- `character_state.spatial`：人物世界站位、朝向、接触、动作阶段；构图导演拥有。
- `character_state.performance`：表演基线、余韵与可见身体状态；表演 Skill 拥有。
- `performance_core`：可见表演，不含摄影机、镜头、光向或世界路径重写。
- `dialogue`：用户/剧本提供的台词事实；声音 Skill 只读，不改原文。
- `voice_core`：台词的声音表演与相对声音节拍，不含镜头时长重写。
- `platform_constraints / adapter_output`：平台能力、资产语法、绝对时间与最终执行格式；平台适配器拥有。
- `conflicts`：所有未解决或已解决冲突的可追踪记录。
- `quality_status`：系统级质量闸门；总导演拥有。
- `trace`：路由模式、已访问模块与调用深度；用于循环检测。

## Change Log

每个专业模块写入后追加：

```json
{
  "module": "emotion-to-performance",
  "paths": ["performance_core", "character_state.performance"],
  "reason": "将既有情绪事实转成当前景别可见表演"
}
```

路径必须符合 [ownership-matrix.json](../contracts/ownership-matrix.json)。只读不产生变更时，返回 `READY` 或 `N/A`，但不要伪造 Change Log。

## 模块交接

每个专业 Skill 只返回一种结果：

```text
RESULT：写入自己的字段并列出 changed_paths。
WARNING：结果可用，但存在非阻塞风险。
CONFLICT：把 conflict proposal 写入自己的 `module_results` 并停止受影响字段；由总导演登记到顶层 conflicts。
NEEDS_UPSTREAM_DECISION：说明需要哪个 Owner 决策，不自行调用它。
```

专业 Skill 不主动调用其他专业 Skill。总导演读取返回状态后决定下一步，确保调用图为单向无环。

## 不变量

1. `constraints.locked` 在任何阶段必须逐值一致。
2. 后调用模块不能因“更可执行”覆盖前模块 Owner 字段。
3. 平台适配器优先级最低，只能改变其执行字段。
4. `dialogue.lines[].text` 不得被声音 Skill 或 Adapter 改写。
5. Visual Rhythm、Performance Micro Timing、Voice Pacing 分字段保存，不共享一个可写 `rhythm`。
6. Suite Mode 中专业 Skill 不直接问用户、不横向调用；只返回冲突给总导演。
7. Standalone Mode 中 Skill 仍完成自身职责，但不假装完成其他模块。
