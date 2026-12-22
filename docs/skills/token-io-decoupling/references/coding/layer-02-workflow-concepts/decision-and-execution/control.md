# 控制边界检查点

## 动作

1. 消费 Stage Feedback owner 的压缩 Progress Signal，补充当前 `Unreleased boundary`，不额外生成第二份进度报告。
2. 检查下一动作是否跨越接口、schema、兼容性、安全、风险、难以逆转修改、范围或外部影响边界。
3. 需要更多证据时发出 Evidence-on-Demand，并**暂停**放行；取得证据后返回本检查点。这是中间动作，不是第四种最终授权结果。
4. 最终只选择 `Continue`、`Amend` 或 `Stop`；只有明确的 `Continue` 才放行已批准范围内的下一 Slice，`Amend` 返回 Contract 与 Decision。单代理作为逻辑暂停；多代理由父级控制放行。
   - 任务记录、授权、范围、实施或相关证据发生实质变化时，任何依赖该事实的先前 Control 结果都会失效。释放或恢复 Slice 前，必须依据当前权威事实重新评估 Control。

5. 由 Root 根据当前记录和执行控制规则判断，记录明确结果、依据与未放行边界。缺少必要事实时先补证。

按[任务计划记录](../../layer-01-fundamental-concepts/execution-planning/task-progress.md)核对当前会话中的目标、范围和未完成项。需求变化时先记录并分析影响，再复核授权。计划文字本身不构成授权。

## 通过条件

下一步要么已在当前范围内发布，要么已暂停并明确需要的修改、证据、能力或授权。

## 边界

本检查点控制发布和权限，不静默批准范围扩大，不替代验证，也不授予 Git 或外部影响授权。

## 相关概念

- [Coding Execution Control](../../layer-01-fundamental-concepts/execution-control/execution-control.md) — 定位 Interaction Slice 和控制边界归属。
- [Coding Execution Decision Gate](../../layer-01-fundamental-concepts/execution-planning/execution-decision-gate.md) — 定位决策和放行条件归属。
- [Coding Delegation State Record Worker Boundary](../../layer-01-fundamental-concepts/delegation/delegation-worker-boundary.md) — 定位父级控制的 Worker 放行边界。
