"""检查工作流判断、编号步骤与基础概念或动作之间的实际引用。"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote

import workflow_module_contracts as contracts

ROOT = Path(__file__).resolve().parents[1]
L3 = ROOT / contracts.CHECKPOINTS_DIR
MODULES = ROOT / contracts.MODULES_DIR
SECTIONS = ("## 触发与输入", "## 决策与结果", "## 失败边界", "## 相关概念")
SECTION_ALIASES = {
    "module-entry-resolution.md": {"## 触发与输入", "## Trigger 和输入"},
}
OWNER_TERMS = {
    "workflow-navigation-selection": (
        "只加载适用分支",
        "调用方提供的事实",
        "不能证明身份、权限",
    ),
    "session-audit-resolution": (
        "balanced/milestone_only",
        "full",
        "立即应用缺省值",
        "不得强制首次提问",
        "不得启动计时器",
    ),
    "session-state-resolution": (
        "规范的父级控制工作流记录",
        "当前 Session 事实",
        "回读",
        "不授予授权",
        "不建立跨调用顺序",
    ),
    "context-source-selection": (
        "来源指针",
        "新鲜度",
        "Hash",
        "先核对当前会话中的任务记录",
        "当前指令优先",
        "计划不授予授权",
        "直接读取权威 owner",
        "证据不足就暂停依赖工作",
        "核验来源路径、章节和版本",
        "单独读取摘要未包含的每个必需直接 owner",
    ),
    "decision-context-selection": (
        "用户明确指令",
        "事实来源",
        "来源路径和版本",
        "核对一致性",
        "已核实事实足够",
        "上下文本身不授权执行",
    ),
    "planning-output-selection": (
        "每项 Coding 任务",
        "默认在当前会话记录",
        "已核实项目事实",
        "仅在用户要求且授权时保存外部计划",
        "确认写入结果，并按要求核验内容",
        "用户明确禁止",
        "须在该动作前记录并分析",
        "普通进度汇报本身不触发计划写入",
        "请求的写入或核验失败时阻塞依赖工作",
        "不能替代要求的完整内容检查",
        "归档仍需单独授权",
    ),
    "bootstrap-selection": (
        "Bootstrap/Refresh",
        "另行审查并授权",
        "Not applicable",
        "当前任务",
        "角色占用",
        "不预留",
    ),
    "executor-selection": (
        "new-executor-needed",
        "不授权创建",
        "Root",
        "两个或更多合格空闲候选",
        "路由每项 Root 直接输出",
        "明确 `sub_agent` 与模式冲突",
        "若合适子代理均忙碌",
        "绝不默认 Root",
        "不预留",
    ),
    "output-route-selection": (
        "不选择执行者",
        "不授权创建子代理",
        "Single-Agent",
        "预期输出量",
        "Multi-Agent 模式",
    ),
    "role-reservation": (
        "new-executor-needed",
        "锁定容量",
        "不释放 Slice",
        "唯一预留",
        "恰好 `+1`",
        "四种角色",
        "阻塞且不申请更多容量",
        "Slice 放行和子代理创建仍是后续独立门禁",
    ),
    "decision-review": (
        "直接阅读",
        "用户目标",
        "证据来源",
        "选定方向",
        "执行控制",
        "当前指纹",
        "判断不扩大授权",
        "不能替代通过条件",
    ),
    "repair-disposition": (
        "具体失败证据",
        "受影响路径",
        "最小修复候选",
        "新指纹",
        "变更 epoch",
    ),
    "documentation-impact": (
        "变更前后指纹",
        "Git 元数据",
        "必需检查",
        "仍可复用的证据",
        "Verification 处置结果",
    ),
}
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
FENCED_CODE_RE = re.compile(r"```[^\n]*\n.*?\n```", re.DOTALL)
INLINE_CODE_SPAN_RE = re.compile(r"(`+)(.*?)\1", re.DOTALL)


def markdown_link_targets(text: str) -> list[str]:
    without_fences = FENCED_CODE_RE.sub("", text)
    without_inline_code = INLINE_CODE_SPAN_RE.sub("", without_fences)
    return LINK_RE.findall(without_inline_code)


STEP_RE = re.compile(r"^(\d+)\. \*\*([A-Z]+\d{2}) —")
REL_LINK_PREFIX = "../../layer-03-workflow-checkpoints/"


def numbered_steps(path: Path) -> list[tuple[str, str, list[str]]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    title = "## 有序模块清单"
    try:
        start = lines.index(title) + 1
    except ValueError:
        return []
    result: list[tuple[str, str, list[str]]] = []
    current_id: str | None = None
    current_body: list[str] = []
    for line in lines[start:]:
        if line.startswith("## "):
            break
        match = STEP_RE.match(line)
        if match:
            if current_id is not None:
                result.append((current_id, "\n".join(current_body), current_body))
            current_id = match.group(2)
            current_body = [line]
        elif current_id is not None:
            current_body.append(line)
    if current_id is not None:
        result.append((current_id, "\n".join(current_body), current_body))
    return result


def main() -> int:
    errors: list[str] = []
    consumed: set[str] = set()
    for slug in contracts.LAYER3_OWNERS:
        path = L3 / f"{slug}.md"
        if not path.is_file():
            errors.append(f"missing Layer-03 owner: {path.relative_to(ROOT)}")
            continue
        lines = path.read_text(encoding="utf-8").splitlines()
        for section in SECTIONS:
            aliases = SECTION_ALIASES.get(path.name) if section == SECTIONS[0] else None
            matches = [
                candidate
                for candidate in (aliases or {section})
                if lines.count(candidate) == 1
            ]
            if len(matches) != 1:
                errors.append(
                    f"{path.relative_to(ROOT)}: expected exactly one {section}"
                )
                continue
            start = lines.index(matches[0]) + 1
            end = next(
                (i for i in range(start, len(lines)) if lines[i].startswith("## ")),
                len(lines),
            )
            if not any(line.strip() for line in lines[start:end]):
                errors.append(f"{path.relative_to(ROOT)}: empty section {section}")
        text = "\n".join(lines)
        operational_text = FENCED_CODE_RE.sub("", text).split("\n## 相关概念", 1)[0]
        required = contracts.L3_REQUIRED_LAYER12_LINK[slug]
        if required not in markdown_link_targets(operational_text):
            errors.append(f"{path.relative_to(ROOT)}: body must link to {required}")
        for term in OWNER_TERMS.get(slug, ()):
            if term.casefold() not in operational_text.casefold():
                errors.append(
                    f"{path.relative_to(ROOT)}: missing semantic requirement: {term}"
                )

    for module in contracts.MODULES:
        module_consumed: set[str] = set()
        path = MODULES / f"{module}.md"
        if not path.is_file():
            errors.append(f"missing module: {path.relative_to(ROOT)}")
            continue
        steps = numbered_steps(path)
        if not steps:
            errors.append(f"{path.relative_to(ROOT)}: missing ordered module checklist")
            continue
        ids = [step_id for step_id, _, _ in steps]
        if len(ids) != len(set(ids)):
            errors.append(f"{path.relative_to(ROOT)}: duplicate local checkpoint ID")
        # 每条链接必须出现在指定编号下，示例代码及文末导航不计入。
        links_by_step = {
            step_id: set(markdown_link_targets(body)) for step_id, body, _ in steps
        }
        for checkpoint, required in contracts.MODULE_CHECKPOINT_LAYER12_TARGETS[
            module
        ].items():
            for target in required:
                if target not in links_by_step.get(checkpoint, set()):
                    errors.append(
                        f"{path.relative_to(ROOT)}: {checkpoint} must directly link to {target}"
                    )
        for checkpoint, owners in contracts.MODULE_CHECKPOINT_L3_OWNERS[module].items():
            for owner in owners:
                if f"{REL_LINK_PREFIX}{owner}.md" not in links_by_step.get(
                    checkpoint, set()
                ):
                    errors.append(
                        f"{path.relative_to(ROOT)}: {checkpoint} must directly consume {owner}"
                    )
        for links in links_by_step.values():
            for raw in links:
                target = unquote(raw.split("#", 1)[0].split("?", 1)[0])
                if "layer-03-workflow-checkpoints/" not in target:
                    continue
                if not target.startswith(REL_LINK_PREFIX):
                    errors.append(
                        f"{path.relative_to(ROOT)}: invalid Layer-03 target {target}"
                    )
                    continue
                target_name = target.removeprefix(REL_LINK_PREFIX)
                if "/" in target_name or not target_name.endswith(".md"):
                    errors.append(
                        f"{path.relative_to(ROOT)}: invalid Layer-03 target {target}"
                    )
                    continue
                slug = target_name.removesuffix(".md")
                if slug not in contracts.LAYER3_OWNERS:
                    errors.append(
                        f"{path.relative_to(ROOT)}: unknown Layer-03 target {target}"
                    )
                    continue
                if not (L3 / target_name).is_file():
                    errors.append(
                        f"{path.relative_to(ROOT)}: missing Layer-03 target {target}"
                    )
                    continue
                module_consumed.add(slug)
                consumed.add(slug)
        for slug in contracts.MODULE_L3_OWNERS[module]:
            if slug not in module_consumed:
                errors.append(
                    f"{path.relative_to(ROOT)}: missing direct numbered-step consumption for {slug}"
                )

    selector = ROOT / contracts.SKILL_DIR / "references/workflows/coding.md"
    if not selector.is_file():
        errors.append(f"missing workflow selector: {selector.relative_to(ROOT)}")
    else:
        text = selector.read_text(encoding="utf-8")
        body = text.partition("\n## 入口\n")[2].split("\n## ", 1)[0]
        expected = "../coding/layer-03-workflow-checkpoints/route-entry.md"
        if expected in markdown_link_targets(body) and "调用[路线入口]" in body:
            consumed.add("route-entry")
        else:
            errors.append(
                f"{selector.relative_to(ROOT)}: Route Entry must be a real Entry link in the selector"
            )
    for slug in contracts.LAYER3_OWNERS:
        if slug not in consumed:
            errors.append(
                f"Layer-03 owner has no numbered module-step/selector consumer: {slug}"
            )

    if errors:
        print("Workflow checkpoint ownership validation failed:", file=sys.stderr)
        print("\n".join(f"- {item}" for item in errors), file=sys.stderr)
        return 1
    print(
        f"Workflow checkpoint ownership validation passed ({len(contracts.LAYER3_OWNERS)} owners and {len(contracts.MODULES)} module checklists)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
