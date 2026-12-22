# 文档模块

本 Layer-04 模块基于当前已验证状态，仅编写获准的文档/注释或用户要求的可复用项目知识，然后按受影响维度分类写入后的影响。不执行最终 Verification、不决策语义变化，也不授权 Git 影响。

## 入口声明

| 字段 | 要求 |
| --- | --- |
| 入口前置条件 | 适用的 Single-Agent 或 Multi-Agent Mode 门禁已有当前释放证据；当前 Session 身份与 authority 已确认；调用方 continuation 和已完成效果均已知，且无未解决的效果歧义。 |
| 必需输入 | 当前 Contract 和范围、待记录状态的当前 implementation/content Verification，以及写前指纹。适用文档、注释或项目笔记输出时，须提供批准路径、读者、目的、来源证据和作者/职责授权。 |
| 允许效果 | 编辑已放行的文档/注释路径；仅按明确请求和授权保存项目笔记；运行适用的文档检查并分类影响。普通非 Skill 文档由 parent 编写。 |
| 结果 | 以当前 documentation epoch、检查、前后指纹、受影响/未受影响维度，以及可复用项目笔记写入/读回结果返回 `complete`；否则连同所需 owner 和 continuation 返回 `needs_prerequisite` 或 `blocked`。 |
| 新鲜度 | 将来源 Verification 和文档结果绑定到当前指纹及适用 epoch。写后变化只使受影响维度失效；可执行内容、Contract 或验收变化也会使 implementation/content 证据失效。 |

## 工作流路线图

```mermaid
flowchart TD
    DOC00["DOC00 解析模块入口"]
    DOC01["DOC01 核验当前已验证状态和批准的文档范围"]
    D_PREFLIGHT{"是否选择了获授权的写前候选检查？"}
    DOC_PREFLIGHT["根据当前可信基线检查准确的文档候选"]
    DOC_PREFLIGHT_NA["not_applicable：无需写前审阅；已记录原因"]
    DOC_NEEDS_PREFLIGHT["needs_prerequisite：确认写前版本与审阅结果；恢复 DOC02"]
    DOC02["DOC02 编写获准输出或记录有证据的无变化"]
    D_MEMORY{"用户是否请求项目笔记？"}
    DOC03["DOC03 保存已授权项目笔记并确认操作"]
    D_MEMORY_VERIFY{"适用 owner 是否要求存储内容核验？"}
    DOC_MEM_VERIFY["使用匹配的核验凭据或内容比较完成 owner 要求的核验"]
    DOC_MEM_VERIFY_NA["not_applicable：无 owner 触发的存储内容检查；已记录原因"]
    DOC04["DOC04 分类写后影响并推进受影响 epoch"]
    DOC05["DOC05 运行当前文档检查并证明未受影响维度可复用"]
    DOC06["DOC06 返回文档结果并路由受影响验证"]
    DOC_NEEDS["needs_prerequisite：取得当前 Verification 或批准范围"]
    DOC_NEEDS_IMPL["needs_prerequisite：将行为/Contract/验收影响返回实现 Verification"]
    DOC_NEEDS_MEM["needs_prerequisite：笔记保存能力、写入或必需核验不可用/失败"]
    DOC_BLOCK["blocked"]
    DOC_MEM_NA["not_applicable：未请求项目笔记"]
    DOC_OUTPUT_NA["not_applicable：无适用输出或获准输出无变化；须有匹配指纹"]
    DOC00 -- 就绪 --> DOC01
    DOC00 -- 证据缺失 --> DOC_NEEDS
    DOC00 -- 冲突或状态不安全 --> DOC_BLOCK
    DOC01 -- 适用输出；当前 Verification、批准范围和授权 --> D_PREFLIGHT
    DOC01 -- 无适用输出；当前 Verification 且前后指纹不变 --> DOC_OUTPUT_NA
    DOC01 -- Verification 过期/缺失或范围不完整 --> DOC_NEEDS
    DOC01 -- 请求/触发输出缺少必需授权/路径/来源 --> DOC_NEEDS
    DOC01 -- 将普通文档分配给子代理或作者未授权 --> DOC_BLOCK
    D_PREFLIGHT -- 已选择；准确候选、范围和可信基线当前有效 --> DOC_PREFLIGHT
    D_PREFLIGHT -- 未选择/无适用候选；记录原因 --> DOC_PREFLIGHT_NA
    D_PREFLIGHT -- 已选择但候选、范围或基线缺失 --> DOC_NEEDS_PREFLIGHT
    DOC_PREFLIGHT -- 所有已选结构检查通过 --> DOC02
    DOC_PREFLIGHT -- 已选检查失败、未知、遗漏或过期 --> DOC_NEEDS_PREFLIGHT
    DOC_PREFLIGHT_NA --> DOC02
    DOC02 -- 基于来源编辑完成或有证据的无变化 --> D_MEMORY
    DOC02 -- 实质含义需要决策 --> DOC_NEEDS_IMPL
    D_MEMORY -- 已请求项目笔记 --> DOC03
    D_MEMORY -- 无此类输出 --> DOC_MEM_NA
    DOC03 -- 写入操作成功 --> D_MEMORY_VERIFY
    D_MEMORY_VERIFY -- 无需存储内容检查；记录 N/A --> DOC_MEM_VERIFY_NA
    D_MEMORY_VERIFY -- owner 要求存储内容核验 --> DOC_MEM_VERIFY
    DOC_MEM_VERIFY -- 匹配的核验凭据或内容比较通过 --> DOC04
    DOC_MEM_VERIFY -- 必需核验失败、不可用或结果不明 --> DOC_NEEDS_MEM
    DOC03 -- 必需能力或写入失败 --> DOC_NEEDS_MEM
    DOC_MEM_VERIFY_NA --> DOC04
    DOC_MEM_NA --> DOC04
    DOC_OUTPUT_NA --> D_MEMORY
    DOC04 -- 仅文档维度改变或前后指纹匹配证明无变化 --> DOC05
    DOC04 -- 可执行内容/Contract/验收改变 --> DOC_NEEDS_IMPL
    DOC04 -- 影响未知 --> DOC_BLOCK
    DOC05 -- 适用检查通过；未受影响维度有依据 --> DOC06
    DOC05 -- 必需文档检查失败或不可用 --> DOC_BLOCK
```

