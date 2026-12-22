# 上下文检查点

## 动作

1. 明确下一切片必须回答的最小问题。
2. 只读取回答该问题所需的文件、元数据、历史或生成证据。
3. 复用缓存或文件上下文前，检查其范围、所有者、来源路径、新鲜度和最终状态 epoch。
4. 将过期、不完整或互相冲突的上下文视为不可用。只刷新受影响的上下文，并记录发生了什么变化。
5. 保持上下文以事实和路由信息为主；不能用它替代 Contract、源文档或验证。
6. 按[查阅当前规则](../../layer-01-fundamental-concepts/workflow-navigation/rule-context.md)直接读取当前判断所需的文档和章节，保留路径与版本，核实摘要未覆盖的必需条件。
7. 需要在 Worker 间交换资料或要求执行备忘时，分别确认来源范围、接收者、返回路径和授权。备忘随当前会话的结果返回。没有授权不得保存外部记录。
8. 需要复用已有知识时，按[代码导航与来源核对](../../layer-01-fundamental-concepts/session-runtime/code-navigation.md)从已获准的来源核实项目事实和版本。无法确认关键事实时先补证，不能据此扩大访问范围。

9. 按[任务计划记录](../../layer-01-fundamental-concepts/execution-planning/task-progress.md)复用当前会话中的任务事实和已有进度。当前指令优先，记录冲突时先核对来源。

## 通过条件

下一切片拥有有界且当前有效的上下文，或已记录具体缺失的上下文并暂停该切片。

## 边界

本检查点只收集和判断上下文，不作实质性决策，不授权实现，也不宣布验证完成。

## 相关概念

- [Coding Context Exchange](../../layer-01-fundamental-concepts/context-exchange/context-exchange.md) — 定位 交接摘要 和新鲜度归属。
- [Coding Session Context Firewall](../../layer-01-fundamental-concepts/session-runtime/session-context-firewall.md) — 定位原始状态进入和事实返回归属。
- [代码导航与来源核对](../../layer-01-fundamental-concepts/session-runtime/code-navigation.md) — 定位可复用项目知识和结构化代码浏览。
