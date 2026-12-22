"""Regression coverage for bounded maintained-Markdown discovery and scanners."""

from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))


def load_script(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / filename)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


discovery = load_script("markdown_discovery", "markdown_discovery.py")
validator = load_script("docs_validator", "check-docs.py")
layer_links = load_script("doc_layer_links_validator", "check-doc-layer-links.py")


class DocumentationIntegrityTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tempdir.name)
        for path in validator.REQUIRED_DOCS:
            self._write(path, "测试文档。\n")
        self._write(
            "docs/skills/token-io-decoupling/agents/openai.yaml",
            'short_description: "中文说明"\n',
        )
        self._write("AGENTS.md", "仓库文档统一使用简体中文。\n")
        self._write(
            "docs/skills/token-io-decoupling/SKILL.md",
            "---\nname: fixture\n---\n中文说明。\n",
        )
        self._write("examples/custom-env/pyvenv.cfg", "home = /usr/bin\n")
        self._write("examples/custom-env/Lib/noise.md", "generated\n")

    def tearDown(self) -> None:
        self.tempdir.cleanup()

    def _write(self, relative: str, content: str) -> Path:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def _run(self, module) -> tuple[int, str]:
        stdout, stderr = StringIO(), StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            result = module.main(self.root)
        return result, stdout.getvalue() + stderr.getvalue()

    def test_valid_authored_fixture_passes_both_scanners(self) -> None:
        self.assertEqual(self._run(validator)[0], 0)
        self.assertEqual(self._run(layer_links)[0], 0)

    def test_only_readme_and_agent_instructions_can_live_outside_docs(self) -> None:
        self._write("examples/README.md", "项目说明。")
        self.assertEqual(self._run(validator)[0], 0)
        self._write("examples/USAGE.md", "误放的指南。")
        result, output = self._run(validator)
        self.assertEqual(result, 1)
        self.assertIn("维护文档应位于 docs/ 目录: examples/USAGE.md", output)

    def test_required_document_missing_fails(self) -> None:
        (self.root / "docs/EXTERNAL_REFERENCES.md").unlink()
        result, output = self._run(validator)
        self.assertEqual(result, 1)
        self.assertIn("docs/EXTERNAL_REFERENCES.md", output)

    def test_rejects_language_variants_and_language_switches(self) -> None:
        for path, content in (
            ("docs/EXTERNAL_REFERENCES_zh_cn.md", "旧文档"),
            ("docs/zh-cn/index.md", "旧目录"),
            ("README.md", "English-only instructions."),
            ("README.md", "[English](README.md) | [简体中文](README.md)"),
            (
                "docs/skills/token-io-decoupling/agents/openai.yaml",
                'short_description: "English | 中文"',
            ),
        ):
            with self.subTest(path=path):
                target = self.root / path
                original = target.read_text() if target.is_file() else None
                self._write(path, content)
                result, output = self._run(validator)
                self.assertEqual(result, 1)
                self.assertIn(path, output)
                if original is None:
                    target.unlink()
                else:
                    target.write_text(original)

    def test_core_document_rejects_product_specific_general_rules(self) -> None:
        path = "docs/skills/token-io-decoupling/references/share/shared-protocols.md"
        self._write(path, "通用规范里夹带 Codex 指令。")
        result, output = self._run(validator)
        self.assertEqual(result, 1)
        self.assertIn(path, output)

    def test_links_to_missing_documents_are_rejected(self) -> None:
        self._write(
            "docs/skills/token-io-decoupling/SKILL.md",
            "[外部资料](../../EXTERNAL_REFERENCES_zh_cn.md)\n",
        )
        for module in (validator, layer_links):
            result, output = self._run(module)
            self.assertEqual(result, 1)
            self.assertIn("missing local target", output)

    def test_local_anchors_and_attachments(self) -> None:
        self._write(
            "docs/guide.md",
            "# 路线、模块\n\n[目录](#路线模块)\n",
        )
        self._write("docs/fixture.json", "{}")
        self._write(
            "README.md",
            "[指南](docs/guide.md#路线模块) [清单](docs/fixture.json)\n",
        )
        self.assertEqual(self._run(validator)[0], 0)
        self._write(
            "README.md", "~~~\n## 示例\n~~~\n[失效](#示例) [清单](docs/missing.json)\n"
        )
        status, output = self._run(validator)
        self.assertEqual(status, 1)
        self.assertIn("无效锚点 #示例", output)
        self.assertIn("无效本地目标 docs/missing.json", output)

    def test_bad_local_target_fails_layer_link_validation(self) -> None:
        self._write("docs/EXTERNAL_REFERENCES.md", "[missing](missing-owner.md)\n")
        result, output = self._run(layer_links)
        self.assertEqual(result, 1)
        self.assertIn("missing local target", output)

    def test_generated_and_operational_noise_is_pruned_but_skill_docs_remain(
        self,
    ) -> None:
        noise = [
            "examples/.venv/lib/python/site-examples/noise.md",
            "examples/.pytest_cache/noise.md",
            "examples/__pycache__/noise.md",
            "examples/dist/noise.md",
            "examples/custom-env/Lib/noise.md",
            ".serena/cache/noise.md",
            "vendor/package/noise.md",
        ]
        for path in noise:
            self._write(path, "sed: --: No such file or directory\n[bad](missing.md)\n")

        discovered = {
            path.relative_to(self.root).as_posix()
            for path in discovery.discover_markdown(self.root)
        }
        self.assertIn("docs/EXTERNAL_REFERENCES.md", discovered)
        for path in noise:
            self.assertNotIn(path, discovered)
        self.assertEqual(self._run(validator)[0], 0)
        self.assertEqual(self._run(layer_links)[0], 0)

    def test_directory_symlink_is_not_traversed(self) -> None:
        outside = Path(self.tempdir.name).parent / f"{self.root.name}-outside"
        outside.mkdir()
        (outside / "foreign.md").write_text("foreign\n", encoding="utf-8")
        link = self.root / "examples/linked-docs"
        link.parent.mkdir(parents=True, exist_ok=True)
        try:
            link.symlink_to(outside, target_is_directory=True)
        except OSError as exc:
            self.skipTest(f"directory symlinks are unavailable: {exc}")
        try:
            self.assertNotIn(
                link / "foreign.md", discovery.discover_markdown(self.root)
            )
        finally:
            link.unlink()
            (outside / "foreign.md").unlink()
            outside.rmdir()

    def test_markdown_file_symlink_is_not_scanned(self) -> None:
        outside = Path(self.tempdir.name).parent / f"{self.root.name}-outside.md"
        outside.write_text("outside root\n", encoding="utf-8")
        link = self.root / "examples/linked.md"
        link.parent.mkdir(parents=True, exist_ok=True)
        try:
            link.symlink_to(outside)
        except OSError as exc:
            outside.unlink()
            self.skipTest(f"file symlinks are unavailable: {exc}")
        try:
            self.assertNotIn(link, discovery.discover_markdown(self.root))
        finally:
            link.unlink()
            outside.unlink()


if __name__ == "__main__":
    unittest.main()
