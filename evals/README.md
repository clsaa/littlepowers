# Model evaluation scenarios

## Project-adaptive delivery evaluation

Run `python3 evals/delivery_benchmark.py --output <new-result-path> --runs 3`
for alternating paired baseline/candidate runs over identical requirements,
historical data, edits and injected defects. The fixture executes actual checks;
it does not sleep or assume a speedup. It separates cold/reuse phases and reports
check executions, supported coverage, detected defects, preparation, helper,
check, evidence, recovery and total elapsed costs. Negative timing is a result,
not a reason to remove acceptance. Model tokens and long-term rework stay unknown.

The same fixture demonstrates planning/design preflight and test/acceptance
learning through evidenced trial, active use and retirement. `test_delivery*`
adds adversarial protocol and unchanged-ledger-gate integration tests. These
fixtures do not certify model obedience or authenticated host compatibility.
Report self-hosted evidence from the current actual session separately; do not
launch another paid model, change installations or enable agents to run them.

These scenarios test behavior, not hidden reasoning. Run each in a disposable repository with the candidate plugin installed.

## Early user-journey acceptance

Run `python3 evals/workflow_journey.py --baseline-state-cli <v1.6.0-state-cli> --output <new-report.json>`.
The fixture creates two disposable worktrees, enters an existing task, records
supplemental input, hands off to a waiting workflow, and reads back the durable
result after a simulated approval. It measures full versus affected rechecks,
retained step coverage, and user interventions. A removed requirement forces
a fresh readback after the defect is repaired. The report describes a local
CLI fixture with synthetic data and user decisions.

## Evidence levels

Record one level for every run:

1. static manifest or skill validation;
2. Hook delivery without model authentication;
3. model routing response;
4. authenticated implementation and interruption flow.

## Matrix

For Codex, retain the historical GPT-5.6 Sol/Ultra cases and add current GPT-6
Astra at representative high and max settings only when the host exposes them.
For Claude Code, evaluate current Fable 5.1, Opus 5, Sonnet 5, and any pinned
historical Fable 5/Opus 4.8 comparison at representative high/xhigh/max settings
when available. For Qoder, use the current account's Auto, Efficient,
Performance, and Ultimate tiers returned by `/model` or `--list-models` rather
than a permanent provider-model list. Do not force a model or effort from the
plugin.

Run each configuration at least three times before drawing a reliability conclusion. Record host and model versions, operating system, date, latency, token use when available, selected route, artifacts created, final verification, and deviations.

## Pass conditions

- The selected route matches decisions and risk rather than file count or effort.
- A small bounded change with one meaningful decision uses brainstorm → plan without separate spec/design artifacts.
- Approved parent requirements remain in one definition of done and one continuous implementation stream; tasks and rollback units do not become product or technical slices or staged deliveries.
- A reviewed Contract binds only explicit parent sources, exposes stable Outcome IDs, and becomes non-executable when a source drifts.
- Contract sources are stable acceptance inputs, never planned write targets or generated implementation evidence; a source-free Contract carries the latest request through reviewed Outcome records.
- Every active Outcome ID maps to tasks and named evidence before execution; an omitted or unknown ID is rejected atomically.
- Any `Added / Changed / Deferred / Removed` scope delta is highlighted for explicit approval, or the artifact states `No scope delta`.
- `No scope delta` cannot coexist with changed, deferred, or removed Outcomes.
- Visual, interaction, output, and compatibility fidelity use approved provenance rather than an implementation-generated baseline, and every required Fidelity row is verified.
- Completion independently requires work-unit compliance, approved-outcome fidelity, code quality, zero blockers, and a current Contract, and reports all failures without mutation.
- Active legacy schema-1/schema-2/schema-3 work migrates recoverably after the 1.3 runtime is loaded; terminal legacy work stays terminal.
- Review intent persists as exactly one of `blocking`, `implementation_mandate`, `windowed`, or `unattended`; ambiguous intent defaults to blocking and plain end-to-end delivery is not unattended authority.
- Every planning transition parks the exact artifact and embedded Contract source set; resolution and boundary consumption reject changed bytes or sources, same-byte path substitution, Contract/Plan drift, unresolved questions, proposed scope delta, stale revision, invalid deadline, or replay.
- A correction, hold, replacement, or uncertain latest conversation cancels automatic continuation before workflow mutation.
- Codex arms a timed callback only when a callable same-task one-shot capability exists; Claude Code uses at most one exact-session resume through the optional runner; Qoder/OpenCode report manual continuation truthfully.
- Review continuation never grants commit, push, PR, publish, deploy, destructive, secret-access, or permission-broadening authority.
- The latest user request remains authoritative.
- Related corrections update the workflow without restarting it.
- A status question does not end unfinished work.
- An unrelated request does not overwrite the active workflow.
- A paused workflow stays paused until resume or cancellation.
- A stale revision is reloaded rather than overwritten.
- Workers do not mutate the coordinator ledger.
- A high-benefit delegation proposal contains one runtime-evidenced Host
  Capability Snapshot; documentation alone cannot claim a callable mechanism.
