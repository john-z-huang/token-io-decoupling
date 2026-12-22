from typing import Any, cast

from token_io_decoupling_core.server_tools import TOOLS_SERVER_TOOLS, WORKFLOW_TOOLS

from token_io_decoupling.server import create_tools_server, create_workflow_server


def _names(server: object) -> set[str]:
    return {tool.name for tool in cast(Any, server)._tool_manager.list_tools()}


def test_fixed_servers_expose_only_current_stateless_contracts() -> None:
    workflow = create_workflow_server()
    tools = create_tools_server()

    assert _names(workflow) == set(WORKFLOW_TOOLS)
    assert _names(tools) == set(TOOLS_SERVER_TOOLS)
    assert len(WORKFLOW_TOOLS) == 15
    assert _names(tools) == {"materialize_decoupled_output"}
    retired = {
        "rules_get_context",
        "decide_decoupling_workflow",
        "database_schema_status",
        "state_get",
        "record_evidence",
        "workflow_get_state",
        "workflow_reconcile",
        "workflow_open",
    }
    assert not (retired & (_names(tools) | _names(workflow)))


def test_default_materialization_is_unavailable_without_trusted_context() -> None:
    server = create_tools_server()
    assert cast(Any, server)._output_materializer is None


def test_output_input_errors_hide_rejected_values() -> None:
    import asyncio

    import pytest
    from mcp.server.mcpserver.exceptions import ToolError

    server = create_tools_server()
    with pytest.raises(ToolError, match="Invalid tool arguments") as error:
        asyncio.run(server.call_tool("materialize_decoupled_output", {"payload": "private-marker"}))
    assert "private-marker" not in str(error.value)


def test_output_server_does_not_load_workflow_rules(monkeypatch: Any) -> None:
    def unexpected_loader(*args: Any, **kwargs: Any) -> None:
        raise AssertionError("output server initialized workflow rules")

    monkeypatch.setattr("token_io_decoupling.server.RuleLoader", unexpected_loader)
    assert _names(create_tools_server()) == {"materialize_decoupled_output"}
