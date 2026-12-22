"""维护 Skill 文档的标题、链接层级和中文规范。"""

from __future__ import annotations

import posixpath
import re
from collections.abc import Iterable, Mapping
from pathlib import PurePosixPath

SKILL_ROOT = "docs/skills/token-io-decoupling"
CODING_ROOT = f"{SKILL_ROOT}/references/coding"
LAYER01_ROOT = f"{CODING_ROOT}/layer-01-fundamental-concepts"
CORE_DOCS = (
    f"{SKILL_ROOT}/references/share/shared-protocols.md",
    f"{LAYER01_ROOT}/session-runtime/session-model.md",
    f"{LAYER01_ROOT}/execution-control/execution-control.md",
    f"{LAYER01_ROOT}/context-exchange/context-exchange.md",
)
REQUIRED_DOCS = (
    "README.md",
    "AGENTS.md",
    "docs/EXTERNAL_REFERENCES.md",
    f"{SKILL_ROOT}/SKILL.md",
    f"{SKILL_ROOT}/references/workflows/coding.md",
    *CORE_DOCS,
)

LAYER01_HEADINGS = (
    "通用规范",
    "Codex CLI / ChatGPT Desktop 特别优化指令",
    "Claude Code CLI / Claude Desktop 特别优化指令",
)
LAYER01_NAVIGATION = "相关概念"
_HEADING_RE = re.compile(r"^## (.+?)\s*$")
_FENCE_RE = re.compile(r"^( {0,3})(`{3,}|~{3,})(.*)$")

_LINK_RE = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
_INLINE_CODE_RE = re.compile(r"(`+)(.*?)\1")


def _advance_fence(
    line: str, fence_char: str = "", fence_width: int = 0
) -> tuple[str, int]:
    """Update a CommonMark fenced-code state from one line."""
    match = _FENCE_RE.match(line.rstrip("\r\n"))
    if match is None:
        return fence_char, fence_width
    marker = match.group(2)
    info = match.group(3)
    char = marker[0]
    width = len(marker)
    if fence_char:
        if char == fence_char and width >= fence_width and not info.strip(" \t"):
            return "", 0
        return fence_char, fence_width
    if char == "`" and "`" in info:
        return "", 0
    return char, width


_MODULES = (
    "entry-readiness",
    "session-readiness",
    "work-definition",
    "single-execution",
    "delegated-execution",
    "verification-repair",
    "documentation",
    "delivery-acceptance",
)
_ROUTE_MODULES = {
    "coding-single-agent": (
        "entry-readiness",
        "session-readiness",
        "work-definition",
        "single-execution",
        "verification-repair",
        "documentation",
        "delivery-acceptance",
    ),
    "coding-multi-agent": (
        "entry-readiness",
        "session-readiness",
        "work-definition",
        "delegated-execution",
        "verification-repair",
        "documentation",
        "delivery-acceptance",
    ),
}


def path_layer(path: PurePosixPath) -> str:
    parts = path.parts
    if path.is_relative_to(SKILL_ROOT):
        parts = path.relative_to(SKILL_ROOT).parts
    if parts[:3] == ("references", "coding", "layer-01-fundamental-concepts"):
        return "layer-01"
    if parts[:3] == ("references", "coding", "layer-02-workflow-concepts"):
        return "layer-02"
    if parts[:3] == ("references", "coding", "layer-03-workflow-checkpoints"):
        return "layer-03"
    if parts[:3] == ("references", "coding", "layer-04-workflows"):
        return (
            "layer-04-module"
            if len(parts) > 3 and parts[3] == "modules"
            else "layer-04-route"
        )
    if parts[:2] == ("references", "share"):
        return "shared-protocols"
    if parts == ("references", "workflows", "coding.md"):
        return "coding-selector"
    if parts and parts[0] == "references":
        return "references"
    return "entry"


