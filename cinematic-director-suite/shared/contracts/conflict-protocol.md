# Suite Conflict Resolution Protocol

## 优先级

```text
USER EXPLICIT CONSTRAINT
> LOCKED ASSET / LOCK MAP
> DIRECTOR INTENT
> DIRECTOR CORE
> PERFORMANCE CORE
> VOICE CORE
> PLATFORM ADAPTER
```

同一层级按“更具体、更新、已确认”的事实优先。后调用不等于更高优先级。

## 标准冲突

```json
{
  "code": "PERFORMANCE_CONFLICT",
  "source_module": "emotion-to-performance",
  "field": "blocking.position",
  "requested": "人物向前走三米",
  "blocked_by": "constraints.locked.blocking.position",
  "status": "UNRESOLVED",
  "resolution_owner": "cinematic-director",
  "allowed_options": ["SIMPLIFY", "SPLIT_SHOT", "CHANGE_IMPLEMENTATION", "DECLINE_CONFLICTING_REQUIREMENT"]
}
```

允许的 `code`：`DIRECTOR_CONFLICT / PERFORMANCE_CONFLICT / VOICE_TIMING_CONFLICT / ADAPTER_CONFLICT / PLATFORM_LIMITATION / OWNERSHIP_CONFLICT / LOCK_CONFLICT / ROUTING_CONFLICT`。

## 处理规则

1. 专业 Skill 检测到非 Owner 字段需要改变时，停止该字段并返回冲突。
2. 总导演先尝试只改变未锁定且由正确 Owner 控制的实现方式。
3. 可通过简化、拆镜、错开非关键并发或改变平台实现解决时，更新 Package 并重新调用受影响的后续模块一次。
4. 任何方案需要触碰用户硬锁或改变 Director Intent 时，只向用户提交一个决定性选择。
5. Adapter 不得把 `ADAPTER_CONFLICT` 包装成“优化建议”后静默改写 Director Core。
6. 未解决冲突存在时，Integration Quality Gate 必须 FAIL。
7. `NEEDS_UPSTREAM_DECISION` 只表示专业模块需要总导演处理；总导演收到已知且未解决的标准冲突后，系统最终状态必须统一为 `CONFLICT`。
8. 未经用户授权，不得把技术替代写成已执行结果；例如固定摄影机与推进冲突时，不得自行改为变焦并标记 READY。

## 无环调用

```text
cinematic-director
  → cinematic-composition-director
  → emotion-to-performance（条件）
  → dialogue-emotion-director（条件）
  → jimeng-seedance-director（条件）
  → cinematic-director / SYSTEM QUALITY GATE
```

箭头表示总导演依次调度，不表示专业 Skill 横向调用。专业 Skill 只能返回 `RESULT / WARNING / CONFLICT / NEEDS_UPSTREAM_DECISION`。同一 Package 修订中，每个专业 Skill 默认最多执行一次；冲突协调后的第二次执行必须增加 `revision` 并记录原因，禁止递归自调用。
