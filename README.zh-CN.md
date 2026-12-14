# Littlepowers


[![CI](https://github.com/clsaa/littlepowers/actions/workflows/test.yml/badge.svg)](https://github.com/clsaa/littlepowers/actions/workflows/test.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Release](https://img.shields.io/github/v/release/clsaa/littlepowers)](https://github.com/clsaa/littlepowers/releases)

[English](README.md)

[下载 v1.9.0](https://github.com/clsaa/littlepowers/releases/tag/v1.9.0) · [安装](#安装本地-v190) · [升级](#更新与回滚)

**[v1.9.0 正式版](docs/releases/v1.9.0.md)** 新增原生 Antigravity 支持（根目录
`plugin.json` 与 `hooks.json`、严格 protojson 的 `SessionStart` 与按
`invocationNum == 0` 门控的 `PreInvocation`、`update_steps` 原生清单镜像、
`invoke_subagent`/`define_subagent`/`swarm` 委派边界、`antigravity-workflow`
原生阶段校验、`schedule` 一次性 Review Lease 唤醒以及 `doctor` 诊断），同时
完整保留 Codex、Claude Code、Qoder 与 OpenCode 兼容。Antigravity 工作流、
Codex Persistent、Claude Code 工作流、Qoder Forge 和 OpenCode 手动阶段可按需使用
[原生工作流检查](references/native-workflows.md)。最终验收仍由根协调者负责。

Littlepowers 是一个同时面向 Antigravity、Codex、Claude Code、Qoder 与 OpenCode 的“按风险规划 + 任务恢复 + 工程纪律”协议。它帮助 Agent 在编码前固定重要决策，在中断后恢复最后一个可靠 checkpoint，并按证据调试、审查重要改动、按实际影响面完成验证；只有并行收益足以覆盖协调成本时，才会建议选择性启用宿主原生子 Agent。

它受 [Superpowers](https://github.com/obra/superpowers) 启发，但不是 fork、没有运行时依赖，也不隶属于 Superpowers 或 obra。

**为什么不选 Superpowers？** Superpowers 对工作普遍施加完整流程礼仪；Littlepowers 按风险伸缩礼仪：一行修复仍是一行修复，小而有决策的改动走 brainstorm → plan，只有存在重大未决问题时才走 brainstorm → spec → design → plan。规划边界使用显式 Review Lease，不再假设每份产物都必须停下。30 秒上手：

```text
使用 Littlepowers 先 brainstorm 这个边界明确的 API 变更，直接写 plan，然后实现并验证。
```

## 工作深度

Littlepowers 根据未解决的决策和失败风险选流程，不根据文件数量或模型推理档位选流程：

| 路径 | 适用情况 | 产物 |
| --- | --- | --- |
| Direct | 目标和实现方式都明确 | 无；长任务可只创建执行 ledger |
| Lean plan | 小而边界明确，但仍需做一个真实决策并形成可执行计划 | brainstorm → plan |
| Compact | 有少量相关决策需要固定 | 一份 shape brief |
| Full | 用户明确要求，或仍有实质性的架构、安全、迁移、跨系统、不可逆操作或高回滚成本决策 | brainstorm → spec → design → plan |

持久产物默认写入 `docs/littlepowers/...`。只有最新用户请求或当前仓库规则明确指定“新 workflow artifact”的根目录时才使用其他路径；已有目录、反向链接、历史文件或带旧工具品牌的路径不会自动覆盖默认值。

Lean、Compact 与 Full 的规划产物可以形成确定性的 Review Gate。最新请求只会选择一种策略：

| 审核策略 | 含义 |
| --- | --- |
| `blocking` | 要求讨论、设计、等待，或意图有歧义：展示产物并等待显式批准 |
| `implementation_mandate` | 已要求实现一个固定且边界明确的 Lean/Compact 结果：门禁通过后连续执行 |
| `windowed` | 等待用户指定时长；未观察到介入时才继续同一个未变目标 |
| `unattended` | 用户明确要求对这个未变目标不要询问或停顿：连续执行 |

单说“端到端”不等于无人值守授权。更正、暂停、替换、未解决问题、拟议 scope delta、产物变化或 Contract 漂移都会停止自动续跑。审核授权也不会授权 commit、push、PR、发布、部署、破坏性操作、秘密访问或扩大权限。

所有路径都会把最新请求以及已批准的 PRD、交互稿、原型、截图集或契约绑定为完整结果。Contract 来源必须在整个 workflow 内保持为稳定的验收输入：不得绑定计划将修改的文件、测试、fixture、生成截图、run card 或实现证据；没有稳定父文件时，由经审核的 Outcome 记录承载最新请求。Agent 不得自行拆成更小的产品切片或技术切片；任何 `Added / Changed / Deferred / Removed` 范围变化都必须突出展示并单独获得批准，没有变化则明确记录 `No scope delta`。实现过程是同一个完成定义下的连续工作流；任务、checkpoint、回滚单元和小提交只负责顺序与安全恢复，不是分期交付。UI 一致性必须对比用户批准的基线，实现自己生成的截图只能用于防回归。

被追踪的工作使用 Outcome Lock 1.3：经审核的 Contract 记录稳定 `OUT-###` ID 和显式父来源摘要；Plan Map 必须在执行前把每个活跃 ID 映射到任务与证据；Verification Record 分别保存工作单元符合性、批准结果一致性和代码质量。Schema 4 把这些检查与持久化 Review Lease 组合起来，在来源漂移、覆盖不完整或 Review Gate 未解决时阻止执行。它无法推断经审核 Contract 本身遗漏的语义，因此阶段审核仍负责契约的语义完整性。

在 Antigravity 中，任务清单可镜像到原生 `update_steps`（最多 12 条）；在 Codex 中镜像到 `update_plan`（在 Claude/Qoder 中使用 Task/Todo 工具，OpenCode 中镜像到其 todo 工具），让计划显示在宿主界面上；Markdown 计划文件仍是持久事实源。

另有三个按条件触发的能力：

- **系统化调试**：先复现和定位最早偏差，再一次验证一个假设；仅要求诊断时不修改代码；
- **按影响面验证**：完成声明必须有最新证据；局部回滚单元只跑 focused checks，共享契约或发布边界才补 broad checks，不因小改动默认跑全量测试；
- **轻量审查**：在用户要求、集成 worker 结果、共享行为里程碑或高回滚成本时，分别给出工作单元符合性、完整目标一致性与代码质量结论；孤立小改动可只做结构化自审。

这些能力本身不会创建 Agent、选择模型、强制 TDD 或要求输出隐藏推理；Antigravity、Codex、Claude Code、Qoder 与 OpenCode 使用同一份实现。

子 Agent 是一项独立且默认关闭的门禁。Littlepowers 最多在计划稳定后、故障已复现且出现独立证据路径后，或重要多视角审查前评估一次；未决范围、顺序依赖、同文件/共享资源、小任务、破坏性操作和外部状态都会否决并行。只有至少两个已就绪工作包能独立验收，且关键路径或上下文隔离收益明确高于启动、冲突、集成与复核成本时，协调 Agent 才会提出一次建议。建议包含角色，以及基于当前宿主实际接口的 Host Capability Snapshot：原生机制、fresh/fork/team 上下文、有效模型/effort、隔离、权限/工具边界、可恢复性与 leaf 约束，同时列明收益、风险和单 Agent 退路。获得当前工作单元的明确授权前，不会启动 worker。

获授权的 worker 都是 leaf Agent。模型与 effort 默认继承；不会自动选择最大 effort、Codex Ultra、Qoder Ultimate、Claude Agent Teams、Qoder Agent Teams 或 Antigravity Swarm。Antigravity、Codex、Claude Code 与 Qoder 只使用当前原生 worker 接口实际暴露的控制；并发修改必须使用 worktree 或同等级隔离。根协调 Agent 始终独占 ledger 写入、集成、验收、共享 broad test 和最终完成声明。显式 snapshot 校验器只在收益门禁通过后运行，不探测宿主、不启动 Agent、不访问网络，也不给普通路径增加工作。

被追踪的任务会写入当前 worktree 下的 `.littlepowers/state.json`。Schema 4 状态包含协议版本、Outcome Lock 摘要、Review Lease 策略及有界门禁审计、workflow ID、单调递增 revision，以及可选的、基于证据的进度。成功的规划 resolution 会绑定原始 key、路径、字节和声明的父来源摘要；Contract bind 与 Plan validation 各自只消费对应边界一次，因此复制到新路径或修改来源都不能复用旧批准。进度应写成里程碑或验收项计数，不能根据时间和文件数量猜百分比。旧 revision 写入会失败，不会覆盖新进度。

三个只读 Hook 负责提供状态：

- `SessionStart` 会在启动、恢复、清空、压缩、受支持的分叉和 Qoder CLI `/new` 时重新读取检查点。新会话与分叉不继承执行权限，继续前应核对当前根目录和交接状态。
- `UserPromptSubmit`（以及 Antigravity 按 `invocationNum == 0` 门控的 `PreInvocation`）：每个受支持的新提示前提供更短的提醒；
- `SubagentStart`：在暴露该事件的宿主上标记父任务由协调 Agent 写入、worker 只读（Antigravity 与 OpenCode 依赖启动提示中的完整所有权边界）。

自动 Hook 恢复具有根亲和性：只有发现的 ledger 根目录本身是 Git 仓库或 worktree 根时才注入。用于管理多个仓库的非 Git 父目录仍可显式运行 state CLI 和 Project Workflow Index，但它的 ledger 不会被猜测并注入从该父目录启动的每个任务。

另外三个边界工具平时保持休眠：

- **工作区交接**：只校验显式指定的另一根目录和活跃 workflow，取消源 ledger 并留下目标指针；它不会扫描兄弟 worktree，也不能改变当前任务根目录。后续必须在目标目录新建任务或会话并重新核验；
- **评审快照**：仅在“广泛且未提交”的候选改动需要防止评审对象漂移时显式运行，返回不含文件内容的有界哈希 token。Hook 不扫描 Git、不哈希项目文件。
- **Project Workflow Index**：最多登记 16 个显式指定、属于同一 Git 仓库的 worktree；只有调用 `project-status` 时才读取其当前分支和 ledger 摘要，不发现、不调度、也不写入成员 workflow。

过大的重要评审可以按信任边界、状态所有权或回滚边界分区，再由一个验收负责人统一汇总共享接口证据一次。评审技能本身不创建 reviewer、不选择模型；只有独立的 Delegation Gate 获得授权后，才可通过宿主原生 worker 接口执行。普通路径没有交接、快照或额外模型调用成本。

## 项目自适应交付

有依赖或不确定性的工作，先推演用户完整路径、共享接口、历史数据和失败恢复，
用项目证据验证高返工风险的假设，再排列实施顺序。任务按完整可验收结果归组，
编辑、命令、检查和回滚步骤放在任务内部；不强制固定任务数、wave 或额外规划文档。

当存在可复用经验或反复出现的成本时，可维护一份项目交付档案，记录影响边界、
检查目录、实际成本和改进记录。按需调用的纯建议器根据当前影响与逐检查证据提出
运行/复用建议；未知影响、环境变化或证据失效不能跳过验证。仓库必需检查、审批、
验收和完成门禁不变。明确的小改动不强制创建档案或调用辅助器。

自迭代覆盖规划、设计、实现、测试、验收和恢复，采用“候选 → 试用 → 生效 → 停用”
闭环：先声明收益指标和不变的质量条件，实际证据满足后才在匹配条件下自动采用；
负收益或失效时退回仍有效的策略或保守默认，不回滚业务数据。不会因此开启子 Agent、
改变模型、扩大权限或自动发布，也没有后台循环和额外模型调用。详见
[协议与边界](references/project-adaptive-delivery.md)和
[评测方式](evals/README.md#project-adaptive-delivery-evaluation)。

## 能力边界

Outcome Lock 与 Review Lease 能确定性拒绝来源漂移、已声明 ID 缺失、无效范围状态、不完整 fidelity、过期门禁重放和虚假完成转换；但它们不能强迫模型从自由文本中提取全部语义、阻止同一轮 steering、覆盖最新用户请求、在不检查最新可见对话时推断“无人介入”，也不能让运行中的任务热加载替换后的插件。非 Git ledger 根目录不会自动获得 Hook 恢复，应显式调用 state CLI。Codex 中，如果消息必须等当前运行结束再处理，请使用 Queue。

暂停中的 workflow 不会因为普通实现提示而自动恢复；必须先完成显式 `resume`。超过 30 天未更新的 ledger 会标记为按时间过期，需先与当前代码和最新请求核对，再决定是否继续。

宿主唤醒是可选能力：Antigravity 可在 `schedule` 可用时设置同会话一次性定时器（`TimerCondition: "any"`）；Codex 需要可调用的同任务一次性 Scheduled Task；Claude Code 需要可选的精确会话 runner；Qoder/OpenCode 当前手动恢复。callback 丢失不会丢失持久门禁。新版 Qoder 文档已定义 `QODER_PLUGIN_ROOT` 以及 SessionStart、UserPromptSubmit、SubagentStart 事件。每个获授权 worker 仍必须携带完整所有权边界，因为 Hook 可能被信任设置或组织策略禁用，它只是纵深防护，不是启动授权。

一个 worktree 只支持一个活跃的顶层 workflow。并行的独立目标应使用不同 worktree。Ultra 或 Claude dynamic workflows 中，只有根协调 Agent 写 ledger；worker 返回证据。Claude dynamic workflow 只能作为已批准 Littlepowers plan 的执行适配器，不能成为第二个产品范围或验收权威。

### 并行 worktree 总览

显式选择一个 Git worktree 作为管理根目录，只登记需要汇总的同仓库
worktree，然后按需查看：

```bash
python3 <state-cli> --root /project project-register \
  --member-root /project-search --label search
python3 <state-cli> --root /project project-status
python3 <state-cli> --root /project project-status --json
python3 <state-cli> --root /project project-unregister \
  --member-root /project-search
```

管理根目录始终显示在结果中。`.littlepowers/project-index.json` 只保存规范化
根路径、可选标签、时间戳和独立 revision。status 每次从显式根目录读取当前
branch、workflow、phase、progress、next action 与 Review Gate 摘要。worktree
被删除、被外部仓库替换或 ledger 损坏时，只产生一条错误记录；健康成员仍会
显示，索引不会被静默裁剪，也不会 resume 任何任务。Hook 永远不读取索引，
因此不使用时没有普通提示成本。它只是项目总览，不是在同一 checkout 中支持
多个 workflow，也不替代 `handoff`。

真正跨工作区时，应先在目标根目录创建活跃 workflow，再用两端明确的 workflow ID 与 revision 交接源 workflow，随后到目标根目录的新任务或会话继续。普通 phase 变化、状态问题和 compaction 不使用 handoff。

Littlepowers 可独立运行。若把它和 Superpowers 同时设为默认 router，可能产生重复或冲突的规划指令。并排评估时应显式调用其中一个带 namespace 的 router，不要在同一仓库同时加入两套持久规则片段。

完整边界见[能力矩阵](docs/capability-matrix.md)。

## 环境要求

- Antigravity（`agy` CLI、Antigravity 2.0 桌面端或 Antigravity IDE）、Codex、Claude Code、Qoder CLI（或 Qoder IDE）、OpenCode 之一
- Python 3.9+
- Windows 上安装 Git Bash

## 安装本地 v1.9.0

将 [`littlepowers-v1.9.0.zip`](https://github.com/clsaa/littlepowers/releases/download/v1.9.0/littlepowers-v1.9.0.zip) 解压到固定位置，只运行对应宿主的命令。
外层目录是 Codex 本地市场，里面的 `littlepowers` 是插件目录（根目录含 Antigravity 所需的 `plugin.json` 与 `hooks.json`）。已有同名市场时，
先按[更新与回滚](#更新与回滚)处理旧版本。可用 [SHA256SUMS](https://github.com/clsaa/littlepowers/releases/download/v1.9.0/SHA256SUMS) 校验两个安装包。

```bash
# Antigravity (CLI / App 2.0 / IDE)
agy plugin install /absolute/path/littlepowers-v1.9.0/littlepowers

# Codex
codex plugin marketplace add /absolute/path/littlepowers-v1.9.0
codex plugin add littlepowers@littlepowers

# Claude Code
claude plugin marketplace add /absolute/path/littlepowers-v1.9.0/littlepowers
claude plugin install littlepowers@littlepowers

# Qoder CLI
qoder plugins install /absolute/path/littlepowers-v1.9.0/littlepowers
```

Qoder 桌面版使用独立的 [`littlepowers-qoder-v1.9.0.zip`](https://github.com/clsaa/littlepowers/releases/download/v1.9.0/littlepowers-qoder-v1.9.0.zip)。检查 Hook 后新建会话。

## 安装到 Antigravity

Antigravity CLI（`agy`）、Antigravity 2.0 应用与 Antigravity IDE 共用根目录原生插件布局（`plugin.json`、`hooks.json` 与 `skills/*/SKILL.md`）。

使用 tag 固定的本地检出安装精确版本：

```bash
git clone --depth 1 --branch v1.9.0 \
  https://github.com/clsaa/littlepowers.git \
  /absolute/path/littlepowers-v1.9.0
agy plugin validate /absolute/path/littlepowers-v1.9.0
agy plugin install /absolute/path/littlepowers-v1.9.0
```

也可直接放到 `~/.gemini/config/plugins/littlepowers/`（全局）或通过 `.agents/plugins.json`（工作区）登记。新建对话并在 `agy plugin list` 或 Customizations 页面确认 11 个技能和 `littlepowers` Hook 已启用。

显式调用：

```text
使用 using-littlepowers 技能，按完整的 brainstorm、spec、design、plan 流程设计并实现这个功能。
```

检查状态：

```text
使用 managing-littlepowers 技能运行 doctor，并显示当前 workflow。
```

Littlepowers 刻意不在插件内捆绑 always-on 的 `rules/AGENTS.md`，使仓库级默认路由保持可选，避免与其他工作流插件冲突。需要默认路由时，将 [AGENTS.md 片段](assets/agents-snippet.md)复制到项目的 `AGENTS.md`（或 `GEMINI.md`）。

在 Antigravity 中，根目录 `hooks.json` 通过严格 protojson 协议（`injectSteps` 或静默 `{}`）注册只读的 `SessionStart` 与 `PreInvocation`（按 `invocationNum == 0` 无状态门控）。原生任务清单通过 `update_steps`（最多 12 条）镜像；可选委派使用 `invoke_subagent`/`define_subagent`（`EnableSubagentTools: false` 实现真实叶子限制、`Workspace: "share" | "branch"` 实现写入隔离），`/swarm` 需显式发起并单独审批；显式 `windowed` Review Gate 可使用单次非常驻 `schedule` 定时器（`TimerCondition: "any"`）。

## 安装到 Codex

1.4.1 新增原生任务清单镜像：有多个实际步骤时，使用当前宿主暴露的
任务工具展示进度；恢复时按稳定 ID 去重，工具缺失或用户修改导致冲突时明确
提示。不会创建侧栏新会话、开启子 Agent 或改全局配置，文件和 Outcome Lock
仍是验收依据。参见[原生清单适配说明](references/native-task-mirror.md)，
其中包含 Claude 新模型的 `CLAUDE_CODE_ENABLE_TODO_TOOLS=1` 可选启用方式。

Codex CLI 0.152.0 起默认关闭计划工具。需要原生清单时，在 Codex `config.toml`
根级添加 `tools.update_plan.enabled = true`（已有 `[tools.update_plan]` 表则设置
其中的 `enabled = true`），随后新建会话；若桌面端仍沿用旧配置，再重启应用。
这不会更改模型/思考强度或开启子 Agent，Littlepowers 不会未经允许自动修改配置。

使用以下命令固定到正式版标签。

```bash
codex plugin marketplace add clsaa/littlepowers --ref v1.9.0
codex plugin add littlepowers@littlepowers
```

新建任务后，用 `/hooks` 检查并信任 Hook。显式调用：

```text
$littlepowers:using-littlepowers 请使用完整的 brainstorm、spec、design、plan 流程设计并实现这个功能。
```

检查状态：

```text
$littlepowers:managing-littlepowers 运行 doctor，并显示当前 workflow。
```

Queue 可延迟发送跟进消息。在[支持持续模式的桌面版本](https://learn.chatgpt.com/docs/long-running-work?surface=app)中，
`/goal` 与 `/persistent` 都可以开启持续执行。部分客户端仍使用带独立目标的旧版 Goal。
保持一个已批准目标，暂停、用户纠正和待审边界在两种模式下都有效。

## 安装到 Claude Code

使用 tag 固定的本地 marketplace 安装精确版本：

```bash
git clone --depth 1 --branch v1.9.0 \
  https://github.com/clsaa/littlepowers.git \
  /absolute/path/littlepowers-v1.9.0
claude plugin marketplace add /absolute/path/littlepowers-v1.9.0
claude plugin install littlepowers@littlepowers
```

重启会话或执行 `/reload-plugins`，检查并启用 Hook。显式调用：

```text
/littlepowers:using-littlepowers 请使用完整的 brainstorm、spec、design、plan 流程设计并实现这个功能。
```

检查状态：

```text
/littlepowers:managing-littlepowers 运行 doctor，并显示当前 workflow。
```

可选的持久规则分别在 [AGENTS.md 片段](assets/agents-snippet.md)和 [CLAUDE.md 片段](assets/claude-snippet.md)。只想在当前项目生效时，请写入项目文件，不要写入全局配置。只有在显式授权 `windowed` 且已经打开未来门禁、同时掌握当前 Claude 会话 UUID 时，才可选地启动一个私有 sleeper：

```bash
python3 /path/to/littlepowers/scripts/littlepowers_review_runner.py schedule \
  --root /canonical/project/root --workflow <workflow-uuid> \
  --gate-revision <opened-revision> --session <session-uuid>
```

它在截止时最多调用一次正常的 `claude -p --resume <session-uuid>`，不保存模型输出、不重试，也不绕过现有权限。拿不到精确会话 UUID 时应手动继续。

用 runner 的 `status` 单独查看 `gate_outcome`。即使进程退出码为 0，原审批也可能仍然开放。
无法恢复原会话或原工具限制时，按[手动恢复说明](references/review-lease.md)处理。

## 安装到 Qoder

Qoder CLI 与 Qoder IDE 共用同一套插件结构。

Qoder 桌面版请下载 [`littlepowers-qoder-v1.9.0.zip`](https://github.com/clsaa/littlepowers/releases/download/v1.9.0/littlepowers-qoder-v1.9.0.zip)，
在 **扩展 → 添加插件 → 导入插件** 中导入。
在新任务中选择本机工作区，即可使用工作区恢复。

使用 tag 固定的本地检出安装精确版本：

```bash
git clone --depth 1 --branch v1.9.0 \
  https://github.com/clsaa/littlepowers.git \
  /absolute/path/littlepowers-v1.9.0
qoder plugins install /absolute/path/littlepowers-v1.9.0
```

本地检出可用 `qoder plugins install /path/to/littlepowers` 安装。npm 包也提供 `qodercli` 命令。
重启会话或执行 `/plugins reload`，先检查插件 Hook 再信任。Qoder IDE 通过 Marketplace
面板安装或导入本地插件目录。在每个客户端分别核实 Hook 是否实际送达。

显式调用：

```text
/using-littlepowers 请使用完整的 brainstorm、spec、design、plan 流程设计并实现这个功能。
```

检查状态：

```text
/managing-littlepowers 运行 doctor，并显示当前 workflow。
```

仓库级默认规则可复制 [AGENTS.md 片段](assets/agents-snippet.md)，Qoder 会自动读取 `AGENTS.md`。Qoder 当前没有经过验证的精确会话 Review Lease 调度器，因此计时门禁到期后手动恢复。新版 Qoder 文档已定义插件 Hook 子进程的 `QODER_PLUGIN_ROOT`，并列出 SessionStart、UserPromptSubmit 与 SubagentStart；当信任设置或组织策略禁用这些事件时，完整 worker 所有权边界仍是必需的。

## 安装到 OpenCode

使用本地解压包时，在 `opencode.json` 的 `plugin` 数组中加入以下
[插件路径](https://opencode.ai/docs/plugins/)，并替换为实际的绝对路径。

```json
{
  "plugin": ["file:///absolute/path/littlepowers-v1.9.0/littlepowers/.opencode/plugins/littlepowers.js"]
}
```

若从已发布的 Git 标签安装，则使用以下条目。

```json
{
  "plugin": ["littlepowers@git+https://github.com/clsaa/littlepowers.git#v1.9.0"]
}
```

重启 OpenCode，在支持该命令的版本上运行 `opencode debug skill`。确认 11 个 Littlepowers 技能及其路径都指向预期安装目录。技能发现与只读恢复应分别验证。

通过技能名显式调用：

```text
使用 using-littlepowers 技能，按完整的 brainstorm、spec、design、plan 流程设计并实现这个功能。
```

仓库级默认规则可复制 [AGENTS.md 片段](assets/agents-snippet.md)，OpenCode 会自动读取 `AGENTS.md`。OpenCode 当前没有经过验证的精确会话 Review Lease 调度器，因此计时门禁到期后手动恢复。OpenCode 没有与 SubagentStart 对应的事件，worker 只读标记不会注入；根协调 Agent 独占写入仍是协议约定。

## 使用方式

说明你想要的结果和规划深度：

```text
使用 Littlepowers 实现这个明确的迁移脚本。它可能跨多轮，请跟踪进度，但不要创建规划文档。
```

```text
使用 Littlepowers 先 brainstorm 这个边界明确的小改动，跳过独立 spec/design，直接写 plan，然后实现并验证完整结果。
```

```text
使用 Littlepowers 的 compact shaping 处理这个 API 变更，然后实现并验证。
```

```text
使用完整的 Littlepowers 流程：brainstorm 备选方案、写 spec、做 design、写 plan，然后实现并验证。
```

用自然语言说明你希望的审核方式：

```text
每份规划产物都和我讨论，并等待我的批准。
```

```text
这个边界明确的小改动已经批准实现：brainstorm 后直接写 plan，然后连续执行，不要再停一次。
```

```text
每份规划产物后等待 15 分钟；如果我没有介入，只继续到下一阶段，然后恢复阻塞审核。
```

```text
无人值守完成这个未变目标；不要在规划边界询问我。
```

也可以显式授权一个边界明确的委派单元：

```text
使用两个宿主原生子 Agent，分别做独立的架构审查和安全审查；然后由根协调 Agent 集成并验证结论。
```

否则 Littlepowers 保持单 Agent；只有高收益门禁通过时才会询问一次。

工程纪律能力也可以单独调用：

```text
使用 Littlepowers 只诊断这个失败的测试，不要修改代码：先复现，定位最早的偏差，给出有证据支持的原因。
```

```text
只读审查这个已集成的改动，然后按它实际的回滚边界验证每一条完成声明。
```

被跟踪的任务进行期间：

- 相关的更正会更新当前 workflow 并继续；
- 对近期活跃 workflow 的状态或旁路问题，先回答再回到记录的下一步；开放门禁随后仍按持久化策略处理，不能被静默消费；
- 任何更正、暂停、替换或不确定性，都会先取消自动续跑，再修改 workflow；
- 无关工作保留 ledger，移到旁路任务或独立 worktree；
- 替换目标会归档旧 ledger；
- 暂停和恢复都是显式状态转换。

真正的跨工作区转移：先在目标根目录创建活跃 workflow，再用两端明确的 workflow ID 与 revision 交接源 workflow，然后从目标根目录的新任务或会话继续。普通 phase 变化、状态问题和 compaction 不使用 handoff。

暂停的 workflow 不会从普通实现提示中恢复；超过 30 天的 ledger 按时间过期，需先核对后才能继续。router 始终服从最新用户请求，意图明确时不需要特殊的取消用词。

## 更新与回滚

先保存检查点，结束或暂停活跃工作流，再更换插件。登记版本、市场来源和安装缓存可能不同。
如果正在运行的技能路径消失或版本冲突，停止使用原会话。新建会话并确认唯一实际加载的根目录，重读技能后再写入。
v1.8.0 与 v1.9.0 共用 schema 4 和协议 1.3。回退时重新安装已知的 v1.8.0，
在新会话中复查 `context`。

第一次成功写入 schema 4 前，会在 `.littlepowers/archive/` 下创建一个带
`pre-schema4-v<schema>` 后缀的精确原始 ledger 归档。1.2 runtime 不能读取
schema-4 当前 ledger；若要回退到 1.2，应先取消开放的 Review Gate，并暂停或完成任务，
把该精确的 schema-3 归档恢复为 `state.json`，再安装旧版本。不能直接手改或降级
活跃 ledger，也不能在活跃任务中热替换插件。

以下示例将已有安装升级至 `v1.9.0`。如需回滚，将版本标签和检出路径中的版本换成 `v1.8.0`。完成后新建会话。

Antigravity 重新安装对应 tag 检出：

```bash
git clone --depth 1 --branch v1.9.0 \
  https://github.com/clsaa/littlepowers.git \
  /absolute/path/littlepowers-v1.9.0
agy plugin uninstall littlepowers
agy plugin install /absolute/path/littlepowers-v1.9.0
```

在 Codex 中重新指定插件市场的版本标签。

```bash
codex plugin remove littlepowers@littlepowers
codex plugin marketplace remove littlepowers
codex plugin marketplace add clsaa/littlepowers --ref v1.9.0
codex plugin add littlepowers@littlepowers
```

Claude Code 使用独立的标签检出目录作为插件市场。

```bash
git clone --depth 1 --branch v1.9.0 \
  https://github.com/clsaa/littlepowers.git \
  /absolute/path/littlepowers-v1.9.0
claude plugin uninstall littlepowers@littlepowers
claude plugin marketplace remove littlepowers
claude plugin marketplace add /absolute/path/littlepowers-v1.9.0
claude plugin install littlepowers@littlepowers
```

Qoder CLI 直接安装同一个 tag 检出：

```bash
git clone --depth 1 --branch v1.9.0 \
  https://github.com/clsaa/littlepowers.git \
  /absolute/path/littlepowers-v1.9.0
qoder plugins uninstall littlepowers
qoder plugins install /absolute/path/littlepowers-v1.9.0
```

OpenCode 将 Git 插件 URL 后缀设为 `#v1.9.0`，必要时强制刷新包缓存并重启。任何宿主更新后都应新建任务/会话，确认 11 个技能并运行管理技能的 `doctor`；插件 reload 不等于 ledger 迁移。

## 隐私与安全

- 无遥测、无运行时网络访问、无对话 transcript 解析；
- Hook 只读 ledger，错误时 fail-open；
- 统一拒绝 Git tracked state、链接/reparse point、异常所有权或写权限、非普通文件，以及读取或序列化后超过 64 KiB 的 state；
- POSIX 写事务逐级固定 workspace 路径和已验证的 state 目录，再相对该目录执行 lock、state 和 archive I/O；中间路径或最终目录被并发替换也不会把写入导向外部；
- 协议 artifact 只接受规范化的 Markdown 相对路径；显式父来源和证据仅在生命周期门禁通过有上限的安全 reader 加载，路径越界、链接、特殊文件、替换竞态和超限输入都会被拒绝，Hook 不会打开或哈希这些文件；
- 可选 review snapshot 只读并受路径数、Git 输出、文件字节数和超时限制，只返回哈希与计数，Hook 永远不会调用它；
- Review Lease 只在阶段转换时检查显式规划产物与已声明的 Outcome Lock 文件；Hook 不计算截止时间、不哈希产物，也不调度工作；
- 可选 Claude runner 只创建一个被忽略的私有 job，单次 sleep、无轮询，以正常权限唤醒精确会话，丢弃输出且不重试；它不是 daemon；
- 写入使用跨进程锁、workflow ID、预期 revision、原子替换和替换前归档；
- Review Lease 只授权未变目标的持久化规划转换。启动子 Agent 另需当前工作单元的明确授权，而且绝不因此获得 commit、push、PR、部署、发布、公开仓库、破坏性操作、秘密访问、权限变更或外部写入权限。Claude dynamic workflow 中，已批准的 Littlepowers plan 是唯一产品范围权威，宿主 workflow 只能作为它的执行适配器。

详见[安全模型](docs/security-model.md)和[模型兼容报告](docs/model-compatibility.md)。通过[安全政策](SECURITY.md)报告漏洞。

## 模型兼容性

Littlepowers 在普通路径不选择模型或 effort。调试、审查与验证只要求可观察证据和简洁结论，不要求输出 chain-of-thought；它们按条件触发，不会在每个提示里重复整套流程。只有子 Agent 获得精确授权后，协调 Agent 才可通过当前宿主接口传入该角色所需且受支持的 worker 配置；默认仍为继承。

Outcome Lock 与 Review Lease 只在 bind、park/resolve、阶段转换、resume/readiness、verification 与 completion 边界增加本地 JSON 校验和 SHA-256。普通路由不会启动独立模型调用、Agent、能力探测、后台扫描、自动测试、scheduler 或 effort 覆盖，也不会读取详细 delegation reference；规划门禁会增加少量工具/续写轮次，因此存在有限的墙钟开销。只有显式 `windowed` 策略可能唤醒一次已配置宿主，它不会选择 reviewer 或模型。收益门禁后的 Host Capability Snapshot 校验器只接受显式事实，不做发现或网络访问。运行成本与显式绑定文件和声明行数成正比，与仓库大小无关，因此不会与当前 Codex、Claude Code 或 Qoder 模型发生模型参数冲突。获授权的并行执行会有意增加 worker token、延迟和集成成本，只有预期收益更高时才建议使用。

- Codex 默认继承当前设置。评测脚本只有在显式指定时才请求特定模型、推理强度或多代理开关。
- Claude Code 的任务工具取决于模型、前后台、供应商和组织策略。切换后重新读取当前任务清单。
- Qoder 通过 `/model` 或 `--list-models` 解析当前模型；Littlepowers 使用 Auto/继承或有理由的宿主相对 tier，不固化滚动 provider 模型列表；
- 历史 GPT-5.6 Sol 与 Ultra 证据仍保留，但本次迭代不声称已经完成最新宿主上的认证委派实现验证。

## 故障排查

[1.4.0 候选版真实 Codex 测试](evals/results/2026-09-20-v1.4.0-codex-live.md)覆盖小改动路由、批准门禁、中断与恢复，并修复了把 worker 指令误报为原生 leaf 限制的问题。当前宿主无法提供有效工具禁用或深度限制时，委派会回退为单 Agent。

Antigravity、Codex、Claude Code、Qoder 和 OpenCode 可用 `doctor --host-observations` 分别报告当前
会话的插件登记、技能发现和 Hook 实际注入情况。输入格式及宿主任务清单不可用时
的账本恢复方式见[管理技能](skills/managing-littlepowers/SKILL.md)。
用 `doctor --check-launcher` 单独检查当前 PATH 下的 Hook 启动器。启动器不可用或版本冲突会单列报告，不改变账本健康检查的退出码。

先运行管理技能的 `doctor` 流程。常见原因：

- 插件或 Hook 未被信任、被禁用，或被组织策略拦截；
- Python 3 不可用，或 Windows 上缺少 Git Bash；
- 提示运行的 worktree 或非 Git 目录与 ledger 不一致；
- ledger 被 Git 跟踪、是链接、格式损坏、超过大小上限，或 artifact 路径越界；
- 另一个协调者推进了 revision——重新加载，不要用旧 revision 重试；
- Review Gate 仍是 `waiting`，或因产物、Contract、Plan Map、scope、baseline 或最新对话变化而成为 `blocked`——检查 `review-status`，不要绕过；
- 计时 callback 没有启动——当前 Codex surface 可能没有同任务一次性调度能力、Claude 会话 UUID 不可用，或 Qoder/OpenCode 需要手动恢复；持久门禁仍可恢复；
- 活跃任务期间插件缓存被替换。新建会话，确认实际加载目录后再恢复。
- Claude Code 仍在使用旧缓存的插件——更新并 reload；
- Antigravity 中确认 `agy plugin validate /path/to/littlepowers` 通过，根目录存在 `plugin.json` 和 `hooks.json`，且 Customizations 页面启用了插件；
- Codex 中计划没有出现在界面里——检查 `tools.update_plan.enabled = true`，新建会话后确认工具已暴露且镜像调用成功。单独写 Markdown 不会生成原生清单；CLI 原生事件与桌面实际显示需要分别验证；
- Qoder 中应确认 Hook 已被信任/策略允许，并确认插件命令解析文档化的 `QODER_PLUGIN_ROOT`；OpenCode 需要确认 `opencode.json` 中的插件条目指向刷新后的安装。

[能力矩阵](docs/capability-matrix.md)区分预期限制与故障。

## 开发与验证

```bash
python3 -m unittest discover -s tests -v
python3 -m compileall -q scripts hooks tests
agy plugin validate .
claude plugin validate --strict .
qoder plugins validate .
```

发布检查还会运行随附的 Codex 技能与插件校验器。GitHub Actions 在 Linux、macOS、Windows 上运行 state 与 Hook 测试套件，并在 Linux 上运行固定版本的 Claude Code 校验。

提交 PR 前请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 卸载

Antigravity：

```bash
agy plugin uninstall littlepowers
```

```bash
codex plugin remove littlepowers@littlepowers
codex plugin marketplace remove littlepowers
```

```bash
claude plugin uninstall littlepowers@littlepowers
claude plugin marketplace remove littlepowers
```

Qoder CLI 使用 `qoder plugins uninstall littlepowers` 单独卸载此插件。

OpenCode 从 `opencode.json` 的 `plugin` 数组中删除对应的本地或 Git 插件条目，然后重启。

同时删除你手工复制到 `AGENTS.md` 或 `CLAUDE.md` 的片段。卸载不会删除 `.littlepowers`；只有在不再需要恢复记录并确认准确 workspace 后，才清理该目录。

## 许可与灵感

Littlepowers 以 MIT 许可发布。设计参考了同为 MIT 许可的 Superpowers v6.1.1。Littlepowers 不是 fork，未获得 Superpowers 或 obra 的认可，是一份专注于按风险规划与有界恢复的独立实现。详见[灵感与出处](docs/inspiration.md)。

## 1.4.2 验证证据的新鲜度

在运行检查之前，用 `verification-inputs --file <path>` 显式捕获相关文件，
需要确认删除时用 `--absent <path>`，然后运行检查并将快照原样写入
Verification Record 的 `inputs`。记录验证及完成时都会重新核对声明的
文件和已批准计划的精确路径、完整字节及嵌入来源；拒绝操作不改变状态或修订号。
仅人工完成且无项目文件的结果可用 `--manual-reason` 写明理由。

旧验证记录可读取，但升级后完成工作需要重新捕获输入、重新运行检查并记录证据，
不能给旧结果补上当前哈希。请在新任务或会话边界升级，不要混用运行时版本。
哈希仅覆盖显式声明的文件字节和缺失状态，不证明测试执行，不自动覆盖其他文件、
环境或宿主 Hook。隐藏路径等不受支持的输入必须另行说明限制。
详见[范围与迁移](references/outcome-lock.md#verification-input-freshness-142)。

## 按需执行效率（1.5.0）

大输出、独立检查及重复状态观察可按需使用[执行效率协议](references/execution-efficiency.md)：先保存完整证据，再返回检查覆盖、关键问题、视觉引用和语义变化。辅助器只提出摘要与 cursor，宿主负责工具、时限和取消，root 在正常边界保存；不新增监控器、遥测或审批权威。能力缺失时明确降级，保存不等于报告送达。本地夹具及已验证的 Linux 进程终止不代表浏览器或所有宿主均已验证。
