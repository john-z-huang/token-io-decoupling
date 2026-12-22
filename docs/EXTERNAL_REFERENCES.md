# 外部参考资料

本索引仅供开发和维护 `token-io-decoupling` Skill 时查阅。它是来源目录，不是执行指导。普通 Coding 任务不应加载本索引；Coding 工作流不依赖它。

| 来源 | URL | 对应文档 | 开发用途与边界 |
| --- | --- | --- | --- |
| Codex 桌面应用 | https://developers.openai.com/codex/app/ | [delegation-mode-confirmation.md](skills/token-io-decoupling/references/coding/layer-01-fundamental-concepts/delegation/delegation-mode-confirmation.md) | 仅作一般 composer 背景资料；不是 `request_user_input_async` 能力来源。 |
| Codex CLI | https://developers.openai.com/codex/cli/ | [delegation-mode-confirmation.md](skills/token-io-decoupling/references/coding/layer-01-fundamental-concepts/delegation/delegation-mode-confirmation.md) | 交互式终端使用的背景资料。 |
| Codex Prompting Guide | https://developers.openai.com/cookbook/examples/gpt-5/codex_prompting_guide | [delegation-mode-confirmation.md](skills/token-io-decoupling/references/coding/layer-01-fundamental-concepts/delegation/delegation-mode-confirmation.md) | 将多个建议呈现为编号选项的背景资料。 |
| Claude Code 工具参考 | https://code.claude.com/docs/en/tools#askuserquestion | [delegation-mode-confirmation.md](skills/token-io-decoupling/references/coding/layer-01-fundamental-concepts/delegation/delegation-mode-confirmation.md) | `AskUserQuestion` 界面及其回复行为的背景资料。 |
| Codex 子代理配置 | https://learn.chatgpt.com/docs/agent-configuration/subagents | [运行环境与模型支持](skills/token-io-decoupling/references/coding/layer-01-fundamental-concepts/session-runtime/runtime-provider-support.md)、[子代理创建](skills/token-io-decoupling/references/coding/layer-01-fundamental-concepts/delegation/delegation-child-creation.md) | 核验创建时模型与推理强度控制，以及自定义配置的优先级；实际调用仍以当前 Session 暴露的控制为准。 |
| Claude 原生子代理 effort | https://code.claude.com/docs/en/sub-agents#choose-an-effort-level | [运行环境与模型支持](skills/token-io-decoupling/references/coding/layer-01-fundamental-concepts/session-runtime/runtime-provider-support.md)、[子代理创建](skills/token-io-decoupling/references/coding/layer-01-fundamental-concepts/delegation/delegation-child-creation.md) | 核对原生子代理的推理强度与配置优先级。 |
