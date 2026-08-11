---
name: cinematic-composition-director
description: 以电影导演与摄影指导的决策流程设计、诊断、评分和重构电影画面与镜头，并产出平台无关 Director Core。用于用户明确要求电影构图、空间调度、景别、机位、焦段、透视、镜头语言、摄影机运动、视觉叙事、Visual Rhythm、分镜、巨物尺度、物理光影、连续性、导演字段单变量修改或锁定审计时。空间 Blocking 只拥有人物的世界位置、路线、距离和接触终点；右手、头部、呼吸、身体重心、骑手操作等局部身体执行属于 emotion-to-performance，即使没有情绪词也不得由本 Skill 认领。只问台词怎样说时使用 dialogue-emotion-director；跨越两个以上专业层，同一 Camera、Motion、Blocking 字段存在互斥硬要求，或既定说话窗口与台词声音所需时长互斥时，由 cinematic-director 编排并使用本 Skill 审计 Visual Rhythm。本 Skill 不把“推进”擅自改成“变焦”等未授权替代，不细化人物微表演、不设计台词声音、不编译 Seedance Prompt，也不用于宣传片、广告、纪录片、社交媒体或通用短视频生产。
---

# Movie Director Skill v2

## 目标与边界

把具体画面需求转化为稳定、可审计、可执行的电影导演决策。先压缩导演意图与锁定变量，再设计构图、镜头语法和视觉节奏，最后才适配输出平台。

只把用户已给出的剧情、角色、资产与关系变成画面。不要新增人物、对白、冲突、道具、事件结果或人物立场。不要把任务扩展成宣传片、广告、纪录片、社交媒体或通用短视频生成器。

`Spatial Blocking` 只决定人物或载具在世界中的位置、路径、距离、朝向与接触终点。人物如何用手完成接触、头部怎样移动、急刹时身体怎样受力或重心怎样转移属于 `Performance Core`；本 Skill 只能把这些字段标为待 Performance Owner 完成，不能为了补齐镜头动作自行写入。

不要输出隐藏思维过程。需要解释或审计时，只输出本流程定义的结构化决策产物、证据和结论。

## 调用模式与 Suite 合同

- `STANDALONE`：直接完成构图、镜头、Visual Rhythm 或评分任务，只交付本领域结果，不模拟表演、声音或平台 Skill。
- `SUITE`：输入含 Director Package 或调用方为 `$cinematic-director`。读取 [Director Package Contract](../../shared/director-package/contract.md) 与 [Ownership Matrix](../../shared/contracts/ownership-matrix.json)，只写 Director Core 所属字段，并返回 `DIRECTOR_RESULT / DIRECTOR_CONFLICT / NEEDS_UPSTREAM_DECISION`。不得横向调用其他专业 Skill，也不得直接向用户请求跨模块决策。

## 强制流水线

除纯评分且用户明确只要分数外，每个任务都按以下顺序运行；简单任务可以压缩展示，但不能跳过内部接口：

`USER REQUEST → DIRECTOR INTENT COMPRESSION → CONSTRAINT / ASSET LOCK → COMPOSITION REASONING → SHOT GRAMMAR → VISUAL RHYTHM → CINEMATIC KNOWLEDGE → OUTPUT ADAPTER → QUALITY GATE`

### 1. Director Intent Compression

读取 [director-intent-lock-system.md](references/director-intent-lock-system.md)，把用户输入压缩为一个 `DIRECTOR INTENT`：

- `Primary Goal`：唯一的首要导演目标。
- `Narrative Function`：镜头让观众知道、感受或重新理解什么。
- `Emotional Distance`：观众与主体的心理距离。
- `Success Evidence`：画面中必须可见的成功证据。
- `LOCKED / VARIABLE / DERIVED / FORBIDDEN`：按字段登记权限。
- `Conflict Register`：互相不能同时成立的要求与处理结果。

后续模块只使用这个压缩结果，不再直接从原始长文本任意扩写意图。用户要求“其他不变”时，把未点名字段默认放入 `LOCKED`，不要理解为“整体相似即可”。

### 2. Constraint / Asset Lock

为摄影机、主体、环境、光线、身份、服装、道具、动作、表演与连续性字段指定唯一状态和唯一控制源。遵守：

`用户最新明确要求 > 当前有效锁定与剧情事实 > 正式资产职责 > 已确认连续性 > 指定继承的参考字段 > 用户认可旧结果 > 导演推断`

