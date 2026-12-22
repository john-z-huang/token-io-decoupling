"""Validate Layer-04 route/module maps and their checklists."""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path
from urllib.parse import unquote

import workflow_module_contracts as contracts

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = "scripts/check-layer-04-workflow-maps.py"
MAP_HEADER = "## 工作流路线图"
LIST_HEADER = "## 有序模块清单"
ROUTE_LIST_HEADER = "## 路线顺序检查清单"
FENCE = re.compile(r"```mermaid\s*\n(.*?)\n```", re.DOTALL)
NODE = re.compile(r"^\s*([A-Z][A-Z0-9_]*)\s*[\[({]", re.MULTILINE)
EDGE = re.compile(
    r"^\s*([A-Z][A-Z0-9_]*)\s*(?:--\s*(.*?)\s*-->|-->)\s*([A-Z][A-Z0-9_]*)\s*$",
    re.MULTILINE,
)
STEP = re.compile(r"(?m)^(\d+)\.\s+\*\*([A-Z]+\d{2}) —")
LINK = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
FENCED_CODE = re.compile(r"```[^\n]*\n.*?\n```", re.DOTALL)
INLINE_CODE_SPAN = re.compile(r"(`+)(.*?)\1", re.DOTALL)


def linked_paths(text: str) -> set[str]:
    operational = INLINE_CODE_SPAN.sub("", FENCED_CODE.sub("", text))
    return {
        unquote(raw.split("#", 1)[0].split("?", 1)[0])
        for raw in LINK.findall(operational)
    }


def fail(errors: list[str], path: Path, message: str) -> None:
    errors.append(f"{path}: {message}")


def get_section(text: str, header: str) -> str | None:
    lines = text.splitlines()
    if lines.count(header) != 1:
        return None
    start = lines.index(header) + 1
    end = next(
        (i for i in range(start, len(lines)) if lines[i].startswith("## ")), len(lines)
    )
    return "\n".join(lines[start:end])


def parse_diagram(text: str, path: Path, errors: list[str]):
    section = get_section(text, MAP_HEADER)
    if section is None:
        fail(errors, path, f"expected exactly one {MAP_HEADER}")
        return {}, set(), {}, ""
    diagrams = FENCE.findall(section)
    if len(diagrams) != 1:
        fail(errors, path, "expected exactly one mermaid flowchart")
        return {}, set(), {}, ""
    raw = diagrams[0]
    declarations = NODE.findall(raw)
    if len(declarations) != len(set(declarations)):
        fail(errors, path, "duplicate map node ID")
    labels: dict[str, str] = {}
    for line in raw.splitlines():
        match = re.match(r"^\s*([A-Z][A-Z0-9_]*)\s*[\[({](.*?)[\])}]\s*$", line)
        if match:
            labels[match.group(1)] = match.group(2)
    edges = {(m.group(1), m.group(3)) for m in EDGE.finditer(raw)}
    for source, target in edges:
        if source not in declarations or target not in declarations:
            fail(errors, path, f"edge references undeclared node {source} -> {target}")
    return labels, edges, {node: set() for node in declarations}, raw


