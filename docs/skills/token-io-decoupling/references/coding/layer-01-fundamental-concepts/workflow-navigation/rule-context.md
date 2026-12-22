# 查阅当前工作流规则

本文档说明 Code Agent 如何从当前 Skill 找到一次判断所需的规则和依据。

## 通用规范

1. 从当前生效的 Skill 入口进入适用的 Coding 路线。找到待决定的步骤，按其中的链接阅读对应规则正文，核实适用条件、必需证据、可以选择的分支和停止条件。
2. 如果正文把关键条件交给其他文档，继续读取该条件直接依赖的章节。只读本次判断所需的内容。目录、摘要、旧版本摘录和先前结论不能替代当前正文。
3. 用可核实的任务事实逐项判断条件，保留文档路径、章节和依据。若用户指令、规则版本或任务状态发生改变，重新检查受影响的条件。缺失规则时按[导航文档可用性](navigation-availability.md)处理。

## Codex CLI / ChatGPT Desktop 特别优化指令

当前没有此项专属优化。按通用规范查阅 Skill 并直接判断。

## Claude Code CLI / Claude Desktop 特别优化指令

当前没有此项专属优化。按通用规范查阅 Skill 并直接判断。

## 相关概念

- [核对检查点证据](checkpoint-structure-checks.md)
- [阶段与返回路径选择](../execution-planning/route-review.md)
- [执行控制](../execution-control/execution-control.md)
- [委派状态记录](../delegation/delegation-state-record.md)
