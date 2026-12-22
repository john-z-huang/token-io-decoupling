# 任务执行主体分配

本文档规定 Root 如何为已获授权的任务选择执行主体和现有子代理。创建、预留职责和派发仍须分别满足相应条件。

## 通用规范

### 确定执行主体

Root 先核对用户指令、任务目标、已获授权的范围、实际权限、能力和所需上下文。此时任务已经过 Context 与 Decision 的确认，具体子代理的 Interaction Slice 可以尚未放行。执行主体的选择不能直接放行实施或派发。

- 用户明确指定执行主体时，先核实模式、身份、职责和可用性。若指定子代理与锁定的 Single-Agent 模式冲突，暂停并交 Root 核实，不能擅自改派。Fork 是新会话，先重新确认模式与数量，继承的代理不属于当前会话候选。
- 用户未指定时，由 Root 按当前 Skill 和已核实事实判断。Single-Agent 模式仅有 Root。Multi-Agent 模式下，Root 保留决策、约定解释、编排和最终验收。对可独立交付的实现、只读验证或有界上下文工作，结合职责、权限、能力与批准名额判断是否委派。
- 使用 `root` 表示 Root 可在获准范围内执行，`sub_agent` 表示需要合格子代理。事实冲突、任务未获准或不能确认安全执行者时，记录 `insufficient_evidence` 和具体缺口，补证后再判断。不要默认改由 Root 承担。
- 执行主体确定后，仍须独立检查[输出量与执行边界](output-token-routing.md)。

### 选择已有子代理

1. 在当前会话的分配记录中核实每个候选的身份、职责、所需能力和权限。排除其他会话的代理、身份不明者及无法承担本任务者。
2. 优先遵守用户明确且合规的选择。未被指定时，从适任且空闲的候选中选择。只有一位时可直接选定。若合格者均忙碌，等待合适者空闲后再核实。
3. 有多位空闲候选时，先选职责相符的 `Primary Output`。否则比较各人已有的、对本任务有直接帮助的当前上下文。不要以历史消息长度、无关材料数量或任意置信阈值排序。仍无法区分时记录 `insufficient_evidence`，由 Root 复核。
4. 派发前再次核实身份、最新可用性、操作权限和当前切片放行状态。独立验证不得交给同一工作项的实现者。

### 没有合适的现有子代理

只有任务本身需要委派、当前模式允许且尚有合适的未占用职责时，才考虑创建。已有空余批准名额时，先按[选择子代理职责](../delegation/child-role-selection.md)确定并预留职责，再核实具体切片与该职责相符。没有剩余名额时，按[委派数量门禁](../delegation/delegation-mode-count-gate.md)取得用户明确批准。四种职责都已占用时停止创建，不能申请扩额来重复分配职责。

## Codex CLI / ChatGPT Desktop 特别优化指令

当前没有此项专属优化。按通用规范查阅 Skill 并直接判断。

## Claude Code CLI / Claude Desktop 特别优化指令

当前没有此项专属优化。按通用规范查阅 Skill 并直接判断。

## 相关概念

- [整理决策依据](decision-context-generation.md)
- [会话职责归属](../session-runtime/session-role-ownership.md)
- [会话模型](../session-runtime/session-model.md)
- [委派状态记录](../delegation/delegation-state-record.md)
- [委派模式重入](../delegation/delegation-mode-reentry.md)
- [子代理派发](../delegation/delegation-child-dispatch.md)
