"""在不包含仓库其余内容的目录中检查 Skill。"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/check-context-exchange.py"
SOURCE = ROOT / "docs/skills/token-io-decoupling"


class StandaloneSkillTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.skill = self.root / "token-io-decoupling-skill"
        shutil.copytree(SOURCE, self.skill, symlinks=True)
        self.entry = self.skill / "SKILL.md"

    def check(self, expected, fragment):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--skill", str(self.skill)],
            cwd=self.root,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        self.assertIn(fragment, result.stdout)

    def test_copy_needs_no_repository_or_session_files(self):
        self.check(0, "检查通过")

    def test_missing_entry(self):
        self.entry.unlink()
        self.check(1, "无法独立读取")

    def test_link_to_existing_repository_file_still_escapes_copy(self):
        outside = self.root / "README.md"
        outside.write_text("仓库说明")
        self.entry.write_text("[外部依赖](../README.md)")
        self.check(1, "独立目录无法访问")

    def test_encoded_parent_path_cannot_escape(self):
        self.entry.write_text("[越界](%2E%2E/README.md)")
        self.check(1, "独立目录无法访问")

    def test_missing_local_file(self):
        self.entry.write_text("[失效](references/missing.md)")
        self.check(1, "独立目录无法访问")

    def test_symlink_is_not_a_portable_reference(self):
        (self.skill / "linked.md").symlink_to(self.entry)
        self.check(1, "符号链接")

    def test_missing_handoff_instructions(self):
        next(self.skill.rglob("context-exchange-handoff.md")).unlink()
        self.check(1, "缺少交接指令")

    def test_navigation_cannot_replace_authorization_instructions(self):
        path = next(self.skill.rglob("context-exchange-workspace-boundary.md"))
        clause = "只有用户明确要求且已获授权时"
        body = path.read_text().replace(clause, "默认")
        path.write_text(body + "\n" + clause)
        self.check(1, "缺少交接要求")

    def test_memo_cannot_imply_external_access(self):
        path = next(self.skill.rglob("content-memo-dispatch.md"))
        path.write_text(path.read_text().replace("不授予外部读写权限", "允许写入"))
        self.check(1, "缺少交接要求")


if __name__ == "__main__":
    unittest.main()
