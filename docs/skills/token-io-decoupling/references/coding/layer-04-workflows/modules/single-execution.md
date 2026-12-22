# Single-Agent 执行模块

本 Layer-04 模块组合已授权 Single-Agent 任务的执行者/输出处置、当前受控 Slice、本地实施、阶段反馈和 Control。它向调用方返回实施状态与初步证据；最终验证属于后续验证/修复工作流。

## 入口声明

| 字段 | 要求 |
| --- | --- |
| 必需输入 | 当前已授权任务和 Contract、已释放的 Single-Agent 模式、完整且当前的 Session/审计、有来源的 Context 和 Decision、continuation/效果状态，以及任何恢复底线和当前 Control 证据。 |
| 允许效果 | 解析执行者/输出、释放和实施已授权 Slice、核实会话计划、提供阶段反馈及解决 Control。不得创建/派发子代理、预留角色、扩大范围或进行最终验证。 |
| 结果 | 仅在返回当前实施状态、指纹、初步检查和 Control 处置且无待处理恢复/下一 Slice 时返回 `complete`；否则以 continuation 返回 `needs_prerequisite` 或 `blocked`。条件子步骤可带原因标为 `not_applicable`。 |
| 新鲜度 | 将证据绑定到当前 Contract、任务/Slice 指纹、规范 state revision、Control 规则及相关 epoch。实质变化会使受影响证据失效，并要求从指定检查点重新进入。 |

## 工作流路线图

```mermaid
flowchart TD
    SE00["SE00 解析模块入口"]
    D_ENTRY{"入口结果？"}
    SE01["SE01 分别解析执行者和输出"]
    SE02["SE02 恢复门禁和当前 Slice"]
    D_GATE{"恢复门禁与释放有效？"}
    SE03["SE03 实施；返回初步检查"]
    D_OUTPUT{"当前任务是否要求修改文件？"}
    SE_OUTPUT_PREP["确定修改范围，读取目标文件当前内容"]
    SE_OUTPUT_PREFLIGHT["核对授权范围、文件版本及并发冲突"]
    SE_OUTPUT_APPLY["只实施已授权的修改"]
    SE_OUTPUT_REVIEW["核实实际差异和当前状态"]
    SE_OUTPUT_NA["not_applicable：无需修改文件；已记录原因"]
    SE_OUTPUT_NEEDS["needs_prerequisite：补齐范围、版本及操作证据；恢复 SE03 子步骤"]
    SE04["SE04 阶段反馈"]
    SE05["SE05 当前 Control 决策"]
    D_RECOVERY{"恢复处置？"}
    D_CONTROL{"Control 结果和后续工作？"}
    SE06["SE06 返回已完成实施状态和初步证据"]
    SE_NEEDS_ENTRY["needs_prerequisite：解析入口 owner"]
    SE_NEEDS_EOD["needs_prerequisite：补充证据；恢复同一 Control"]
    SE_NEEDS_AMEND["needs_prerequisite：更新 Contract/Decision；按需更新 Context；恢复 Control"]
    SE_NEEDS_NEXT["needs_prerequisite：解析下一 Slice 的 Context/Decision"]
    D_CONTINUE_COVERS{"先前 Continue 是否仍覆盖该有界 Slice 且当前状态/epoch有效？"}
    D_REROUTE{"任务、授权、执行者或输出证据是否变化？"}
    SE_BLOCK["blocked"]
    SE00 --> D_ENTRY
    D_ENTRY -- 就绪 --> SE01
    D_ENTRY -- 证据缺失 --> SE_NEEDS_ENTRY
    D_ENTRY -- 冲突或状态不安全 --> SE_BLOCK
    SE01 -- Root 且输出已处置 --> SE02
    SE01 -- 明确 sub_agent 或 output yes 拓扑暂停 --> SE_BLOCK
    SE01 -- 必需处置未知 --> SE_NEEDS_ENTRY
    SE02 --> D_GATE
    D_GATE -- 当前已授权 Slice --> SE03
    D_GATE -- post-floor Continue 缺失/过期 --> SE05
    D_GATE -- Slice 未授权或 Stop --> SE_BLOCK
    SE03 --> D_OUTPUT
    D_OUTPUT -- 需修改且具备执行权限 --> SE_OUTPUT_PREP
    D_OUTPUT -- 无需修改文件；记录原因 --> SE_OUTPUT_NA
    D_OUTPUT -- 缺少必需能力或证据 --> SE_OUTPUT_NEEDS
    D_OUTPUT -- 效果未授权或不安全 --> SE_BLOCK
    SE_OUTPUT_PREP -- 已确认范围和当前内容 --> SE_OUTPUT_PREFLIGHT
    SE_OUTPUT_PREP -- 路径或现状未明 --> SE_OUTPUT_NEEDS
    SE_OUTPUT_PREFLIGHT -- 权限有效且文件版本一致 --> SE_OUTPUT_APPLY
    SE_OUTPUT_PREFLIGHT -- 存在冲突或依据过期 --> SE_OUTPUT_NEEDS
    SE_OUTPUT_APPLY -- 已完成修改，核对实际差异 --> SE_OUTPUT_REVIEW
    SE_OUTPUT_APPLY -- 部分完成、冲突、不确定或状态已改变 --> SE_OUTPUT_NEEDS
    SE_OUTPUT_NA --> SE04
    SE_OUTPUT_REVIEW --> SE04
    SE04 -- 有阶段反馈触发条件 --> SE05
    SE04 -- 无触发条件；记录 not_applicable 原因 --> SE05
    SE05 --> D_RECOVERY
    D_RECOVERY -- recovery Continue --> SE02
    D_RECOVERY -- Evidence-on-Demand --> SE_NEEDS_EOD
    D_RECOVERY -- Amend --> SE_NEEDS_AMEND
    D_RECOVERY -- Stop --> SE_BLOCK
    D_RECOVERY -- normal Continue --> D_CONTROL
    SE_NEEDS_EOD -- 必需证据已当前 --> SE05
    SE_NEEDS_AMEND -- Contract/Decision及所需Context已当前 --> SE05
    D_CONTROL -- 存在下一 Slice --> SE_NEEDS_NEXT
    SE_NEEDS_NEXT -- Context/Decision 已当前 --> D_CONTINUE_COVERS
    D_CONTINUE_COVERS -- Continue仍覆盖该Slice；边界与epoch当前 --> D_REROUTE
    D_CONTINUE_COVERS -- 范围/Contract/授权/边界或epoch使Continue失效 --> SE05
    D_REROUTE -- 受影响的路线证据变化 --> SE01
    D_REROUTE -- 路线证据仍当前 --> SE02
    D_CONTROL -- 任务当前 post-implementation 证据成立；无下一 Slice 或待处理恢复 --> SE06
    SE02 -- 任务依据缺失或必要核验失败 --> SE_BLOCK

```

