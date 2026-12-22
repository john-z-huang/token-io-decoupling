"""Canonical Layer-01 paths for packaged standalone policy owners."""

OWNER_PATHS: dict[str, str] = {
    "child-role-selection": (
        "docs/skill/references/coding/layer-01-fundamental-concepts/delegation/child-role-selection.md"
    ),
    "task-assignment": (
        "docs/skill/references/coding/layer-01-fundamental-concepts/execution-planning/task-assignment.md"
    ),
    "output-token-routing": (
        "docs/skill/references/coding/layer-01-fundamental-concepts/execution-planning/output-token-routing.md"
    ),
    "session-role-ownership": (
        "docs/skill/references/coding/layer-01-fundamental-concepts/session-runtime/session-role-ownership.md"
    ),
    "decision-context-generation": (
        "docs/skill/references/coding/layer-01-fundamental-concepts/execution-planning/decision-context-generation.md"
    ),
}

DELEGATION_POLICY_OWNERS: tuple[str, ...] = (
    "child-role-selection",
    "task-assignment",
    "output-token-routing",
    "session-role-ownership",
    "decision-context-generation",
)