def is_navigation_document(path: PurePosixPath) -> bool:
    return path.name == "README.md"


def allowed_link(
    source: str,
    target: str,
    is_navigation: bool,
    source_path: PurePosixPath | None = None,
    target_path: PurePosixPath | None = None,
) -> bool:
    same_layer_navigation = is_navigation and source == target
    if source in {"references", "layer-01"}:
        return same_layer_navigation or target == "layer-01"
    if source == "layer-02":
        return same_layer_navigation or target in {"references", "layer-01"}
    if source == "layer-03":
        return same_layer_navigation or target in {
            "shared-protocols",
            "layer-01",
            "layer-02",
        }
    if source == "layer-04-route":
        route_root = PurePosixPath(CODING_ROOT) / "layer-04-workflows"
        module_root = route_root / "modules"
        canonical_modules = {module_root / f"{module}.md" for module in _MODULES}
        if is_navigation and target == "layer-04-module" and target_path is not None:
            return (
                target_path.parent == module_root and target_path in canonical_modules
            )
        if same_layer_navigation or target in {
            "shared-protocols",
            "layer-01",
            "layer-02",
            "layer-03",
        }:
            return True
        if target != "layer-04-module" or source_path is None or target_path is None:
            return False
        return (
            source_path.parent == route_root
            and target_path in canonical_modules
            and target_path.stem in _ROUTE_MODULES.get(source_path.stem, ())
        )
    if source in {"layer-04-module", "layer-04"}:
        return same_layer_navigation or target in {
            "shared-protocols",
            "layer-01",
            "layer-02",
            "layer-03",
        }
    if source == "coding-selector":
        return is_navigation or target in {
            "layer-01",
            "layer-02",
            "layer-03",
            "layer-04",
            "layer-04-route",
            "layer-04-module",
        }
    return True


def normalize_markdown_target(source: PurePosixPath, raw: str) -> str | None:
    target = raw.split("#", 1)[0].split("?", 1)[0]
    if (
        not target
        or "://" in target
        or target.startswith(("mailto:", "{{"))
        or not target.endswith(".md")
    ):
        return None
    if target.startswith("/") or "\\" in target or "\x00" in target:
        return ""
    normalized = posixpath.normpath(posixpath.join(source.parent.as_posix(), target))
    if normalized in {".", ".."} or normalized.startswith(("../", "/")):
        return ""
    return normalized if len(normalized) <= 512 else ""


def links_in_markdown(content: str) -> Iterable[tuple[int, str, str]]:
    fence_char = ""
    fence_width = 0
    for line_number, line in enumerate(content.splitlines(), 1):
        previous = fence_char
        fence_char, fence_width = _advance_fence(line, fence_char, fence_width)
        if previous or fence_char:
            continue
        for label, raw_target in _LINK_RE.findall(_INLINE_CODE_RE.sub("", line)):
            yield line_number, label, raw_target


def document_link_issues(documents: Mapping[str, str]) -> list[str]:
    """CLI-compatible messages for the full repository Markdown link validator."""
    present_paths = set(documents)
    issues: list[str] = []
    for path, content in sorted(documents.items()):
        source = PurePosixPath(path)
        source_layer = path_layer(source)
        for line_number, _, raw_target in links_in_markdown(content):
            target_text = raw_target.split("#", 1)[0].split("?", 1)[0]
            if (
                not target_text
                or "://" in target_text
                or target_text.startswith(("mailto:", "{{"))
                or not target_text.endswith(".md")
            ):
                continue
            target = normalize_markdown_target(source, raw_target)
            if target == "":
                issues.append(
                    f"target escapes repository: {path}:{line_number} -> {target_text}"
                )
                continue
            assert target is not None
            if target not in present_paths:
                issues.append(f"missing local target: {path}:{line_number} -> {target}")
                continue
            target_path = PurePosixPath(target)
            target_layer = path_layer(target_path)
            is_navigation = is_navigation_document(source)
            if not allowed_link(
                source_layer, target_layer, is_navigation, source, target_path
            ):
                issues.append(
                    f"layer violation: {path}:{line_number} ({source_layer}) -> "
                    f"{target} ({target_layer})"
                )
    return issues


