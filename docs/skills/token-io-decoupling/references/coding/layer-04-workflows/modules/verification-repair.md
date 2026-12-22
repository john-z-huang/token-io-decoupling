# 验证与修复模块

本 Layer-04 模块捕获并验证当前最终状态、分类和报告结果，并将具体失败路由到获授权的窄范围修复，再返回当前 Verification。入口不要求已有最终 Verification 结果；本模块针对当前状态产出最终 Verification。

## 入口声明

| 字段 | 要求 |
| --- | --- |
| 入口前置条件 | 适用的 Single-Agent 或 Multi-Agent Mode 门禁已有当前释放证据；当前 Session 身份与 authority 已确认；调用方 continuation 和已完成效果均已知，且无未解决的效果歧义。本入口不授权独立 verifier；所需独立性须已由其 owner 授权并提供证据。 |
| 必需输入 | 当前 Contract 和验收条件、已完成的实施或子代理实际结果、当前任务范围与来源/效果证据，以及可供捕获最终 Verification 的当前状态。 |
| 允许效果 | 读取状态、运行已授权检查、分类/报告证据，并按直接 owners 路由已诊断的修复。修复写入仅限于另行授权的窄范围。 |
| 结果 | 以当前最终指纹/epoch、必需检查、独立性状态、结果类别、未解决项目/阻塞报告，且无未解决必需失败返回 `complete`；否则连同 owner 和 continuation 返回 `needs_prerequisite` 或 `blocked`。 |
| 新鲜度 | 将各结果绑定到准确的当前指纹及适用的 implementation/content、documentation 和 Git metadata epoch。任何修复或其他相关变化仅使覆盖范围内的维度失效，并返回当前 Verification。 |

## 工作流路线图

```mermaid
flowchart TD
    VR00["VR00 解析模块入口"]
    VR01["VR01 在效果后捕获实际当前最终状态/指纹；映射标准和维度"]
    VR02["VR02 解析独立 Change Verification 职责"]
    D_INDEP{"Contract 是否要求独立验证？"}
    VR03["VR03 运行当前整体和定向检查；以最新证据为准"]
    VR04["VR04 按当前指纹复核验证范围并报告"]
    D_RESULT{"当前 Verification 结果？"}
    VR05["VR05 路由具体失败或有依据的 Repair N/A"]
    D_REPAIR{"Repair 处置？"}
    VR_SCOPE["VR 应用 Repair Scope Gate"]
    VR_EXEC["VR 执行窄范围 Repair"]
    VR_HANDOFF["VR 应用 Repair Verification Handoff"]
    VR06["VR06 返回当前最终 Verification 结果"]
    VR_DONE["complete"]
    VR_INDEP_NA["not_applicable：Contract 不要求独立 Session"]
    VR_NEEDS["needs_prerequisite：取得必需证据或验证者"]
    VR_SEMANTIC["needs_prerequisite：将实质 Contract/Decision 变化交回调用方"]
    VR_BLOCK["blocked"]
    VR00 -- 就绪 --> VR01
    VR00 -- 前置证据缺失 --> VR_NEEDS
    VR00 -- 冲突或状态不安全 --> VR_BLOCK
    VR01 -- 实际当前状态已解决；指纹、标准和 epoch 已映射 --> VR02
    VR01 -- 实际状态、指纹或范围证据缺失/不确定 --> VR_NEEDS
    VR01 -- 状态矛盾/不安全 --> VR_BLOCK
    VR02 --> D_INDEP
    D_INDEP -- 要求独立；验证者已确认为可用且独立性证据当前 --> VR03
    D_INDEP -- 不要求；同 Session 检查标记为逻辑验证 --> VR_INDEP_NA
    VR_INDEP_NA --> VR03
    D_INDEP -- 必需验证者或当前独立性证据缺失/不可用 --> VR_NEEDS
    VR03 --> VR04
    VR04 -- 逐项核对当前验证证据 --> D_RESULT
    D_RESULT -- 所有必需项目当前有效且通过 --> VR06
    D_RESULT -- 有具体失败证据 --> VR05
    D_RESULT -- 必需检查不可用或证据缺口 --> VR_NEEDS
    D_RESULT -- 结果与 Contract/范围冲突 --> VR_BLOCK
    VR05 --> D_REPAIR
    D_REPAIR -- 无具体失败；Repair 有依据地 N/A --> VR01
    D_REPAIR -- 诊断和候选完整 --> VR_SCOPE
    D_REPAIR -- Contract/Decision 实质变化 --> VR_SEMANTIC
    D_REPAIR -- 缺少诊断、授权或交接依据 --> VR_BLOCK
    VR_SCOPE -- 窄范围修复已授权 --> VR_EXEC
    VR_SCOPE -- 实质变化需要 Contract/Decision --> VR_SEMANTIC
    VR_SCOPE -- 范围/授权未解决 --> VR_BLOCK
    VR_EXEC -- 窄修复和聚焦证据已返回 --> VR_HANDOFF
    VR_EXEC -- 范围未授权或效果不安全 --> VR_BLOCK
    VR_HANDOFF -- 新指纹/epoch 已返回 --> VR01
    VR_HANDOFF -- 交接证据缺失 --> VR_BLOCK
    VR06 --> VR_DONE
```

