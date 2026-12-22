# 决策复核

Code Agent 在决策、执行控制和验证阶段分别复核当前判断。每个阶段只处理自己的问题。

## 触发与输入

直接阅读[判断要点](../layer-01-fundamental-concepts/execution-planning/decision-criteria.md)和当前阶段引用的 Skill 指令。核对用户目标、已授权范围、选定模式、实际状态和证据来源。恢复工作前先确认这些事实仍有效。

## 决策与结果

1. 按[决策](../layer-02-workflow-concepts/decision-and-execution/decision.md)比较方案，记录选定方向、依据和未放行边界。执行者、输出与角色仍由各自的检查点决定。
2. 按[执行控制](../layer-02-workflow-concepts/decision-and-execution/control.md)核对实际结果与下一步影响，由 Root 记录 `Continue`、`Amend` 或 `Stop`。证据不足时先暂停补证。
3. 按[验证版本](../layer-02-workflow-concepts/verification-and-repair/verification-epoch.md)核实当前指纹、受影响维度和独立验证结果。逐项列出通过、失败和未验证的事项。

## 失败边界

记录判断所据的文档章节、当前事实和结论。判断不扩大授权，不能替代通过条件。证据过期时返回对应步骤重新核对，指令冲突或关键事实无法确认时暂停依赖工作。

## 相关概念

- [执行决策门禁](../layer-01-fundamental-concepts/execution-planning/execution-decision-gate.md)
