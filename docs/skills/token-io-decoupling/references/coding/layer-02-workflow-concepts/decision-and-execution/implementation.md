# 实现检查点

## 动作

1. 重新读取切片目标、授权路径、允许的修改和返回条件。
2. 只检查该切片所需的文件，明确拟议差异和可能受影响的行为。
3. 修改前按[文件变更核对](../../layer-01-fundamental-concepts/execution-planning/file-change-review.md)确认目标路径、权限和当前版本。保留原有改动。只实施获准的最小改动并核对实际结果。遇到并发冲突或部分完成时，暂停受影响的写入，核实差异并按需重新取得授权。
4. 不要把无关清理、重构、生成产物或外部影响带入切片。
5. 运行可以指导修复的聚焦临时检查，但不要把它们当作最终验收。
6. 返回已修改路径、相关输出、剩余问题和尚未发布的边界。

实施前按[任务计划记录](../../layer-01-fundamental-concepts/execution-planning/task-progress.md)核对目标与范围。先记录并分析影响授权、验收或方向的变化，再由父级确认受影响的工作能否继续。

## 通过条件

获批准的切片已在范围内实现，且聚焦检查要么通过，要么提供了可交给修复检查点的具体问题。

## 边界

本检查点不扩大范围，不改变实质性决策，不执行最终验证，不写入验证后的文档，也不产生未授权的 Git 影响。

## 相关概念

- [Coding Execution Control](../../layer-01-fundamental-concepts/execution-control/execution-control.md) — 定位授权路径、修改和返回边界归属。
- [Coding Execution Planning](../../layer-01-fundamental-concepts/execution-planning/execution-planning.md) — 定位有界规划和已放行 slice 归属。
- [Coding Execution Decision Gate](../../layer-01-fundamental-concepts/execution-planning/execution-decision-gate.md) — 定位方向和实现放行归属。
- [文件变更核对](../../layer-01-fundamental-concepts/execution-planning/file-change-review.md) — 核实写前版本和写后效果。
- [Coding Delegation State Record Worker Boundary](../../layer-01-fundamental-concepts/delegation/delegation-worker-boundary.md) — 定位命名路径的 Worker 访问边界。