## 有序模块清单

1. **VR00 — 解析入口。** 提供本声明、当前 Contract/标准、实施或子代理实际结果、任务范围、来源/效果证据和 continuation，调用[模块入口解析](../../layer-03-workflow-checkpoints/module-entry-resolution.md)。不要求预先存在最终 Verification 结果。证据缺失时返回 `needs_prerequisite`；冲突、状态不安全或效果无法恢复时返回 `blocked`。
2. **VR01 — 捕获实际当前最终状态。** 应用[Verification](../../layer-02-workflow-concepts/verification-and-repair/verification.md)检查实际当前状态、捕获准确指纹/epoch，并将每项 Contract 验收条件映射到覆盖维度。先按[文件变更核对](../../layer-01-fundamental-concepts/execution-planning/file-change-review.md)对照最新文件，查清部分完成、冲突或结果不明的操作。代码/配置/测试变化影响 implementation/content 维度；维护文档/注释变化影响 documentation 维度；改变可执行内容、Contract 或验收条件的文档还影响 implementation/content 维度。应用[Verification Epoch](../../layer-02-workflow-concepts/verification-and-repair/verification-epoch.md)，分别跟踪 implementation/content、documentation 和 Git metadata。只有指纹和 epoch 未变化的维度才能复用先前证据。当前状态或标准缺失/不确定时，返回 `needs_prerequisite` 或阻塞依赖验证。应用[任务计划记录](../../layer-01-fundamental-concepts/execution-planning/task-progress.md)：核实当前任务范围与验收标准。独立验证者仅接收获授权计划/来源范围，可报告有来源的验证结果，不得编辑被审实现。
3. **VR02 — 解析独立性要求。** 应用[Verification Independence](../../layer-02-workflow-concepts/verification-and-repair/verification-independence.md)和[Session 职责归属](../../layer-01-fundamental-concepts/session-runtime/session-role-ownership.md)。Contract 要求独立 Change Verification Session 时，使用该职责并仅提供给定范围证据和验收条件；否则将同 Session 检查分类为逻辑验证。在 Multi-Agent 执行中，Worker/子代理实际正文或结果是实施证据，不是独立验证；复用或完整可见也不满足必需的独立验证。必需的独立性不可用时返回 `needs_prerequisite`；不得声称满足 Contract。
4. **VR03 — 运行当前检查。** 针对 VR01 捕获的准确实际状态指纹运行适用的最强整体和定向检查。涵盖所有必需标准及变化维度所需检查。实施阶段的自检仍是初步证据，不能替代这些当前检查。不得对受影响维度复用较早 epoch 的证据。必需检查不可运行时，保留不可用原因及阻塞影响。
5. **VR04 — 分类并报告证据。** 应用[Verification Reporting](../../layer-02-workflow-concepts/verification-and-repair/verification-reporting.md)和[Verification Epoch](../../layer-02-workflow-concepts/verification-and-repair/verification-epoch.md)。报告通过、失败、不可用和假设的检查、剩余风险、未解决项目及阻塞影响。按[决策复核](../../layer-03-workflow-checkpoints/decision-review.md)直接核对当前指纹和受影响维度，确认独立验证的范围与结果。未通过必需检查时不得宣告成功。按计划 owner 规定的边界记录新验证事实；影响依赖动作的变化须在该动作前记录。保留验证独立性，不能用计划中的预期结果代替实测。
6. **VR05 — 路由失败或确立 Repair N/A。** 应用[Repair Disposition](../../layer-03-workflow-checkpoints/repair-disposition.md)。具体失败必须有诊断、受影响路径和最小候选；之后依次应用[Repair Scope Gate](../../layer-02-workflow-concepts/verification-and-repair/repair-scope-gate.md)、[Repair Execution](../../layer-02-workflow-concepts/verification-and-repair/repair-execution.md)及[Repair Verification Handoff](../../layer-02-workflow-concepts/verification-and-repair/repair-verification-handoff.md)。仅执行已授权的窄范围修复，保留实际变更路径/证据，并将新指纹/受影响 epoch 返回 VR01 进行当前重验。Contract 或 Decision 实质变化时，返回 `needs_prerequisite` 给调用方进行语义审查和调度；不得把它当作修复。无具体失败时，以证据依据记录 Repair `not_applicable` 并返回 VR01，确认当前 Verification 结果。诊断、授权、有界范围、修复证据或交接缺失时，阻塞依赖工作。
7. **VR06 — 返回当前最终 Verification。** 返回当前指纹、每个适用 epoch 及状态、标准与证据的映射、独立性分类、检查/结果类别、剩余风险、未解决项目和阻塞影响。仅当所有必需的当前 Verification 项目通过、必需的独立验证已满足、且没有未解决的必需修复/证据时返回 `complete`。此结果本身不宣告整体验收。

## 相关概念

- [Verification](../../layer-02-workflow-concepts/verification-and-repair/verification.md)
- [Repair Disposition](../../layer-03-workflow-checkpoints/repair-disposition.md)
- [Verification Epoch](../../layer-02-workflow-concepts/verification-and-repair/verification-epoch.md)
