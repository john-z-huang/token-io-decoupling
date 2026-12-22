# 上下文来源选择

本检查点负责选择和核验当前任务需要的指令、会话记录、项目事实和交接材料。

## 触发与输入

Session 已解决后，根据已验证事实和任务范围执行上下文来源选择。应用[Context](../layer-02-workflow-concepts/entry-and-context/context.md)、[Session Context Firewall](../layer-01-fundamental-concepts/session-runtime/session-context-firewall.md)、[代码导航与来源核对](../layer-01-fundamental-concepts/session-runtime/code-navigation.md)、[查阅当前规则](../layer-01-fundamental-concepts/workflow-navigation/rule-context.md)，并在触发条件成立时应用 context-exchange owners。

## 决策与结果

1. 定义当前最小 Context 问题、任务范围及可回答它的来源类别。应用 Context owner；不读取无关项目状态。
2. 先核对当前会话中的任务记录，检查目标、范围和待办是否仍有效。当前指令优先，计划不授予授权。关键记录缺失时先补证，证据不足就暂停依赖工作。
3. 若需要复用既有工作，只在获准范围内查阅相关项目记录，并对照项目原文核验来源指针和新鲜度。没有记录时直接核对权威项目文件。
4. 从当前步骤的链接直接读取权威 owner，核验来源路径、章节和版本。已有 Hash 时对照原文核验一致性，单独读取摘要未包含的每个必需直接 owner。无法确认必需规则时暂停依赖工作。
5. 应用 Session Context Firewall 限制来源范围和入口。需要 Worker memo 或 memo 派发时，应用[内容 Memo 派发](../layer-01-fundamental-concepts/context-exchange/content-memo-dispatch.md)及其[内容 Memo 生命周期](../layer-01-fundamental-concepts/context-exchange/content-memo-lifecycle.md)，核实接收者、返回路径和所需证据；未触发时记录 `Not applicable` 及原因。Worker 需要跨 Worker 交换/bootstrap 时，应用[工作流 Context Exchange](../layer-01-fundamental-concepts/context-exchange/context-exchange.md)及[工作区边界](../layer-01-fundamental-concepts/context-exchange/context-exchange-workspace-boundary.md)。仅在具体交接或恢复时应用[Context Exchange Handoff](../layer-01-fundamental-concepts/context-exchange/context-exchange-handoff.md)。按各自 owner 分别判断独立触发条件，分别核实授权范围和接收者。执行备忘随当前会话返回。缺少获准的交接方式时暂停依赖工作的派发。
6. 返回带来源指针、来源溯源、新鲜度/epoch 及限制说明的最小当前事实。关键上下文过期、不完整或冲突时阻塞依赖决策。memo 适用性、同意和持久化仍由各自 owner 负责。

## 失败边界

关键上下文过期、不可访问或冲突时，阻塞依赖它的决策。不得扩大来源范围、从记忆推断授权或将会话摘要当成已核验的项目事实。

## 相关概念

- [Context](../layer-02-workflow-concepts/entry-and-context/context.md)
