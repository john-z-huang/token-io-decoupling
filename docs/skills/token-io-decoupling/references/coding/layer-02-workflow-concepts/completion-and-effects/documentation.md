# 文档检查点

## 动作

1. 确认获批准的文档路径、读者、目的和来源证据。
   - 依照[文件变更核对](../../layer-01-fundamental-concepts/execution-planning/file-change-review.md)核对准备修改的段落和当前文件，发现版本变化时先解决差异。
2. 只修改获批准的 Markdown 或注释范围。遵循目标项目的文档规范，检查正文、引用与入口是否一致。
3. 仓库文档、代码注释或项目笔记发生变化时，推进 documentation epoch，并对该变更运行适用检查；其中包括在相关时运行 Markdown、链接、空白、项目语言规范和范围检查。
4. 记录文档变更是否影响可执行内容、Contract 或验收条件。按当前 epoch 要求重新验证受影响维度；documentation epoch 变化本身不要求重跑无关的产品行为测试。
5. 不得以文档为名加入新行为、策略、范围或 Git 影响，并报告无法运行的检查。
6. 仅在用户明确要求且已授权时，才将外部笔记保存到指定位置。核实结果并完成要求的内容检查。失败或状态不明时，报告未完成并暂停依赖工作。

## 通过条件

已获批文档准确描述最新验证状态，有可复核的变更记录和检查结果。用户另行要求的笔记已保存并完成必要核验。内容影响已重新验证，缺少必需证据时不得通过。

## 边界

本检查点不替代实现验证，不授权产品决策，也不授权 Git 影响。

## 相关概念

- [Coding Content Memo](../../layer-01-fundamental-concepts/context-exchange/content-memo.md) — 定位可复用 memo 内容契约归属。
- [Coding Content Memo Lifecycle](../../layer-01-fundamental-concepts/context-exchange/content-memo-lifecycle.md) — 定位 memo 生命周期归属。
- [Coding Execution Control](../../layer-01-fundamental-concepts/execution-control/execution-control.md) — 定位获准文档范围归属。
- [文件变更核对](../../layer-01-fundamental-concepts/execution-planning/file-change-review.md) — 核对目标与当前状态。
