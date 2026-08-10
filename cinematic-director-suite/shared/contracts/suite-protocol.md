# Cinematic Director Suite Protocol

## 路由

1. 单一专业请求直接使用对应 Skill，不为了完整性调用总导演或其他模块。
2. 跨两个以上专业域、要求完整镜头设计、或需要从导演设计到平台成稿时，先使用 `cinematic-director`。
3. 没有人物关键表演时跳过 performance；没有台词时跳过 dialogue；输出目标不是即梦/Seedance 时跳过 adapter。
4. 已有合法 Director Package 且只需平台转换时直接进入 adapter。
5. 只有抽象感受、没有明确构图或人物表演承载通道时，使用总导演做一次路由澄清，不自动触发 performance。
6. 同一字段存在互斥硬要求时，即使只有一个专业 Owner，也由总导演登记冲突并调用该 Owner 审计；不得通过未授权替代静默消解。

## Suite Mode

总导演创建 Package、冻结输入事实、选择模块并维护 `trace`。专业 Skill：

- 只读上游字段；
- 只写 Ownership Matrix 允许的路径；
- 返回 changed paths 与状态；
- 不横向调用、不自行追问、不产生最终系统结论。

## Standalone Mode

专业 Skill 可以直接完成本领域任务并向用户交付本领域结果。缺失信息会改变其专业结论时可问一个关键问题；不得模拟未执行的其他 Skill，也不得越权填充它们的字段。

## Integration Quality Gate

系统交付前检查：

```text
ROUTING
INTENT
LOCK INTEGRITY
OWNERSHIP
COMPOSITION
PERFORMANCE
DIALOGUE
RHYTHM
CONTINUITY
ADAPTER FIDELITY
CIRCULAR DEPENDENCY
PROMPT POLLUTION
```

值只能是 `PASS / FAIL / N/A / PENDING`。Performance、Dialogue、Adapter 可按路由为 N/A；Routing、Intent、Lock Integrity、Ownership、Rhythm、Continuity、Circular Dependency 与 Prompt Pollution 在系统交付时必须 PASS。Composition 在纯声音任务可 N/A。任何必要项为 FAIL/PENDING 时禁止输出“已完成”的最终平台成稿。
