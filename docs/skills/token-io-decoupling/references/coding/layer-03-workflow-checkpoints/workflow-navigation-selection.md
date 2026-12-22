# 工作流导航选择

Code Agent 根据当前任务选择需要查阅的 Skill 文档。

## 触发与输入

进入路线或恢复工作时，核对当前任务、调用方提供的事实和[能力清单](../layer-02-workflow-concepts/entry-and-context/environment-capability-inventory.md)，按[导航文档可用性](../layer-01-fundamental-concepts/workflow-navigation/navigation-availability.md)确认文档可读。

## 决策与结果

1. 按[查阅当前规则](../layer-01-fundamental-concepts/workflow-navigation/rule-context.md)从当前步骤的链接直接阅读所需章节。只加载适用分支，不用目录或摘要替代正文。
2. 按[核对检查点证据](../layer-01-fundamental-concepts/workflow-navigation/checkpoint-structure-checks.md)记录已读章节、适用条件、实际证据及未解决项。入口已指向准确章节时可跳过目录检索，并记录理由。

## 失败边界

找到文档不能证明身份、权限、当前状态或检查点已经通过。必需指令无法读取、版本冲突或事实不足时，暂停依赖该判断的工作并报告缺口。

## 相关概念

- [运行环境](../layer-02-workflow-concepts/entry-and-context/environment.md)
