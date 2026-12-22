# 派发时约定执行备忘

本文档说明 Root 如何在已放行任务中明确 Worker 是否需要附上执行备忘。

## 通用规范

派发时明确当前工作范围、获准访问的来源、接收者和返回要求。使用 `write_content_memo: true` 要求 Worker 随会话消息附上简短备忘，`false` 表示不用另附备忘。不要自行推断缺失的开关。两种情况都须按已放行的返回条件交付结果和验证证据。

此开关仅影响会话返回内容，不授予外部读写权限。外部保存须有用户明确要求和相应授权。Root 复核来源和返回证据后，才可据此决定下一步。

## Codex CLI / ChatGPT Desktop 特别优化指令

当前没有此项专属优化。按通用规范查阅 Skill 并直接判断。

## Claude Code CLI / Claude Desktop 特别优化指令

当前没有此项专属优化。按通用规范查阅 Skill 并直接判断。

## 相关概念

- [执行备忘内容](content-memo.md)
- [更新与复用执行备忘](content-memo-lifecycle.md)
- [上下文工作区边界](context-exchange-workspace-boundary.md)
