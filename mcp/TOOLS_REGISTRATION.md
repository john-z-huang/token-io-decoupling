# Two MCP executables and Codex registration

[English](TOOLS_REGISTRATION.md) | [简体中文](TOOLS_REGISTRATION_zh_cn.md)

This document owns the two standalone MCP executable inventories and their Codex registration. The [development guide](DEVELOPMENT.md) owns building, installing, and final inspection; workflow owners retain policy authority and protected tools retain their operation-specific authorization checks.

## Two standalone executables

The MCP runtime has two separately installed executables. Each starts a stdio MCP server with no startup arguments:

| Executable and Codex registration | Inventory |
| --- | --- |
| `token-io-decoupling-workflow` | 15 tools for capabilities, plans, memory, compliance, decisions and evidence checks. |
| `token-io-decoupling-tools` | `materialize_decoupled_output` |

The administrative `token-io-decoupling` command is not an MCP runtime. It provides setup, Skill installation, and environment-forwarding repair. Its `setup codex` command resolves, verifies, and registers the two current MCP executables. It operates only on those two registration tables; it does not recognize or migrate other registrations. Users may also register them separately with their absolute executable paths:

```sh
codex mcp add token-io-decoupling-workflow -- /absolute/path/to/token-io-decoupling-workflow
codex mcp add token-io-decoupling-tools -- /absolute/path/to/token-io-decoupling-tools
```

## Inventory and operation boundaries

The inventories are fixed in [the tool manifest](packages/token_io_decoupling_core/src/token_io_decoupling_core/server_tools.py).

Discovery does not grant authority. `materialize_decoupled_output` is the sole separately guarded output operation; it requires a trusted startup-injected authorization provider, the current per-call Worker binding, an independent grant, pinned roots and current preflight. Without its trusted provider and grant, the tool remains unavailable. See [Worker output materialization](OUTPUT_MATERIALIZATION.md).

The [dev-toolkits registry](https://github.com/john-z-huang/dev-toolkits/blob/87aa72cc47020144746c763ad2a0f4a08888cc44/packages/mcp-server-register/src/mcp_server_register/registration.py) independently exposes 28 matching names. This server forwards no calls. Check target schemas and permissions before use.

- Git and repository (17). Branch and commit checks may call an API. Staging, commits, worktrees and synchronization may mutate local state or contact remotes. Commit supports expected_snapshot and rebase adds base revision parameters.
- GitHub (9). Queries may access the network. Push, creation and merge mutate remote state. Issue and PR creation take title_file and body_file instead of inline text.
- AI (2). check_api_input and generate_skill_content use an API. Generation also accepts ShortDraft. Avoid duplicate submissions.

Three session helpers and two decision tools were retired after migration. This server no longer depends on the old development package. Output validation errors still hide rejected input values.

The tools executable forwards the API and proxy variable names plus `OPENAI_TIMEOUT_MAX_RETRIES`; it never writes their values. Setup uses empty argument lists for both executables, preserves other settings in either target registration, and leaves unrelated configuration entries untouched. The two MCP processes retain their separate configuration and capability requirements.

## Setup safety and idempotency

`token-io-decoupling setup codex --dry-run` reads the configuration and preflights only the two current target sections, but starts no MCP subprocess and writes nothing. A real setup resolves the installed workflow and tools executables, verifies their current inventories, and updates only their two target tables with empty argument lists. It preserves other settings in those target tables and all unrelated configuration entries. It does not inspect, classify, remove, or migrate other registrations; any one-time cleanup of older installations is an administrative delivery action outside this maintained command. Malformed current target sections, unsupported transport fields, invalid supported setting types, or conflicting environment-variable sources fail closed; there is no override flag. These checks validate the settings setup uses and do not claim broader policy-conflict detection.

Setup writes a regular configuration file atomically, preserves its mode, checks that the file has not changed before replacement, and rejects unsupported TOML layouts instead of silently moving unrelated content. Avoid concurrent configuration writers: the input check is not a global lock. Repeating a successful setup when both target registrations are already correct is a no-op. On failure, report the last confirmed state.

## Verification

Tests compare both inventories with the expected manifests and cover role rejection, output argument validation, redaction, preservation of target and unrelated configuration, setup preview, and safe conflict handling with temporary configuration. Installed stdio checks cover both executables and their exact inventories.

Registering two executables does not by itself establish measured Token savings; both tool inventories remain available.

## Related concepts

- [MCP development guide](DEVELOPMENT.md)
- [Codex caller matching](CODEX_CALLER_CONTEXT.md)
- [Worker output materialization](OUTPUT_MATERIALIZATION.md)
