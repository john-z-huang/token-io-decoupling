# Coding Execution Planning

本文档负责两级执行规划：将已批准方向转换为有界计划和阶段提纲，并安排 reconnaissance 在实现放行之前发生。不定义决策门禁策略、Interaction Slice 字段、阶段反馈、角色/Session 语义、上下文传输或委派生命周期。

## 通用规范

### 两级规划

将已批准方向转换为有界的检查、实现和定向检查步骤。计划记录阶段提纲以及每个阶段预期产出的证据，但不把阶段写成命令列表。

### 从 reconnaissance 到实现放行

需要更多项目事实时先限定一个只读调查范围，返回有出处的发现、可行选项和未解决的问题。确认方向后再安排实施。按[任务计划记录](task-progress.md)在会话中保留步骤和证据。规划本身不能扩大授权。

## Codex CLI / ChatGPT Desktop 特别优化指令

当前会话有已授权的 `/plan` 控制时，可在实施前用它起草方案。未提供时直接在会话中规划。起草不会授予实施权限。

## Claude Code CLI / Claude Desktop 特别优化指令

可以在已获授权且可用的规划模式中分析项目。核实当前会话的模式和读写边界，不能直接切换时按通用规范记录方案。启动时的限制见[运行环境与模型支持](../session-runtime/runtime-provider-support.md)。

## 相关概念

- [任务计划记录](task-progress.md) — 明确交接和进度更新要求。
- [Coding Execution Control](../execution-control/execution-control.md) — 定位 Interaction Slice 放行和边界控制。
- [Coding Execution Decision Gate](execution-decision-gate.md) — 定位 Decision Brief 和实现放行决策。
- [Coding Execution Stage Feedback](../execution-control/execution-stage-feedback.md) — 定位有界阶段反馈。
- [Coding Session Model](../session-runtime/session-model.md) — 定位角色和 Session 归属。
- [Coding Context Exchange](../context-exchange/context-exchange.md) — 定位上下文传输归属。
- [Coding 子 Agent 生命周期](../delegation/delegation-child-lifecycle.md) — 定位委派生命周期归属。
