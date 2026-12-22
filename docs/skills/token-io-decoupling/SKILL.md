---
name: token-io-decoupling-skill
description: "在代码探索、重构和测试中分开推理、执行与独立验证。按任务选择单代理或多代理路线，明确交接内容和授权边界。"
---

# Token I/O Decoupling

本 Skill 保留 Coding 工作流中推理、执行和独立验证的分工实践。指令可以列出检查顺序，无法保证 Agent 按顺序完成或在失败时停止。能否继续取决于当前证据和已有授权。不要据此承诺成本或延迟收益。

## 适用范围

仓库或项目探索、实现、重构、调试、测试、文档、开发工具输出以及非简单 Git 工作均使用 Coding。单代理和多代理路线各有七步，共用六个模块。第四步按模式选择执行模块。

## 工作流结构

[Coding 工作流](references/workflows/coding.md)负责确认任务约定、能力和模式。按当前步骤选择对应层次，从相对链接读取所需章节。已有证据仍适用于当前版本时可以复用。

| 文档层次 | 解决的问题 | 例子 |
| --- | --- | --- |
| [基础概念](references/coding/layer-01-fundamental-concepts/README.md) | 哪些条件约束操作 | [任务执行者分配](references/coding/layer-01-fundamental-concepts/execution-planning/task-assignment.md) |
| [工作流动作](references/coding/layer-02-workflow-concepts/README.md) | 执行哪一步，需返回哪些证据 | [实施](references/coding/layer-02-workflow-concepts/decision-and-execution/implementation.md) |
| [判断分支](references/coding/layer-03-workflow-checkpoints/README.md) | 当前事实支持哪个选择 | [决策复核](references/coding/layer-03-workflow-checkpoints/decision-review.md) |
| [路线与模块](references/coding/layer-04-workflows/README.md) | 按什么顺序工作，失败后从哪里恢复 | [单代理](references/coding/layer-04-workflows/coding-single-agent.md)和[多代理](references/coding/layer-04-workflows/coding-multi-agent.md) |

## 交接与恢复

1. 先明确目标、范围、授权、不可改变的约束和验收标准。分析任务在提交结论后结束。实施须有相应授权。
2. 只交接当前步骤需要的事实、来源、待验证假设和返回条件。记录哪些操作已经发生以及证据对应哪个版本。委派前独立检查执行能力、名额和授权。
3. 实施者报告实际变化、初步检查和未解决问题。验证者依据当前文件重新检查受影响的行为和错误路径。要求独立验证时，实施者自检只能作为补充。
4. 若结果与预期不符，先判断原因和受影响范围，再决定补证、修复或返回用户确认。修复后重新取得受影响的验证证据。恢复中断任务前先核实已发生的效果，避免重复写入或派发。

以修复并发写入为例。推理者提供可复现的两次相同请求、允许修改的存储模块、必须保留的权限检查和期望结果。执行者只接收相关代码和测试。若两名执行者准备改同一文件且发现基线变化，先暂停重叠部分，核实差异并重新划分写入范围。执行者返回差异、两次请求的状态和文件内容。若第二次请求遭到预期之外的拒绝，记录原因并交回修复。独立验证者根据最新差异重跑并发和拒绝用例，记录仍未覆盖的条件。旧版本的通过记录不能用于验收修改后的代码。

角色分配见[职责选择](references/coding/layer-01-fundamental-concepts/delegation/child-role-selection.md)，交接范围见[按需传递上下文](references/coding/layer-01-fundamental-concepts/context-exchange/content-memo-dispatch.md)，验证和返工见[独立验证](references/coding/layer-02-workflow-concepts/verification-and-repair/verification-independence.md)和[修复后交接](references/coding/layer-02-workflow-concepts/verification-and-repair/repair-verification-handoff.md)。示例不授予委派或写入权限。仅在获准创建子代理时核对模型和推理强度绑定，后续操作和子代理自身无需重复核对。

## 决策和记录

Code Agent 直接阅读当前步骤的规则，按用户目标、已有授权和最新证据自行判断。选择路线、执行者或修复方案时，简记依据和未解决的问题。不要把工作流判断交给外部服务。缺少关键事实时先补证，无法核实时暂停依赖工作。