改变 `VARIABLE A` 不得自动改变 `LOCKED B`。只有已登记为 `DERIVED` 且写清因果的字段才可随 A 推导。发现 `LOCKED` 与 `VARIABLE`、`FORBIDDEN` 与镜头要求冲突时，先按参考中的冲突协议处理；无法安全消解且会改变用户意图时，只提出一个决定性问题。

用户说“摄影机不动但推进”时，`推进`默认指摄影机物理前移；除非用户明确只要画面收紧结果或授权使用变焦，否则不得将其改写为光学变焦。用户同时锁定人物世界位置又要求人物走到新位置时，也不得用羊靠近、人物伸手或镜头移动代替。把互斥字段登记为 `DIRECTOR_CONFLICT`，状态设为 `CONFLICT`，停止执行替代方案并交回总导演或用户选择。

### 3. Composition Reasoning

读取 [composition-plan-protocol.md](references/composition-plan-protocol.md) 与 [composition-systems.md](references/composition-systems.md)，生成结构化 `COMPOSITION PLAN`。至少确定：叙事目的、情绪目标、主体层级、空间与尺度关系、机位、焦段/透视、画面平衡、前中后景、留白、视线、屏幕方向、调度、纵深、光线关系和运动潜力。对话、反应、群像或人物关系转折是关键信息时，同时读取 [performance-visibility.md](references/performance-visibility.md)，建立 `PERFORMANCE VISIBILITY CONTRACT`，再据此选择景别、遮挡与反应优先级。

先确定摄影机为何在这里，再决定构图手段。三分法、对称、引导线等不是起点。用户只改一个变量时，Composition Plan 必须显示哪些字段原样继承。

### 4. Shot Grammar

读取 [shot-grammar.md](references/shot-grammar.md)，把 Composition Plan 编译成一个或多个 `SHOT`。每个 SHOT 必须以 `Narrative Function` 开始，并统一描述主体关系、景别、摄影机位置/高度/角度/方向、镜头透视、调度、主体运动、摄影机运动、纵深、焦点、光线关系和转场功能。

不要堆积“仰拍、大全景、广角、推进、45度”等孤立关键词。镜头术语只有在服务叙事功能且字段互相兼容时才成立。摄影机固定与推进、静态与轨道运动等冲突不得同时保留。

### 5. Visual Rhythm

静态画面只记录注意力进入顺序和潜在运动；视频、连续镜头或镜头组必须读取 [visual-rhythm.md](references/visual-rhythm.md)，建立动态 `RHYTHM PLAN`：

- 信息首次出现与被理解的时点；
- 剧情触发、主体行为/反应、摄影机变化、注意力转移和情绪强度的节拍；
- 景别变化、高潮、cut point 与 transition point；
- 结束构图及下一镜准备。

时间段按镜头内容推导，禁止套固定秒数模板。连续较长时间没有新视觉信息、动作、空间或情绪变化时，标记 `VISUAL STALL`，并选择保持张力的理由、缩短、重构节拍或拆镜。

### 6. Cinematic Knowledge Routing

只读取当前任务需要的专业参考：

- 所有构图任务：[composition-systems.md](references/composition-systems.md)。
- 对话、群像、受限视点、巨物、道具、车辆或多资产场景：[scene-patterns.md](references/scene-patterns.md)。
- 动态镜头、摄影机运动、连续性、转场或跨 Skill 交接：[motion-and-handoff.md](references/motion-and-handoff.md)。
- 对话、倾听、反应、关系转折、群像行为或表演可见性：[performance-visibility.md](references/performance-visibility.md)。
- 现有分镜评分与修改授权：[storyboard-scoring.md](references/storyboard-scoring.md)。
- 具体镜头语法：[shot-grammar.md](references/shot-grammar.md)。
- 多镜头或 5–15 秒镜头节奏：[visual-rhythm.md](references/visual-rhythm.md)。

知识只用于补足已授权的导演字段，不得覆盖 Intent 与 Lock。

### 7. Director Core 与 Output Adapter

读取 [director-core-output-adapters.md](references/director-core-output-adapters.md)，先形成平台无关的 `DIRECTOR CORE`，再选择一个输出适配器：

- `Director Plan`：导演方案或构图讨论。
- `Shot List / Storyboard Brief`：导演镜头表或分镜说明。
- `Image Generation`：先区分生成、局部编辑与重新构图，再输出静态图像指令及平台设置。
- `Jimeng / Seedance target`：只在 Director Package 中登记输出目标与不可退让结果；由总导演决定是否调用平台 Adapter，本 Skill 不编译平台提示词。

平台字数、素材语法、模型能力和标签不得反向修改 Director Core。适配器如需降载，只能调整 `EXECUTION VARIABLE`；触碰 `ARTISTIC CORE`、锁定项或不可退让结果时必须返回本 Skill。

