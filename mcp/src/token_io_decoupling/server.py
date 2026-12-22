"""Official MCP v2 stdio transport for the bounded Token I/O API."""

from __future__ import annotations

from collections.abc import Callable
from importlib import resources
from pathlib import Path
from typing import Any, cast

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.mcpserver.server import Context
from pydantic import ValidationError
from token_io_decoupling_core.binding import BindingError, BindingProvider, DenyingBindingProvider
from token_io_decoupling_core.codex_context import CodexCallerBoundProvider
from token_io_decoupling_core.rules import RuleLoader
from token_io_decoupling_core.server_tools import (
    TOOLS_SERVER_NAME,
    TOOLS_SERVER_TOOLS,
    WORKFLOW_SERVER_NAME,
    WORKFLOW_TOOLS,
)
from token_io_decoupling_transport.identity import (
    binding_details as _binding_details,
)
from token_io_decoupling_transport.identity import (
    bound_role as _bound_role,
)
from token_io_decoupling_transport.registration import ToolRegistrar
from token_io_decoupling_transport.tool_metadata import (
    tools_server_description,
    tools_server_instructions,
    workflow_server_description,
    workflow_server_instructions,
)
from token_io_decoupling_workflow.compliance_preflight import CompliancePreflightService
from token_io_decoupling_workflow.decisions import DecisionsAdvisor, DecisionsRuntimeConfig
from token_io_decoupling_workflow.output_materialization import (
    OutputMaterializationService,
    OutputMaterializerConfig,
)
from token_io_decoupling_workflow.serena_memory import SerenaMemoryReadService
from token_io_decoupling_workflow.task_plan_core import TaskPlanService
from token_io_decoupling_workflow.tools import register_output_tool, register_workflow_tools


class _OutputServer(MCPServer[Any]):
    """Keep rejected output payloads out of transport errors."""

    async def call_tool(
        self, name: str, arguments: dict[str, Any], context: Context | None = None
    ) -> Any:
        try:
            return await super().call_tool(name, arguments, context)
        except ToolError as error:
            if isinstance(error.__cause__, ValidationError):
                raise ToolError("Invalid tool arguments. Check the input schema.") from None
            raise


