# Littlepowers


[![CI](https://github.com/clsaa/littlepowers/actions/workflows/test.yml/badge.svg)](https://github.com/clsaa/littlepowers/actions/workflows/test.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Release](https://img.shields.io/github/v/release/clsaa/littlepowers)](https://github.com/clsaa/littlepowers/releases)

[简体中文](README.zh-CN.md)

[Download v1.9.0](https://github.com/clsaa/littlepowers/releases/tag/v1.9.0) · [Install](#install-the-local-v190-package) · [Upgrade](#update-and-roll-back)

**[v1.9.0](docs/releases/v1.9.0.md)** adds native Antigravity support (root
`plugin.json` and `hooks.json` with strict protojson `SessionStart` and
`invocationNum == 0`-gated `PreInvocation`, `update_steps` checklist mirroring,
`invoke_subagent`/`define_subagent`/`swarm` delegation boundaries,
`antigravity-workflow` native checks, `schedule` one-shot Review Lease wake-up,
and `doctor` surface diagnostics) while preserving full Codex, Claude Code,
Qoder, and OpenCode compatibility. [Native workflow checks](references/native-workflows.md)
are optional for Antigravity workflows, Codex Persistent, Claude Code workflows,
Qoder Forge and manual OpenCode runs. Only the coordinator can accept results.

Littlepowers is a proportional planning, recovery, and engineering-discipline protocol for Antigravity, Codex, Claude Code, Qoder, and OpenCode. It helps an agent shape consequential work before coding, recover the last durable checkpoint after an interruption, debug from evidence, review material changes, verify completion at the actual impact scope, and opt into native subagents only when parallel work is likely to pay for itself.

It is inspired by [Superpowers](https://github.com/obra/superpowers), but it is an independent implementation with no runtime dependency or affiliation.

**Why not Superpowers?** Superpowers applies its full workflow ceremony broadly; Littlepowers scales the ceremony to the risk. A one-line fix stays a one-line fix, a bounded change can go brainstorm → plan, and only material unresolved decisions need brainstorm → spec → design → plan. Planning boundaries use an explicit Review Lease instead of assuming that every artifact must always stop. Try it in 30 seconds:

```text
Use Littlepowers to brainstorm this bounded API change, write the plan directly, then implement and verify it.
```

## What it changes

Littlepowers selects planning depth by unresolved decisions and risk:

| Route | When to use it | Durable artifact |
| --- | --- | --- |
| Direct | The outcome and approach are clear | None; long work may still use an execution ledger |
| Lean plan | A small bounded change needs one real decision and an executable plan | Brainstorm → plan |
| Compact | A few connected decisions need shaping | One shape brief |
| Full | Explicit request, or material unresolved architecture, security, migration, cross-system, irreversible, or costly-rollback choices | Brainstorm → spec → design → plan |

Durable artifacts default to `docs/littlepowers/...`. A different root is used only when the latest user request or a current repository instruction explicitly names it for new workflow artifacts. Existing directories, backlinks, and historical or tool-branded paths do not silently override the default.

Lean, Compact, and Full planning artifacts can become deterministic Review Gates. The latest request selects exactly one policy:

| Review policy | Meaning |
| --- | --- |
| `blocking` | Discuss, design, wait, or ambiguous intent: present the artifact and require explicit approval |
| `implementation_mandate` | A fixed bounded Lean/Compact outcome was already requested for implementation: continue through execution when invariants pass |
| `windowed` | Wait for a user-specified duration, then continue the unchanged objective only after observing no intervention |
| `unattended` | The user explicitly said not to ask or stop for the unchanged objective: continue through execution |

“End-to-end” alone is not unattended authority. A correction, hold, replacement, unresolved question, proposed scope delta, changed artifact, or drifted Contract stops automatic continuation. Review authority never grants commit, push, PR, publish, deploy, destructive, secret-access, or permission-broadening authority.

All routes bind the latest request and any approved parent PRD, interaction flow, prototype, screenshot set, or contract as the complete outcome. Contract sources must remain stable acceptance inputs for the workflow: never bind a planned write target, test, fixture, generated screenshot, run card, or implementation evidence that the plan will update. If no stable parent file exists, the reviewed Outcome records carry the latest request. The agent cannot create a smaller product or technical slice on its own. Any `Added / Changed / Deferred / Removed` scope delta is highlighted for explicit approval; otherwise it records `No scope delta`. Implementation runs as one continuous stream under one definition of done. Tasks, checkpoints, rollback units, and small commits control order and safe recovery; they are not staged deliveries. For UI fidelity, implementation-generated screenshots are regression evidence, not substitutes for a user-approved baseline.

Tracked work uses Outcome Lock protocol 1.3. A reviewed Contract records stable `OUT-###` IDs and explicit parent-source digests; a Plan Map must map every active ID to tasks and evidence before execution; a Verification Record keeps work-unit compliance, approved-outcome fidelity, and code quality independent. Schema 4 combines those checks with a persisted Review Lease and blocks execution on drift, incomplete coverage, or an unresolved gate. It cannot infer a requirement that was omitted from the reviewed Contract, so route review still owns semantic completeness.

When the host exposes its native checklist tool, tracked steps can be mirrored
through it (Antigravity `update_steps`, Codex `update_plan`, Claude/Qoder Task
or Todo tools, or OpenCode's todo tool). Codex 0.152.0+ requires
the plan-tool opt-in described below. The Markdown plan remains the durable
source of truth; tool availability and actual UI rendering must be verified.

Three complementary skills apply only when their conditions are present:

- **Systematic debugging** reproduces a failure, traces the earliest supported divergence, tests one hypothesis at a time, and preserves diagnosis-only authority.
- **Proportional verification** gates completion on fresh evidence. Local rollback units get focused checks; shared contracts and releases add the relevant broad checks after integration. A full suite is not the default after every small edit.
- **Lightweight review** gives separate work-unit compliance, approved-outcome fidelity, and code-quality verdicts for requested reviews, delegated integrations, shared milestones, or material rollback risk. Tiny isolated edits may use focused self-review.

These skills do not by themselves create agents, choose models, require
mandatory TDD, or expose hidden reasoning. Antigravity, Codex, Claude Code, Qoder, and
OpenCode discover the same implementation.

Delegation is a separate, default-off gate. Littlepowers evaluates it at most
once after a stable plan, after a reproduced bug yields independent evidence
paths, or before a material multi-perspective review. It vetoes unsettled,
sequential, same-file, shared-resource, tiny, destructive, and external-state
work. When at least two ready packets have independently verifiable outputs and
clear critical-path or context-isolation value, the coordinator presents one
proposal with roles plus a Host Capability Snapshot of the runtime-observed
mechanism, fresh/fork/team context, effective model/effort, isolation,
permission boundary, durability, and leaf enforcement. It also names benefit,
risk, and a single-agent fallback. No worker starts before exact work-unit
authorization.

Authorized workers are leaf agents. Inheritance is the default model/effort
choice; maximum effort, Codex Ultra, Qoder Ultimate, Claude Agent Teams,
Qoder Agent Teams, and Antigravity Swarm are never selected automatically. Antigravity, Codex, Claude Code, and
Qoder use only controls exposed by the current native worker interface.
Concurrent mutation requires worktrees or equivalent isolation. The root
coordinator remains the sole ledger writer, integrator, acceptance owner,
shared broad-test runner, and final verifier. The explicit snapshot validator
runs only after the benefit gate passes; it performs no discovery, launch,
network access, or ordinary-path work.

All tracked routes use a worktree-local `.littlepowers/state.json` ledger. The schema-4 ledger records protocol identity, the Outcome Lock summary, Review Lease policy and bounded gate audit, objective, phase, current task, optional evidence-based progress, next action, workflow ID, and monotonic revision. A successful planning resolution is bound to its original key, path, bytes, and declared parent-source digests; Contract bind and Plan validation each consume their boundary once, so copied paths or changed sources cannot reuse an old approval. The ledger ignores itself in Git. Progress names a milestone or acceptance-check count; Littlepowers does not infer percentages from time or file count.

Three read-only hook boundaries expose that ledger to the host:

- `SessionStart` refreshes the checkpoint at startup, resume, clear, compaction, supported forks and Qoder CLI `/new`. Forks and new conversations inherit no authority. Reconcile the root and any handoff before continuing.
- `UserPromptSubmit` (and Antigravity `PreInvocation` gated on `invocationNum == 0`) provides a shorter reminder before each supported prompt.
- `SubagentStart` marks the parent workflow as coordinator-owned and read-only for workers on hosts that expose it (on Antigravity and OpenCode, the full launch-prompt ownership envelope carries this boundary).

The root coordinator is the only ledger writer. A stale revision fails instead of overwriting newer state.

Automatic Hook recovery is root-affine: it injects a ledger only when the discovered ledger root is itself a Git repository or worktree root. A non-Git parent used to manage several repositories can still use explicit state CLI commands and the Project Workflow Index, but its ledger is never guessed into every task launched from that parent.

Three boundary tools stay dormant until explicitly needed:

- **Workspace handoff** verifies a named active workflow in another root, cancels only the source ledger, and leaves a pointer for a new task or session rooted at the target. It never scans sibling worktrees or changes the current task root.
- **Review snapshot** hashes a bounded Git candidate and returns a content-free token so a broad uncommitted review can detect stale input. It runs only when explicitly invoked; hooks never scan Git or hash project files.
- **Project Workflow Index** records at most 16 explicitly named worktrees from the same Git repository and reads their current branch and ledger summaries only when `project-status` is called. It never discovers, schedules, or writes a member workflow.

If a material review is too large for one reliable pass, split it by trust, state ownership, or rollback boundary and use one acceptance owner to aggregate shared-interface coverage once. The review skill does not create reviewers or select models. Only the separate authorized Delegation Gate may do so through the host's native worker interface. The ordinary route therefore pays no handoff/snapshot or extra-model cost.

## Project-adaptive delivery

Connected work walks the complete user outcome and tests costly assumptions
before ordering implementation. Tasks group coherent observable results; file
edits, commands, checks and rollback steps stay inside those groups. There is
no fixed task quota, mandatory wave or additional planning artifact.

When recurring friction warrants it, an optional project profile records
boundaries, checks, observed costs and evidence-backed improvements. A pure
on-demand helper proposes impact-based checks and per-check evidence reuse;
unknown impact or stale evidence requires fresh verification. Required checks,
approval and completion gates remain authoritative. Small understood work
does not pay profile/helper overhead.

Project learning spans planning, design, implementation, testing, acceptance and
recovery: `candidate → trial → active → retired`. A predeclared trial must show
benefit without lowering coverage or quality before automatic use in matching
conditions. Invalid/negative strategies fall back safely, without rolling back
business data or granting agents, model changes, publication or new permissions.
No background loop or extra model call is introduced. See the
[protocol and limits](references/project-adaptive-delivery.md) and
[evaluation method](evals/README.md#project-adaptive-delivery-evaluation).

## What it cannot guarantee

Outcome Lock and Review Lease deterministically reject drift, missing declared IDs, invalid scope state, incomplete declared fidelity, stale gate replay, and false completion transitions. They cannot force a model to extract every meaning from free-form prose, prevent same-turn steering, override the latest user request, infer silence without inspecting the latest visible conversation, or make an active task hot-load a replacement plugin. Automatic Hook recovery is intentionally unavailable for a non-Git ledger root; use the state CLI explicitly there. In Codex, use Queue when a follow-up must wait for the current run to finish.

Hooks may be disabled by trust settings or organization policy. Host wake-up is optional: Antigravity uses a same-conversation one-shot `schedule` timer (`TimerCondition: "any"`) when callable, Codex requires a callable same-task one-shot Scheduled Task capability, Claude Code requires the optional exact-session runner, and Qoder/OpenCode currently resume manually. A lost callback leaves the durable gate intact. Current Qoder documentation defines `QODER_PLUGIN_ROOT` and the SessionStart, UserPromptSubmit, and SubagentStart events. Every authorized worker still carries its full ownership envelope because Hook delivery is optional defense in depth, not launch authority. Recovery can only return to the last checkpoint that was written. One worktree supports one active top-level workflow; use another worktree for independent concurrent work. In Claude dynamic workflows, keep the approved Littlepowers plan as the sole product-scope authority and use the host workflow only as its execution adapter.

### Parallel worktree overview

Choose one Git worktree as the explicit manager root. Register only the other
same-repository worktrees that you want to see, then request status on demand:

```bash
python3 <state-cli> --root /project project-register \
  --member-root /project-search --label search
python3 <state-cli> --root /project project-status
python3 <state-cli> --root /project project-status --json
python3 <state-cli> --root /project project-unregister \
  --member-root /project-search
```

The manager root is always included. `.littlepowers/project-index.json` stores
only canonical roots, optional labels, timestamps, and its own revision. Status
freshly reads branch, workflow, phase, progress, next action, and Review Gate
metadata from each explicit root. A missing worktree, foreign replacement, or
invalid ledger becomes one error row; healthy rows remain visible and nothing
is pruned or resumed. Hooks never read the index, so an unused index adds no
ordinary prompt cost. This is a project overview, not multi-workflow support in
one checkout and not a replacement for `handoff`.

Littlepowers is standalone. Enabling it and Superpowers as simultaneous default routers can produce duplicate planning instructions. For side-by-side evaluation, invoke one namespaced router explicitly and do not install both durable guidance snippets in the same repository.

See the [capability matrix](docs/capability-matrix.md) for exact boundaries.

## Requirements

- Antigravity (CLI `agy`, Antigravity 2.0 App, or Antigravity IDE), Codex, Claude Code, Qoder CLI or the Qoder IDE, or OpenCode
- Python 3.9 or later
- Git Bash on Windows for the shared plugin hook launcher

## Install the local v1.9.0 package

Extract [`littlepowers-v1.9.0.zip`](https://github.com/clsaa/littlepowers/releases/download/v1.9.0/littlepowers-v1.9.0.zip) to a stable location. Choose just the
commands for your host. The outer folder provides a local Codex marketplace.
The nested `littlepowers` folder is the plugin (with root `plugin.json` and
`hooks.json` for Antigravity). If a marketplace with the
same name already exists, follow [update and rollback](#update-and-roll-back)
at a new session boundary. Use [SHA256SUMS](https://github.com/clsaa/littlepowers/releases/download/v1.9.0/SHA256SUMS) to verify either archive.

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

For Qoder desktop use the separate [`littlepowers-qoder-v1.9.0.zip`](https://github.com/clsaa/littlepowers/releases/download/v1.9.0/littlepowers-qoder-v1.9.0.zip).
Review the hooks and start a fresh session.

## Install in Antigravity

Antigravity CLI (`agy`), Antigravity 2.0 App, and Antigravity IDE discover the same native plugin layout from the repository root (`plugin.json`, `hooks.json`, and `skills/*/SKILL.md`).

For an exact release, install a tag-pinned checkout:

```bash
git clone --depth 1 --branch v1.9.0 \
  https://github.com/clsaa/littlepowers.git \
  /absolute/path/littlepowers-v1.9.0
agy plugin validate /absolute/path/littlepowers-v1.9.0
agy plugin install /absolute/path/littlepowers-v1.9.0
```

Alternatively, place the checkout under `~/.gemini/config/plugins/littlepowers/` (global) or register it via `.agents/plugins.json` (workspace). Start a new conversation and verify the 11 skills and `littlepowers` hook bundle are enabled in `agy plugin list` or the Customizations page.

Invoke the router:

```text
Use the using-littlepowers skill to design and build this feature end to end. Use the full brainstorm, spec, design, and plan path.
```

Inspect recovery state:

```text
Use the managing-littlepowers skill to run doctor and show the active workflow.
```

Littlepowers intentionally does not bundle an always-on `rules/AGENTS.md` inside the plugin so repository-wide routing remains opt-in and avoids colliding with other workflow plugins. Copy [the optional AGENTS.md snippet](assets/agents-snippet.md) into the project's `AGENTS.md` (or `GEMINI.md`) when you want default routing.

In Antigravity, root `hooks.json` registers read-only `SessionStart` and `PreInvocation` handlers using strict Antigravity protojson (`injectSteps` or `{}`), gating `PreInvocation` statelessly on `invocationNum == 0`. Tracked steps mirror through `update_steps` (up to 12 steps) when exposed. Opt-in delegation uses `invoke_subagent` / `define_subagent` (with `EnableSubagentTools: false` for leaf enforcement and `Workspace: "share" | "branch"` for isolated mutation), while `/swarm` requires explicit team authorization. Explicit `windowed` Review Gates may arm a single non-daemon `schedule` one-shot timer with `TimerCondition: "any"`.

## Install in Codex

### Native checklist visibility

Meaningful multi-step work can mirror its plan into the current host's native
checklist. Littlepowers uses only tools actually exposed in that session,
reconciles owned task IDs on resume, and reports unavailable/conflicting display
state instead of overwriting unrelated tasks. This does not create sidebar
conversations or enable subagents. Files and Outcome Lock remain authoritative.
See [native checklist setup and limits](references/native-task-mirror.md),
including Claude Code's `CLAUDE_CODE_ENABLE_TODO_TOOLS=1` opt-in for newer models.

Codex CLI 0.152.0+ defaults the planning tool to off. To opt in, add
`tools.update_plan.enabled = true` at the root of your Codex `config.toml`
(or set `enabled = true` in an existing `[tools.update_plan]` table), then
start a new task/session. Restart the desktop host if it retains old settings.
This does not change model/effort or enable subagents; Littlepowers never
changes this setting without permission.

### Install from a published tag

Pin the exact release tag.

```bash
codex plugin marketplace add clsaa/littlepowers --ref v1.9.0
codex plugin add littlepowers@littlepowers
```

Start a new task. Codex asks you to review executable hooks; inspect `/hooks` before trusting them.

Invoke the router:

```text
$littlepowers:using-littlepowers Design and build this feature end to end. Use the full brainstorm, spec, design, and plan path.
```

Inspect recovery state:

```text
$littlepowers:managing-littlepowers Run doctor and show the active workflow.
```

For repository-wide defaults, copy [the optional AGENTS.md snippet](assets/agents-snippet.md) into the project's `AGENTS.md`. Use `~/.codex/AGENTS.md` only when you want the behavior in every repository.

Use Queue for a deferred follow-up and a side question for unrelated work.
On [supported desktop builds](https://learn.chatgpt.com/docs/long-running-work?surface=app),
`/goal` can enable Persistent mode like `/persistent`. Other builds may
offer legacy Goal with its own objective. Keep a single approved objective
and respect pauses, corrections and open reviews in either mode.

## Install in Claude Code

For an exact release, use a tag-pinned local marketplace checkout:

```bash
git clone --depth 1 --branch v1.9.0 \
  https://github.com/clsaa/littlepowers.git \
  /absolute/path/littlepowers-v1.9.0
claude plugin marketplace add /absolute/path/littlepowers-v1.9.0
claude plugin install littlepowers@littlepowers
```

Start a new session or run `/reload-plugins`. Review the installed hooks before enabling them.

Invoke the router:

```text
/littlepowers:using-littlepowers Design and build this feature end to end. Use the full brainstorm, spec, design, and plan path.
```

Inspect recovery state:

```text
/littlepowers:managing-littlepowers Run doctor and show the active workflow.
```

For repository-wide defaults, copy [the optional CLAUDE.md snippet](assets/claude-snippet.md) into the project's `CLAUDE.md`. Use `~/.claude/CLAUDE.md` only for a personal global default.

Claude Code uses its native resume, clear, and compaction flow. Littlepowers does not recommend Codex-only commands in Claude Code. After an explicit `windowed` authorization has opened a future gate, an agent with the exact current Claude session UUID may optionally arm one private sleeper:

```bash
python3 /path/to/littlepowers/scripts/littlepowers_review_runner.py schedule \
  --root /canonical/project/root --workflow <workflow-uuid> \
  --gate-revision <opened-revision> --session <session-uuid>
```

It performs at most one normal `claude -p --resume <session-uuid>` call at the deadline, stores no model output, and never retries or bypasses configured permissions. Without the exact session UUID, continue manually.

The runner's `status` command reports `gate_outcome` independently. A zero
exit can leave the review open. Use [manual recovery](references/review-lease.md)
when the exact background session or tool restrictions cannot be restored.

## Install in Qoder

Qoder CLI and the Qoder IDE share the same plugin layout.

For Qoder desktop, import [`littlepowers-qoder-v1.9.0.zip`](https://github.com/clsaa/littlepowers/releases/download/v1.9.0/littlepowers-qoder-v1.9.0.zip)
through **Extensions → Add plugin → Import plugin**. Open a
local workspace in a new task to use workspace recovery.

For an exact release, install a tag-pinned checkout:

```bash
git clone --depth 1 --branch v1.9.0 \
  https://github.com/clsaa/littlepowers.git \
  /absolute/path/littlepowers-v1.9.0
qoder plugins install /absolute/path/littlepowers-v1.9.0
```

For a local checkout, run `qoder plugins install /path/to/littlepowers`.
The npm package also exposes `qodercli`. Restart or run `/plugins reload`
and inspect the hooks before trusting them. In Qoder IDE use the Marketplace
panel or import the local plugin folder. Check delivery separately in each client.

Invoke the router:

```text
/using-littlepowers Design and build this feature end to end. Use the full brainstorm, spec, design, and plan path.
```

Inspect recovery state:

```text
/managing-littlepowers Run doctor and show the active workflow.
```

For repository-wide defaults, copy [the optional AGENTS.md snippet](assets/agents-snippet.md) into the project's `AGENTS.md`; Qoder reads it automatically. Qoder currently has no verified exact-session Review Lease scheduler, so an eligible timed gate resumes manually. Current Qoder documentation defines `QODER_PLUGIN_ROOT` for plugin Hook subprocesses and documents SessionStart, UserPromptSubmit, and SubagentStart. The full worker ownership envelope remains mandatory when those events are disabled or blocked by trust or organization policy.

## Install in OpenCode

For the extracted local package, add this [plugin entry](https://opencode.ai/docs/plugins/)
to the existing `plugin` array in `opencode.json`. Replace the example path.

```json
{
  "plugin": ["file:///absolute/path/littlepowers-v1.9.0/littlepowers/.opencode/plugins/littlepowers.js"]
}
```

For a published Git tag, use this entry instead.

```json
{
  "plugin": ["littlepowers@git+https://github.com/clsaa/littlepowers.git#v1.9.0"]
}
```

Restart OpenCode and run `opencode debug skill` when available. Confirm the
11 Littlepowers skills and their paths under the intended installation.
Skill discovery and read-only recovery are separate checks.

Invoke the router by naming the skill:

```text
Use the using-littlepowers skill to design and build this feature end to end. Use the full brainstorm, spec, design, and plan path.
```

For repository-wide defaults, copy [the optional AGENTS.md snippet](assets/agents-snippet.md) into the project's `AGENTS.md`; OpenCode reads it automatically. OpenCode has no verified exact-session Review Lease scheduler, so an eligible timed gate resumes manually. It also has no SubagentStart equivalent, so the worker read-only marker is not injected there; coordinator-only ledger writes remain the protocol.

## Use it

Ask for the outcome and planning depth you want:

```text
Use Littlepowers to implement this clear migration script. Track it because it may take several turns, but do not create planning documents.
```

```text
Use Littlepowers to brainstorm this bounded change, write the plan directly without a separate spec or design, then implement and verify the complete outcome.
```

```text
Use Littlepowers compact shaping for this API change, then implement and verify it.
```

```text
Use the full Littlepowers workflow. Brainstorm alternatives, write the spec, design the solution, write the plan, then implement and verify it.
```

State the desired review behavior in ordinary language:

```text
Discuss each planning artifact with me and wait for approval.
```

```text
This bounded change is approved for implementation: brainstorm once, write the plan, then continue without another planning stop.
```

```text
After each planning artifact, wait 15 minutes; if I have not intervened, continue only to the next phase and return to blocking review.
```

```text
Complete this unchanged objective unattended. Do not ask me at planning boundaries.
```

You can also authorize a bounded delegated unit explicitly:

```text
Use two native subagents for the independent architecture and security reviews,
then integrate and verify their findings as the root coordinator.
```

Otherwise Littlepowers stays single-agent and asks once only when its
high-benefit gate recommends delegation.

The engineering disciplines can also be invoked directly:

```text
Use Littlepowers to diagnose this failing test without editing. Reproduce it, trace the first divergence, and report the supported cause.
```

```text
Review this integrated change read-only, then verify each completion claim at its actual rollback scope.
```

During tracked work:

- related corrections update the active workflow;
- status or side questions on a recent active workflow are answered before returning to the next action; an open gate then follows its stored policy rather than being silently consumed;
- any correction, hold, replacement, or uncertainty cancels automatic continuation before the workflow changes;
- unrelated work preserves the ledger and moves to a side task or separate worktree;
- replacement archives the prior ledger;
- pause and resume are explicit state transitions.

For a real cross-workspace transfer, create the active target workflow first, hand off the source with both explicit workflow IDs and revisions, then continue from a new task or session rooted at the target. Handoff is not used for ordinary phases, status questions, or compaction.

A paused workflow never resumes from an ordinary implementation prompt. A ledger older than 30 days is marked stale by age and is reconciled before it can continue.

The router receives the latest user request and treats it as authoritative. It does not require special cancellation words when the intent is clear.

## Update and roll back

Checkpoint and finish or pause before changing the installation. If the loaded
path disappears or versions disagree, stop using that task. Registry entries,
marketplace sources and installed caches can differ. Start a new session,
confirm one loaded root and reread its skills before writing. v1.8.0 and
v1.9.0 share schema 4 and protocol 1.3. To roll back, reinstall the known
v1.8.0 package in a new session and recheck `context`.

Schema 4 migration is deterministic and creates one exact
`.littlepowers/archive/<timestamp>-<workflow>-r<revision>-pre-schema4-v<schema>.json`
archive before the first successful schema-4 write. A 1.2 runtime cannot read a
schema-4 current ledger. To roll the runtime back to 1.2, first cancel any open
Review Gate and pause or finish the task, restore that exact pre-schema4 schema-3
archive as `state.json`, then install the older runtime. Never edit or downgrade
the live ledger in place, and never hot-replace the plugin inside an active task.

The examples below upgrade an existing installation to `v1.9.0`. To roll back,
replace the tag and checkout paths with `v1.8.0`. Start a new session afterwards.

For Antigravity, replace the installed plugin directory from a tagged checkout:

```bash
git clone --depth 1 --branch v1.9.0 \
  https://github.com/clsaa/littlepowers.git \
  /absolute/path/littlepowers-v1.9.0
agy plugin uninstall littlepowers
agy plugin install /absolute/path/littlepowers-v1.9.0
```

For Codex, replace the pinned marketplace reference.

```bash
codex plugin remove littlepowers@littlepowers
codex plugin marketplace remove littlepowers
codex plugin marketplace add clsaa/littlepowers --ref v1.9.0
codex plugin add littlepowers@littlepowers
```

For Claude Code, use a separate checkout of the desired tag as the marketplace:

```bash
git clone --depth 1 --branch v1.9.0 \
  https://github.com/clsaa/littlepowers.git \
  /absolute/path/littlepowers-v1.9.0
claude plugin uninstall littlepowers@littlepowers
claude plugin marketplace remove littlepowers
claude plugin marketplace add /absolute/path/littlepowers-v1.9.0
claude plugin install littlepowers@littlepowers
```

For Qoder CLI, install the same tagged checkout directly:

```bash
git clone --depth 1 --branch v1.9.0 \
  https://github.com/clsaa/littlepowers.git \
  /absolute/path/littlepowers-v1.9.0
qoder plugins uninstall littlepowers
qoder plugins install /absolute/path/littlepowers-v1.9.0
```

For OpenCode, set the Git plugin URL suffix to `#v1.9.0`, refresh its package
cache if necessary, and restart OpenCode.
After any host change, open a new task/session, confirm all eleven skills, and
run the management skill's `doctor`; do not treat plugin reload as ledger
migration.

## Privacy and security

- No telemetry, runtime network calls, or transcript parsing.
- Hooks only read the ledger and fail open when state is missing or invalid.
- The shared reader rejects a Git-tracked state file, links and reparse points, unexpected ownership or write permissions, non-regular files, and state over 64 KiB. The writer also checks the serialized size before replacement.
- POSIX transactions pin both the workspace path and validated state directory before lock, state, and archive I/O, preventing an intermediate or final pathname swap from redirecting writes.
- Protocol artifacts are normalized Markdown paths. Explicit parent and evidence files are read only at lifecycle gates through a bounded safe reader that rejects path escapes, links, special files, replacement races, and oversized input. Hooks never open or hash those files.
- The optional review snapshot is read-only, bounded by path/output/byte/time limits, returns hashes and counts rather than file content, and is never called by a hook.
- Review Lease checks only the explicit planning artifact and declared Outcome Lock files at phase transitions; hooks do not evaluate deadlines, hash artifacts, or schedule work.
- The optional Claude runner creates one private ignored job, sleeps once without polling, invokes the existing exact session with normal permissions, discards output, and has no retry loop. It is not a daemon.
- Mutations use a cross-process lock, workflow ID, expected revision, atomic replacement, and an archive before replacement.
- A Review Lease authorizes only the stored planning transition for the unchanged objective. Delegation separately requires exact work-unit authorization and never grants commits, branches, pushes, pull requests, deployments, publication, visibility changes, destructive actions, secret access, permission changes, or external writes. In Claude dynamic workflows, the approved Littlepowers plan remains the sole product-scope authority and the host workflow is only its execution adapter.

Read the [security model](docs/security-model.md) before broader deployment. Report vulnerabilities through [the security policy](SECURITY.md).

## Model compatibility

Littlepowers does not select a model or effort level on the ordinary path. Its planning depth follows task risk, not reasoning effort. Its debugging, review, and verification skills ask for observable evidence and concise verdicts, not private chain-of-thought. Only after exact delegation authorization may a role-specific supported worker setting be passed through the current host; inheritance remains the default.

Outcome Lock and Review Lease add local JSON validation and SHA-256 work only at bind, park/resolve, transition, resume/readiness, verification, and completion boundaries. Ordinary routing starts no independent model call, agent, capability probe, background scan, automatic test run, scheduler, or effort override, and does not read the detailed delegation reference. Planning gates do add a small number of tool/continuation turns and therefore some wall-clock overhead. Only an explicitly windowed policy may arm one host callback; it resumes the configured host once without selecting a reviewer or model. The post-gate Host Capability Snapshot validator accepts explicit facts and performs no discovery or network access. Runtime work is proportional to explicitly bound files and declared rows, not repository size, so it has no model-parameter conflict with current Codex, Claude Code, or Qoder models. An authorized delegated run intentionally adds worker token, latency, and integration cost and is recommended only when its expected benefit is higher.

- Codex inherits current settings. The live evaluation runner also leaves model, effort and multi-agent features unset unless requested.
- Claude Code tool exposure can change with the model, foreground or background execution, provider and policy. Read the current task list again after switching.
- Qoder resolves current models through `/model` or `--list-models`; Littlepowers uses Auto/inheritance or justified host-relative tiers instead of hard-coding its rolling provider catalog.
- Historical GPT-5.6 Sol and Ultra evidence remains recorded, but this iteration does not claim authenticated latest-host delegated implementation certification.

Compatibility evidence and untested claims are separated in the dated [model compatibility report](docs/model-compatibility.md).

The [1.4.0 candidate's authenticated Codex tests](evals/results/2026-09-20-v1.4.0-codex-live.md)
cover proportional routing, approval, interruption, and recovery. They also
found and repaired false leaf-enforcement labeling. On a native worker surface
without an effective tool/depth boundary, delegation stays single-agent.

## Troubleshooting

For Antigravity, Codex, Claude Code, Qoder and OpenCode, `doctor --host-observations` can report
registration, skill discovery, and actual Hook delivery from the current
session. See the [management skill](skills/managing-littlepowers/SKILL.md) for
the bounded input format and the recovery path when the host task list is unavailable.
Use `doctor --check-launcher` to probe the bundled Hook launcher on the current
PATH. A failed probe or runtime identity conflict is distinct from ledger health.

Run the management skill's `doctor` flow first. Common causes:

- The plugin or hooks were not trusted, were disabled, or are blocked by managed policy.
- Python 3 or Git Bash on Windows is unavailable.
- The prompt runs in a different worktree or non-Git directory than the ledger.
- The ledger is tracked, linked, malformed, oversized, or contains an escaping artifact path.
- Another coordinator advanced the revision; reload instead of retrying a stale write.
- A Review Gate is still `waiting` or became `blocked` because its artifact, Contract, Plan Map, scope, baseline, or latest conversation changed; inspect `review-status` rather than bypassing it.
- A timed callback was not armed because this Codex surface lacks same-task one-shot scheduling, the Claude session UUID was unavailable, or Qoder/OpenCode requires manual resume. The durable gate remains recoverable.
- A plugin cache changed during an active task. Resume in a fresh session after confirming the loaded root.
- Claude Code still uses an older cached plugin; update and reload it.
- In Antigravity, confirm `agy plugin validate /path/to/littlepowers` succeeds, root `plugin.json` and `hooks.json` are present at the plugin root, and `PreInvocation` / `SessionStart` hooks are enabled in Customizations.
- In Codex, check `tools.update_plan.enabled = true` and actual tool exposure in a new session, then confirm a native mirror call succeeded. Writing Markdown alone does not render a checklist. CLI native events and desktop visual verification are separate evidence.
- In Qoder, confirm Hook trust/policy and that the plugin command resolves the documented `QODER_PLUGIN_ROOT`; in OpenCode, confirm the plugin entry in `opencode.json` points at a refreshed install.

The [capability matrix](docs/capability-matrix.md) distinguishes expected limitations from faults.

## Develop and verify

```bash
python3 -m unittest discover -s tests -v
python3 -m compileall -q scripts hooks tests
agy plugin validate .
claude plugin validate --strict .
qoder plugins validate .
```

Release checks also run the bundled Codex skill and plugin validators. GitHub Actions exercises the state and hook suite on Linux, macOS, and Windows and runs pinned Claude Code validation on Linux.

See [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

## Verification freshness in 1.4.2

Verification now requires an explicit pre-check input snapshot: run
`verification-inputs --file <path>` (repeat per relevant file; use `--absent`
for an intended deletion), run checks, and copy the snapshot unchanged into
the Verification Record `inputs`. Recording and completion reject stale inputs
and changed exact approved plan bytes, including prose outside the Plan Map.
A genuinely manual outcome may instead supply `--manual-reason` with a concrete
justification. Existing receipts must capture inputs and rerun checks; old
hashes are never silently adopted. See [scope, limits and migration](references/outcome-lock.md#verification-input-freshness-142).

This protects declared files only and does not prove test execution, complete
scope selection or automatic host Hook loading. Upgrade at a fresh task/session boundary; do not mix runtime versions within
an active workflow.

## Uninstall

Antigravity:

```bash
agy plugin uninstall littlepowers
```

Codex:

```bash
codex plugin remove littlepowers@littlepowers
codex plugin marketplace remove littlepowers
```

Claude Code:

```bash
claude plugin uninstall littlepowers@littlepowers
claude plugin marketplace remove littlepowers
```

For Qoder CLI, run `qoder plugins uninstall littlepowers` to remove only this plugin.

For OpenCode remove the local or Git entry for Littlepowers from the
`plugin` array in `opencode.json` and restart.

Also remove any snippet you copied into `AGENTS.md` or `CLAUDE.md`. Uninstalling does not delete `.littlepowers`; keep it for recovery, or remove the exact workspace directory only after its record is no longer needed.

## License and inspiration

Littlepowers is MIT-licensed. The design was informed by Superpowers v6.1.1, also MIT-licensed. Littlepowers is not a fork, is not endorsed by Superpowers or obra, and contains an independent implementation focused on proportional planning and bounded recovery. See [inspiration and provenance](docs/inspiration.md).

### On-demand execution efficiency

Large results and repeated observations can use the dependency-free
[execution-efficiency protocol](references/execution-efficiency.md) to retain
full evidence, emit bounded summaries and propose recoverable event cursors.
The host owns tool calls, deadlines and cancellation; this adds no monitor,
telemetry or approval authority. Local synthetic tests are not host certification.
