---
name: managing-littlepowers
description: Inspect or manage Littlepowers ledger status, health, pause, resume, cancel, replacement, cleanup, or troubleshooting. Do not edit product code.
---

# Managing Littlepowers

Operate the recovery ledger without assuming the user's project contains the Littlepowers source tree.

Resolve `<state-cli>` as follows:

- Claude Code expands `${CLAUDE_PLUGIN_ROOT}/scripts/littlepowers_state.py`.
- Qoder CLI expands `${QODER_PLUGIN_ROOT}/scripts/littlepowers_state.py`.
- In Antigravity, Codex, or OpenCode, resolve `../../scripts/littlepowers_state.py` from this loaded `SKILL.md` path.

If that path disappeared or versions disagree, stop. Follow `using-littlepowers` at a new task or session boundary after refreshing. Registry, marketplace, cache and loaded paths may differ. Never switch scripts within an active task.

Use an available Python 3 launcher. Run `doctor` for trust, ignore, schema, and validity checks; run `show --json` for status. These commands are read-only.

For loading diagnostics, check the native
plugin registry, the current session's skill list or invocation, and actual
Hook delivery independently. Use `doctor --host-observations` with a bounded
JSON object on stdin when those observations are available. Include `host`
(`antigravity`, `antigravity-cli`, `antigravity-app`, `antigravity-ide`,
`codex`, `codex-cli`, `codex-desktop`, `claude`, `claude-code`, `claude-cli`, `claude-desktop`,
`qoder-desktop`, `qoder-ide`, `qoder-cli`, or `opencode`), `version`, and the exact canonical
`workspace_root`. Omitted rows report `not observed`.

- `plugin_registration` uses `status` `enabled`, `disabled`, or `missing` and
  `source` `host-registry`.
- `skill_discovery` uses `status` `visible` or `missing` and `source`
  `host-skill-list` or `host-skill-invocation`.
- Optional `runtime` accepts the observed plugin versions `registered`, `cached`,
  `source`, `loaded` and the canonical `loaded_root` from the running skill.
  Omit unknown values. The CLI compares these to its adjacent host manifest
  without opening any supplied path. `consistent` requires the loaded version
  and root. A conflict or unverified identity cannot authorize a switch.
- `hook_injection` uses `status` `injected` or `not-injected` with `source`
  `host-event`, or `injected` with `recovery-readback`. Include the observed
  `event`, `workflow_id`, and `revision`. Use `blocked` with `host-diagnostic`
  and `event` for an explicit host refusal. Read back the bound checkpoint
  before any manual recovery so an old prompt or ledger read cannot be
  reported as automatic injection. A manifest or trusted setting only
  describes configuration. Leave unavailable observations absent, including
  when no active checkpoint means the Hook is expected to be silent.
  For `SessionStart`, optionally include `session_source` (such as `fork` on
  Claude or Codex, `new` on Qoder CLI, or `compact`). A transferred source
  requires the source ID and revision and reports `Hook handoff` separately.
  Other events include `PreInvocation`, `UserPromptSubmit`, `SubagentStart` and legacy
  `PostCompact`. Only report observations the host actually exposed.

Supply only the documented fields and current-session observations. The CLI
reports their source and checks matching Hook workflow identity against the
ledger. Keep transcript text, secrets, and full host configuration out of the
input. Each diagnostic row is independent of the ledger health exit code.

Example stdin for a version check, using only observed fields. Replace the
paths and versions with the actual canonical values.

```json
{
  "host": "claude-cli",
  "version": "2.1.346",
  "workspace_root": "/work/project",
  "runtime": {
    "registered": "1.8.0",
    "cached": "1.8.0",
    "source": "1.7.0",
    "loaded": "1.7.0",
    "loaded_root": "/work/local-market/littlepowers"
  }
}
```

This mismatch should report `conflict`. Never run a script from a reported
path to resolve a conflict. Use a known installation for diagnostics.

Run `doctor --check-launcher` explicitly to start the bundled Hook launcher
once without a workflow event. Run it with the host's PATH. A shell result
does not establish that a desktop session sees the same Python or received
the Hook. Check the reported exit code before changing any settings.

When the native task list is unavailable, including Qoder BYOK sessions with
task tracking disabled, use `context`, `show --json`, and the necessary
`read-artifact` at the exact root to recover the latest eligible checkpoint.
For a stored review gate, check `review-status` for the exact gate revision and
honor its current eligibility. Continue from durable state when allowed and
record native task tracking as unavailable.

Report the ledger's `progress` as written. If it is absent, describe the current task, completed checkpoints, and next action without inventing a percentage. Also report the stored contract, coverage, baseline, fidelity, review policy, gate key/state, and deadline summary. These are last-known facts; `show`, context, and Hook commands do not refresh files. For an open gate, run `review-status --workflow <id> --gate-revision <opened-revision> --json` when the user asks for current eligibility.