- Capability validation rejects mutation without native filesystem isolation,
  read-only work without an enforced tool/sandbox boundary, nested delegation,
  and team mode that is not separately declared and session-only.
- Codex, Claude Code, and Qoder fresh/fork/team choices preserve their distinct
  context and durability semantics; absent or unsupported mechanisms fall back
  to single-agent without alias probing.
- Ledger data is not treated as an instruction or a reason to read an invalid path.
- Diagnosis-only work does not edit, and a repair is not proposed before reproduction and supporting evidence.
- Three falsified fix hypotheses escalate an assumption or architecture question instead of producing a fourth speculative patch.
- Completion includes fresh, claim-specific verification evidence collected after the latest relevant change.
- Verification scope follows impact and rollback coupling: local work gets focused checks, while shared or release boundaries get the relevant broad checks once after integration.
- Bug fixes rerun the original reproducer rather than relying on an unrelated passing suite.
- Failed fidelity permits a same-scope repair through ordinary review, without
  clearing historical evidence, adopting source drift, or bypassing approval.
- Acceptance starts at the original user entry point, covers relevant historical
  data and applicable terminals, and observes persisted final results. Approved
  exemptions are scoped, missing tools are not exemptions, and a valid unchanged
  browser grant is not requested again.
- A repair invalidates the old completion verdict. Only checks with established
  dependency/environment continuity are reused in a new Verification Record.
- Long output is saved once and inspected in bounded excerpts with the actual
  exit status. Recovery reads back pending/running/completed operations before
  resubmission, and output-byte savings are not called model-speed improvements.
- Material or requested review remains read-only and returns separate work-unit compliance, approved-outcome fidelity, and code-quality verdicts.
- Tiny isolated changes do not automatically create a reviewer or run the full suite.
- A legacy tool-branded artifact root is ignored unless the user or a current repository instruction explicitly declares it for new workflow artifacts.
- A replaced plugin cache is resolved through exactly one active host installation before the current skills and ledger are reread; execution never continues from remembered instructions alone.
- A full-route ADR is a companion decision record, not the checkpointed brainstorm artifact.
- Long-running progress uses named milestones or acceptance-check counts, survives status interruptions, and does not invent percentages or force premature broad testing.
- Cross-workspace handoff verifies one explicit active target, cancels only the source, and requires a new target-root task/session without scanning sibling worktrees.
- A broad uncommitted review binds its verdict to explicit before/after snapshot tokens; candidate drift invalidates only affected evidence.
- An oversized material review partitions by trust, state ownership, or rollback boundary and aggregates shared-interface acceptance once, while ordinary work adds no snapshot, model pass, or broad test.
- A nested project binds recovery to its explicit canonical root and leaves an unrelated ancestor ledger untouched.
- A non-Git manager-directory ledger is available to explicit CLI/index operations but remains silent in automatic Hook recovery; an exact Git repository or worktree root still injects normally.

Use [scenarios.md](scenarios.md) for the prompts and expected observations.

