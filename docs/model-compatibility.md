# Model compatibility

**Reviewed:** 2026-12-14

**Release:** 1.9.0

**Refresh trigger:** Recheck before release when any supported host version,
model alias, worker schema, or Hook contract changes; otherwise recheck after
30 days.

Littlepowers does not choose a model, reasoning effort, context window, or
worker on the ordinary path. Planning depth follows risk and unresolved
decisions. Only after the opt-in Delegation Gate finds a high-benefit candidate
does the coordinator inspect the current native interface, validate one Host
Capability Snapshot, and present the exact work unit for authorization.
Inheritance remains the default.

This report covers model and host compatibility, not simultaneous
orchestration with another workflow plugin. Littlepowers and Superpowers can
expose namespaced skills, but enabling both as default routers may duplicate or
contradict process instructions; evaluate one default router at a time.

## Host and model observations, 12 December 2026

| Client | Reference used for this release | What to verify in a session |
| --- | --- | --- |
| Antigravity (CLI, App 2.0, IDE) | Local `agy` CLI (`agy plugin validate`), Antigravity native plugin/hook specs | Root `plugin.json` and `hooks.json` discovery, `SessionStart` and `PreInvocation` (`invocationNum == 0`) protojson delivery, `update_steps` availability, and `doctor --host-observations` runtime identity |
| Codex CLI and desktop | [CLI 0.177.3](https://github.com/openai/codex/releases/tag/rust-v0.177.3) and the local desktop App Server 0.177.1 | Loaded skill path, Hook trust, current model and tools, then recovery after [fork](https://learn.chatgpt.com/docs/hooks#sessionstart), compaction or handoff |
| Claude Code | [CLI 2.1.346](https://github.com/anthropics/claude-code/releases/tag/v2.1.346) and the [desktop engine boundary](https://code.claude.com/docs/en/desktop#claude-code-version-in-the-code-tab) | Compare the loaded folder to the cache, check task tools by session type, and distinguish a [fork event](https://code.claude.com/docs/en/hooks#sessionstart) from an ordinary resume |
| Qoder | [CLI 1.1.111](https://changelog.qoder.com/zh/cli), [IDE 1.44.1](https://changelog.qoder.com/zh/ide) and [desktop 0.6.9](https://changelog.qoder.com/zh/app) | Test each client separately. A visible registration or skill cannot establish automatic Hook delivery |
| OpenCode | Local 1.18.16 and JavaScript adapter fixtures | Confirm native skill visibility, child markers and read-only context in the target build |

These versions identify reference points, without establishing minimums or a
quality ranking. See the [release verification notes](releases/v1.8.0.md) for
the actual test surfaces. A loopback endpoint can observe a client's request
and return fixed responses. It supplies no evidence of model reasoning,
availability to a specific account, UI rendering, elapsed model time or cost.

### Antigravity

Antigravity surfaces (`antigravity-cli`, `antigravity-app`, `antigravity-ide`) own ordinary model selection (`agy models` or Settings → Model Selection). Littlepowers inherits the active session model by default; only after exact delegation authorization may `invoke_subagent` specify `"flash_lite"`, `"flash"`, or `"pro"` when justified for a bounded worker role. Verify `update_steps`, `invoke_subagent`, `schedule`, and hook delivery independently in each Antigravity client surface.

### Codex

The bundled catalog in 0.177.3 defaults to GPT-6.3 Astra. The
[model picker transition](https://learn.chatgpt.com/docs/models) removed
GPT-5.6 Sol and Terra for most users on 2 December 2026. The announced
automatic transition for affected threads begins on 23 December. Check the
current model on resume. Keep old Sol runs as historical comparisons only.

On supported desktop models, [Persistent mode](https://learn.chatgpt.com/docs/long-running-work?surface=app)
can be enabled by either `/persistent` or `/goal`. Other clients may retain a
separate Goal objective. Reconcile user corrections and approved scope
before resuming a long run. Inspect [effective sandbox and approvals](https://learn.chatgpt.com/docs/agent-configuration/subagents#approvals-and-sandbox-controls)
for each authorized worker. A role name alone cannot enforce read-only access.

The [controlled runner](../evals/README.md) leaves model, effort and
multi-agent flags unset by default. Version 3 reports keep requests and
observations independent. The
[exec JSONL schema](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/exec/src/exec_events.rs)
does not expose effective model, reasoning effort or feature version. These
fields remain null even when a selection was requested or a tool ran.

### Claude Code

[Model configuration](https://code.claude.com/docs/en/model-config) names
Opus, Sonnet and Haiku 5.5 and Fable 5.2. Alias resolution varies by provider.
Check policy, actual model and [task tool availability](https://code.claude.com/docs/en/tools-reference#task-tool-availability)
after switching. A foreground 5.x session can omit tools that a background
or cloud session provides. Never change user settings to acquire them.
Without a current list, show progress from the ledger. Check a new list
before adopting or updating any native IDs.

A [redirected background resume](https://code.claude.com/docs/en/sessions#resume-a-running-background-session)
can fail before sending a prompt. Even a process returning zero can leave
the original gate open. Inspect the matching workflow and opening revision
with the runner's `status` and the state CLI's `review-status`.

### Qoder

Use `/model` or `--list-models` in the current client. Account and service
access can differ as [legacy tiers retire](https://docs.qoder.com/zh/release-notes/model-retirement-notice).
[Fast](https://docs.qoder.com/zh/product-overview/fast-mode-announcement),
[Step 5](https://docs.qoder.com/zh/events/step-5-discount) and
[MiniMax M4](https://docs.qoder.com/zh/events/minimax-m4-discount) are
examples to check when exposed. Keep ordinary selection with the host.
[Forge](https://docs.qoder.com/qoder/forge) may select different models by
stage. Return evidence to the same approved task. Recheck the file scope
after any edits. If BYOK has no task tools, rely on the ledger.

The [CLI](https://docs.qoder.com/cli/hooks) uses `SessionStart.source=new` for
`/new`. The [IDE](https://docs.qoder.com/extensions/hooks) documents startup
through `type`. [Desktop Hook visibility](https://docs.qoder.com/qoder/hooks)
and execution need separate observations. For a complete plugin refresh use
[`/plugins reload` or restart](https://docs.qoder.com/cli/plugins).

## Engineering-discipline and performance compatibility

The debugging, verification, and review skills request observable summaries—
reproducer results, commands, exit status, verdicts, and file locations—not
hidden reasoning or chain-of-thought. They do not select a model, effort,
context window, reviewer, or worker count.

Ordinary routing does not read the detailed delegation reference or run the
capability validator. Hooks read only the bounded ledger summary. Outcome Lock
and Review Lease parse bounded Markdown/JSON and hash explicitly named files at
lifecycle boundaries; they do not scan the repository or call a model. The
Host Capability Snapshot helper accepts explicit command-line facts only and
does not inspect host configuration, environment, project files, ledger,
transcript, or network.

This keeps the ordinary path free of extra Agent/model calls, background work,
capability probes, effort overrides, or broad tests. Planning gates add a small
number of local tool/continuation turns. An authorized delegated run
intentionally adds worker tokens, latency, and integration work and is proposed
only when the measured critical-path or context-isolation benefit is likely to
be higher.

Testing stays proportional. Tiny isolated changes get focused checks;
connected behavior gets affected-boundary checks; broad shared or release
boundaries run the relevant broad suite once after integration. This matches
current model guidance and prevents a capable high-effort model from converting
every small edit into repeated full-suite work.

Littlepowers does not call Superpowers or depend on its runtime. Both can expose
namespaced skills, but making both default workflow authorities can still
create process-level duplication even though neither creates a model-parameter
conflict.

## Opt-in delegated model controls

Selection remains host-relative:

- search, inventory, logs, and bounded scouting prefer an efficient current
  tier at medium effort;
- bounded independent implementation prefers a balanced current tier or
  inheritance at medium/high effort;
- architecture, security, migration, and adversarial review prefer the current
  frontier/coordinator tier at high or xhigh when supported.

Every proposal includes a validated Host Capability Snapshot. Maximum effort,
Codex Ultra, Qoder Ultimate, Claude Agent Teams, Qoder Agent Teams, and
Antigravity Swarm are never
automatic. Unsupported settings fall back to inheritance without cycling model
aliases. The user authorizes one exact work unit; model selection never expands
commit, push, PR, publish, deployment, destructive, secret, permission, or
external-write authority.

Historical routing and coordination evidence remains in
[the v0.3 alpha report](../evals/results/2026-07-17-v0.3-alpha.1.md),
[the v0.4 discipline report](../evals/results/2026-07-17-v0.4-alpha.1.md), and
[the 1.4.0-alpha.1 delegation report](../evals/results/2026-08-21-v1.4.0-alpha.1.md).
Those results are not silently promoted to current-host certification.

## Validation levels

Release evidence must distinguish:

1. manifest, policy-validator, and static skill validation;
2. Hook delivery without model authentication;
3. authenticated model routing response;
4. authenticated implementation, interruption, and delegated integration flow.

Before a stable release claims a current-host quality, cost, or speed benefit,
run at least three comparable cases per host/role combination and record only
observable data: elapsed time, accepted findings or patches, conflicts,
duplicate work, rework, exposed token/cost data, and final quality evidence.
Do not record chain-of-thought. Until those runs exist, report the adapter as
documentation/structurally compatible rather than orchestration-certified.
