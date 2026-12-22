"""Independent literal mutation tests and repository integration for route/module maps."""

from __future__ import annotations

import importlib.util
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/check-layer-04-workflow-maps.py"
sys.path.insert(0, str(SCRIPT.parent))
SPEC = importlib.util.spec_from_file_location("workflow_map_validator", SCRIPT)
assert SPEC and SPEC.loader
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)
REPO = SCRIPT.parents[1]
ROUTES = REPO / "docs/skills/token-io-decoupling/references/coding/layer-04-workflows"


class WorkflowRoutesAndModulesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        shutil.copytree(ROUTES, self.root / ROUTES.relative_to(REPO))
        shutil.copy2(REPO / "AGENTS.md", self.root / "AGENTS.md")

    def tearDown(self):
        self.tmp.cleanup()

    def read(self, rel):
        return (self.root / rel).read_text(encoding="utf-8")

    def mutate(self, rel, old, new):
        path = self.root / rel
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    def assert_rejected(self):
        self.assertTrue(validator.check_repository(self.root))

    def insert_map_edge(self, rel, edge):
        path = self.root / rel
        text = path.read_text(encoding="utf-8")
        map_start = text.index("```mermaid")
        closing_fence = text.index("```", map_start + len("```mermaid"))
        path.write_text(
            text[:closing_fence] + f"    {edge}\n" + text[closing_fence:],
            encoding="utf-8",
        )

    def test_real_repository_routes_and_all_eight_module_maps_pass(self):
        self.assertEqual(validator.check_repository(REPO), [])

    def test_overview_cannot_swap_execution_modules_between_modes(self):
        path = self.root / ROUTES.relative_to(REPO) / "README.md"
        original = path.read_text(encoding="utf-8")
        single = "modules/single-execution.md"
        delegated = "modules/delegated-execution.md"
        swapped = (
            original.replace(single, "{swap}")
            .replace(delegated, single)
            .replace("{swap}", delegated)
        )
        self.assertNotEqual(original, swapped)
        path.write_text(swapped, encoding="utf-8")
        errors = validator.check_repository(self.root)
        for prefix in ("SM", "MM"):
            self.assertTrue(any(f"{prefix} 步骤编号" in error for error in errors))

    def test_complete_single_and_multi_route_order_is_required(self):
        self.mutate(
            "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/coding-single-agent.md",
            "2. **SM02 — Session 就绪。",
            "2. **SM03 — Session 就绪。",
        )
        self.assert_rejected()

    def test_extra_route_checkpoint_is_reported_without_index_error(self):
        self.mutate(
            "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/coding-single-agent.md",
            "7. **SM07 — 交付与验收。",
            "7. **SM07 — 交付与验收。\n8. **SM08 — Unexpected checkpoint.",
        )
        errors = validator.check_repository(self.root)
        self.assertTrue(any("exactly ordered checkpoints" in error for error in errors))
        self.assertFalse(any("IndexError" in error for error in errors))

    def test_route_must_call_exact_module_at_its_step(self):
        self.mutate(
            "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/coding-single-agent.md",
            "modules/single-execution.md",
            "modules/delegated-execution.md",
        )
        self.assert_rejected()

    def test_single_agent_cannot_gain_delegated_execution_checkpoint(self):
        self.mutate(
            "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/coding-single-agent.md",
            'SM04["SM04 Single-Agent 执行；核实改动和当前状态"]',
            'DE04["DE04 delegated execution"]',
        )
        self.assert_rejected()

    def test_route_shortcut_around_verification_is_rejected(self):
        self.mutate(
            "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/coding-single-agent.md",
            "SM04 -- 当前实施结果与初步证据 --> SM05",
            "SM04 -- 当前实施结果与初步证据 --> SM07",
        )
        self.assert_rejected()

    def test_route_entry_returns_to_recorded_caller_not_first_module(self):
        self.mutate(
            "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/coding-single-agent.md",
            "恢复原挂起调用位置 --> RESUME",
            "恢复原挂起调用位置 --> SM01",
        )
        self.assert_rejected()

    def test_resume_requires_guarded_recorded_target_and_conflict_block(self):
        self.mutate(
            "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/coding-multi-agent.md",
            "记录目标为 MM07",
            "any caller may select MM07",
        )
        self.assert_rejected()

    def test_module_checkpoint_must_exist_in_both_map_and_numbered_list(self):
        self.mutate(
            "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/modules/documentation.md",
            'DOC04["DOC04 分类写后影响并推进受影响 epoch"]',
            'DOC99["DOC99 分类写后影响并推进受影响 epoch"]',
        )
        self.assert_rejected()

    def test_module_map_cannot_have_unreachable_orphan(self):
        self.mutate(
            "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/modules/work-definition.md",
            'WD03["WD03 解决当前会话计划"]',
            'WD03["WD03 解决当前会话计划"]\n    ORPHAN["orphan"]',
        )
        self.assert_rejected()

    def test_fixed_module_contract_rejects_deleted_control_coverage_edge(self):
        self.mutate(
            "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/modules/single-execution.md",
            "Continue仍覆盖该Slice；边界与epoch当前 --> D_REROUTE",
            "Continue仍覆盖该Slice；边界与epoch当前 --> SE05",
        )
        self.assert_rejected()

    def test_project_note_verification_paths_cannot_skip_impact_or_continue_on_failure(
        self,
    ):
        required = "owner 要求存储内容核验"
        passed = "匹配的核验凭据或内容比较通过"
        failed = "必需核验失败、不可用或结果不明"
        rel = "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/modules/documentation.md"
        path = self.root / rel
        original = path.read_text(encoding="utf-8")
        mutations = (
            ("DOC_MEM_VERIFY_NA --> DOC04", "DOC_MEM_VERIFY_NA --> DOC05"),
            (
                f"DOC_MEM_VERIFY -- {passed} --> DOC04",
                f"DOC_MEM_VERIFY -- {passed} --> DOC05",
            ),
            (
                f"DOC_MEM_VERIFY -- {failed} --> DOC_NEEDS_MEM",
                f"DOC_MEM_VERIFY -- {failed} --> DOC04",
            ),
            (
                f"D_MEMORY_VERIFY -- {required} --> DOC_MEM_VERIFY",
                f"D_MEMORY_VERIFY -- {required} --> DOC_MEM_VERIFY_NA",
            ),
        )
        for old, new in mutations:
            with self.subTest(edge=old):
                path.write_text(original, encoding="utf-8")
                self.mutate(rel, old, new)
                self.assert_rejected()
        path.write_text(original, encoding="utf-8")

    def test_missing_task_evidence_cannot_continue_execution(self):
        for module, checkpoint, block in (
            ("single-execution", "SE02", "SE_BLOCK"),
            ("delegated-execution", "DE04", "DE_BLOCK"),
        ):
            label = "任务依据缺失或必要核验失败"
            with self.subTest(module=module):
                rel = f"docs/skills/token-io-decoupling/references/coding/layer-04-workflows/modules/{module}.md"
                path = self.root / rel
                original = path.read_text(encoding="utf-8")
                self.mutate(
                    rel,
                    f"{checkpoint} -- {label} --> {block}",
                    f"{checkpoint} -- {label} --> D_GATE",
                )
                self.assert_rejected()
                path.write_text(original, encoding="utf-8")

    def test_plan_default_cannot_revert_to_optional_planning_intent(self):
        rel = "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/modules/work-definition.md"
        self.mutate(rel, "请求且授权外部记录？", "存在规划意图？")
        self.assert_rejected()

    def test_external_record_cannot_skip_authorization_conflict(self):
        rel = "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/modules/work-definition.md"
        self.mutate(
            rel,
            "D_PLAN -- 外部记录要求与授权冲突 --> WD_BLOCK",
            "D_PLAN -- 外部记录要求与授权冲突 --> WD_PLAN_NA",
        )
        self.assert_rejected()

    def test_completed_plan_cannot_skip_final_update_before_archive(self):
        self.mutate(
            "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/modules/delivery-acceptance.md",
            "DA04 保留计划全文；追加最终证据；核实授权范围和归档结果",
            "DA04 Archive matching plan and read back",
        )
        self.assert_rejected()

    def test_completion_cannot_replace_history_with_summary(self):
        self.mutate(
            "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/modules/delivery-acceptance.md",
            "最终摘要不能替换累积记录",
            "最终摘要允许替换累积记录",
        )
        self.assert_rejected()

    def test_archive_requires_identical_content_not_just_final_status(self):
        self.mutate(
            "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/modules/delivery-acceptance.md",
            "归档与已核验的原记录一致",
            "活动状态已完成",
        )
        self.assert_rejected()

    def test_archive_map_cannot_weaken_preservation(self):
        rel = "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/modules/delivery-acceptance.md"
        self.mutate(rel, "内容保留通过；归档与原记录一致", "归档包含摘要")
        self.assert_rejected()

    def test_missing_required_plan_cannot_take_archive_exception(self):
        self.mutate(
            "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/modules/delivery-acceptance.md",
            "D_PLAN -- 必需记录缺失或不可访问 --> DA_NEEDS_PLAN",
            "D_PLAN -- 必需记录缺失或不可访问 --> DA_PLAN_NA",
        )
        self.assert_rejected()

    def test_archive_exception_requires_no_request(self):
        self.mutate(
            "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/modules/delivery-acceptance.md",
            "D_PLAN -- 未请求归档 --> DA_PLAN_NA",
            "D_PLAN -- no active plan --> DA_PLAN_NA",
        )
        self.assert_rejected()

    def test_fixed_module_contract_rejects_archive_before_all_criteria_edge(self):
        self.mutate(
            "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/modules/delivery-acceptance.md",
            "DA03 -- 所有 criteria 已映射且适用项在当前 epoch 均通过 --> D_PLAN",
            "DA02 -- exact target and staged/committed fingerprint match; effect result confirmed --> D_PLAN",
        )
        self.assert_rejected()

    def test_fixed_module_contract_rejects_weakened_control_coverage_label(self):
        self.mutate(
            "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/modules/single-execution.md",
            "先前 Continue 是否仍覆盖该有界 Slice",
            "prior Continue may cover this bounded Slice",
        )
        self.assert_rejected()

    def test_repository_scope_map_labels_are_required_in_the_graph(self):
        cases = (
            (
                "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/modules/work-definition.md",
                "核验项目与写入范围",
                "核验存储范围",
            ),
            (
                "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/modules/delivery-acceptance.md",
                "核实授权范围和归档结果",
                "跳过授权核验",
            ),
        )
        for rel, old, new in cases:
            with self.subTest(path=rel):
                original = self.read(rel)
                self.mutate(rel, old, new)
                errors = validator.check_repository(self.root)
                self.assertTrue(
                    any(
                        "is missing required safety label" in error for error in errors
                    ),
                    errors,
                )
                (self.root / rel).write_text(original, encoding="utf-8")

    def test_repository_scope_semantics_are_required_with_unchanged_maps(self):
        cases = (
            (
                "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/modules/work-definition.md",
                "仅在用户要求且授权时，核对项目身份、目标和写入范围",
                "selected storage scope and paired active/archive namespaces",
            ),
            (
                "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/modules/delivery-acceptance.md",
                "核对用户授权、项目和目标范围",
                "same verified workspace storage scope",
            ),
        )
        for rel, old, new in cases:
            with self.subTest(path=rel):
                original = self.read(rel)
                self.mutate(rel, old, new)
                errors = validator.check_repository(self.root)
                self.assertTrue(
                    any(
                        "module lost required semantic contract" in error
                        for error in errors
                    ),
                    errors,
                )
                (self.root / rel).write_text(original, encoding="utf-8")

    def test_auxiliary_bootstrap_must_resume_original_task_at_de01(self):
        self.mutate(
            "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/modules/delegated-execution.md",
            "辅助任务完成后返回 DE01",
            "after the auxiliary task completes, continue to DE02",
        )
        self.assert_rejected()

    def test_amend_requires_current_contract_decision_and_context_before_continue(self):
        self.mutate(
            "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/modules/single-execution.md",
            "Contract/Decision及所需Context已当前 --> SE05",
            "scope is ready --> SE05",
        )
        errors = validator.check_repository(self.root)
        self.assertTrue(any("SE_NEEDS_AMEND -> SE05" in error for error in errors))

    def test_module_graph_must_preserve_documentation_checks(self):
        self.mutate(
            "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/modules/documentation.md",
            "DOC05 -- 适用检查通过；未受影响维度有依据 --> DOC06",
            "DOC05 --> DOC_BLOCK",
        )
        self.assert_rejected()

    def test_entry_map_must_keep_needs_and_block_outcomes(self):
        self.mutate(
            "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/modules/entry-readiness.md",
            "ER00 --> D_ENTRY",
            "ER00 --> ER01",
        )
        self.assert_rejected()

    def test_control_and_auxiliary_bootstrap_contracts_remain_distinct(self):
        single = (ROUTES / "modules/single-execution.md").read_text(encoding="utf-8")
        delegated = (ROUTES / "modules/delegated-execution.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("下一 Slice", single)
        self.assertIn("返回 DE01", delegated)
        self.assertIn("单独授权并评估原任务", delegated)
        self.assertIn("write_content_memo: true` 或 `false", delegated)
        self.assertIn("立即进入 DE07，让子代理继续执行", delegated)
        self.assertIn("从 DE07 的结果收集/审阅子步骤恢复", delegated)
        self.assertIn("收集结果期间不得重新派发或重复写入", delegated)
        self.assertNotIn(
            "子代理结果待处理时，返回 `needs_prerequisite` 并从 DE07 重新开始",
            delegated,
        )

    def test_project_note_confirmation_and_conditional_verification_precede_impact(
        self,
    ):
        path = ROUTES / "modules/documentation.md"
        errors = []
        _, edges, _, _ = validator.parse_diagram(
            path.read_text(encoding="utf-8"), path, errors
        )
        self.assertEqual([], errors)
        self.assertNotIn(("DOC03", "DOC04"), edges)
        for edge in (
            ("DOC03", "D_MEMORY_VERIFY"),
            ("D_MEMORY_VERIFY", "DOC_MEM_VERIFY_NA"),
            ("DOC_MEM_VERIFY_NA", "DOC04"),
            ("D_MEMORY_VERIFY", "DOC_MEM_VERIFY"),
            ("DOC_MEM_VERIFY", "DOC04"),
            ("DOC_MEM_VERIFY", "DOC_NEEDS_MEM"),
        ):
            self.assertIn(edge, edges)
        da = (ROUTES / "modules/delivery-acceptance.md").read_text(encoding="utf-8")
        self.assertIn(
            "DA03 -- 所有 criteria 已映射且适用项在当前 epoch 均通过 --> D_PLAN", da
        )
        self.assertIn("DA04 -- 内容保留、更新、归档或读回失败 --> DA_BLOCK", da)

    def test_route_change_return_and_effect_epoch_rules_are_explicit(self):
        for name in ("coding-single-agent.md", "coding-multi-agent.md"):
            text = (ROUTES / name).read_text(encoding="utf-8")
            self.assertIn("恢复原挂起调用位置", text)
            self.assertIn("epoch/effect 复核通过", text)
            self.assertIn("调用方记录缺失或冲突", text)

    def test_work_definition_cannot_skip_decision_review(self):
        rel = "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/modules/work-definition.md"
        original = self.read(rel)
        self.insert_map_edge(rel, "WD01 --> WD03")
        errors = validator.check_repository(self.root)
        self.assertTrue(
            any(
                "map nodes, critical labels, and directed branch edges differ" in error
                for error in errors
            ),
            errors,
        )
        (self.root / rel).write_text(original, encoding="utf-8")

    def test_file_edits_require_version_check_and_result_review(self):
        cases = (
            ("single-execution", "SE_OUTPUT_PREP --> SE_OUTPUT_APPLY"),
            ("single-execution", "SE_OUTPUT_APPLY --> SE04"),
            ("delegated-execution", "DE_OUTPUT_PREP --> DE_OUTPUT_APPLY"),
            ("delegated-execution", "DE_OUTPUT_APPLY --> D_RESULT"),
        )
        for module, shortcut in cases:
            rel = f"docs/skills/token-io-decoupling/references/coding/layer-04-workflows/modules/{module}.md"
            original = self.read(rel)
            self.insert_map_edge(rel, shortcut)
            errors = validator.check_repository(self.root)
            with self.subTest(module=module, shortcut=shortcut):
                self.assertTrue(
                    any(
                        "map nodes, critical labels, and directed branch edges differ"
                        in error
                        for error in errors
                    ),
                    errors,
                )
            (self.root / rel).write_text(original, encoding="utf-8")

    def test_selected_documentation_preflight_missing_candidate_cannot_be_not_applicable(
        self,
    ):
        rel = "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/modules/documentation.md"
        original = self.read(rel)
        self.insert_map_edge(
            rel,
            "D_PREFLIGHT -- selected candidate or baseline missing --> DOC_PREFLIGHT_NA",
        )
        errors = validator.check_repository(self.root)
        self.assertTrue(
            any(
                "map nodes, critical labels, and directed branch edges differ" in error
                for error in errors
            ),
            errors,
        )
        (self.root / rel).write_text(original, encoding="utf-8")

    def test_delegated_pending_result_resumes_review_without_replaying_output(self):
        mutations = (
            (
                "DE06 -- 派发已确认；子代理执行期间进入 --> DE07",
                "DE06 -- 派发已确认；子代理执行期间进入 --> DE_NEEDS_PENDING",
            ),
            (
                "DE_NEEDS_PENDING -- 收到实际结果；复用已有证据，不重复写入 --> DE_RESULT_REVIEW",
                "DE_NEEDS_PENDING -- 收到实际结果；复用已有证据，不重复写入 --> DE_OUTPUT_PREP",
            ),
            (
                "DE_NEEDS_PENDING -- 收到实际结果；复用已有证据，不重复写入 --> DE_RESULT_REVIEW",
                "DE_NEEDS_PENDING -- 收到实际结果；复用已有证据，不重复写入 --> DE_OUTPUT_APPLY",
            ),
            (
                "DE_NEEDS_PENDING -- 收到实际结果；复用已有证据，不重复写入 --> DE_RESULT_REVIEW",
                "DE_NEEDS_PENDING -- 收到实际结果；复用已有证据，不重复写入 --> DE07",
            ),
        )
        rel = "docs/skills/token-io-decoupling/references/coding/layer-04-workflows/modules/delegated-execution.md"
        for old, new in mutations:
            original = self.read(rel)
            self.mutate(rel, old, new)
            errors = validator.check_repository(self.root)
            with self.subTest(changed_edge=new):
                self.assertTrue(
                    any(
                        "required module safety edge is missing" in error
                        or "map nodes, critical labels, and directed branch edges differ"
                        in error
                        for error in errors
                    ),
                    errors,
                )
            (self.root / rel).write_text(original, encoding="utf-8")

        original = self.read(rel)
        self.insert_map_edge(rel, "DE_RESULT_REVIEW --> DE_OUTPUT_APPLY")
        errors = validator.check_repository(self.root)
        with self.subTest(changed_edge="DE_RESULT_REVIEW --> DE_OUTPUT_APPLY"):
            self.assertTrue(
                any(
                    "map nodes, critical labels, and directed branch edges differ"
                    in error
                    for error in errors
                ),
                errors,
            )
        (self.root / rel).write_text(original, encoding="utf-8")


if __name__ == "__main__":
    unittest.main()
