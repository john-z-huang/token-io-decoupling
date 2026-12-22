# 两个 MCP 程序与 Codex 注册

[English](TOOLS_REGISTRATION.md) | [简体中文](TOOLS_REGISTRATION_zh_cn.md)

本文负责两个独立 MCP 可执行程序的工具清单和 Codex 注册。[开发指南](DEVELOPMENT_zh_cn.md)负责构建、安装和最终检查；工作流 owner 保留策略权威，受保护工具保留其操作专属授权检查。

## 两个独立可执行程序

MCP 运行时由两个分别安装的可执行程序组成。每个程序都不需要启动参数，即可启动 stdio MCP Server：

| 可执行程序与 Codex 注册名 | 清单 |
| --- | --- |
| `token-io-decoupling-workflow` | 15 个能力诊断、任务计划、记忆、合规、决策与证据校验工具。 |
| `token-io-decoupling-tools` | `materialize_decoupled_output` |

管理命令 `token-io-decoupling` 不是 MCP 运行时，负责 setup、Skill 安装和环境变量转发修复。它的 `setup codex` 命令会解析、核验并注册当前两个 MCP 可执行程序。它只操作这两个注册表，不会识别或迁移其他注册。用户也可使用绝对可执行文件路径分别注册：

```sh
codex mcp add token-io-decoupling-workflow -- /absolute/path/to/token-io-decoupling-workflow
codex mcp add token-io-decoupling-tools -- /absolute/path/to/token-io-decoupling-tools
```

## 清单与操作边界

固定工具清单由[工具清单文件](packages/token_io_decoupling_core/src/token_io_decoupling_core/server_tools.py)负责。

工具发现不授予权限。 `materialize_decoupled_output` 是唯一单独受守卫的输出操作；它需要可信启动时注入的授权 provider、当前逐次调用 Worker 绑定、独立授权、固定根目录和当前预检。若无可信 provider 和授权，该工具不可用。详见 [Worker 输出材料化](OUTPUT_MATERIALIZATION_zh_cn.md)。

[dev-toolkits 注册表](https://github.com/john-z-huang/dev-toolkits/blob/87aa72cc47020144746c763ad2a0f4a08888cc44/packages/mcp-server-register/src/mcp_server_register/registration.py)独立提供以下 28 个同名工具。本服务不转发请求，调用前请重新核对目标 schema 和授权。

- Git 与仓库（17）。分支和提交检查可能请求 API，暂存、提交、工作树和同步操作可改变本地状态或访问远端。提交支持 expected_snapshot，变基增加基准提交参数。
- GitHub（9）。查询可联网，推送、创建和合并会改变远端。创建 Issue 和 PR 使用 title_file、body_file 替代内联标题和正文。
- AI（2）。check_api_input 和 generate_skill_content 会使用 API，后者也接受 ShortDraft。不要重复发送输入。

旧版的三个会话辅助工具和两个决策工具已在迁移后退役。本服务不再依赖旧开发工具包，输出参数校验错误仍会隐藏被拒绝的输入值。

tools 可执行程序转发 API 和代理变量名以及 `OPENAI_TIMEOUT_MAX_RETRIES`，不写入变量值。Setup 为两个可执行程序使用空参数列表，保留两个目标注册表中的其他设置，并保留无关配置项。两个 MCP 进程保留各自的配置与能力要求。

## Setup 安全与幂等性

`token-io-decoupling setup codex --dry-run` 会读取配置并仅预检当前两个目标表，但不启动 MCP 子进程，也不写入。真实 setup 会解析已安装的 workflow 和 tools 可执行程序，核验其当前清单，并仅更新这两个目标表，且使用空参数列表。它保留目标表中的其他设置及所有无关配置项。它不会检查、分类、删除或迁移其他注册；旧安装的一次性清理由维护命令之外的交付操作负责。当前目标表格式错误、包含不支持的传输字段、受支持设置的类型无效或环境变量来源冲突时会失败关闭，且没有覆盖选项。这些检查只核验 setup 使用的设置，不表示会检测更广泛的策略冲突。

Setup 以原子方式写入常规配置文件，保留文件权限模式，在替换前检查文件是否已改变，并拒绝会导致无关内容被静默移动的不支持 TOML 布局。避免并发配置写入：输入检查不是全局锁。两个目标注册均正确时，重复成功运行不会产生变更。失败时按最后确认的状态报告。

## 验证

测试会将两个清单与预期 manifest 比较，并使用临时配置覆盖角色拒绝、输出参数校验、脱敏、目标与无关配置保留、setup 预览及安全冲突处理。安装版 stdio 检查覆盖两个可执行程序及其精确清单。

注册两个可执行程序本身不能证明已测量的 Token 节省；两个工具清单仍然可用。

## 相关概念

- [MCP 开发指南](DEVELOPMENT_zh_cn.md)
- [Codex 调用方匹配](CODEX_CALLER_CONTEXT_zh_cn.md)
- [Worker 输出材料化](OUTPUT_MATERIALIZATION_zh_cn.md)