def graph_checks(
    path: Path,
    labels: dict[str, str],
    edges: set[tuple[str, str]],
    raw: str,
    start: str,
    errors: list[str],
    final_checkpoint: str | None = None,
    require_skip: bool = True,
) -> None:
    nodes = set(labels)
    if start not in nodes:
        fail(errors, path, f"missing map entry checkpoint {start}")
        return
    adjacency = {node: set() for node in nodes}
    for source, target in edges:
        adjacency.setdefault(source, set()).add(target)
    reached = set()
    pending = [start]
    while pending:
        node = pending.pop()
        if node in reached:
            continue
        reached.add(node)
        pending.extend(adjacency.get(node, set()) - reached)
    for node in sorted(nodes - reached):
        fail(errors, path, f"orphan/unreachable map node {node}")
    for node, label in labels.items():
        terminal_label = re.fullmatch(
            r"\s*(?:complete|blocked)\s*", label, re.IGNORECASE
        )
        terminal_id = node in {"BLOCK", "DONE"} or node.endswith(("_BLOCK", "_DONE"))
        if (terminal_label or terminal_id) and adjacency.get(node):
            fail(errors, path, f"terminal node {node} has outgoing edges")
    if not any(
        node == "BLOCK"
        or node.endswith("_BLOCK")
        or re.fullmatch(r"\s*blocked\s*", label, re.IGNORECASE)
        for node, label in labels.items()
    ):
        fail(errors, path, "map lacks explicit blocked result")
    complete_node = any(
        node == "DONE"
        or node.endswith("_DONE")
        or re.fullmatch(r"\s*complete\s*", label, re.IGNORECASE)
        for node, label in labels.items()
    ) or (final_checkpoint is not None and not adjacency.get(final_checkpoint))
    if not complete_node and final_checkpoint is None:
        fail(errors, path, "map lacks explicit complete result")
    if not any("needs_prerequisite" in label for label in labels.values()):
        fail(errors, path, "map lacks explicit needs_prerequisite return")
    if require_skip and not re.search(
        r"not_applicable|\bN/?A\b|不适用", raw, re.IGNORECASE
    ):
        fail(errors, path, "map lacks explicit conditional skip/not_applicable result")


def module_checkpoint_ids(text: str, path: Path, errors: list[str]) -> list[str]:
    title = LIST_HEADER
    section = get_section(text, title)
    if section is None:
        fail(errors, path, f"expected exactly one {title}")
        return []
    matches = list(STEP.finditer(section))
    numbers = [int(m.group(1)) for m in matches]
    if numbers != list(range(1, len(matches) + 1)):
        fail(errors, path, "module checklist numbering is not contiguous from 1")
    ids = [m.group(2) for m in matches]
    if len(ids) != len(set(ids)):
        fail(errors, path, "duplicate checklist checkpoint ID")
    return ids


