"""检查 Coding 四层目录的 README 是否完整列出分类、正文、路线和模块。"""

from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path, PurePosixPath

from document_rules import (
    CODING_ROOT,
    links_in_markdown,
    normalize_markdown_target,
)

LAYERS = (
    "layer-01-fundamental-concepts",
    "layer-02-workflow-concepts",
    "layer-03-workflow-checkpoints",
    "layer-04-workflows",
)
CODING = PurePosixPath(CODING_ROOT)


def _check_navigation(directory: Path, root: Path, errors: list[str]) -> None:
    readme = directory / "README.md"
    source = PurePosixPath(readme.relative_to(root))
    if not readme.is_file():
        errors.append(f"缺少目录首页 {source}")
        return

    targets = Counter(
        target
        for _, _, raw in links_in_markdown(readme.read_text(encoding="utf-8"))
        if (target := normalize_markdown_target(source, raw))
    )
    if source.as_posix() in targets:
        errors.append(f"{source} 链接到自身")

    expected = []
    for path in sorted(directory.iterdir()):
        if path.is_symlink() or path == readme:
            continue
        if path.is_file() and path.suffix == ".md":
            if path.name == "INDEX.md":
                errors.append(f"请将 {path.relative_to(root)} 合并到 {source}")
            else:
                expected.append(path)
        elif path.is_dir() and any(path.rglob("*.md")):
            if path == root / CODING / "layer-04-workflows/modules":
                # 第四层首页并列展示完整路线和可独立使用的模块。
                expected.extend(sorted(path.glob("*.md")))
            else:
                expected.append(path / "README.md")
                _check_navigation(path, root, errors)

    for path in expected:
        target = path.relative_to(root).as_posix()
        if targets[target] == 0:
            errors.append(f"{source} 缺少链接 {target}")
        elif targets[target] > 1:
            errors.append(f"{source} 重复链接 {target}")


def validate(root: Path) -> list[str]:
    errors: list[str] = []
    for layer in LAYERS:
        _check_navigation(root / CODING / layer, root, errors)
    return errors


def main() -> int:
    errors = validate(Path(__file__).resolve().parents[1])
    if errors:
        print("分层文档导航检查失败", file=sys.stderr)
        print("\n".join(f"- {error}" for error in errors), file=sys.stderr)
        return 1
    print("四层文档导航检查通过。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
