# 输出路线选择

本检查点依据 [Output Token Routing](../layer-01-fundamental-concepts/execution-planning/output-token-routing.md)，独立评估每项 Root 直接输出是否应改由 Root 之外的路线提供。它不选择执行者。

## 触发与输入

当前任务范围和模式建立后，根据请求形式、预期输出量、用户明确指令、锁定模式和当前已核实事实，逐项评估 Root 直接输出。不得使用无关输入/transcript 体量或任意数值阈值。

## 决策与结果

1. 若用户明确指定输出由谁提供或是否提供，记录该指令并按授权范围执行；其他门禁仍有效。
2. 否则逐项返回 `yes`、`no`、`insufficient_evidence` 或 `failed`，并附适用指令、当前证据及理由。输入过期或规则冲突表示未决，绝不等于 `no`。
3. `yes` 表示大型输出应避免由 Root 直接生成。在 Single-Agent 模式下挂起并报告拓扑边界。在 Multi-Agent 模式下，使用合适且空闲的当前 Session 子代理，或等待/挂起直至其空闲。`no` 允许 Root 在其他所有门禁约束下继续。
4. 保持此结果与执行者选择相互独立。仅有 `yes` 不授权创建子代理。只有另行确定需要新执行者后，才可依序进入角色/容量、Slice 和创建门禁。
5. 将逐项结果及证据返回路线调度；此处不释放 Slice 或派发。

## 失败边界

事实不足、来源过期或输出证据冲突时，返回未决。直接查阅相关规则后，仍无充分事实则阻塞。不得默认 `no`、仅因输出体量创建子代理或绕过锁定模式边界。

## 相关概念

- [Output Token Routing](../layer-01-fundamental-concepts/execution-planning/output-token-routing.md)
- [Delegation State Record](../layer-01-fundamental-concepts/delegation/delegation-state-record.md)
- [Delegation Count Gate](../layer-01-fundamental-concepts/delegation/delegation-mode-count-gate.md)