按[任务计划记录](references/coding/layer-01-fundamental-concepts/execution-planning/task-progress.md)在当前会话跟踪进展和交接。只有用户明确要求并授权时才保存外部记录。宿主未提供某项能力时报告具体影响，继续其他已获授权且不依赖该能力的步骤。

## 从这里开始

按以下顺序逐项执行。确认当前检查点的结果后才能进入下一项；条件步骤不适用时，记录原因，不得默默跳过。

1. 读取 [Coding 工作流](references/workflows/coding.md)并完成 Contract 检查点；确认任务约束和验收条件。
2. 完成运行环境检查点；建立或加载运行环境能力清单，确认本任务所需能力。
3. 使用该清单完成模式检查点。本次会话首次 Coding 指令遵循用户明确给出的有效模式/数量选择或自定义指令映射，不再询问。否则呈现 Mode reference 中的四项菜单。只有必须放行 Mode gate 且没有有效用户选择时，才选择选项 1，记录 `mode_source: default` 和 `child_count: 1`；明确表示无偏好时也选择该缺省值。不得从待回复的提问或预选项推断用户已作选择。选项 3 数量无效，或选项 4 输入有歧义/无效时，只提出一个聚焦补问并保持 Mode 未放行。这只预留容量：展示菜单、选择模式或锁定数量均不得初始化子代理。后续指令沿用已锁定模式/数量。
4. 加载[会话审计可见性](references/coding/layer-01-fundamental-concepts/session-runtime/session-audit-visibility.md)，了解偏好值和可见性语义。立即应用用户显式偏好或其缺省值；不得提问、等待或将可见性配置设为前置条件。
5. Contract、Environment、能力清单和 Mode 通过后，调用[路线入口](references/coding/layer-03-workflow-checkpoints/route-entry.md)，只选择其授权路线：已释放的 `mode: Single-Agent Coding` 使用[单代理路线](references/coding/layer-04-workflows/coding-single-agent.md)；已释放的 `mode: Multi-Agent Coding` 且已锁定正整数 `child_count` 时使用[多代理路线](references/coding/layer-04-workflows/coding-multi-agent.md)。
6. 按所选路线的编号检查点顺序逐项执行。只加载当前步骤需要的 reference；每项完成或明确处置后才能进入下一项。
7. 任务改变方向或最终验收前，返回 [Coding 工作流](references/workflows/coding.md)；报告 `COMPLETE` 前确认路线的完成证据。

## 硬约束

- 采取行动前记录用户、运行环境、仓库、权限、安全和 Session 硬约束。
- “不要创建子代理”“不要使用浏览器”等任务级禁止条件在整个任务中持续有效。
- 绝对禁止 Computer Use：不得通过图形界面控制计算机、浏览器或桌面应用——包括以操纵控件为目的的截图、鼠标／键盘模拟、点击、辅助功能 API、窗口自动化、远程桌面控制或 GUI 脚本——也不得把此类交互包装为 API、CLI、MCP Server、辅助程序或其他 Agent 调用来绕过。本节是黑名单而非允许渠道清单：当前 Session 实际暴露且已获授权的其他工具、命令或能力仍然允许。若必需步骤需要借助被禁止的操作，应停止并报告阻塞，而不是尝试、委派或跳过。
- 路线选择或任何委派/Session 拓扑工作前，模式检查点必须组合并验证委派 references；这些 references 在各自的原子边界内规定会话级模式选择及默认多代理路线和单个子代理预算、子代理数量、条件创建、分配、复用、替换、例外和限制。预留预算本身不会初始化或授权创建子代理。
- 不得虚构授权、能力、证据、产品支持，或为未维护场景推导可执行路线。
- Core 规则不依赖具体产品；受支持的运行环境分支和模型绑定见[运行环境与模型厂商支持](references/coding/layer-01-fundamental-concepts/session-runtime/runtime-provider-support.md)。
- 按需读取 reference。不要仅因为可能以后有用，就预加载整个 Skill、`references/` 或原始项目状态。

## 完成

遵循选定的 Coding 工作流，只有其最终验收门禁拥有明确证据后才能返回 `COMPLETE`。清楚报告跳过或不可用的检查、假设、剩余风险和未授权效果。
