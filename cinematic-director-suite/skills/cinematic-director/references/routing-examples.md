# Routing Examples

| 请求 | 路由 | 跳过 |
|---|---|---|
| 帮我设计这个镜头的电影构图 | composition | performance / dialogue / adapter |
| 这个人物看到巨物后应该怎么表演 | performance；已有 Director Core 时只读 | dialogue / adapter |
| 这句台词应该怎么说 | dialogue | composition / adapter |
| 把已经确定的镜头转换成 Seedance 提示词 | adapter；输入不足则 NEEDS_UPSTREAM_DECISION | 不重新导演 |
| 完整设计8秒镜头，人物看到巨物说“天啊”，最后给Seedance Prompt | director → composition → performance → dialogue → adapter | 无无关模块 |
| 只调整人物表情，构图、摄影机、光线不变 | performance；锁定三类导演字段 | composition / dialogue / adapter |
| 只改变摄影机角度，人物表演完全不变 | composition；锁定 performance_core | performance / dialogue |

“人物情绪镜头”若重点是如何拍到关系、机位和景别，路由 composition；若镜头已定、重点是人物怎样反应，路由 performance；两者都要求时由 cinematic-director 调度二者。