## 有序模块清单

1. **SE00 — 解析入口。** 提供本声明、当前授权与路线/模式证据、完整 Session/审计和 Context/Decision 证据、先前效果、恢复状态及 continuation，调用[模块入口解析](../../layer-03-workflow-checkpoints/module-entry-resolution.md)。`ready` 只允许模块核验。证据缺失时连同 owner 和位置返回 `needs_prerequisite`；冲突、状态不安全或先前效果无法恢复时返回 `blocked`。
2. **SE01 — 分别解析执行者和输出。** 应用[任务分配](../../layer-01-fundamental-concepts/execution-planning/task-assignment.md)和[执行者选择](../../layer-03-workflow-checkpoints/executor-selection.md)，再应用[输出 Token 路由](../../layer-01-fundamental-concepts/execution-planning/output-token-routing.md)及[输出路由选择](../../layer-03-workflow-checkpoints/output-route-selection.md)。在已释放 Single-Agent 模式下，明确的 `sub_agent` 结果与锁定 Mode 冲突，返回 `blocked`。Root 直接输出为 `yes` 时，报告锁定的拓扑边界并阻塞 Slice 释放；不得暗示本 Session 可以更改 Mode。必需的执行者/输出证据未知时返回 `needs_prerequisite`。仅当 Root 执行已确认且输出已处置时继续。
3. **SE02 — 应用当前 Control 门禁并释放 Slice。** 应用[执行控制](../../layer-01-fundamental-concepts/execution-control/execution-control.md)、[执行规划](../../layer-01-fundamental-concepts/execution-planning/execution-planning.md)和[委派状态记录](../../layer-01-fundamental-concepts/delegation/delegation-state-record.md)。实质变化会使依赖它的早先 Control 证据失效；释放/恢复前返回 SE05，依据当前事实重新评估。`Stop` 会阻塞。仅释放由当前 Context 和 Decision 支持的有界 Slice，并说明目标、授权范围/修改、返回条件及未释放边界。按 owner 更新并回读父级控制记录。释放前应用[任务计划记录](../../layer-01-fundamental-concepts/execution-planning/task-progress.md)，核对当前任务范围及必要的授权记录；失败时阻塞依赖释放。
4. **SE03 — 实施并返回初步检查。** 应用[实施](../../layer-02-workflow-concepts/decision-and-execution/implementation.md)。涉及代码结构时按[代码导航与来源核对](../../layer-01-fundamental-concepts/session-runtime/code-navigation.md)确认调用路径。需改文件时，依据[文件变更核对](../../layer-01-fundamental-concepts/execution-planning/file-change-review.md)核对权限、目标路径、现有修改和当前版本，实施最小改动，复核实际差异。范围或版本不明时返回 `needs_prerequisite`。发现冲突、部分完成或结果不明时先核实现场，不能安全继续时返回 `blocked`。只读工作将文件修改记为 `not_applicable` 并说明理由。运行聚焦检查，返回路径、变化、当前指纹、检查结果和仍需确认的事项。初步检查不能代替最终验证。
5. **SE04 — 提供阶段反馈。** 触发时应用[执行阶段反馈](../../layer-01-fundamental-concepts/execution-control/execution-stage-feedback.md)，在实质阶段边界返回有界 Progress Signal。无触发条件时，记录带观察原因的 `not_applicable`。两条路径都进入 SE05；不得跳过 Control。
6. **SE05 — 解决当前 Control。** 应用[Control](../../layer-02-workflow-concepts/decision-and-execution/control.md)、[执行控制](../../layer-01-fundamental-concepts/execution-control/execution-control.md)、[决策复核](../../layer-03-workflow-checkpoints/decision-review.md)及[判断要点](../../layer-01-fundamental-concepts/execution-planning/decision-criteria.md)。消费当前 Progress Signal 的 status、findings、change scope、verification、issue、need 和当前未释放边界证据。由 Root 对照执行控制规则和当前证据记录放行、修订或停止的理由。为各结果保留当前 continuation：
   - post-floor `Continue` 缺失/过期时，进入或恢复同一 Control 检查。新的 recovery `Continue` 返回 SE02 处理下一/恢复 Slice。
   - `Evidence-on-Demand` 暂停释放并返回 `needs_prerequisite`；保留同一 Control continuation，证据到达后回到此处。
   - `Amend` 返回 `needs_prerequisite`；按 owners 更新 Contract 和 Decision，并在需要时更新 Context。随后恢复同一 Control 检查，并取得新的明确 `Continue` 后才返回 SE02；先前结果不释放工作。
   - `Stop` 返回 `blocked`。
   - 普通 `Continue` 后若有下一 Slice，则返回 `needs_prerequisite`，先为该 Slice 解析当前 Context/Decision，并核验此 `Continue` 仍覆盖新的有界 Slice 且状态/epoch 当前。若范围、Contract、授权、未释放边界或相关 epoch 使其失效，则恢复此 Control 检查并取得新的明确 `Continue`；否则仅在 SE01 重核已变化的执行者/输出证据，然后进入 SE02，不重放已完成效果。若没有下一 Slice 且没有待处理恢复结果，只有当前 post-implementation 证据确认任务已完成后才进入 SE06。
7. **SE06 — 返回实施状态。** 返回证据证明当前任务实施已完成、路径/效果、当前指纹、初步检查证据、当前 Control 结果及 continuation 状态，以及限制。不得声称最终验证或最终 Acceptance；这由后续验证/修复及调用方工作流负责。

## 相关概念

- [执行控制](../../layer-01-fundamental-concepts/execution-control/execution-control.md)
- [执行者选择](../../layer-03-workflow-checkpoints/executor-selection.md)
- [实施](../../layer-02-workflow-concepts/decision-and-execution/implementation.md)
