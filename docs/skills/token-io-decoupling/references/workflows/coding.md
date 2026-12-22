# Coding 工作流

探索仓库、实现或调试代码、运行测试、维护文档和处理 Git 状态时，按本工作流选择路线。Code Agent 根据用户授权和当前证据自行判断，记录依据和结果。证据不足时先补查，暂停依赖这些证据的工作。

## 入口

1. 先完成[任务约定检查](../coding/layer-02-workflow-concepts/entry-and-context/contract.md)，核实目标、边界和验收条件。
2. 按[运行环境](../coding/layer-02-workflow-concepts/entry-and-context/environment.md)确认实际可用的操作，建立或复用[能力清单](../coding/layer-02-workflow-concepts/entry-and-context/environment-capability-inventory.md)。
3. 按[模式检查](../coding/layer-02-workflow-concepts/entry-and-context/mode.md)核实用户选择、能力与委派限制。只有明确放行后才能进入所选路线。
4. 使用当前证据调用[路线入口](../coding/layer-03-workflow-checkpoints/route-entry.md)，确认任务约定、运行环境、能力清单和模式检查均已通过。将已确认的模式和适用的数量证据交给所选路线的首个模块（`SM01` 或 `MM01`）。

依照[任务计划记录](../coding/layer-01-fundamental-concepts/execution-planning/task-progress.md)，在当前会话保留目标、范围、判断依据、进度与待办。交接前核实最新变化，只传递所需事实。仅在用户要求并授权时写入外部记录，核实结果后再依赖。

## 路线

- [单代理 Coding](../coding/layer-04-workflows/coding-single-agent.md)：模式检查已确认 `mode: Single-Agent Coding` 时使用。任务在当前会话中完成。
- [多代理 Coding](../coding/layer-04-workflows/coding-multi-agent.md)：模式检查已确认 `mode: Multi-Agent Coding` 且锁定正整数 `child_count` 时使用。模式检查负责四项菜单、默认值和无效输入处理。锁定数量不创建子代理，也不授予派发权限。

两条路线各有七步，第四步按模式选择单代理执行或委派执行，其余六步共用模块。只加载已选路线和当前步骤需要的模块。按路线清单确认执行顺序，记录条件步骤不适用的原因。若事实变化使路线失效，暂停受影响的工作，按需更新任务约定并重新核实路线入口。

验证发现具体失败时，先确认修复范围和授权，修复后按当前版本重新验证。文档改动影响行为或验收条件时，返回验证步骤，复验通过后再恢复原文档步骤。提交、推送或归档都需要用户明确要求并授权。

## 文档层级

按当前问题选择相应层次。第四层首页可查各步骤对应的模块和中断后的恢复位置。

| 层级 | 作用 | 允许依赖的目标 |
| --- | --- | --- |
| [第一层 · 基础概念](../coding/layer-01-fundamental-concepts/README.md) | 基础原子概念 | 其他第一层概念 |
| [第二层 · 工作流动作](../coding/layer-02-workflow-concepts/README.md) | 通用工作流检查点动作与证据 | 通用参考资料和第一层概念 |
| [第三层 · 判断分支](../coding/layer-03-workflow-checkpoints/README.md) | 当前任务的适用性、分支与组合决策 | 共享协议、第一层概念和第二层动作 |
| [第四层 · 路线与模块](../coding/layer-04-workflows/README.md) | 按顺序组合模块并处理恢复 | 共享协议与前三层指令。路线只调用指定模块，模块之间不得互相调用 |

同层目录首页可以链接本层正文。需要跨层组合时，由上层指令说明如何调用下层规则，避免下层反向依赖具体路线。

## 完成

只有选定路线以当前证据通过验收后，才能返回 `COMPLETE`。报告不可用检查、假设、剩余风险、已授权影响和已记录的委派状态。没有明确授权时不得产生外部影响。
