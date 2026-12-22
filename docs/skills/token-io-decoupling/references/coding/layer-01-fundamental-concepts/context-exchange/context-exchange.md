# 上下文交换

本文档说明如何为当前任务整理有界事实，供已获授权的参与者复用。

## 通用规范

先确定接收者需要解决的问题和获准读取的范围。只传递必要的中性事实、可定位的来源、对应版本和失效条件，注明哪些事项仍待核实。保留文件路径、符号名和必要的证据引用，不复制整份源码或完整会话。

接收者按授权核对来源。涉及仓库状态时，结合当前工作树、提交、相关差异、未跟踪文件及任务范围判断是否仍可复用。状态有变化时只刷新受影响的事实。来源不明或过期时先补证，暂停依赖该结论的动作。

默认用当前会话中的任务说明和返回消息传递。需要外部记录时按[上下文工作区边界](context-exchange-workspace-boundary.md)核实授权。摘要不能代替任务约定或最终的独立验证。

## Codex CLI / ChatGPT Desktop 特别优化指令

当前没有此项专属优化。按通用规范查阅 Skill 并直接判断。

## Claude Code CLI / Claude Desktop 特别优化指令

当前没有此项专属优化。按通用规范查阅 Skill 并直接判断。

## 相关概念

- [交接任务状态](context-exchange-handoff.md)
- [会话上下文边界](../session-runtime/session-context-firewall.md)
- [子代理派发](../delegation/delegation-child-dispatch.md)
