# 决策检查点

## 动作

1. 说明下一切片所依赖的决策。
2. 列出相关事实、约束、可选方案、选定方向和被放弃的方案。
3. 确认选定方向仍在 Contract 以及已命名路径或修改范围内。
4. 只发布一个具体的 Development 切片。如果新事实改变了决策，继续前先修改 Contract 并重新决策。

5. Code Agent 直接读取当前适用的 Skill 指令，对照事实和限制记录选择依据。必需证据不足时暂停放行，列出需要补齐的材料。

## 通过条件

下一切片拥有一个获批准的方向、明确范围，以及工作必须暂停的边界。

## 边界

本检查点决定下一步允许做什么，不实现，不执行最终验证，不写入验证后的文档，也不产生 Git 影响。

## 相关概念

- [Coding Execution Decision Gate](../../layer-01-fundamental-concepts/execution-planning/execution-decision-gate.md) — 定位 Decision Brief 和放行条件归属。
- [Coding Execution Planning](../../layer-01-fundamental-concepts/execution-planning/execution-planning.md) — 定位有界规划归属。
- [Coding Execution Control](../../layer-01-fundamental-concepts/execution-control/execution-control.md) — 定位已放行 slice 边界归属。