def graph_fingerprint(labels: dict[str, str], raw: str) -> str:
    declared = [
        (match.group(1), labels.get(match.group(1), "")) for match in NODE.finditer(raw)
    ]
    edges = [
        (match.group(1), match.group(2) or "", match.group(3))
        for match in EDGE.finditer(raw)
    ]
    payload = "\n".join(
        [f"N {node} {label}" for node, label in sorted(declared)]
        + [f"E {source} {label} {target}" for source, label, target in sorted(edges)]
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def check_module(root: Path, module: str, errors: list[str]):
    path = root / contracts.MODULES_DIR / f"{module}.md"
    if not path.is_file():
        errors.append(f"missing module map/checklist: {path}")
        return None
    text = path.read_text(encoding="utf-8")
    ids = module_checkpoint_ids(text, path, errors)
    labels, edges, _, raw = parse_diagram(text, path, errors)
    prefix = contracts.MODULE_PREFIXES[module]
    expected_ids = list(contracts.MODULE_CHECKPOINTS[module])
    if ids != expected_ids:
        fail(
            errors,
            path,
            f"module checklist must use the fixed ordered checkpoints {expected_ids}",
        )
    if len(ids) != len(set(ids)):
        fail(errors, path, "checkpoint IDs are not unique")
    for checkpoint in ids:
        if checkpoint not in labels:
            fail(errors, path, f"checklist checkpoint missing from map: {checkpoint}")
    for source, target in contracts.MODULE_REQUIRED_EDGES[module]:
        if (source, target) not in edges:
            fail(
                errors,
                path,
                f"required module safety edge is missing: {source} -> {target}",
            )
    for node, fragment in contracts.MODULE_REQUIRED_LABEL_FRAGMENTS.get(
        module, {}
    ).items():
        if fragment not in labels.get(node, ""):
            fail(errors, path, f"{node} is missing required safety label: {fragment}")
    for (source, target), fragment in contracts.MODULE_REQUIRED_EDGE_LABELS.get(
        module, {}
    ).items():
        edge_label = next(
            (
                match.group(2) or ""
                for match in EDGE.finditer(raw)
                if (match.group(1), match.group(3)) == (source, target)
            ),
            None,
        )
        if edge_label is None or (fragment and fragment not in edge_label):
            fail(
                errors,
                path,
                f"required safety edge label is missing or weakened: {source} -> {target} ({fragment})",
            )
    for checkpoint in labels:
        if (
            checkpoint.startswith(prefix)
            and re.fullmatch(prefix + r"\d{2}", checkpoint)
            and checkpoint not in ids
        ):
            fail(errors, path, f"map checkpoint is absent from checklist: {checkpoint}")
    graph_checks(
        path,
        labels,
        edges,
        raw,
        ids[0] if ids else "",
        errors,
        final_checkpoint=ids[-1] if ids else None,
    )
    if graph_fingerprint(labels, raw) != contracts.MODULE_GRAPH_SHA256[module]:
        fail(
            errors,
            path,
            "map nodes, critical labels, and directed branch edges differ from the fixed module contract",
        )
    for fragment in contracts.MODULE_SEMANTIC_FRAGMENTS.get(module, ()):
        if fragment not in text:
            fail(errors, path, f"module lost required semantic contract: {fragment}")
    if ids and not re.search(
        r"complete|完成", get_section(text, LIST_HEADER) or "", re.IGNORECASE
    ):
        fail(errors, path, "final module checkpoint must define its completion result")
    # All modules resolve their own entry prerequisites first; all results must return, skip, complete, or block.
    step_section = get_section(text, LIST_HEADER) or ""
    if not re.search(
        r"module-entry-resolution|模块入口解析", step_section, re.IGNORECASE
    ):
        fail(
            errors, path, "numbered entry step does not consume module-entry-resolution"
        )
    if "needs_prerequisite" not in raw:
        fail(errors, path, "map has no needs_prerequisite node")
    return ids, labels, edges, raw, text


def check_route(root: Path, route: str, errors: list[str]):
    path = root / contracts.ROUTES_DIR / f"{route}.md"
    if not path.is_file():
        errors.append(f"missing route map/checklist: {path}")
        return None
    text = path.read_text(encoding="utf-8")
    title = ROUTE_LIST_HEADER
    checklist = get_section(text, title)
    if checklist is None:
        fail(errors, path, f"expected exactly one {title}")
        checklist = ""
    matches = list(STEP.finditer(checklist))
    prefix = contracts.TOP_PREFIXES[route]
    expected_ids = [f"{prefix}{i:02d}" for i in range(1, 8)]
    ids = [m.group(2) for m in matches]
    if [int(m.group(1)) for m in matches] != list(range(1, 8)) or ids != expected_ids:
        fail(
            errors,
            path,
            f"route checklist must have exactly ordered checkpoints {expected_ids}",
        )
    expected_modules = contracts.ROUTE_MODULES[route]
    for i, match in enumerate(matches[: len(expected_modules)]):
        step_text = checklist[
            match.start() : matches[i + 1].start()
            if i + 1 < len(matches)
            else len(checklist)
        ]
        target = f"modules/{expected_modules[i]}.md"
        if target not in linked_paths(step_text):
            fail(errors, path, f"{expected_ids[i]} must call its exact module {target}")
    labels, edges, _, raw = parse_diagram(text, path, errors)
    for checkpoint in expected_ids:
        if checkpoint not in labels:
            fail(errors, path, f"route checkpoint missing from map: {checkpoint}")
    forbidden = "DE" if route == "coding-single-agent" else None
    if forbidden and re.search(
        r"\bDE\d{2}\b|Child Creation|Child Dispatch|Worker Memo|子代理创建|子代理派发",
        raw,
    ):
        fail(errors, path, "Single-Agent route map contains delegated-execution branch")
    graph_checks(path, labels, edges, raw, expected_ids[0], errors, require_skip=False)
    allowed = {(expected_ids[i], expected_ids[i + 1]) for i in range(6)}
    allowed.update(
        {
            (expected_ids[4], expected_ids[4]),
            (expected_ids[5], expected_ids[4]),
            (expected_ids[6], "DONE"),
            ("NEEDS", "RESUME"),
            ("NEEDS", "BLOCK"),
            ("RESUME", "BLOCK"),
            ("ROUTE_ENTRY", "RESUME"),
            ("ROUTE_ENTRY", "BLOCK"),
            (expected_ids[1], "ROUTE_ENTRY"),
            (expected_ids[2], "ROUTE_ENTRY"),
        }
    )
    allowed.update(
        (f"{prefix}{i:02d}", target)
        for i in range(1, 8)
        for target in ("NEEDS", "BLOCK")
    )
    allowed.update(("RESUME", checkpoint) for checkpoint in expected_ids)
    for edge in edges - allowed:
        fail(
            errors,
            path,
            f"unexpected route edge {edge[0]} -> {edge[1]}; possible gate bypass",
        )
    for edge in allowed - edges:
        # These main-chain/continuation edges are required; outcome edges are conditional but still required.
        if edge[0] in expected_ids or edge in {
            ("NEEDS", "RESUME"),
            ("NEEDS", "BLOCK"),
            ("RESUME", "BLOCK"),
            ("ROUTE_ENTRY", "RESUME"),
            ("ROUTE_ENTRY", "BLOCK"),
        }:
            fail(errors, path, f"required route edge {edge[0]} -> {edge[1]} is missing")
    if not re.search(
        r"ROUTE_ENTRY\s+--\s+[^\n]*恢复原挂起调用位置[^\n]*-->\s+RESUME", raw
    ):
        fail(errors, path, "Route Entry must return to the original suspended caller")
    for checkpoint in expected_ids:
        guard = "记录目标为"
        if not re.search(
            rf"RESUME\s+--\s+[^\n]*{re.escape(guard)}[^\n]*{checkpoint}[^\n]*-->\s+{checkpoint}",
            raw,
            re.IGNORECASE,
        ):
            fail(
                errors,
                path,
                f"RESUME must have guarded recorded-target return for {checkpoint}",
            )
    if not re.search(
        r"RESUME\s+--\s+[^\n]*(?:记录缺失|冲突)[^\n]*-->\s+BLOCK", raw, re.IGNORECASE
    ):
        fail(errors, path, "missing/conflicting continuation record must block")
    return labels, edges


def check_route_overview(root: Path, errors: list[str]) -> None:
    path = root / contracts.ROUTES_DIR / "README.md"
    if not path.is_file():
        fail(errors, path, "缺少路线与模块首页")
        return

    # 比对首页两列和路线清单共用的定义，避免链接有效却指向另一模式的模块。
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("|"):
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            if len(cells) >= 3 and linked_paths(cells[2]):
                rows.append(cells)
    for route, modules in contracts.ROUTE_MODULES.items():
        prefix = contracts.TOP_PREFIXES[route]
        column = 0 if prefix == "SM" else 1
        actual = [
            (row[column], linked_paths(row[2])) for row in rows if row[column] != "—"
        ]
        expected = [
            (f"{prefix}{step:02d}", {f"modules/{module}.md"})
            for step, module in enumerate(modules, 1)
        ]
        if actual != expected:
            fail(errors, path, f"{prefix} 步骤编号、顺序或模块链接与 {route}.md 不一致")


def check_repository(root: Path) -> list[str]:
    errors: list[str] = []
    check_route_overview(root, errors)
    for route in contracts.ROUTE_MODULES:
        check_route(root, route, errors)
    for module in contracts.MODULES:
        check_module(root, module, errors)
    path = root / "AGENTS.md"
    if not path.is_file() or SCRIPT not in path.read_text(encoding="utf-8"):
        errors.append(f"{path}: missing map validator rule/command")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    errors = check_repository(args.root.resolve())
    if errors:
        print("Layer-04 workflow map validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print(
        "Layer-04 workflow map validation passed (seven-checkpoint routes and eight module maps)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
