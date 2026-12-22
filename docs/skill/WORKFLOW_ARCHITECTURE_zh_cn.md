# 工作流架构

[English](WORKFLOW_ARCHITECTURE.md) | [简体中文](WORKFLOW_ARCHITECTURE_zh_cn.md)

本文档负责本仓库本地工作流工具的架构边界；不取代 Skill Markdown 工作流 owner、不决定授权，也不存储规范任务状态。

## 工作流与规则

工作流服务检查调用方提供的事实和证据。Agent 直接阅读当前工作流文档并判断下一步。结构检查不授予权限，也不代表验收通过。

无状态规则与工作流路径无需 SQLite 数据库、API 凭据或网络请求。可选语义建议可以依据开发指南中的独立 API 授权和凭据规则，发送显式配置的 API 请求；其结果仍仅供建议，不能授权工作。两个独立 MCP 可执行程序继续保留；其支持的客户端及工具清单见[MCP 开发指南](../../mcp/DEVELOPMENT_zh_cn.md)。

## 受保护的输出物化

可选输出物化操作独立于工作流评估。它需要由可信启动配置注入的授权 provider，提供当前 Worker 绑定和 assignment 上下文；另须提供独立 grant 并通过既有的逐次调用检查。工具调用方不能选择或提供该 provider 上下文。当前没有标准 provider；未显式配置可信 provider 和 grant 时，此能力不可用。应用请求范围不等于宿主认证。[输出物化](references/coding/layer-01-fundamental-concepts/execution-planning/output-materialization_zh_cn.md) owner 仍负责准备、全新预检、manifest 检查和写入时重新授权。

## 实现包

MCP workspace 包含三个独立构建的包。core 负责契约、清单和规则资源，transport 负责工具注册、请求范围和参数结构，workflow 负责结构校验、任务计划、决策支持和输出物化。根包提供两个服务入口和安装管理命令。详见[开发指南](../../mcp/DEVELOPMENT_zh_cn.md)。

```mermaid
flowchart TD
    Root[CLI 和两个可执行入口] --> Transport[Transport]
    Root --> Workflow[Workflow]
    Root --> Core[Core 契约和规则资源]
    Transport --> Workflow
    Transport --> Core
    Workflow --> Core
```

## API 与数据边界

每个可选 OpenAI API 请求都必须使用开发指南指定的必需进程环境值和固定模型。配置缺失时必须在发出请求前失败。工作流工具不持久化 Session 状态，也不执行 Git、文件、Agent 创建或派发操作。输出物化是范围明确的例外；缺少可信启动配置时仍不可用。

内部规则注册表与当前文档绑定。源码与安装包必须使用一致的规则。规则哈希用于发现变化，不能证明授权。

## 相关概念

- [工作流规则上下文](references/coding/layer-01-fundamental-concepts/workflow-navigation/rule-context_zh_cn.md) — 有界查找和所供事实结构检查。
- [工作流导航可用性](references/coding/layer-01-fundamental-concepts/workflow-navigation/navigation-availability_zh_cn.md) — 直接读取 owner 的回退和不可用处置。
- [Coding Delegation State Record](references/coding/layer-01-fundamental-concepts/delegation/delegation-state-record_zh_cn.md) — 父级控制任务记录。
- [Output Materialization](references/coding/layer-01-fundamental-concepts/execution-planning/output-materialization_zh_cn.md) — 独立守卫的输出写入。
- [Coding 工作流选择器](workflows/coding_zh_cn.md) — 路线导航。
