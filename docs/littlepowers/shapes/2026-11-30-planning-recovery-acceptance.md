# Littlepowers 迭代简报转录与规划

## 图片转录

### Littlepowers 迭代简报

以 Littlepowers 1.6.0 为基线。近期用例出现了未经请求的工期估算、插件安装后恢复状态不明，以及到预发走查才暴露的操作问题。先修规划和跨宿主恢复，再把真实用户路径和逐项证据复用接入验收。[Littlepowers 1.6.0](https://github.com/clsaa/littlepowers/releases/tag/v1.6.0)

#### 迭代清单

1. **P0 · 让计划可以直接执行。** 在 `writing-plans` 中按结果、依赖、验证和真实阻塞组织任务。工期估算留给明确的排期请求，已批准的执行窗口单列。用普通迭代和带截止时间的迭代各验证一次。
2. **P0 · 验证三端加载与恢复。** 扩展 `doctor`，分别呈现插件登记、技能可发现和 Hook 实际注入状态。在 Codex、Qoder 桌面、Qoder CLI 各走一次启动、压缩和恢复，核对原工作流、项目根目录和审批状态。补一个 BYOK 缺少宿主任务面板时仍能从工作流账本继续的用例。[Qoder CLI 发布记录](https://changelog.qoder.com/cli)
3. **P1 · 提前验收真实用户路径。** 用「进入任务 → 补充输入 → 交接 → 回读结果」做脱敏样例。调用 1.6.0 已有的检查选择逻辑复用有效证据，复验受变更影响的检查。记录复验次数、用户介入次数和验收覆盖。

#### 公开参考与测试基线

- **Superpowers v7.0.2。** 先读项目和已有规格，只追问会改变交付的未决事项。7.0.1 缩短了容易在压缩后丢失内容的技能，7.0.2 修复了多宿主初始化和辅助脚本选错仓库的问题。[v7.0.1](https://github.com/obra/superpowers/releases/tag/v7.0.1) · [v7.0.2](https://github.com/obra/superpowers/releases/tag/v7.0.2)
- **Codex。** 截至 2026-11-28，官方稳定版为桌面 26.1120、CLI 0.172.0。模型回归选 GPT-6.2 Sol 和 Astra。[版本](https://learn.chatgpt.com/docs/changelog) · [模型](https://learn.chatgpt.com/docs/model-selection#how-to-think-about-models-and-reasoning-effort)
- **Qoder。** 同日官方稳定版为桌面 0.5.21、IDE 1.42.1、CLI 1.1.101。模型回归选 Auto 和 Qwen4-Max，CLI 可用项以目标账号执行 `qodercli --list-models` 的结果为准。[桌面](https://changelog.qoder.com/app) · [IDE](https://changelog.qoder.com/ide) · [CLI](https://changelog.qoder.com/cli) · [模型](https://docs.qoder.com/cli/model)

## 迭代计划

2026-11-30，采用 Compact。按用户提供的简报实现三项产品成果，并落实其后续提出的 GitHub 正式发布。先固定测试基线与用户路径，接着完成两项 P0，再用 P1 的集成走查确认交付。

规划基线为 2026-10-31 发布的 `v1.6.0`，tag 指向 `035e161bcbae52842523c8df34e2bc6286dc32f8`。该版 `doctor` 检查账本与项目索引，已有逐项证据选择与复用。工程约束沿用 schema 4、Outcome Lock 1.3 和现有 Review Lease。Hook 保持只读、无网络和无会话记录访问，根协调者持有账本写权限。[基线发行记录](https://github.com/clsaa/littlepowers/releases/tag/v1.6.0) · [基线 doctor](https://github.com/clsaa/littlepowers/blob/v1.6.0/scripts/littlepowers_state.py#L6218) · [1.6.0 发布审计](../evidence/2026-10-31-v1.6.0-release.md) · [仓库约束](../../../AGENTS.md)

### 本次发布的验收调整

用户在继续发布时明确指示「先不用qoder测试」。

- **调整** 本次采纳已完成的 Codex、Qoder CLI 和本地回归证据，并提供已验证与延后的测试范围。
- **延后** 余下的 Qoder 桌面启动、压缩、恢复及模型回归，以及真实 BYOK 会话。
- **新增和移除** 无。本次发布包含三端诊断、Qoder 桌面安装包和基于账本的恢复路径。

### 实施前固定基线

- 在隔离的 Git worktree 和宿主测试会话中，先用 `v1.6.0` 记录规划样例、三端加载能力与用户路径首轮结果。准备一份已有 checkpoint、产物和待审门禁的 1.6.0 测试账本，候选版用它验证旧状态恢复。记录宿主版本、插件包摘要、模型、根目录、工作流 ID、revision、门禁及下一步。
- 用已验签的 Qoder 桌面 0.5.21 完成候选 ZIP 导入和启用的观测。桌面注入和模型用例随本次发布验收调整延后。[Qoder 桌面插件](https://docs.qoder.com/qoder/plugins) · [Qoder 桌面 Hooks](https://docs.qoder.com/qoder/hooks) · [现有 Hook 清单](../../../hooks/hooks.json)
- 规划时读到的本地二进制包括 ChatGPT.app 26.1027.51404、Codex CLI 0.147.0、Qoder.app 0.3.4 和 Qoder CLI 1.1.19。实测使用另行取得的目标版本，最终记录带上实际版本与证据范围。

### T1 · P0 · 产出可直接执行的计划（OUT-001）

- 更新 `skills/writing-plans/SKILL.md` 和相应用例。每项任务以可观察成果开头，列依赖、验证命令与证据、真实阻塞和解除条件。默认按依赖排序，只有用户明确请求排期时才给工期估算。用户给出的截止时间原样列为约束，已获批准的执行窗口另列来源、起止和时区，审批语义沿用现有规则。
- 回归两个输入。普通迭代给出可执行的任务顺序，工期估算保持缺省。带截止时间的迭代先验证截止约束被保留且估算保持缺省，再明确请求排期并提供已批准窗口，验证估算、截止时间与执行窗口分别呈现。用实际输出核对全部任务字段。证据 `test:plan-scheduling`。
- 主要位置为 `skills/writing-plans/SKILL.md`、`evals/scenarios.md` 和已有技能约束测试 `tests/test_manifests.py`。可单独撤回技能文案及对应断言。

### T2 · P0 · 诊断并恢复三端工作流（OUT-002）

- 扩展 `doctor`，保留默认账本检查和退出码。宿主诊断按需使用当前会话的有界观测，逐条呈现插件登记、技能可发现性、Hook 实际注入，以及观测来源和缺口。登记以原生清单或安装面板为证据，发现以该会话的技能清单或实际调用为证据，注入以匹配当前根、工作流和事件的宿主接收记录或真实恢复回读为证据。区分明确禁用、缺少观测和已验证。回归已登记但技能不可见、技能可见但 Hook 未注入，以及空账本时 Hook 静默。
- 用 Codex 桌面随附 App Server 的真实 Hook 事件验证启动、压缩后首条请求和恢复，保留 Qoder CLI 已完成的同链路记录。在手动读取账本前核对原工作流 ID、规范化根目录、revision、待审状态和下一步。显式人工审批按现有规则推进，错误根目录样例核对两个账本都没有被误写。证据 `host:startup-compact-resume`。
- 保留任务跟踪不可用的模拟记录。通过已绑定根目录的 `context`、`show --json` 和所需的 `read-artifact` 回到原 checkpoint，用 `review-status` 核实待审门禁，按账本继续获准的下一步并回读一次推进。真实 BYOK 会话延后。证据 `test:unavailable-task-tools`。[Qoder CLI 发布记录](https://changelog.qoder.com/cli)
- 主要位置为 `scripts/littlepowers_state.py`、`skills/managing-littlepowers/SKILL.md`、`tests/test_hook.py`、`tests/test_state.py`。以原生事件证据决定 `hooks/` 与宿主包清单是否需要适配。回滚时成对撤回受影响宿主的清单和事件适配，使用基线测试账本重验恢复。证据 `test:doctor-observations`。

| 实测面 | 2026-11-28 固定基线 | 模型与执行方式 |
| --- | --- | --- |
| Codex | 桌面 26.1120、CLI 0.172.0 | 桌面用 GPT-6.2 Sol 跑完整链路，Astra 跑同一恢复断言。CLI 用于辅助诊断和隔离插件验证。 |
| Qoder 桌面 | Qoder.app 0.5.21 | 已完成 ZIP 导入和启用。其余桌面链路与 Auto、Qwen4-Max 回归延后。IDE 1.42.1 为参考版本。 |
| Qoder CLI | 1.1.101 | 保留 Auto 启动和压缩、Qwen4-Max 恢复的实测。真实 BYOK 用例延后。 |

报告记录每次所选模型和宿主可观测的实际模型。表中版本是简报固定基线。目标版、目标模型或宿主事件无法取得时，记录产品、版本、缺口、证据和解除条件。[OpenAI 官方版本](https://learn.chatgpt.com/docs/changelog) · [OpenAI 官方模型](https://learn.chatgpt.com/docs/model-selection#how-to-think-about-models-and-reasoning-effort) · [Qoder 桌面](https://changelog.qoder.com/app) · [Qoder IDE](https://changelog.qoder.com/ide) · [Qoder CLI](https://changelog.qoder.com/cli) · [Qwen4-Max 公告](https://forum.qoder.com/t/qwen4-max-is-here-with-day-0-support-in-qoder/14076)

### T3 · P1 · 提前走查用户旅程并复用逐项证据（OUT-003）

- 采用本地脱敏样例。用户从正常入口进入一个存在历史 checkpoint 的任务，补充一条会改变最终结果的要求，显式指向目标 worktree 和工作流交接，在目标会话按原审批状态完成并回读持久化结果。分别证明进入正确项目、补充输入真正生效、交接指向正确目标、最终产物可回读且包含新增要求。用现有 `handoff` 与 `read-artifact` 路径，覆盖旧账本与候选版产生的状态。预发走查前完成这四段。证据 `interaction:four-step-journey`。[现有交接用例](../../../evals/scenarios.md#25-explicit-cross-workspace-handoff)
- 补齐一组可比较的首轮与复验数据。在 `evals/` 复用 `scripts/littlepowers_delivery.py` 的 `select`、`reuse`、`merge_inputs`。首轮用 `verification-inputs` 留存检查前输入与逐项回执。制造一处影响交接或回读的受控变更，确认受影响的检查被重新执行，且至少一项有原始、完整、适用回执的无关检查被复用。加入失效回执用例，确认先前成功之后的失败会触发复验，必跑检查照常执行。按原始输入形成新的 Verification Record。证据 `test:affected-check-reuse`。[已有复用规则](../../../references/project-adaptive-delivery.md#per-check-evidence)
- 同表记录复验次数（首轮后实际执行的检查数，重试按次计）、用户介入次数（正常补充和审批、额外解阻各记次数）与验收覆盖（有有效证据的步骤数 ÷ 4），并给出每项通过、失败或阻塞。以同一数据和检查集对照基线，四段全部通过为验收条件。样例与评估脚本可一并撤回，保留尝试记录供复盘。

### 验证与完成条件

在候选检出中执行针对性回归。T1 保留真实规划输出，T2 保留已完成的宿主记录与明确延后的项目，T3 保留逐步结果与新旧回执。全量测试在集成后执行。发布前执行仓库规定的官方技能、Codex 插件及 Claude strict 校验，并核对最终 Qoder 安装包与已通过插件校验的候选包字节一致。[仓库约束](../../../AGENTS.md)

```bash
python3 -m unittest discover -s tests -p 'test_manifests.py' -v
python3 -m unittest discover -s tests -p 'test_hook.py' -v
python3 -m unittest discover -s tests -p 'test_state.py' -v
python3 -m unittest discover -s tests -p 'test_delivery*.py' -v
python3 -m unittest discover -s tests -v
```

三项产品成果及必跑检查全部有通过证据后，核对变更与计划映射并汇总。完成记录带上宿主版本、模型、事件、账本对照、用户旅程结果和逐项复验指标。

### T4 · 发布并回读正式版本（OUT-004）

- 以 `v1.7.0` 为候选，因为新增了可见的宿主诊断。同步版本字段和精确 tag 安装示例，补中英文使用说明及发行说明。以干净的候选检出跑规定校验并核对发布包。
- 在验收通过后，将候选提交及精确 tag 推到 `clsaa/littlepowers` 并创建 GitHub 正式发行。远端回读 `main`、tag 指向和正式发行状态，重新核对该 tag 的插件包版本。采用项目现有的 GitHub 插件发行方式。证据 `build:release-candidate`、`host:github-stable-release`。

<!-- littlepowers:contract:v1 -->
```json
{
  "route": "compact",
  "sources": [],
  "scope_delta": {
    "status": "proposed",
    "consequences": ["按用户明确指示，延后剩余 Qoder 桌面和真实 BYOK 实测，沿用既有 Qoder CLI、安装包与本地回退证据。"]
  },
  "baseline": {"requirement": "not_applicable", "source_ids": []},
  "review": {"code_quality_required": true},
  "outcomes": [
    {
      "id": "OUT-001",
      "title": "按成果、依赖、验证和真实阻塞组织可执行计划。仅在明确排期请求下估算，单列已批准的执行窗口，并验证普通与有截止时间的迭代",
      "disposition": "active"
    },
    {
      "id": "OUT-002",
      "title": "doctor 分项呈现插件登记、技能可发现与 Hook 实际注入。以 Codex 和已完成的 Qoder CLI 实测验证会话恢复，验证任务清单缺失时的账本回退。延后余下 Qoder 桌面和真实 BYOK 实测",
      "disposition": "changed"
    },
    {
      "id": "OUT-003",
      "title": "预发前验收进入任务、补充输入、交接和回读结果的脱敏样例。复用 1.6.0 逐项有效证据，重验受影响项，记录复验次数、用户介入次数与验收覆盖",
      "disposition": "active"
    },
    {
      "id": "OUT-004",
      "title": "以版本一致的已验收插件包完成 Littlepowers 的 GitHub 正式发行，并回读远端 tag、发布状态和插件版本",
      "disposition": "active"
    }
  ],
  "fidelity": []
}
```
<!-- /littlepowers:contract -->

<!-- littlepowers:plan-map:v1 -->
```json
{
  "mappings": [
    {"outcome": "OUT-001", "tasks": ["T1"], "evidence": ["test:plan-scheduling"]},
    {"outcome": "OUT-002", "tasks": ["T2"], "evidence": ["test:doctor-observations", "host:startup-compact-resume", "test:unavailable-task-tools"]},
    {"outcome": "OUT-003", "tasks": ["T3"], "evidence": ["interaction:four-step-journey", "test:affected-check-reuse"]},
    {"outcome": "OUT-004", "tasks": ["T4"], "evidence": ["build:release-candidate", "host:github-stable-release"]}
  ]
}
```
<!-- /littlepowers:plan-map -->
