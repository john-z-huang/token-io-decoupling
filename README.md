# Token I/O Decoupling

这是一套面向 Code Agent 的中文 Skill 指令。它把任务判断、执行和验证分开，让每个步骤只读取必要的上下文，交接时保留能复核结论的证据。

## 项目迁移说明

原有 MCP Server 的 **Workflow 部分已整体废弃**。具有实际价值的独立 MCP Server 工具方法已迁移到 [dev-toolkits 项目的 MCP Server](https://github.com/john-z-huang/dev-toolkits)。旧工作流接口已停止维护，不需要为它们寻找同名替代方法。

当前项目只提供 Skill 指令。Code Agent 直接阅读相关章节，结合用户授权、项目事实和验证结果，自行决定执行路线、分工及后续动作。本仓库不再发布 CLI 或 MCP Server，使用 Skill 无需安装 Dev Toolkits、配置 API 密钥或启动本地服务。

## 使用方法

1. 在仓库内直接让 Agent 阅读 [SKILL.md](docs/skills/token-io-decoupling/SKILL.md)。如需在其他项目中使用，把[完整 Skill 目录](docs/skills/token-io-decoupling/)复制到宿主的 Skill 目录下，目标文件夹以原有入口名 `token-io-decoupling-skill` 命名。保留内部相对路径，确保入口位于 `token-io-decoupling-skill/SKILL.md`。
2. 说明目标、允许修改的范围、能否委派以及验收条件。Agent 从 [Coding 工作流](docs/skills/token-io-decoupling/references/workflows/coding.md) 选择适用路线，按需读取引用的章节。
3. 要求 Agent 返回变更、证据、未验证项和剩余风险。会话内记录足以跟踪一般任务。保存外部计划或项目笔记需要用户明确要求和授权。

例如，可以把下面的任务交给 Agent。

> 只分析两次并发写入为何覆盖彼此。使用单代理模式，给出调用路径、能复现问题的最小输入和建议验证步骤。不要改文件。

如果随后授权修复，Agent 需要依据最新代码重新验证。已有分析可以复用，旧版本的通过记录不能证明新实现正确。

## 阅读导航

| 要解决的问题 | 入口 |
| --- | --- |
| 如何分配上下文、执行与验证职责 | [工作流结构](docs/skills/token-io-decoupling/SKILL.md#工作流结构) |
| 两条路线如何组合模块，中断后从哪里继续 | [七步路线与八个模块](docs/skills/token-io-decoupling/references/coding/layer-04-workflows/README.md) |
| 不委派时怎样执行和验证 | [单代理路线](docs/skills/token-io-decoupling/references/coding/layer-04-workflows/coding-single-agent.md) |
| 获准委派后如何分工和交接 | [多代理路线](docs/skills/token-io-decoupling/references/coding/layer-04-workflows/coding-multi-agent.md) |
| 如何维护中文文档及运行校验 | [文档语言](AGENTS.md#文档语言) · [本地校验](AGENTS.md#必需验证) |

`scripts/` 和 `tests/` 仅供维护者离线检查文档。Skill 运行时只需其自身目录。实际效果取决于宿主能力和任务内容，未测量时请勿承诺 Token 或时间收益。
