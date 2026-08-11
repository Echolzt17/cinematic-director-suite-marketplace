# Director Core 与输出适配器

## 目录

- 分层原则
- Director Core 最小结构与操作分类
- Director Plan Adapter
- Shot List / Storyboard Brief Adapter
- Image Generation Adapter
- Jimeng / Seedance Adapter
- 适配后回查

## 分层原则

Director Core 是平台无关的导演事实。Output Adapter 只翻译，不重新导演。

```text
DIRECTOR CORE
├─ INTENT
├─ LOCK MAP
├─ COMPOSITION PLAN
├─ PERFORMANCE VISIBILITY（适用时）
├─ SHOTS
├─ RHYTHM PLAN
├─ CONTINUITY
└─ QUALITY GATE
        ↓
OUTPUT ADAPTER
        ↓
导演方案 / 镜头表 / 图像指令 / 即梦或 Seedance 提示词
```

## Director Core 最小结构

```json
{
  "version": "2.0",
  "intent": {},
  "constraints": {
    "locked": {},
    "variable": {},
    "derived": {},
    "forbidden": {}
  },
  "composition_plan": {},
  "performance_visibility": {},
  "shots": [],
  "rhythm_plan": {},
  "continuity": {},
  "quality_gate": {},
  "output": {
    "adapter": "director-plan",
    "operation": "PLAN",
    "execution_variables": [],
    "artistic_core": [],
    "non_negotiable_results": []
  }
}
```

`artistic_core` 至少包含 Primary Goal、核心机位/透视、主体关系与尺度、关键空间站位、物理光场和结束构图。`execution_variables` 只包含平台可调整的时间切分、次要动态、运镜复杂度、转场技术和生成模式。

`operation` 只能从当前适配器需要的操作中选择：`PLAN / GENERATE / EDIT / RECOMPOSE / VIDEO_ADAPT`。先确定操作，再写平台语言：

- `GENERATE`：没有必须逐像素继承的基础画面，从 Director Core 描述最终画面事实。
- `EDIT`：保持同一视点、透视与环境几何，只修改已授权局部字段。
- `RECOMPOSE`：改变摄影机位置/高度/角度、焦段透视、主要景别或环境几何；必须取得相应 VARIABLE 授权，不能伪装成局部编辑。
- `VIDEO_ADAPT`：把 SHOT、RHYTHM 与连续性转译到视频平台，不改艺术核心。

## Director Plan Adapter

输出导演结论、锁定表、Composition Plan、Shot/Rhythm Plan 与风险。保留结构化信息，不添加平台标签或模型参数。

## Shot List / Storyboard Brief Adapter

每镜输出：镜号、时长、Narrative Function、景别、机位、镜头透视、调度、摄影机运动、光线、节奏、起止帧和连续性。不要把平台素材编号写入镜头语法。

## Image Generation Adapter

先输出独立的 `PLATFORM SETTINGS`（平台需要时）：画幅/比例、分辨率或质量、参考资产绑定、生成/编辑模式。Director Core 中的画幅仍是导演事实；适配器只决定它放在 UI 参数还是提示词正文，不得丢失或改写。

`GENERATE` 使用肯定、可观察的最终画面事实，删除同义词与空泛风格词，不用关键词堆积替代 Composition Plan。

`EDIT` 转换为：

```text
OPERATION：EDIT
CHANGE：本次 VARIABLE 的最小目标状态；只写获授权变化。
PRESERVE EXACTLY：逐项列出锁定的机位、景别、背景、透视、身份、服装、道具、站位、光源、色调与连续性。
DERIVED CONSEQUENCES：仅列 source → consequence → limit 已登记的物理后果。
FORBIDDEN：不得改变、重绘或新增的结果。
FINAL FRAME：Composition Plan 的可见画面事实。
```

编辑已有图像时，未获授权字段默认 `PRESERVE EXACTLY`。无因果关系的多个局部修改优先分开执行；属于同一物理变化的 VARIABLE 与 DERIVED 可以同一遍完成。不得用“重绘、优化电影感、统一风格”等模糊词隐含整体重构。

如果请求改变机位、焦段透视、主要景别或环境几何，切换为 `RECOMPOSE`，明确哪些原图字段继续控制身份、场景资产与光场，哪些构图字段获准重建。未经授权不得切换。

## Jimeng / Seedance Adapter

把完整 Director Core 交给 `$jimeng-seedance-director`。适配器负责：

- 选择支持的模型与生成模式；
- 绑定用户实际 `@素材`；
- 把 SHOT 与 RHYTHM PLAN 编成绝对时间；
- 对齐可见表演、台词声音、口型和共同生理事件；
- 在平台限制内压缩文字；
- 报告 `可直接执行 / 需降载 / 需拆镜 / 建议替换资产`。

适配器不得：

- 改写 Primary Goal；
- 触碰 LOCKED / FORBIDDEN；
- 用平台偏好替换核心机位、主体尺度、空间关系或光向；
- 把细腻表演压缩回宽泛情绪词；
- 为满足模板新增未要求的视觉风格。

降载顺序：删次要装饰 → 简化复合运镜 → 错开非关键并发 → 有理由硬切 → 拆分生成单元。若仍需改变 Artistic Core，返回主导演 Skill。

## 适配后回查

逐项比较 Director Core 与最终输出：

- 每个 LOCKED 是否仍保持？
- 每个 VARIABLE 是否准确出现？
- DERIVED 是否没有越界？
- 操作类型是否准确，局部 EDIT 是否偷换成 RECOMPOSE？
- PLATFORM SETTINGS 与提示词正文是否共同承载画幅、资产和模式，没有互相矛盾？
- SHOT 的机位、透视、轴线与光线是否保真？
- 节奏高潮、切点和结束状态是否保真？
- 是否出现 Prompt Pollution？

差异必须是可追踪的 execution variable；否则适配失败。
