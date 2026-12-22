# 选择子代理职责

本文档说明 Root 如何根据已获授权的任务和当前会话记录选择一个子代理职责。选择完成后，预留名额、放行切片和创建仍须逐项核实。

## 通用规范

### 选择条件

1. 在 Context 与 Decision 之后，核对任务目标、范围、交付物、依赖、验证要求和已获授权的影响。先选择并预留职责，再放行对应子代理的 Interaction Slice。未确定工作边界时不得预留具体职责。
2. 查阅[会话职责归属](../session-runtime/session-role-ownership.md)和[委派状态记录](delegation-state-record.md)。只使用当前会话中未被预留或创建的职责。已创建者即使完成、失败、中断、取消或不可用，职责也仍被占用。Fork 需先重新确认模式与数量，不能把继承的代理当作本会话候选。
3. 用户明确指定职责时，核实该职责是否适用。用户明确要求创建但未指定职责时，只有任务符合 `Primary Output`、此职责尚可用且其他创建前置条件满足时，才可默认选择它。其他情况由 Root 阅读当前 Skill 规则后直接匹配职责。

### 职责与任务的对应关系

| 职责 | 适用任务 | 必须保留的边界 |
| --- | --- | --- |
| `Primary Output` | 已授权的代码或配置实现，编写或编辑本 Skill 的指令和参考文档 | 只处理已放行范围。一般项目文档与注释仍由 Root 负责 |
| `Change Verification` | 独立只读检查当前变更和验收证据 | 使用独立的当前会话身份，不能实现、修复、暂存或提交受审变更。没有独立验证者时如实报告 |
| `Context Bootstrap/Refresh` | 有界检索或刷新当前任务所需上下文 | 返回可定位的来源和缺口，不能代替 Root 决定方向或批准实施 |
| `Documentation/Comments & Git Operations` | 仅限明确放行、符合职责且有权限的非简单 Git 操作 | 不能扩大路径、操作或授权范围。职责名称不会转移一般文档和注释责任 |

### 无法确定职责时

事实冲突、任务横跨多个职责且尚未划定边界、缺少必要规则、身份不清或没有适任职责时，记录 `insufficient_evidence`，暂停创建并补证。预留前再次核实模式、用户指令、会话身份、职责唯一性、批准预算、权限和宿主能力。四种职责均已占用时不得申请扩额。只有确有一个不同的空余职责且剩余容量不足时，才按[委派数量门禁](delegation-mode-count-gate.md)请求批准。

## Codex CLI / ChatGPT Desktop 特别优化指令

当前没有此项专属优化。按通用规范查阅 Skill 并直接判断。

## Claude Code CLI / Claude Desktop 特别优化指令

当前没有此项专属优化。按通用规范查阅 Skill 并直接判断。

## 相关概念

- [整理决策依据](../execution-planning/decision-context-generation.md)
- [会话模型](../session-runtime/session-model.md)
- [委派模式重入](delegation-mode-reentry.md)
- [子代理职责分配](delegation-child-role-allocation.md)
- [子代理创建](delegation-child-creation.md)
