# Native workflow checks

Use this optional exchange when a host stage returns test or review results against an approved Plan Map. Skip it for Direct work or when a normal focused check is enough. The helper is local, read-only and independent of any host API. It starts no agents, tools, timers or sessions.

## Choose the boundary

| Host label | Coordinator behavior |
| --- | --- |
| `antigravity-workflow` | Use for an explicitly authorized Antigravity `run_workflow`, `/goal`, or `/swarm` stage returning evidence against the current approved task. Recheck root, revision, and inputs independently; host orchestration never grants approval, ledger write access, or completion. |
| `codex-persistent` | At a new turn, compaction or fork, reconcile the latest user message, root, checkpoint and review status. Persistent mode and legacy Goal supply no approval or permission to delegate. |
| `claude-workflow` | Use an explicitly authorized Claude Code workflow stage. Recheck the current session's restrictions and tool availability after resuming. A background completion message cannot resolve a gate. |
| `qoder-forge` | Map the selected Forge test or review stage to a task in the same approved plan. Recheck after a stage, model or worktree change. A separate Forge project needs its own explicit root. |
| `opencode` | Use the same checks manually in the current project. No scheduler is assumed. |

These labels scope reports. They imply no installed capability. Only the root coordinator can write the ledger. Follow the [delegation gate](delegation.md) before any worker launch, give workers a bounded leaf assignment and keep their parent-ledger access read-only. A host script, pass indication or notification cannot authorize a commit, release, external write or new scope.

## Before the native checks

1. Read the latest user request and `context`. Stop on intervention, handoff, pause, open review, drift or ownership ambiguity. Complete any authorized edits first. At the normal execution checkpoint set `--current-task` to the exact Plan Map task label, such as `T1`.
2. Use the canonical root and the latest workflow ID and revision. Name the relevant final inputs explicitly. A deleted input uses `--absent`. The same no-follow and size limits as `verification-inputs` apply. If a meaningful file scope is unavailable, use ordinary coordinator verification.
3. Run `brief` before the checks. For example, with the loaded plugin and known checkpoint in shell variables, run the following in Bash.

```bash
native="$PLUGIN_ROOT/scripts/littlepowers_native.py"
scope=(--root "$PROJECT_ROOT" --workflow "$WORKFLOW" --expect-revision "$REVISION"
       --host qoder-forge --task T1 --file src/display.py --file tests/test_display.py)
python3 -B "$native" brief "${scope[@]}"
```

Read the task, selected inputs and `return_template`. Every approved outcome mapped to this task contributes its planned evidence tokens. The binding covers the root, workflow, revision, host label, task, contract, plan and input digests. It detects mismatches but cannot prove who ran a check. Send only the relevant task, constraints, checks and return template through an authorized channel. Do not send ledger or transcript contents.

## On return

Return the template as one JSON object. Keep the exact binding and each outcome and evidence pair. Replace `unknown` with `pass` or `fail` only for observed results. Include a short non-sensitive observation for each pass or failure, up to 1,024 characters. Leave unobserved checks `unknown` with `null` observations. For example, one returned row might be

```json
{"outcome":"OUT-001","evidence":"test:display","status":"pass","observation":"3 display tests passed, exit 0"}
```

The coordinator supplies the original arguments and reads the returned JSON on stdin. Never interpolate a worker's text into a command. The helper accepts up to 256 KiB of unique-key UTF-8 JSON, with only `binding` and `checks` at the top level. It never opens report-supplied paths or echoes observations.

```bash
python3 -B "$native" review "${scope[@]}" < "$RETURNED_JSON"
```

- Exit 0 with `needs_root_verification` means the reported checks match and claim success. `accepted` stays false. Inspect actual output, reproduce critical checks independently and use the ordinary [Verification Record](outcome-lock.md) for all active outcomes and fidelity comparisons.
- Exit 1 lists failed, unknown or missing checks. Preserve earlier failures and address them before relying on later results.
- Exit 2 rejects a stale binding, duplicate or foreign checks, malformed report, ineligible state, changed inputs or unapproved task. Reconcile with the user request and ledger. After corrections or scope changes obtain a fresh brief and rerun affected checks. Never copy a new binding onto old results.

A result can be inspected repeatedly at the same unchanged checkpoint. It cannot advance the checkpoint. Changes outside the declared files, such as a tool, account or permission change, still require coordinator judgment and fresh checks.
