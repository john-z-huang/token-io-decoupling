"""Fixed tool inventories exposed by the two local Codex MCP servers."""

WORKFLOW_SERVER_NAME = "token-io-decoupling-workflow"
TOOLS_SERVER_NAME = "token-io-decoupling-tools"

WORKFLOW_TOOLS = frozenset(
    {
        "workflow_capabilities",
        "task_plan_update",
        "task_plan_complete",
        "task_plan_archive",
        "serena_memory_tail_read",
        "serena_memory_write_check",
        "validate_decoupling_compliance",
        "workflow_select_child_effort",
        "workflow_generate_decision_context",
        "workflow_select_child_role",
        "workflow_select_executor",
        "workflow_select_child",
        "workflow_assess_output_tokens",
        "workflow_evaluate",
        "evaluate_control_checkpoint",
    }
)

TOOLS_SERVER_TOOLS = frozenset({"materialize_decoupled_output"})

if len(WORKFLOW_TOOLS) != 15 or len(TOOLS_SERVER_TOOLS) != 1:
    raise RuntimeError("fixed MCP server tool inventories do not match their contract")
