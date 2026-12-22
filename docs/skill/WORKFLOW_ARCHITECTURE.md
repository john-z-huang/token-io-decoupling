# Workflow Architecture

[English](WORKFLOW_ARCHITECTURE.md) | [简体中文](WORKFLOW_ARCHITECTURE_zh_cn.md)

This document owns the architecture boundary for the repository's local workflow tools. It does not replace the Skill's Markdown workflow owners, determine authorization, or store canonical task state.

## Workflow and rules

The workflow service checks submitted facts and evidence. Agents consult the current workflow documents directly to decide what to do next. Structural checks grant no permissions or acceptance.

The stateless rule and workflow path requires no SQLite database, API credential, or network request. Optional semantic advice may use an explicitly configured API request under the separate API authorization and credential rules in the development guide; its result remains advisory and may not authorize work. The two standalone MCP executables remain distinct; their supported clients and installed tool inventories are documented in the [MCP development guide](../../mcp/DEVELOPMENT.md).

## Protected output materialization

The optional output materialization operation is separate from workflow evaluation. It requires a trusted startup-injected authorization provider that supplies current Worker binding and assignment context, plus the separately configured grant and existing per-call checks. Tool callers cannot select or supply that provider context. There is no standard provider; without an explicitly trusted provider and grant, the capability is unavailable. Application request scope is not host authentication. Preparation, fresh preflight, manifest checks, and write-time reauthorization remain required by the [Output Materialization](references/coding/layer-01-fundamental-concepts/execution-planning/output-materialization.md) owner.

## Implementation packages

The MCP workspace contains separately built `core`, `transport`, and `workflow` distributions. Core owns stable contracts, manifests, rules and packaged resources; transport owns MCP registration, request scopes and schemas; workflow owns stateless evaluation, task planning, decision support and the optional materialization service. The root distribution exposes the two MCP executables and administrative setup. The [development guide](../../mcp/DEVELOPMENT.md) owns current tool counts, package commands, build and verification procedures.

```mermaid
flowchart TD
    Root[CLI and two executable entry points] --> Transport[Transport]
    Root --> Workflow[Workflow]
    Root --> Core[Core contracts and rule resources]
    Transport --> Workflow
    Transport --> Core
    Workflow --> Core
```

## API and data boundaries

Every optional OpenAI API request must use the required process environment values and fixed model described by the development guide. Missing configuration fails before a request. Workflow tools do not persist session state or perform Git, file, Agent-creation, or dispatch effects. Output materialization is the explicitly bounded exception and remains unavailable without its trusted startup configuration.

The internal rule registry binds checks to the current documents. Source and installed rules must agree. Rule hashes detect changes and confer no authority.

## Related concepts

- [Workflow Rule Context](references/coding/layer-01-fundamental-concepts/workflow-navigation/rule-context.md) — bounded lookup and supplied-fact structural checks.
- [Workflow Navigation Availability](references/coding/layer-01-fundamental-concepts/workflow-navigation/navigation-availability.md) — direct-owner fallback and unavailable disposition.
- [Coding Delegation State Record](references/coding/layer-01-fundamental-concepts/delegation/delegation-state-record.md) — parent-controlled task record.
- [Output Materialization](references/coding/layer-01-fundamental-concepts/execution-planning/output-materialization.md) — separately guarded output writes.
- [Coding workflow selector](workflows/coding.md) — route navigation.
