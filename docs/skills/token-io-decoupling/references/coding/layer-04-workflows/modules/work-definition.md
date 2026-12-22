# 工作定义模块

本 Layer-04 模块用当前事实建立任务上下文，并产出符合 Contract 的决策及当前会话计划。它不选择执行者、不评估输出路由、不预留角色、不释放 Slice，也不执行 Bootstrap。

## 入口声明

| 字段 | 要求 |
| --- | --- |
| 必需输入 | 当前已授权 Contract 和任务范围、已释放路线/模式证据、当前规范 Session state 和已完成的审计读回、已知任务事实/来源指针、取得所需 Context 的已授权可用方式，以及调用方 continuation/效果状态。WD01 建立当前 Context；它不是入口前置条件。 |
| 允许效果 | 有界且已授权的只读 Context 检索；由 Code Agent 直接查阅规则并核对当前证据；在当前会话记录计划，仅按用户授权另存。不得执行 executor/output 路由、角色预留、Slice 释放、Bootstrap、实施或子代理派发。 |
| 结果 | 本模块以当前有来源的 Context、符合 Contract 的 Decision/未释放边界，以及当前计划与有依据的条件步骤 `not_applicable` 返回 `complete`；否则返回带暂停位置的 `needs_prerequisite` 或 `blocked`。条件性 Context 来源和计划子步骤可根据触发证据标为 `not_applicable`，但不得整体跳过必需的工作定义模块。 |
| 新鲜度 | 保留来源、版本与相关 epoch。决策前重新确认；实质变化会使受影响证据失效，并要求调用方从受影响子步骤重新进入。 |

## 工作流路线图

```mermaid
flowchart TD
    WD00["WD00 解析模块入口"]
    D_ENTRY{"入口结果？"}
    WD01["WD01 建立有界当前 Context"]
    WD02["WD02 在 Contract 范围内决策"]
    WD03["WD03 解决当前会话计划"]
    D_PLAN{"请求且授权外部记录？"}
    WD_PLAN["核验项目与写入范围；确认外部记录及必要检查"]
    WD_DONE["complete"]
    WD_CONTEXT_NA["not_applicable：可选 Context 来源不存在"]
    WD_PLAN_NA["not_applicable：仅在会话记录计划"]
    WD_NEEDS["needs_prerequisite：返回 owner 恢复"]
    WD_BLOCK["blocked"]
    WD00 --> D_ENTRY
    D_ENTRY -- ready --> WD01
    D_ENTRY -- needs_prerequisite --> WD_NEEDS
    D_ENTRY -- blocked --> WD_BLOCK
    WD01 -- 必需事实当前有效 --> WD02
    WD01 -- 条件来源不存在 / N/A --> WD_CONTEXT_NA
    WD_CONTEXT_NA --> WD02
    WD01 -- 必需上下文缺失 --> WD_NEEDS
    WD01 -- 冲突未解决 --> WD_BLOCK
    WD02 -- 直接查阅指令并核对当前证据及路线 --> WD03
    WD02 -- 必需事实缺失或过期 --> WD_NEEDS
    WD02 -- 路线、Contract 或授权冲突 --> WD_BLOCK
    WD03 --> D_PLAN
    D_PLAN -- 是；核对授权 --> WD_PLAN
    WD_PLAN -- 已核验 --> WD_DONE
    WD_PLAN -- 写入或必需核验失败/结果不明 --> WD_BLOCK
    D_PLAN -- 未请求外部记录 --> WD_PLAN_NA
    D_PLAN -- 外部记录要求与授权冲突 --> WD_BLOCK
    WD_PLAN_NA --> WD_DONE
```

## 有序模块清单

