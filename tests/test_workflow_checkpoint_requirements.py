"""Independent integration and mutation regressions for module-local L3 consumption."""

from __future__ import annotations

import importlib.util
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/check-workflow-checkpoints.py"
sys.path.insert(0, str(SCRIPT.parent))
SPEC = importlib.util.spec_from_file_location("workflow_checkpoints", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
ROOT = SCRIPT.parents[1]


class WorkflowCheckpointRequirementsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        for rel in (
            "docs/skills/token-io-decoupling/references/coding/layer-03-workflow-checkpoints",
            "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/modules",
            "docs/skills/token-io-decoupling/references/workflows",
        ):
            shutil.copytree(ROOT / rel, self.root / rel)
        self.original = (MODULE.ROOT, MODULE.L3, MODULE.MODULES)
        MODULE.ROOT = self.root
        MODULE.L3 = (
            self.root
            / "docs/skills/token-io-decoupling/references/coding/layer-03-workflow-checkpoints"
        )
        MODULE.MODULES = (
            self.root
            / "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/modules"
        )

    def tearDown(self):
        MODULE.ROOT, MODULE.L3, MODULE.MODULES = self.original
        self.tmp.cleanup()

    def test_repository_has_real_consumption_for_all_l3_owners(self):
        self.assertEqual(MODULE.main(), 0)

    def test_navigation_must_limit_reading_to_applicable_branches(self):
        path = MODULE.L3 / "workflow-navigation-selection.md"
        original = path.read_text(encoding="utf-8")
        self.assertIn("只加载适用分支", original)
        path.write_text(
            original.replace("只加载适用分支", "读取全部分支", 1), encoding="utf-8"
        )
        self.assertEqual(MODULE.main(), 1)

    def test_link_only_in_related_concepts_does_not_count(self):
        path = MODULE.MODULES / "documentation.md"
        text = path.read_text(encoding="utf-8")
        target = "[Documentation Impact](../../layer-03-workflow-checkpoints/documentation-impact.md)"
        text = text.replace(target, "", 1)
        text += f"\n## 相关概念\n\n{target}\n"
        path.write_text(text, encoding="utf-8")
        self.assertEqual(MODULE.main(), 1)

    def test_wrong_directory_does_not_count(self):
        path = MODULE.MODULES / "documentation.md"
        text = path.read_text(encoding="utf-8").replace(
            "../../layer-03-workflow-checkpoints/documentation-impact.md",
            "../../layer-02-workflow-concepts/documentation-impact.md",
            1,
        )
        path.write_text(text, encoding="utf-8")
        self.assertEqual(MODULE.main(), 1)

    def test_missing_module_entry_resolution_consumer_fails(self):
        path = MODULE.MODULES / "entry-readiness.md"
        path.write_text(
            path.read_text(encoding="utf-8").replace(
                "../../layer-03-workflow-checkpoints/module-entry-resolution",
                "../../disabled/module-entry-resolution",
            )
        )
        self.assertEqual(MODULE.main(), 1)

    def test_unconsumed_owner_fails_even_if_owner_exists(self):
        path = MODULE.MODULES / "documentation.md"
        path.write_text(
            path.read_text(encoding="utf-8").replace(
                "../../layer-03-workflow-checkpoints/documentation-impact.md",
                "../../other/documentation-impact.md",
                1,
            )
        )
        self.assertEqual(MODULE.main(), 1)

    def test_decision_review_at_wrong_local_checkpoint_does_not_count(self):
        path = MODULE.MODULES / "work-definition.md"
        text = path.read_text(encoding="utf-8")
        link = "[决策复核](../../layer-03-workflow-checkpoints/decision-review.md)"
        text = text.replace(link, "", 1)
        text = text.replace(
            "**WD01 — 建立有界当前 Context。",
            "**WD01 — 建立有界当前 Context。 " + link,
            1,
        )
        path.write_text(text, encoding="utf-8")
        self.assertEqual(MODULE.main(), 1)

    def test_related_links_cannot_replace_required_checkpoint_evidence(self):
        for slug, target in (
            (
                "session-state-resolution",
                "../layer-01-fundamental-concepts/session-runtime/session-model.md",
            ),
            (
                "repair-disposition",
                "../layer-02-workflow-concepts/verification-and-repair/repair.md",
            ),
        ):
            with self.subTest(checkpoint=slug):
                path = MODULE.L3 / f"{slug}.md"
                original = path.read_text(encoding="utf-8")
                body, marker, related = original.partition("\n## 相关概念")
                self.assertIn(target, body)
                path.write_text(
                    body.replace(target, "other.md")
                    + marker
                    + related
                    + f"\n- [仅作导航]({target})\n",
                    encoding="utf-8",
                )
                self.assertEqual(MODULE.main(), 1)
                path.write_text(original, encoding="utf-8")

    def test_execution_steps_must_link_to_file_change_review(self):
        target = "../../layer-01-fundamental-concepts/execution-planning/file-change-review.md"
        for module in ("single-execution", "delegated-execution"):
            with self.subTest(module=module):
                path = MODULE.MODULES / f"{module}.md"
                original = path.read_text(encoding="utf-8")
                self.assertIn(target, original)
                path.write_text(
                    original.replace(target, "file-change-review.md", 1),
                    encoding="utf-8",
                )
                self.assertEqual(MODULE.main(), 1)
                path.write_text(original, encoding="utf-8")

    def test_git_reference_must_be_in_delivery_step(self):
        path = MODULE.MODULES / "delivery-acceptance.md"
        original = path.read_text(encoding="utf-8")
        target = "../../layer-02-workflow-concepts/completion-and-effects/git.md"
        self.assertIn(target, original)
        text = original.replace(target, "git.md", 1)
        text = text.replace("**DA03 —", f"**DA03 — [版本控制]({target})", 1)
        path.write_text(text, encoding="utf-8")
        self.assertEqual(MODULE.main(), 1)

    def test_empty_required_layer_three_section_fails(self):
        path = MODULE.L3 / "route-entry.md"
        text = path.read_text(encoding="utf-8").replace(
            "## 触发与输入\n\n", "## 触发与输入\n\n## 决策与结果\n\n", 1
        )
        path.write_text(text, encoding="utf-8")
        self.assertEqual(MODULE.main(), 1)

    def test_route_entry_requires_real_selector_link_in_entry_step(self):
        path = (
            self.root / "docs/skills/token-io-decoupling/references/workflows/coding.md"
        )
        text = path.read_text(encoding="utf-8").replace(
            "[路线入口](../coding/layer-03-workflow-checkpoints/route-entry.md)",
            "路线入口",
            1,
        )
        path.write_text(text, encoding="utf-8")
        self.assertEqual(MODULE.main(), 1)

    def test_inline_code_owner_link_does_not_count_as_consumption(self):
        path = MODULE.MODULES / "documentation.md"
        text = path.read_text(encoding="utf-8")
        link = "[Documentation Impact](../../layer-03-workflow-checkpoints/documentation-impact.md)"
        self.assertIn(link, text)
        text = text.replace(link, f"`{link}`", 1)
        path.write_text(text, encoding="utf-8")
        self.assertEqual(MODULE.main(), 1)

    def test_inline_code_route_entry_link_does_not_count(self):
        path = (
            self.root / "docs/skills/token-io-decoupling/references/workflows/coding.md"
        )
        text = path.read_text(encoding="utf-8")
        link = "[路线入口](../coding/layer-03-workflow-checkpoints/route-entry.md)"
        self.assertIn(link, text)
        text = text.replace(link, f"``{link}``", 1)
        path.write_text(text, encoding="utf-8")
        self.assertEqual(MODULE.main(), 1)

    def test_audit_defaults_without_prompt_or_timer_are_required(self):
        path = MODULE.L3 / "session-audit-resolution.md"
        path.write_text(
            path.read_text(encoding="utf-8").replace(
                "立即应用缺省值", "等待用户回复", 1
            )
        )
        self.assertEqual(MODULE.main(), 1)

    def test_context_source_hash_and_freshness_semantics_are_required(self):
        path = MODULE.L3 / "context-source-selection.md"
        path.write_text(path.read_text(encoding="utf-8").replace("Hash", "摘要", 1))
        self.assertEqual(MODULE.main(), 1)

    def test_owner_safety_clause_in_related_section_or_fence_does_not_count(self):
        path = MODULE.L3 / "context-source-selection.md"
        original = path.read_text(encoding="utf-8")
        operation = "先核对当前会话中的任务记录"
        self.assertIn(operation, original)
        related = original.replace(operation, "略过核对", 1) + f"\n- {operation}\n"
        fenced = original.replace(operation, "略过核对", 1)
        related_marker = "\n## 相关概念"
        self.assertIn(related_marker, fenced)
        fenced = fenced.replace(
            related_marker, f"\n```text\n{operation}\n```\n{related_marker}", 1
        )
        for relocated, text in (("相关概念", related), ("fenced code", fenced)):
            with self.subTest(relocated=relocated):
                path.write_text(text, encoding="utf-8")
                self.assertEqual(MODULE.main(), 1)

    def test_session_canonical_authority_and_readback_safety_is_required(self):
        path = MODULE.L3 / "session-state-resolution.md"
        text = path.read_text(encoding="utf-8").replace("不授予授权", "授予授权", 1)
        path.write_text(text, encoding="utf-8")
        self.assertEqual(MODULE.main(), 1)

    def test_missing_context_evidence_blocks_dependent_work(self):
        path = MODULE.L3 / "context-source-selection.md"
        original = path.read_text(encoding="utf-8")
        self.assertIn("证据不足就暂停依赖工作", original)
        text = original.replace("证据不足就暂停依赖工作", "缺失证据也继续", 1)
        path.write_text(text, encoding="utf-8")
        self.assertEqual(MODULE.main(), 1)

    def test_planning_requires_conditional_verification_and_phase_updates(self):
        path = MODULE.L3 / "planning-output-selection.md"
        original = path.read_text(encoding="utf-8")
        for clause in (
            "确认写入结果，并按要求核验内容",
            "普通进度汇报本身不触发计划写入",
            "须在该动作前记录并分析",
            "请求的写入或核验失败时阻塞依赖工作",
        ):
            with self.subTest(clause=clause):
                self.assertIn(clause, original)
                path.write_text(
                    original.replace(clause, "省略核验", 1), encoding="utf-8"
                )
                self.assertEqual(MODULE.main(), 1)

    def test_bounded_evidence_cannot_replace_required_complete_checks(self):
        path = MODULE.L3 / "planning-output-selection.md"
        original = path.read_text(encoding="utf-8")
        clause = "不能替代要求的完整内容检查"
        self.assertIn(clause, original)
        path.write_text(original.replace(clause, "可跳过核验", 1), encoding="utf-8")
        self.assertEqual(MODULE.main(), 1)

    def test_role_reservation_must_not_release_slice_or_create_child(self):
        path = MODULE.L3 / "role-reservation.md"
        text = path.read_text(encoding="utf-8").replace("不释放 Slice", "释放 Slice", 1)
        path.write_text(text, encoding="utf-8")
        self.assertEqual(MODULE.main(), 1)

    def test_repair_handoff_and_epoch_reverification_require_current_fingerprint(self):
        path = MODULE.L3 / "repair-disposition.md"
        text = path.read_text(encoding="utf-8").replace("新指纹", "旧指纹", 1)
        path.write_text(text, encoding="utf-8")
        self.assertEqual(MODULE.main(), 1)

    def test_documentation_impact_must_preserve_before_after_epochs(self):
        path = MODULE.L3 / "documentation-impact.md"
        text = path.read_text(encoding="utf-8").replace("变更前后指纹", "变更后指纹", 1)
        path.write_text(text, encoding="utf-8")
        self.assertEqual(MODULE.main(), 1)


if __name__ == "__main__":
    unittest.main()