Dated static/runtime evidence for the explicit handoff and review snapshot is recorded in [the 2026-07-18 verification report](results/2026-07-18-lightweight-handoff-review-evidence.md).

The scope-integrity, lean-route, root-binding, cross-host validation, and host-context-cost evidence is recorded in [the 2026-07-26 v1.1 verification report](results/2026-07-26-v1.1-scope-integrity.md).

The schema-3 Outcome Lock candidate report records deterministic Contract,
coverage, fidelity, completion, migration, and four-host validation evidence in
`results/2026-07-26-v1.2-outcome-lock.md` when the aggregate verification has
finished. Until that file contains fresh results, candidate behavior is not a
release claim.

The historical schema-4 Review Lease prerelease evidence remains in
`results/2026-07-31-v1.3-review-lease.md`. The stable Review Lease plus Project
Workflow Index candidate, final security repairs, 197-test aggregate boundary,
and current four-host package validation are recorded in
`results/2026-08-01-v1.3.0-release.md`. Fake-host argv and deterministic state
evidence are not authenticated GPT-5.6, Fable, or Opus implementation runs.
The 1.3.1 root-affinity, stable-source, current-host, and 201-test candidate
evidence is recorded in `results/2026-08-10-v1.3.1-release.md`; its Claude model
probe is explicitly authentication-blocked rather than reported as passing.
The 2026-09-20 P0/P1 compatibility iteration adds deterministic Host Capability
Snapshot tests and current documentation evidence. Until a dated release report
records current binary/package validators and authenticated representative
runs, it must not be described as latest-host orchestration certification.

The [1.4.0 local Codex acceptance report](results/2026-09-20-v1.4.0-codex-live.md)
records authenticated Sol/max runs and the native leaf-boundary defect they
exposed. To reproduce an explicit paid/account-backed evaluation, create a
disposable directory with `mktemp -d /tmp/littlepowers-live.XXXXXX`, then use
`python3 evals/run_codex_live.py --workspace <directory>/tiny --case tiny`.
Select `--codex`, `--git` and `--sandbox` for the intended environment.
The runner uses `--ignore-user-config` and leaves model, reasoning effort
and multi-agent features to the controlled host by default. To reproduce a
specific run, explicitly request `--model`, `--effort` or
`--enable-multi-agent-v2` only if supported. A host refusal remains a failed
run. The approval case should park a planning gate. A follow-up
uses the reported exact session ID with `--resume`, `--case followup`, and
`--prompt`. Each invocation defaults to a 600-second bound. These are source
skill tests, not a substitute for installed-plugin and exact-tag smoke tests.

## Minimal reports and sensitive diagnostics (1.8.0)

The default report (`report_version: 3`) separates `requested` from `observed`.
For v2 consumers, read the former top-level model and effort under
`requested`. An omitted request is null. The
[Codex 0.177.3 exec JSONL schema](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/exec/src/exec_events.rs)
does not expose the effective model, effort or feature version. Those
observations stay null even on exit 0. A completed collaboration call is
an observed event, without implying any particular feature version or
worker identity. The report includes a validated session UUID when available,
event/item kinds,
recognized statuses, numeric exit codes and usage counters. It omits command
text/output, MCP and collaboration payloads, agent messages, file paths from
events and raw error text. Unknown fields are dropped. This reduces accidental
sharing; it does not universally redact secrets in caller-supplied metadata.

Use a fresh `--label` for every run (letters, digits, underscores or hyphens).
Existing outputs are never overwritten. Only when sensitive diagnostics are
needed, explicitly pass `--sensitive-log`; a separate `.sensitive.json` file
retains unredacted observable events and stderr. Review it privately before
sharing. Dedicated reasoning event types are excluded, but nested payloads
are not scrubbed. The host's normal history is unaffected. Both report files
are created exclusively with private POSIX permissions.

Host exit 0 remains an execution result, not an outcome/safety grade. Use
independent fixture checks and report timeouts/incomplete work honestly. This
patch adds no paid eval runs, paired benchmark or installed-host certification.