1. **WD00 — 解析入口。** 提供本声明、当前已授权 Contract 和任务范围、已释放路线/模式证据、当前规范 Session state 和已完成的审计读回、已知任务事实/来源指针、取得所需 Context 的已授权可用方式，以及 continuation/效果状态，调用[模块入口解析](../../layer-03-workflow-checkpoints/module-entry-resolution.md)。规范 state 和已完成审计读回是必需输入；当前任务 Context 在 WD01 建立。从记录的子步骤恢复。缺少前置条件时，连同语义 owner 一起返回；冲突或无法恢复的状态则阻塞。
2. **WD01 — 建立有界当前 Context。** 应用[Context](../../layer-02-workflow-concepts/entry-and-context/context.md)、[上下文来源选择](../../layer-03-workflow-checkpoints/context-source-selection.md)和[Session Context Firewall](../../layer-01-fundamental-concepts/session-runtime/session-context-firewall.md)。定义下一项任务所需的最小问题，只检查必需来源。核实当前会话的任务记录，缺失时回查原始依据。当前指令优先，plan 不授予授权。仅在所需内容缺失或过期时读取相关可复用 项目笔记，并核验来源指针/新鲜度；如果没有或不可用，返回经批准的权威项目来源，只有必需事实仍无法核实时才阻塞。按[查阅当前规则](../../layer-01-fundamental-concepts/workflow-navigation/rule-context.md)直接阅读所需章节，确认版本和适用范围。仅在需要项目/代码结构证据时应用[代码导航与来源核对](../../layer-01-fundamental-concepts/session-runtime/code-navigation.md)；否则记录 `not_applicable` 及原因。返回有来源的当前事实、来源链、新鲜度/epoch 和限制；过期、冲突或缺失的关键事实会阻塞依赖决策。
   - 按[决策上下文选择](../../layer-03-workflow-checkpoints/decision-context-selection.md)和[整理决策依据](../../layer-01-fundamental-concepts/execution-planning/decision-context-generation.md)确认用户指令、必要事实和来源。证据不足时暂停并补查。
   - 仅在 Multi-Agent 模式下，若上下文来源选择 owner 确认触发了跨执行者交接或 memo 前置条件，则只按该触发检查相应的[Context Exchange](../../layer-01-fundamental-concepts/context-exchange/context-exchange.md)、[工作区边界](../../layer-01-fundamental-concepts/context-exchange/context-exchange-workspace-boundary.md)、[交接](../../layer-01-fundamental-concepts/context-exchange/context-exchange-handoff.md)或[Content Memo Dispatch](../../layer-01-fundamental-concepts/context-exchange/content-memo-dispatch.md)。核实接收者、来源和返回边界，未触发的分支说明原因。
3. **WD02 — 在 Contract 范围内决策。** 应用[Decision](../../layer-02-workflow-concepts/decision-and-execution/decision.md)、[执行决策门禁](../../layer-01-fundamental-concepts/execution-planning/execution-decision-gate.md)和[执行规划](../../layer-01-fundamental-concepts/execution-planning/execution-planning.md)。说明实质问题、已核实事实、未知项、选项、所选方向、拒绝的替代方案、授权范围/效果、返回条件和未释放边界。对于仍开放的实质选择，准备必需的 Decision Brief，且只释放侦察；确认 Contract 允许所选方向后再进入后续释放。Session 实质恢复后，仅在调用方要求时于此重评当前 Decision/Contract 证据；不得重开 Mode 或重复已完成的审计提问。
   - 应用[决策复核](../../layer-03-workflow-checkpoints/decision-review.md)，由 Code Agent 直接阅读适用指令，根据当前事实比较方案，记录结论、依据和未解决项。
   - 恢复任务时按[阶段与返回路径选择](../../layer-01-fundamental-concepts/execution-planning/route-review.md)核对锁定的 mode/count、路线和暂停位置。证据不足时返回补证，路线或授权冲突时阻塞。
   - 执行者选择和输出路由不属于本模块范围，仍由之后另行授权的执行路径处理。
4. **WD03 — 核对当前会话计划。** 按[规划输出选择](../../layer-03-workflow-checkpoints/planning-output-selection.md)和[任务计划记录](../../layer-01-fundamental-concepts/execution-planning/task-progress.md)，在当前会话记录目标、范围、下一动作及验收条件。仅在用户要求且授权时，核对项目身份、目标和写入范围，另存计划并确认结果。未请求时将外部写入记为 `not_applicable`。证据不足时先补证，授权冲突或必需写入失败时阻塞。只有事实、决策和计划均有效时才返回 `complete`，此处不授权实施。

## 相关概念

- [Context](../../layer-02-workflow-concepts/entry-and-context/context.md)
- [上下文来源选择](../../layer-03-workflow-checkpoints/context-source-selection.md)
- [Decision](../../layer-02-workflow-concepts/decision-and-execution/decision.md)
- [规划输出选择](../../layer-03-workflow-checkpoints/planning-output-selection.md)
