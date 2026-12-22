# 第三层 · 工作流判断分支

根据当前事实判断路线或模块的前置条件是否满足、下一步适用哪个分支。每个检查点只说明输入、判断结果和失败边界，沿用第一层规则与第二层通过条件。路线或模块负责把检查点对应到具体步骤，记录返回证据并决定后续调度。

## 入口与会话

- [选择路线入口](route-entry.md)
- [判断能否进入工作流模块](module-entry-resolution.md)
- [选择工作流导航](workflow-navigation-selection.md)
- [确认会话状态](session-state-resolution.md)
- [确认会话审计设置](session-audit-resolution.md)

## 上下文与执行选择

- [选择上下文来源](context-source-selection.md)
- [选择决策依据](decision-context-selection.md)
- [选择规划输出](planning-output-selection.md)
- [选择初始化方式](bootstrap-selection.md)
- [选择执行者](executor-selection.md)
- [选择输出方式](output-route-selection.md)
- [预留角色](role-reservation.md)

## 复核与处置

- [复核决策](decision-review.md)
- [判断修复方式](repair-disposition.md)
- [判断文档影响](documentation-impact.md)
