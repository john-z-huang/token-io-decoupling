import importlib.util
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/check-layer-navigation.py"
sys.path.insert(0, str(SCRIPT.parent))
SPEC = importlib.util.spec_from_file_location("layer_navigation", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)
SECTIONS_SCRIPT = SCRIPT.with_name("check-layer-01-sections.py")
SECTIONS_SPEC = importlib.util.spec_from_file_location(
    "layer_01_sections", SECTIONS_SCRIPT
)
SECTIONS = importlib.util.module_from_spec(SECTIONS_SPEC)
assert SECTIONS_SPEC and SECTIONS_SPEC.loader
SECTIONS_SPEC.loader.exec_module(SECTIONS)


class SkillNavigationTests(unittest.TestCase):
    def test_layer_01_checker_imports_without_scripts_path_or_cached_rules(self):
        isolated_check = textwrap.dedent(
            """\
            import importlib.util
            import sys
            from pathlib import Path

            script = Path(sys.argv[1]).resolve()
            scripts_dir = str(script.parent)
            assert scripts_dir not in sys.path

            spec = importlib.util.spec_from_file_location(
                "isolated_layer_01_sections", script
            )
            assert spec and spec.loader
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            assert callable(module.check_document)
            assert callable(module.main)
            assert module.top_level_sections("## 通用规范") == [(1, "通用规范", 0)]
            assert scripts_dir not in sys.path
            """
        )
        result = subprocess.run(
            [sys.executable, "-I", "-c", isolated_check, str(SECTIONS_SCRIPT)],
            cwd=Path(__file__).resolve().parents[1],
            capture_output=True,
            text=True,
            check=False,
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr or result.stdout)

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.coding = self.root / MODULE.CODING
        self.base = self.root / SECTIONS.LAYER_01
        self.routes = self.coding / "layer-04-workflows"
        for layer in MODULE.LAYERS:
            base = self.coding / layer
            base.mkdir(parents=True)
            (base / "root-owner.md").write_text("根目录文档", encoding="utf-8")
            self.write_readme(base, "root-owner.md")
        deep = self.base / "category/nested"
        deep.mkdir(parents=True)
        (deep / "deep-owner.md").write_text("嵌套文档", encoding="utf-8")
        self.write_readme(self.base, "root-owner.md", "category/README.md")
        self.write_readme(deep.parent, "nested/README.md")
        self.write_readme(deep, "deep-owner.md")
        modules = self.routes / "modules"
        modules.mkdir()
        (modules / "execution.md").write_text("执行模块", encoding="utf-8")
        self.write_readme(self.routes, "root-owner.md", "modules/execution.md")

    @staticmethod
    def write_readme(directory: Path, *targets: str) -> None:
        links = "".join(f"- [文档]({target})\n" for target in targets)
        (directory / "README.md").write_text("# 目录\n\n" + links, encoding="utf-8")

    def test_readmes_cover_nested_owners_and_direct_module_links(self):
        self.assertEqual(MODULE.validate(self.root), [])

    def test_layer_01_section_discovery_reaches_nested_owners(self):
        discovered = SECTIONS.discover_owner_documents(self.base)
        self.assertIn(self.base / "root-owner.md", discovered)
        self.assertIn(self.base / "category/nested/deep-owner.md", discovered)
        self.assertFalse(any(path.name == "README.md" for path in discovered))

    def test_missing_layer_and_nested_readmes_are_reported(self):
        nested = self.base / "category/nested/README.md"
        layer = self.coding / "layer-03-workflow-checkpoints/README.md"
        nested.unlink()
        layer.unlink()
        errors = MODULE.validate(self.root)
        for path in (nested, layer):
            self.assertIn(f"缺少目录首页 {path.relative_to(self.root)}", errors)

    def test_readme_must_link_to_child_and_direct_document(self):
        self.write_readme(self.base, "category/nested/deep-owner.md")
        errors = MODULE.validate(self.root)
        for path in ("root-owner.md", "category/README.md"):
            self.assertTrue(any("缺少链接" in e and e.endswith(path) for e in errors))

    def test_routes_must_link_to_each_module(self):
        self.write_readme(self.routes, "root-owner.md")
        errors = MODULE.validate(self.root)
        self.assertTrue(
            any("缺少链接" in e and e.endswith("modules/execution.md") for e in errors)
        )

    def test_readme_cannot_link_to_itself(self):
        self.write_readme(
            self.base, "root-owner.md", "category/README.md", "./README.md"
        )
        self.assertTrue(any("链接到自身" in e for e in MODULE.validate(self.root)))

    def test_labels_and_relative_paths_can_vary(self):
        readme = self.base / "README.md"
        readme.write_text(
            "[根文档](./root-owner.md)\n[分类](category/README.md)\n", encoding="utf-8"
        )
        self.assertEqual(MODULE.validate(self.root), [])

    def test_separate_index_is_rejected(self):
        (self.base / "INDEX.md").write_text("# 旧索引", encoding="utf-8")
        self.assertTrue(any("合并到" in e for e in MODULE.validate(self.root)))

    def test_repeated_navigation_target_is_rejected(self):
        self.write_readme(
            self.base, "root-owner.md", "category/README.md", "./root-owner.md#标题"
        )
        self.assertTrue(any("重复链接" in e for e in MODULE.validate(self.root)))

    def test_plain_paths_and_code_examples_do_not_count_as_links(self):
        readme = self.base / "category/nested/README.md"
        readme.write_text(
            "deep-owner.md\n`[文档](deep-owner.md)`\n```md\n[文档](deep-owner.md)\n```\n",
            encoding="utf-8",
        )
        self.assertTrue(
            any(
                "缺少链接" in e and e.endswith("deep-owner.md")
                for e in MODULE.validate(self.root)
            )
        )


if __name__ == "__main__":
    unittest.main()
