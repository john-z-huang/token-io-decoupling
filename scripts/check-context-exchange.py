"""检查会话交接指令和独立复制后的 Skill 引用。"""

from __future__ import annotations

import argparse
from pathlib import Path
from urllib.parse import unquote, urlsplit

from document_rules import SKILL_ROOT, links_in_markdown

EXCHANGE = Path("references/coding/layer-01-fundamental-concepts/context-exchange")
# 检查实际执行段，不把导航和示例里的文字当成操作要求。
REQUIREMENTS = {
    "context-exchange.md": ("来源不明或过期时先补证", "默认用当前会话"),
    "context-exchange-workspace-boundary.md": (
        "不要求共享存储",
        "只有用户明确要求且已获授权时",
        "不得包含凭据",
    ),
    "context-exchange-handoff.md": (
        "先核对自己的授权",
        "暂停受影响的工作",
        "交接本身不要求写入外部记录",
    ),
    "content-memo-dispatch.md": (
        "write_content_memo: true",
        "不授予外部读写权限",
    ),
    "content-memo.md": ("不改变任务授权",),
    "content-memo-lifecycle.md": ("按最新证据更新并随消息返回",),
}


def validate(skill: Path) -> list[str]:
    errors = []
    if skill.is_symlink() or not (skill / "SKILL.md").is_file():
        return [f"无法独立读取 Skill 入口 {skill}"]
    root = skill.resolve()
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            errors.append(f"Skill 目录不应依赖符号链接 {path.relative_to(root)}")
            continue
        if not path.is_file() or path.suffix != ".md":
            continue
        text = path.read_text(encoding="utf-8")
        for number, _, link in links_in_markdown(text):
            url = urlsplit(link)
            if url.scheme in {"https", "http", "mailto"}:
                continue
            relative = Path(unquote(url.path))
            target = (path.parent / relative).resolve()
            if (
                url.netloc
                or url.scheme
                or relative.is_absolute()
                or not target.is_relative_to(root)
                or not target.exists()
            ):
                errors.append(
                    f"{path.relative_to(root)}:{number} 独立目录无法访问 {link}"
                )
    for filename, clauses in REQUIREMENTS.items():
        path = root / EXCHANGE / filename
        if not path.is_file() or not path.resolve().is_relative_to(root):
            errors.append(f"缺少交接指令 {filename}")
            continue
        section = (
            path.read_text(encoding="utf-8")
            .partition("## 通用规范")[2]
            .partition("\n## ")[0]
        )
        for clause in clauses:
            if clause not in section:
                errors.append(f"{filename} 缺少交接要求 {clause}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--skill", type=Path, default=Path(__file__).resolve().parents[1] / SKILL_ROOT
    )
    errors = validate(parser.parse_args().skill)
    if errors:
        print("\n".join(errors))
        return 1
    print("会话交接和 Skill 独立目录检查通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