def chinese_document_issue(path: str, content: str) -> str | None:
    """检查中文正文与旧语言路径。"""
    if path.endswith("_zh_cn.md") or path.startswith("docs/zh-cn/"):
        return "请使用无语言后缀的标准文档路径"
    if not re.search(r"[\u4e00-\u9fff]", content):
        return "缺少简体中文正文"
    for _, label, target in links_in_markdown(content):
        if label.strip().casefold() in {"english", "简体中文"}:
            return "请移除语言切换链接"
        linked = normalize_markdown_target(PurePosixPath(path), target)
        if linked and (
            linked.endswith("_zh_cn.md") or linked.startswith("docs/zh-cn/")
        ):
            return "链接仍指向旧语言路径"
    return None


def top_level_sections(content: str) -> list[tuple[int, str, int]]:
    """Return line number, heading text, and content offset outside fenced code."""
    sections: list[tuple[int, str, int]] = []
    fence_char = ""
    fence_width = 0
    offset = 0
    for number, line in enumerate(content.splitlines(keepends=True), 1):
        previous_fence_char = fence_char
        fence_char, fence_width = _advance_fence(line, fence_char, fence_width)
        if previous_fence_char or fence_char:
            offset += len(line)
            continue
        if match := _HEADING_RE.match(line.rstrip("\r\n")):
            sections.append((number, match.group(1), offset))
        offset += len(line)
    return sections


def layer01_section_issues(path: str, content: str) -> list[str]:
    relative = path
    expected = LAYER01_HEADINGS
    sections = top_level_sections(content)
    errors: list[str] = []
    for heading in expected:
        occurrences = [
            (line, offset) for line, found, offset in sections if found == heading
        ]
        if not occurrences:
            errors.append(f"{relative}: 缺少必需标题 `## {heading}`")
        elif len(occurrences) > 1:
            lines = ", ".join(str(line) for line, _ in occurrences)
            errors.append(f"{relative}: 标题 `## {heading}` 重复出现于第 {lines} 行")
    positions = [
        next((i for i, (_, found, _) in enumerate(sections) if found == heading), None)
        for heading in expected
    ]
    known_positions = [position for position in positions if position is not None]
    if len(known_positions) == len(positions) and known_positions != sorted(
        known_positions
    ):
        errors.append(
            f"{relative}: 三个必需标题顺序错误；应为通用规范 → Codex → Claude Code"
        )
    allowed = {*expected, LAYER01_NAVIGATION}
    for line, heading, _offset in sections:
        if heading not in allowed:
            errors.append(
                f"{relative}:{line}: 非模块二级标题 `## {heading}`；概念子主题应使用 `###`"
            )
    for heading in expected:
        match = next(
            (
                (index, offset)
                for index, (_, found, offset) in enumerate(sections)
                if found == heading
            ),
            None,
        )
        if match is None:
            continue
        index, offset = match
        line_end = content.find("\n", offset)
        start = line_end + 1 if line_end >= 0 else len(content)
        end = sections[index + 1][2] if index + 1 < len(sections) else len(content)
        if not content[start:end].strip():
            errors.append(
                f"{relative}:{sections[index][0]}: 模块 `## {heading}` 为空；"
                "无特别优化时也须明确写明没有"
            )
    navigation = next(
        (
            index
            for index, (_, heading, _) in enumerate(sections)
            if heading == LAYER01_NAVIGATION
        ),
        None,
    )
    if (
        navigation is not None
        and positions[-1] is not None
        and navigation < positions[-1]
    ):
        errors.append(f"{relative}: 导航章节必须位于三个内容模块之后")
    return errors
