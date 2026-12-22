"""检查简体中文文档入口、链接和核心规范。"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote

import document_rules
from markdown_discovery import discover_markdown

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_DOCS = document_rules.REQUIRED_DOCS
SKILL = "docs/skills/token-io-decoupling"
PRODUCT_SPECIFIC_PATTERNS = {
    "Luna": re.compile(r"\bLuna\b", re.IGNORECASE),
    "concrete GPT model": re.compile(r"\bgpt-[a-z0-9_.-]+", re.IGNORECASE),
    "Codex": re.compile(r"\bCodex\b", re.IGNORECASE),
    "OpenAI": re.compile(r"\bOpenAI\b", re.IGNORECASE),
    "Claude": re.compile(r"\bClaude(?:\s+Code)?\b", re.IGNORECASE),
    "Anthropic": re.compile(r"\bAnthropic\b", re.IGNORECASE),
    "Sonnet": re.compile(r"\bSonnet\b", re.IGNORECASE),
    "Opus": re.compile(r"\bOpus\b", re.IGNORECASE),
    "Codex home path": re.compile(r"~/.codex(?:/|\b)", re.IGNORECASE),
    "Claude home path": re.compile(r"~/.claude(?:/|\b)", re.IGNORECASE),
    "reasoning_effort parameter": re.compile(r"\breasoning_effort\b", re.IGNORECASE),
}


def heading_ids(content: str) -> set[str]:
    """解析正文中的标题，忽略围栏示例，按出现顺序区分重名标题。"""
    headings: set[str] = set()
    fence = ""
    width = 0
    for line in content.splitlines():
        previous = fence
        fence, width = document_rules._advance_fence(line, fence, width)
        if previous or fence:
            continue
        match = re.match(r"^ {0,3}#{1,6}\s+(.+?)\s*$", line)
        if not match:
            continue
        base = re.sub(r"[^\w -]", "", match[1].lower()).replace(" ", "-")
        name = base
        index = 0
        while name in headings:
            index += 1
            name = f"{base}-{index}"
        headings.add(name)
    return headings


def local_reference_issues(root: Path, documents: dict[str, str]) -> list[str]:
    """文件级 Markdown 检查由共享内核负责，这里补充锚点和其他本地附件。"""
    errors: list[str] = []
    anchors: dict[str, set[str]] = {}
    root = root.resolve()
    for path, content in documents.items():
        for line, _, raw in document_rules.links_in_markdown(content):
            if "://" in raw or raw.startswith(("mailto:", "{{")):
                continue
            base, _, fragment = raw.partition("#")
            base = unquote(base.partition("?")[0])
            if base.endswith(".md") and not fragment:
                continue
            source = root / path
            target = (source.parent / base).resolve() if base else source
            if not target.is_relative_to(root) or not target.exists():
                errors.append(f"{path}:{line}: 无效本地目标 {raw}")
                continue
            relative = target.relative_to(root).as_posix()
            if fragment and relative in documents:
                if relative not in anchors:
                    anchors[relative] = heading_ids(documents[relative])
                if unquote(fragment) not in anchors[relative]:
                    errors.append(f"{path}:{line}: 无效锚点 {raw}")
    return errors


def main(root: Path | None = None) -> int:
    root = Path(root or ROOT).absolute()
    errors: list[str] = []
    documents = {
        path.relative_to(root).as_posix(): path.read_text(encoding="utf-8")
        for path in discover_markdown(root)
    }
    for path in REQUIRED_DOCS:
        if path not in documents:
            errors.append(f"缺少必要文档: {path}")
    for path, content in documents.items():
        if not path.startswith("docs/") and Path(path).name not in {
            "AGENTS.md",
            "README.md",
        }:
            errors.append(f"维护文档应位于 docs/ 目录: {path}")
        issue = document_rules.chinese_document_issue(path, content)
        if issue:
            errors.append(f"{path}: {issue}")
        if "sed: --: No such file or directory" in content:
            errors.append(f"文档中残留命令错误: {path}")
    errors.extend(document_rules.document_link_issues(documents))
    errors.extend(local_reference_issues(root, documents))

    for path in document_rules.CORE_DOCS:
        # 厂商章节有专属规则，只有开头和通用规范需要保持中立。
        general = documents.get(path, "").split("\n## Codex CLI / ChatGPT Desktop ", 1)[
            0
        ]
        for label, pattern in PRODUCT_SPECIFIC_PATTERNS.items():
            if pattern.search(general):
                errors.append(f"通用规范中出现产品专属词 {label}: {path}")

    skill = documents.get(f"{SKILL}/SKILL.md", "")
    if not skill.startswith("---\n") or "\n---\n" not in skill[4:]:
        errors.append(f"{SKILL}/SKILL.md 缺少完整的 YAML 前言")

    metadata = root / SKILL / "agents/openai.yaml"
    if (
        not metadata.is_file()
        or metadata.is_symlink()
        or not metadata.resolve().is_relative_to(root.resolve())
    ):
        errors.append(f"无法读取 {SKILL}/agents/openai.yaml")
    else:
        description = re.search(
            r"""^\s*short_description:\s*(["'])(.+)\1\s*$""",
            metadata.read_text(encoding="utf-8"),
            re.MULTILINE,
        )
        if (
            not description
            or not re.search(r"[\u4e00-\u9fff]", description[2])
            or " | " in description[2]
        ):
            errors.append(
                f"{SKILL}/agents/openai.yaml 的 short_description 应仅使用简体中文"
            )

    if errors:
        print("中文文档检查失败", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print("中文文档检查通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