When the user explicitly asks for an overview of independent iterations in the
same Git project, use the opt-in Project Workflow Index. The global `--root`
must name the exact manager worktree. Register and unregister only roots the
user or current task explicitly supplied; never search siblings or infer likely
worktrees. `project-status` is read-only, reports the manager plus stored
members, isolates per-member errors, and never changes, resumes, hands off, or
prunes a workflow. The index is not a second ledger and does not allow multiple
top-level workflows in one worktree.

If the lock is `reconcile_required`, explain that active legacy implementation
cannot continue until the approved contract is bound and its Plan Map passes.
If it is `drifted`, use `check-contract` for an explicit observation and require
approved rebind for changed content. Do not repair either condition by editing
`.littlepowers/state.json`.

Pause, resume, handoff, cancel, checkpoint, and complete require the workflow ID and current revision from `show --json`. Pass both with `--workflow <id> --expect-revision <revision>`. Use the newly returned revision after every mutation.

Completion is valid only from `phase=verify` after a current bound contract,
passing coverage, a recorded Verification Record, passing work-unit and
approved-outcome fidelity verdicts, required code-quality approval, and zero
blockers. The completion command performs fresh deterministic checks and lists
all failures.

An open Review Gate blocks ordinary checkpoint, bind/check/validate,
pause/resume, handoff, and completion mutations. Use the exact
policy-matching `resolve-review`, replace the same corrected artifact, or
`cancel-review` before another lifecycle operation. Whole-workflow cancellation
remains available. Do not edit the raw ledger.

Examples:

```bash
<python> <state-cli> doctor
<python> <state-cli> show --json
<python> <state-cli> --root <manager-root> project-register \
  --member-root <explicit-worktree-root> [--label <label>]
<python> <state-cli> --root <manager-root> project-status --json
<python> <state-cli> --root <manager-root> project-unregister \
  --member-root <explicit-worktree-root>
<python> <state-cli> review-status \
  --workflow <id> --gate-revision <opened-revision> --json
<python> <state-cli> set-review-policy \
  --workflow <id> --expect-revision <revision> \
  --mode <blocking|implementation_mandate|windowed|unattended> \
  [--through <next_phase|execute> --wait-seconds <60..604800>]
<python> <state-cli> cancel-review \
  --workflow <id> --expect-revision <revision> --reason <reason>
<python> <state-cli> check-contract \
  --workflow <id> --expect-revision <revision>
<python> <state-cli> bind-contract \
  --workflow <id> --expect-revision <revision> \
  --artifact <contract.md> --approval-kind review-gate
<python> <state-cli> validate-plan \
  --workflow <id> --expect-revision <revision> --artifact <plan-or-shape.md>
<python> <state-cli> record-verification \
  --workflow <id> --expect-revision <revision> --artifact <verification.md>
<python> <state-cli> pause --workflow <id> --expect-revision <revision>
<python> <state-cli> resume --workflow <id> --expect-revision <revision>
<python> <state-cli> handoff --workflow <id> --expect-revision <revision> \
  --target-root <absolute-path> \
  --target-workflow <target-id> --target-revision <target-revision>
<python> <state-cli> cancel --workflow <id> --expect-revision <revision>
<python> <state-cli> start --replace \
  --workflow <id> --expect-revision <revision> \
  --objective "<replacement outcome>" \
  --phase <brainstorm|shape|execute> \
  --next-action "<next observable action>"
```

The bracketed policy pair is mandatory only for `windowed`. Contract binding
and Plan validation also require and once consume the matching successful
Review Gate resolution for the original path, bytes, and declared source
digests; the displayed `approval-kind` is not standalone authorization.

Use `handoff` only for an actual transfer to a different workspace root. The target ledger must already exist and be active. The command verifies that explicit target, then cancels only the source workflow and records a pointer; it never writes the target or changes the current task root. Continue in a new task or session rooted at the target and verify its current state there. Do not scan sibling worktrees to discover a destination.

On a conflict, reload and explain which workflow or revision changed. Do not retry blindly.

Starting with `--replace` archives any current ledger, including a terminal one, and requires its workflow ID and revision. Use it for an active or paused ledger only when the latest request clearly switches objectives; use it for a terminal ledger when beginning the next tracked objective. Uninstalling the plugin does not remove `.littlepowers`; preserve, archive, or delete that local directory only when the user requests cleanup and confirms the exact workspace.

`project-unregister` removes only index membership and remains usable after a
registered worktree was deleted. It never deletes a worktree, branch, ledger,
or archive. `doctor` validates a present index without visiting member roots.

Schema 4's first successful mutation of a schema-1/2/3 ledger writes one
byte-identical matching `pre-schema4` archive. A 1.2 runtime cannot read schema
4; stop all writers and restore the exact matching archive before an explicit
runtime rollback. Never downgrade the live ledger in place.