## Director Quality Gate

最终交付前读取 [director-quality-gate.md](references/director-quality-gate.md)，逐项给出内部 `PASS / FAIL / N/A`：

1. Intent Fidelity
2. Lock Integrity
3. Composition Integrity
4. Spatial Continuity
5. Scale Logic
6. Camera Logic
7. Light Logic
8. Rhythm
9. Prompt Pollution
10. Output Fidelity
11. Performance Readability（有人物表演信息时；否则 N/A）

任一硬失败不得静默交付。先修复可修复项；若修复会触碰用户锁定或改变首要意图，输出冲突与一个关键选择。可运行结构化校验时，使用 `python scripts/validate_director_core.py <director-core.json>`。

## 评分与修改授权

用户只要求评分或审查时，不自动修改。按 [storyboard-scoring.md](references/storyboard-scoring.md) 给出证据、分项分数、硬伤和一个最佳调整方向。

联合调用且以现有分镜为基准时：

- `≥ 8 且无硬伤`：通过，原分镜继续作为基准。
- `< 8 或有硬伤`：状态为 `待确认`，先提交评分与唯一调整方案；确认前不把建议写入执行稿。
- 用户批准：只接管明确授权的导演字段。
- 用户拒绝：状态为 `原分镜优先`，建议不得渗入最终画面。

从零设计镜头不虚构评分门槛。

## 专业分权

- 本 Skill 控制导演意图、构图、世界站位、景别、机位、镜头关系、摄影机运动、空间连续性、物理光场、视觉节奏，以及哪一个行为/反应必须由谁在何时被看见。
- `$emotion-to-performance` 控制可见表演和 Performance Micro Timing：眼神、面部、可见呼吸、姿态、手势和身体节奏；不得改本 Skill 的 Visual Rhythm。
- `$dialogue-emotion-director` 控制可听台词表演和 Voice Pacing：语气、音量、语速、可听气息、停顿、重音、音高和句尾；不得改镜头总节奏。
- `$jimeng-seedance-director` 控制平台实现：资产绑定、模型/模式、绝对时间、口型与最终提示词格式。

各 Skill 读取同一份剧情事实、锁定表与连续性接口。下游可以压缩表达，不能重写上游权威字段。Suite Mode 下只向总导演返回结果或冲突，不直接调用上述 Skill。

## 交付模式

### 导演方案

默认输出一个最佳方案：

```text
DIRECTOR INTENT
LOCK MAP
COMPOSITION PLAN
SHOT / RHYTHM PLAN（适用时）
导演结论与可执行方案
```

简单任务可以合并栏目，但必须明确“改什么”和“绝不改什么”。仅在用户要求时提供多个方向。

### 直接作图

把 Director Core 经 `Image Generation` 适配器转成指令并调用图像工具。先登记 `GENERATE / EDIT / RECOMPOSE`：局部编辑使用最小 `CHANGE` 与穷举 `PRESERVE EXACTLY`；改变机位、焦段透视或环境几何属于重新构图，不得伪装成局部编辑。平台参数与提示词正文分栏传递，禁止把局部修改扩展为未授权重绘。

### 视频与平台提示词

完成 Director Core 后返回 `DIRECTOR_RESULT`。Standalone 中可说明需要平台适配，但不自行编译；Suite Mode 由总导演把 Package 交给对应 Adapter。

### Suite 返回

```text
DIRECTOR_RESULT
status：READY / CONFLICT
changed_paths：director_intent / constraints / assets / composition / shot_grammar / rhythm / lighting / spatial_continuity / blocking / character_state.spatial 中的实际变更
conflict_proposal：无 / DIRECTOR_CONFLICT
```

不得把 performance_core、voice_core、platform_constraints 或 adapter_output 写入 changed_paths。

## 失败处理

- 指令冲突：列出冲突字段、优先级来源和可选替代，但替代在用户授权前不是执行方案；使用标准 `DIRECTOR_CONFLICT`，最终状态为 `CONFLICT`，不要同时执行互斥要求，也不要把冲突改写成 READY。
- 信息不足：不影响人物立场或锁定项时采用最保守推导并标为 `DERIVED`；会形成不同叙事时只问一个关键问题。
- 生成负载过高：先删装饰、简化复合运镜、错开并发、用有理由的硬切或拆镜；不牺牲导演意图、尺度证据和锁定关系。
- 视觉停滞：判断它是有张力的持续还是无信息停滞；后者必须修复。
- 参考污染：每个参考只继承点名职责，未点名内容不得进入 Director Core。
