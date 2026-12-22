"""Shared immutable contract for Coding's Layer-04 route/module structure."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = Path("docs/skills/token-io-decoupling")
CODING_DIR = SKILL_DIR / "references/coding"
CHECKPOINTS_DIR = CODING_DIR / "layer-03-workflow-checkpoints"
ROUTES_DIR = CODING_DIR / "layer-04-workflows"
MODULES_DIR = ROUTES_DIR / "modules"
MODULES = (
    "entry-readiness",
    "session-readiness",
    "work-definition",
    "single-execution",
    "delegated-execution",
    "verification-repair",
    "documentation",
    "delivery-acceptance",
)
ROUTE_MODULES = {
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
MODULE_PREFIXES = {
    "entry-readiness": "ER",
    "session-readiness": "SR",
    "work-definition": "WD",
    "single-execution": "SE",
    "delegated-execution": "DE",
    "verification-repair": "VR",
    "documentation": "DOC",
    "delivery-acceptance": "DA",
}
# 检查点序列与流程图摘要分别约束现行路线的顺序、节点和分支。
MODULE_CHECKPOINTS = {
    "entry-readiness": ("ER00", "ER01", "ER02", "ER03"),
    "session-readiness": ("SR00", "SR01", "SR02", "SR03", "SR04"),
    "work-definition": ("WD00", "WD01", "WD02", "WD03"),
    "single-execution": ("SE00", "SE01", "SE02", "SE03", "SE04", "SE05", "SE06"),
    "delegated-execution": (
        "DE00",
        "DE01",
        "DE02",
        "DE03",
        "DE04",
        "DE05",
        "DE06",
        "DE07",
        "DE08",
        "DE09",
    ),
    "verification-repair": ("VR00", "VR01", "VR02", "VR03", "VR04", "VR05", "VR06"),
    "documentation": ("DOC00", "DOC01", "DOC02", "DOC03", "DOC04", "DOC05", "DOC06"),
    "delivery-acceptance": ("DA00", "DA01", "DA02", "DA03", "DA04", "DA05"),
}
MODULE_REQUIRED_EDGES = {
    "entry-readiness": (
        ("D_ENTRY", "ER01"),
        ("D_ENTRY", "ER_NEEDS"),
        ("D_ENTRY", "ER_BLOCK"),
        ("ER03", "ER_DONE"),
    ),
    "session-readiness": (
        ("SR02", "SR03"),
        ("SR02", "SR01"),
        ("SR03", "D_MODE"),
        ("D_MODE", "SR_DONE"),
    ),
    "work-definition": (
        ("WD01", "WD02"),
        ("WD02", "WD03"),
        ("WD02", "WD_NEEDS"),
        ("WD02", "WD_BLOCK"),
        ("WD03", "D_PLAN"),
        ("WD_PLAN", "WD_DONE"),
    ),
    "single-execution": (
        ("D_GATE", "SE03"),
        ("D_GATE", "SE05"),
        ("SE03", "D_OUTPUT"),
        ("D_OUTPUT", "SE_OUTPUT_PREP"),
        ("SE_OUTPUT_PREP", "SE_OUTPUT_PREFLIGHT"),
        ("SE_OUTPUT_PREFLIGHT", "SE_OUTPUT_APPLY"),
        ("SE_OUTPUT_APPLY", "SE_OUTPUT_REVIEW"),
        ("SE_OUTPUT_REVIEW", "SE04"),
        ("D_OUTPUT", "SE_OUTPUT_NA"),
        ("SE_OUTPUT_NA", "SE04"),
        ("D_OUTPUT", "SE_OUTPUT_NEEDS"),
        ("D_RECOVERY", "SE_NEEDS_EOD"),
        ("SE_NEEDS_EOD", "SE05"),
        ("D_RECOVERY", "SE_NEEDS_AMEND"),
        ("SE_NEEDS_AMEND", "SE05"),
        ("D_RECOVERY", "D_CONTROL"),
        ("D_CONTROL", "SE_NEEDS_NEXT"),
        ("D_CONTINUE_COVERS", "D_REROUTE"),
        ("D_CONTINUE_COVERS", "SE05"),
        ("D_REROUTE", "SE02"),
    ),
    "delegated-execution": (
        ("DE01", "DE02"),
        ("DE02", "D_EXEC"),
        ("D_EXEC", "DE03"),
        ("D_ROLE", "DE04"),
        ("D_GATE", "DE05"),
        ("DE05", "D_CHILD"),
        ("D_CHILD", "DE06"),
        ("DE06", "DE07"),
        ("DE_NEEDS_PENDING", "DE_RESULT_REVIEW"),
        ("DE07", "D_OUTPUT"),
        ("D_OUTPUT", "DE_OUTPUT_PREP"),
        ("DE_OUTPUT_PREP", "DE_OUTPUT_PREFLIGHT"),
        ("DE_OUTPUT_PREFLIGHT", "DE_OUTPUT_APPLY"),
        ("DE_OUTPUT_APPLY", "DE_OUTPUT_REVIEW"),
        ("DE_OUTPUT_REVIEW", "D_RESULT"),
        ("D_OUTPUT", "DE_OUTPUT_NA"),
        ("DE_OUTPUT_NA", "D_RESULT"),
        ("D_OUTPUT", "DE_NEEDS_OUTPUT"),
        ("D_RESULT", "DE_RESULT_REVIEW"),
        ("D_RESULT", "DE_NEEDS_PENDING"),
        ("D_RESULT", "DE_NEEDS_SLICE"),
        ("DE_RESULT_REVIEW", "DE08"),
        ("DE_RESULT_REVIEW", "DE_NEEDS_PENDING"),
        ("D_RECOVERY", "DE_NEEDS_AMEND"),
        ("DE_NEEDS_AMEND", "DE08"),
        ("D_RECOVERY", "DE04"),
        ("D_RECOVERY", "D_CONTROL"),
        ("D_CONTINUE_COVERS", "D_REROUTE"),
        ("D_REROUTE", "DE01"),
    ),
    "verification-repair": (
        ("D_RESULT", "VR05"),
        ("VR05", "D_REPAIR"),
        ("D_REPAIR", "VR_SCOPE"),
        ("VR_SCOPE", "VR_EXEC"),
        ("VR_EXEC", "VR_HANDOFF"),
        ("VR_HANDOFF", "VR01"),
        ("D_RESULT", "VR06"),
    ),
    "documentation": (
        ("D_PREFLIGHT", "DOC_PREFLIGHT"),
        ("D_PREFLIGHT", "DOC_PREFLIGHT_NA"),
        ("D_PREFLIGHT", "DOC_NEEDS_PREFLIGHT"),
        ("DOC_PREFLIGHT", "DOC02"),
        ("DOC_PREFLIGHT_NA", "DOC02"),
        ("D_MEMORY", "DOC03"),
        ("DOC03", "D_MEMORY_VERIFY"),
        ("D_MEMORY_VERIFY", "DOC_MEM_VERIFY_NA"),
        ("DOC_MEM_VERIFY_NA", "DOC04"),
        ("D_MEMORY_VERIFY", "DOC_MEM_VERIFY"),
        ("DOC_MEM_VERIFY", "DOC04"),
        ("DOC_MEM_VERIFY", "DOC_NEEDS_MEM"),
        ("DOC03", "DOC_NEEDS_MEM"),
        ("DOC04", "DOC05"),
        ("DOC05", "DOC06"),
    ),
    "delivery-acceptance": (
        ("D_VERIFIED", "D_GIT"),
        ("D_GIT", "DA02"),
        ("DA02", "DA03"),
        ("DA03", "D_PLAN"),
        ("D_PLAN", "DA04"),
        ("DA04", "DA05"),
    ),
}
MODULE_REQUIRED_LABEL_FRAGMENTS = {
    "delivery-acceptance": {
        "DA04": "保留计划全文；追加最终证据；核实授权范围和归档结果"
    },
    "work-definition": {
        "D_PLAN": "请求且授权外部记录？",
        "WD_PLAN": "核验项目与写入范围",
        "WD_PLAN_NA": "仅在会话记录计划",
    },
    "single-execution": {"D_CONTINUE_COVERS": "先前 Continue 是否仍覆盖"},
    "delegated-execution": {"D_CONTINUE_COVERS": "先前 Continue 是否仍覆盖"},
}
MODULE_REQUIRED_EDGE_LABELS = {
    "work-definition": {
        ("D_PLAN", "WD_PLAN"): "是；核对授权",
        ("D_PLAN", "WD_PLAN_NA"): "未请求外部记录",
        ("D_PLAN", "WD_BLOCK"): "外部记录要求与授权冲突",
        ("WD02", "WD03"): "直接查阅指令并核对当前证据及路线",
    },
    "single-execution": {
        ("SE_NEEDS_AMEND", "SE05"): "Contract/Decision及所需Context已当前",
        ("D_CONTINUE_COVERS", "D_REROUTE"): "Continue仍覆盖该Slice；边界与epoch当前",
        ("SE02", "SE_BLOCK"): "任务依据缺失或必要核验失败",
        (
            "SE_OUTPUT_PREFLIGHT",
            "SE_OUTPUT_APPLY",
        ): "权限有效且文件版本一致",
        ("SE_OUTPUT_APPLY", "SE_OUTPUT_REVIEW"): "已完成修改，核对实际差异",
    },
    "delegated-execution": {
        ("DE01", "DE02"): "实际任务已明确授权",
        ("DE06", "DE07"): "派发已确认；子代理执行期间进入",
        (
            "DE_OUTPUT_APPLY",
            "DE_OUTPUT_REVIEW",
        ): "修改已完成并返回当前差异",
        ("D_RESULT", "DE_NEEDS_PENDING"): "子代理结果待处理",
        ("D_RESULT", "DE_RESULT_REVIEW"): "实际结果可供审阅",
        (
            "DE_NEEDS_PENDING",
            "DE_RESULT_REVIEW",
        ): "收到实际结果；复用已有证据，不重复写入",
        ("DE_RESULT_REVIEW", "DE08"): "实际结果和保留证据已审阅",
        ("DE_RESULT_REVIEW", "DE_NEEDS_PENDING"): "结果仍待处理",
        ("DE_NEEDS_AMEND", "DE08"): "Contract/Decision及所需Context已当前",
        ("D_CONTINUE_COVERS", "D_REROUTE"): "Continue仍覆盖Slice且边界/epoch当前",
        ("DE04", "DE_BLOCK"): "任务依据缺失或必要核验失败",
        (
            "DE_OUTPUT_PREFLIGHT",
            "DE_OUTPUT_APPLY",
        ): "权限有效且文件版本一致",
    },
    "verification-repair": {
        ("VR_SCOPE", "VR_EXEC"): "窄范围修复已授权",
        ("VR_HANDOFF", "VR01"): "新指纹/epoch 已返回",
        ("D_RESULT", "VR06"): "所有必需项目当前有效且通过",
    },
    "documentation": {
        ("D_PREFLIGHT", "DOC_PREFLIGHT"): "已选择；准确候选、范围和可信基线当前有效",
        ("D_PREFLIGHT", "DOC_PREFLIGHT_NA"): "未选择/无适用候选；记录原因",
        ("D_PREFLIGHT", "DOC_NEEDS_PREFLIGHT"): "已选择但候选、范围或基线缺失",
        ("DOC03", "D_MEMORY_VERIFY"): "写入操作成功",
        ("D_MEMORY_VERIFY", "DOC_MEM_VERIFY_NA"): "无需存储内容检查；记录 N/A",
        ("D_MEMORY_VERIFY", "DOC_MEM_VERIFY"): "owner 要求存储内容核验",
        ("DOC_MEM_VERIFY", "DOC04"): "匹配的核验凭据或内容比较通过",
        ("DOC_MEM_VERIFY", "DOC_NEEDS_MEM"): "必需核验失败、不可用或结果不明",
        ("DOC03", "DOC_NEEDS_MEM"): "必需能力或写入失败",
        ("DOC04", "DOC05"): "仅文档维度改变",
        ("DOC05", "DOC06"): "适用检查通过",
    },
    "delivery-acceptance": {
        ("DA03", "D_PLAN"): "所有 criteria 已映射",
        ("D_PLAN", "DA04"): "归档已授权且目标已确认",
        ("DA04", "DA05"): "内容保留通过；归档与原记录一致",
        ("D_PLAN", "DA_PLAN_NA"): "未请求归档",
        ("D_PLAN", "DA_NEEDS_PLAN"): "必需记录缺失或不可访问",
    },
}
MODULE_GRAPH_SHA256 = {
    "delegated-execution": "dd1d12ddd1c994b4b92abdf1dce3bdf939aecb9e07bddbb01d1958538a269b7b",
    "delivery-acceptance": "307331e6abbeb48407edf33d5c6389c721d7b16e355894da4c25b7222e6f3f8a",
    "documentation": "33360277ec4a55a33de98a4e73d9873f292feae47e4177b711161333720324a7",
    "entry-readiness": "1015e32d706bb5025603a9fc1e8bfa9e75fd130bcfd5c81b5cf43385be3e13fc",
    "session-readiness": "a3756c195fef91d6e186c428fb1d030b0430d8dd0e677d10dd7da2af894245e1",
    "single-execution": "cbe9c1f2d1883d51877ad5c123a74e0a29ff32723936c4b30e280951c27d7e8e",
    "verification-repair": "d220052cc6faeb656ab35d0f108c7f93352b309f1b6b1598cefe2a56fee93b1b",
    "work-definition": "828fe6ae7f22dc2a5e62c9f5316a5a4402c85460b583939ce424a57d86974573",
}
MODULE_SEMANTIC_FRAGMENTS = {
    "single-execution": (
        "按 owners 更新 Contract 和 Decision，并在需要时更新 Context",
        "取得新的明确 `Continue` 后才返回 SE02",
    ),
    "delegated-execution": (
        "单独授权并评估原任务",
        "辅助任务完成后返回 DE01",
        "确认派发及显式 memo 值后，立即进入 DE07，让子代理继续执行",
        "从 DE07 的结果收集/审阅子步骤恢复",
        "收集结果期间不得重新派发或重复写入",
        "`write_content_memo: true` 或 `false`",
    ),
    "documentation": (
        "DOC03 -- 写入操作成功 --> D_MEMORY_VERIFY",
        "D_MEMORY_VERIFY -- 无需存储内容检查；记录 N/A --> DOC_MEM_VERIFY_NA",
        "D_MEMORY_VERIFY -- owner 要求存储内容核验 --> DOC_MEM_VERIFY",
        "DOC_MEM_VERIFY -- 必需核验失败、不可用或结果不明 --> DOC_NEEDS_MEM",
        "DOC04 -- 仅文档维度改变",
    ),
    "delivery-acceptance": (
        "DA03 -- 所有 criteria 已映射且适用项在当前 epoch 均通过 --> D_PLAN",
        "DA04 -- 内容保留、更新、归档或读回失败 --> DA_BLOCK",
        "最终摘要不能替换累积记录",
        "归档与已核验的原记录一致",
        "核对用户授权、项目和目标范围",
    ),
    "work-definition": ("仅在用户要求且授权时，核对项目身份、目标和写入范围",),
}
TOP_PREFIXES = {"coding-single-agent": "SM", "coding-multi-agent": "MM"}
LAYER3_OWNERS = (
    "route-entry",
    "workflow-navigation-selection",
    "session-audit-resolution",
    "session-state-resolution",
    "context-source-selection",
    "decision-context-selection",
    "planning-output-selection",
    "bootstrap-selection",
    "executor-selection",
    "output-route-selection",
    "role-reservation",
    "decision-review",
    "repair-disposition",
    "documentation-impact",
    "module-entry-resolution",
)
MODULE_L3_OWNERS = {
    "entry-readiness": {"module-entry-resolution", "workflow-navigation-selection"},
    "session-readiness": {
        "module-entry-resolution",
        "session-state-resolution",
        "session-audit-resolution",
    },
    "work-definition": {
        "module-entry-resolution",
        "context-source-selection",
        "decision-context-selection",
        "planning-output-selection",
        "decision-review",
    },
    "single-execution": {
        "module-entry-resolution",
        "executor-selection",
        "output-route-selection",
        "decision-review",
    },
    "delegated-execution": {
        "module-entry-resolution",
        "bootstrap-selection",
        "executor-selection",
        "output-route-selection",
        "role-reservation",
        "decision-review",
    },
    "verification-repair": {
        "module-entry-resolution",
        "repair-disposition",
        "decision-review",
    },
    "documentation": {"module-entry-resolution", "documentation-impact"},
    "delivery-acceptance": {"module-entry-resolution"},
}
L3_REQUIRED_LAYER12_LINK = {
    "route-entry": "../layer-02-workflow-concepts/entry-and-context/contract.md",
    "workflow-navigation-selection": "../layer-01-fundamental-concepts/workflow-navigation/navigation-availability.md",
    "session-audit-resolution": "../layer-01-fundamental-concepts/session-runtime/session-audit-visibility.md",
    "session-state-resolution": "../layer-01-fundamental-concepts/session-runtime/session-model.md",
    "context-source-selection": "../layer-02-workflow-concepts/entry-and-context/context.md",
    "decision-context-selection": "../layer-01-fundamental-concepts/execution-planning/decision-context-generation.md",
    "planning-output-selection": "../layer-01-fundamental-concepts/execution-planning/execution-planning.md",
    "bootstrap-selection": "../layer-01-fundamental-concepts/delegation/delegation-child-role-allocation.md",
    "executor-selection": "../layer-01-fundamental-concepts/execution-planning/task-assignment.md",
    "output-route-selection": "../layer-01-fundamental-concepts/execution-planning/output-token-routing.md",
    "role-reservation": "../layer-01-fundamental-concepts/delegation/child-role-selection.md",
    "decision-review": "../layer-01-fundamental-concepts/execution-planning/decision-criteria.md",
    "repair-disposition": "../layer-02-workflow-concepts/verification-and-repair/repair.md",
    "documentation-impact": "../layer-02-workflow-concepts/completion-and-effects/documentation.md",
    "module-entry-resolution": "../layer-01-fundamental-concepts/execution-planning/workflow-module-contract.md",
}
MODULE_CHECKPOINT_LAYER12_TARGETS = {
    "entry-readiness": {
        "ER01": ("../../layer-02-workflow-concepts/entry-and-context/contract.md",),
        "ER03": ("../../layer-02-workflow-concepts/entry-and-context/mode.md",),
    },
    "session-readiness": {
        "SR04": (
            "../../layer-01-fundamental-concepts/delegation/delegation-mode-count-gate.md",
        )
    },
    "work-definition": {
        "WD02": (
            "../../layer-01-fundamental-concepts/execution-planning/route-review.md",
        ),
    },
    "single-execution": {
        "SE02": (
            "../../layer-01-fundamental-concepts/execution-control/execution-control.md",
        ),
        "SE03": (
            "../../layer-02-workflow-concepts/decision-and-execution/implementation.md",
            "../../layer-01-fundamental-concepts/execution-planning/file-change-review.md",
        ),
        "SE04": (
            "../../layer-01-fundamental-concepts/execution-control/execution-stage-feedback.md",
        ),
    },
    "delegated-execution": {
        "DE04": (
            "../../layer-01-fundamental-concepts/execution-control/execution-control.md",
        ),
        "DE05": (
            "../../layer-01-fundamental-concepts/delegation/delegation-child-creation.md",
        ),
        "DE06": (
            "../../layer-01-fundamental-concepts/delegation/delegation-child-dispatch.md",
        ),
        "DE07": (
            "../../layer-02-workflow-concepts/decision-and-execution/implementation.md",
            "../../layer-01-fundamental-concepts/execution-planning/file-change-review.md",
        ),
    },
    "verification-repair": {
        "VR01": (
            "../../layer-01-fundamental-concepts/execution-planning/file-change-review.md",
        ),
    },
    "documentation": {
        "DOC02": (
            "../../layer-01-fundamental-concepts/execution-planning/file-change-review.md",
        ),
    },
    "delivery-acceptance": {
        "DA02": ("../../layer-02-workflow-concepts/completion-and-effects/git.md",),
        "DA03": (
            "../../layer-02-workflow-concepts/completion-and-effects/acceptance.md",
        ),
    },
}
MODULE_CHECKPOINT_L3_OWNERS = {
    "entry-readiness": {
        "ER00": {"module-entry-resolution", "route-entry"},
        "ER02": {"workflow-navigation-selection"},
    },
    "session-readiness": {
        "SR00": {"module-entry-resolution"},
        "SR02": {"session-state-resolution"},
        "SR03": {"session-audit-resolution"},
    },
    "work-definition": {
        "WD00": {"module-entry-resolution"},
        "WD01": {"context-source-selection", "decision-context-selection"},
        "WD02": {"decision-review"},
        "WD03": {"planning-output-selection"},
    },
    "single-execution": {
        "SE00": {"module-entry-resolution"},
        "SE01": {"executor-selection", "output-route-selection"},
        "SE05": {"decision-review"},
    },
    "delegated-execution": {
        "DE00": {"module-entry-resolution"},
        "DE01": {"bootstrap-selection"},
        "DE02": {"executor-selection", "output-route-selection"},
        "DE03": {"role-reservation"},
        "DE08": {"decision-review"},
    },
    "verification-repair": {
        "VR00": {"module-entry-resolution"},
        "VR04": {"decision-review"},
        "VR05": {"repair-disposition"},
    },
    "documentation": {
        "DOC00": {"module-entry-resolution"},
        "DOC04": {"documentation-impact"},
    },
    "delivery-acceptance": {"DA00": {"module-entry-resolution"}},
}