def _build_server(
    *,
    name: str,
    allowed_tools: frozenset[str],
    with_worker_tools: bool,
    binding_provider: BindingProvider | None = None,
    require_bound: bool = False,
    require_codex_context: bool = False,
    decisions_config: DecisionsRuntimeConfig | None = None,
    decisions_client_factory: Callable[[str, str], object] | None = None,
    task_plan_service: TaskPlanService | None = None,
    serena_memory_service: SerenaMemoryReadService | None = None,
    compliance_service: CompliancePreflightService | None = None,
    output_materializer_config: OutputMaterializerConfig | None = None,
) -> MCPServer[Any]:
    local = binding_provider is None
    provider = binding_provider or DenyingBindingProvider()
    if task_plan_service is not None and not isinstance(task_plan_service, TaskPlanService):
        raise TypeError("task_plan_service must be a TaskPlanService")
    if serena_memory_service is not None and not isinstance(
        serena_memory_service, SerenaMemoryReadService
    ):
        raise TypeError("serena_memory_service must be a SerenaMemoryReadService")
    if compliance_service is not None and not isinstance(
        compliance_service, CompliancePreflightService
    ):
        raise TypeError("compliance_service must be a CompliancePreflightService")
    bound_role = _bound_role(provider) if binding_provider is not None else None
    if require_bound and bound_role is None:
        raise BindingError("authenticated host channel did not provide a usable bound identity")
    embedded = bound_role is not None
    if require_codex_context and not embedded and not local:
        raise BindingError("Codex caller matching requires a usable bound identity")

    server_type = _OutputServer if with_worker_tools else MCPServer
    description = tools_server_description() if with_worker_tools else workflow_server_description()
    instructions = (
        tools_server_instructions() if with_worker_tools else workflow_server_instructions()
    )
    server = server_type(
        name=name,
        version="0.1.0",
        description=description,
        instructions=instructions,
    )

    state_provider = CodexCallerBoundProvider(provider) if require_codex_context else provider
    output_materializer = (
        OutputMaterializationService(
            authorization_provider=output_materializer_config.authorization_provider,
            compliance_service=compliance_service,
            config=output_materializer_config,
        )
        if (
            with_worker_tools
            and output_materializer_config is not None
            and compliance_service is not None
        )
        else None
    )
    registrar = ToolRegistrar(
        server,
        provider=provider,
        state_provider=state_provider,
        allowed_tools=allowed_tools,
        require_codex_context=require_codex_context,
        bound_role_for=_bound_role,
    )
    if with_worker_tools:
        register_output_tool(registrar, provider, output_materializer)
    else:
        registry_resource = resources.files("token_io_decoupling_core").joinpath(
            "_resources", "registry.json"
        )
        rules = (
            RuleLoader()
            if registry_resource.is_file()
            else RuleLoader(repository_root=Path(__file__).resolve().parents[3])
        )
        config = decisions_config or DecisionsRuntimeConfig()
        advisor = DecisionsAdvisor(rules, config, client_factory=decisions_client_factory)
        task_plans = task_plan_service if task_plan_service is not None else TaskPlanService()
        register_workflow_tools(
            registrar,
            task_plan_service=task_plans,
            serena_memory_service=serena_memory_service,
            compliance_service=compliance_service,
            rules=rules,
            advisor=advisor,
            decisions_config=decisions_config,
            provider=provider,
            embedded=embedded,
            require_codex_context=require_codex_context,
            binding_details=_binding_details,
        )
    discovered = [tool.name for tool in server._tool_manager.list_tools()]
    actual = set(discovered)
    if len(discovered) != len(actual) or actual != allowed_tools:
        raise ValueError(
            "MCP server inventory differs from its fixed manifest "
            f"(missing={sorted(allowed_tools - actual)!r}, "
            f"unexpected={sorted(actual - allowed_tools)!r})"
        )
    cast(Any, server)._output_materializer = output_materializer
    return server


def create_workflow_server(
    binding_provider: BindingProvider | None = None,
    *,
    require_bound: bool = False,
    require_codex_context: bool = False,
    decisions_config: DecisionsRuntimeConfig | None = None,
    decisions_client_factory: Callable[[str, str], object] | None = None,
    task_plan_service: TaskPlanService | None = None,
    serena_memory_service: SerenaMemoryReadService | None = None,
    compliance_service: CompliancePreflightService | None = None,
) -> MCPServer[Any]:
    """Create the fixed local workflow stdio server."""
    return _build_server(
        name=WORKFLOW_SERVER_NAME,
        allowed_tools=WORKFLOW_TOOLS,
        with_worker_tools=False,
        binding_provider=binding_provider,
        require_bound=require_bound,
        require_codex_context=require_codex_context,
        decisions_config=decisions_config,
        decisions_client_factory=decisions_client_factory,
        task_plan_service=task_plan_service,
        serena_memory_service=serena_memory_service,
        compliance_service=compliance_service,
    )


def create_tools_server(
    binding_provider: BindingProvider | None = None,
    *,
    require_bound: bool = False,
    require_codex_context: bool = False,
    compliance_service: CompliancePreflightService | None = None,
    output_materializer_config: OutputMaterializerConfig | None = None,
) -> MCPServer[Any]:
    """Create the fixed local worker tools stdio server."""
    return _build_server(
        name=TOOLS_SERVER_NAME,
        allowed_tools=TOOLS_SERVER_TOOLS,
        with_worker_tools=True,
        binding_provider=binding_provider,
        require_bound=require_bound,
        require_codex_context=require_codex_context,
        compliance_service=compliance_service,
        output_materializer_config=output_materializer_config,
    )