## 有序模块清单

1. **DOC00 — 解析入口。** 调用[模块入口解析](../../layer-03-workflow-checkpoints/module-entry-resolution.md)，提供当前 Contract/范围、适用的 implementation/content Verification、当前 epoch、已知效果、写前指纹和 continuation。仅在适用输出时提供批准路径、读者、目的、来源证据和作者授权。缺少必需证据时返回 `needs_prerequisite`；范围矛盾、状态不安全或效果未授权时返回 `blocked`。
2. **DOC01 — 核验状态并判断适用输出。** 应用[Documentation](../../layer-02-workflow-concepts/completion-and-effects/documentation.md)和[Session 职责归属](../../layer-01-fundamental-concepts/session-runtime/session-role-ownership.md)。确认当前 Contract/范围、适用的 implementation/content Verification 和写前指纹。首先依据当前 Contract 和用户授权 判断是否适用文档、注释或可复用项目笔记 输出。输出适用时，必须具备准确批准路径、读者、目的、来源及作者/职责授权；缺少必需授权/路径/来源时返回 `needs_prerequisite` 或 `blocked`，不得标为 `not_applicable`。普通非 Skill 文档/注释由 parent 编写。只有通过全部 release gates 后，才可将 Skill 指令/参考文档分配给 child；parent 在 Documentation 和 Acceptance 阶段审查。必需 Verification 缺失或过期时返回 Verification。
3. **DOC02 — 编写获准输出或记录有证据的无变化。** 按[文件变更核对](../../layer-01-fundamental-concepts/execution-planning/file-change-review.md)确认授权路径、拟改内容和最新版本。若用户或项目要求提前审阅，先核对准确差异，审阅未通过或证据过期时暂停依赖写入，返回 `needs_prerequisite`。未要求提前审阅时说明理由。仅根据已验证来源编辑授权 Markdown/注释路径，按项目规范核对正文、引用和入口的一致性。不得以文档名义引入行为、政策、Contract、验收、范围或 Git 变化。实质语义选择返回调用方 Contract/Decision 路径。无适用输出或获准输出实际无差异时，只有前后指纹匹配才可记录 `not_applicable`。保留已完成效果，恢复时不得重放。
4. **DOC03 — 仅保存已授权项目笔记。** 用户明确要求且授权时，先根据[执行备忘](../../layer-01-fundamental-concepts/context-exchange/content-memo.md)和[更新与复用](../../layer-01-fundamental-concepts/context-exchange/content-memo-lifecycle.md)区分临时交接内容与需保存的项目笔记。仅将请求的部分写到指定位置，确认结果并完成必要核验。未请求时记为 `not_applicable`。写入失败、状态不明或必需核验缺失时暂停依赖步骤，不能改存其他位置。
5. **DOC04 — 分类写后影响。** 在任何请求的项目笔记写入和 owner 要求的内容核验之后，结合前后指纹应用[Documentation Impact](../../layer-03-workflow-checkpoints/documentation-impact.md)及[Verification Epoch](../../layer-02-workflow-concepts/verification-and-repair/verification-epoch.md)。实际维护文档/注释/项目笔记 变化推进 documentation epoch。若无输出变化且指纹匹配，不推进 epoch，并以证据记录 `not_applicable`。仅推进受影响维度，保留未受影响证据理由。可执行内容、Contract 或验收变化还须分类为 implementation/content 影响，并返回当前 Verification。影响未知时阻塞。
6. **DOC05 — 运行文档检查并评估证据复用。** 所有文档和项目笔记写入后，运行适用的 Markdown、链接、空白、项目语言规范和范围检查。仅文档影响时，凭指纹理由保留未受影响的当前证据，并重跑变更的文档检查。没有变更输出时，以匹配指纹将检查标为 `not_applicable`。行为/Contract/验收影响返回 implementation/content Verification；必需重验未解决时不得完成。
7. **DOC06 — 返回文档证据。** 返回变更路径、来源依据、当前 documentation fingerprint/epoch、检查及结果、前后维度分类、复用未变证据的理由，以及项目笔记结果或有原因的 `not_applicable`。所有适用检查通过或有依据地 `not_applicable`、已确认所有请求的笔记写入结果且 owner 要求的存储内容核验通过或有依据地 `not_applicable`，并且内容影响重新验证均已解决后，才返回 `complete`。这不授权 Git 或整体验收。

## 相关概念

- [Documentation](../../layer-02-workflow-concepts/completion-and-effects/documentation.md)
- [Documentation Impact](../../layer-03-workflow-checkpoints/documentation-impact.md)
- [Verification Epoch](../../layer-02-workflow-concepts/verification-and-repair/verification-epoch.md)
