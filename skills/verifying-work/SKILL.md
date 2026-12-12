---
name: verifying-work
description: Verify changed work with fresh evidence before completion or readiness claims. Use after implementation, fixes, integration, or release preparation.
---

# Verifying work

Match every success claim to fresh observable evidence. Test count alone is not proof, and a broad suite is not automatically better than a check that directly exercises the changed behavior.

## Define the claims

List the immediate and inherited acceptance claims that the final report must support. Include the approved outcome, original symptom for a bug, affected contracts for connected work, approved baseline for fidelity work, and package or platform claims for a release. Do not claim more than the available environment can verify.

For user-facing acceptance, repair after failed acceptance, or reuse of earlier
evidence, read [acceptance-and-evidence](../../references/acceptance-and-evidence.md).
Fix the applicable terminals, tools, historical-data coverage and approved
exemptions before the run. Follow the original user's journey through its final
observable result; an implementation demo or passing unit suite is not enough.

Inspect the changes since the last evidence was collected. A check becomes stale after any relevant code, configuration, dependency, generated artifact, or environment change. Rerun it when ordering is uncertain.

For [native workflow checks](../../references/native-workflows.md),
`needs_root_verification` means the returned claims match the requested
checks. Inspect the underlying evidence and verify independently before
entering the normal Verification Record. Host messages alone cannot pass it.

## Classify impact and rollback scope

Choose the smallest level that covers the plausible rollback boundary:

- **Local:** one isolated contract and an independently reversible file or feature. Run the original reproducer or focused unit/skill check, then inspect the diff.
- **Connected:** several modules or consumers share a boundary and rollback needs coordination. Add the affected integration, build, type, or contract checks to the focused check.
- **Broad:** state or schema, security, hooks, packaging, public API, migration, cross-platform behavior, or a release is affected. Run focused checks first, then the relevant broad suite or release matrix once after integration.

Impact is not line count. A one-line manifest or shared-contract edit may be broad; a larger isolated fixture change may remain local. A full suite is not the default after every small edit.

When independently reversible features are combined, verify each feature at its own boundary first. Run aggregate broad checks only when their integration or release surface requires them.

For a meaningful check catalog, expensive repeated checks or a project profile,
use [project-adaptive delivery](../../references/project-adaptive-delivery.md).
Select by current claims, impact, environment and verified per-check history;
cost only orders work. Reuse original snapshots only after eligibility checks,
rerun affected/unknown checks, and preserve mandatory integrated acceptance.
Measure preparation/recovery overhead too; no reduced coverage to report speed.

## Capture declared inputs before checks

Read [`../../references/outcome-lock.md`](../../references/outcome-lock.md).
After the last implementation edit, run `verification-inputs` with explicit
`--file` paths and any intended `--absent` paths BEFORE running checks. Copy
its output unchanged into the Verification Record `inputs` field. Include the
code, tests, configuration and local dependencies relevant to each claim; do
not include the record itself, ledger, snapshot output or generated check logs.
Never recapture stale inputs without rerunning affected checks. Use a justified
`--manual-reason` only for an outcome with no project-file implementation.

Recording and completion recheck declared input hashes/absence and exact
consumed plan approval. The scope is explicit, bounded and coordinator-owned;
hashes do not prove tests executed, cover undeclared files or environmental
changes, or replace inspection. Old receipts without inputs require capture,
new checks and re-recording, not silent adoption of current hashes.

## Collect fresh evidence

For each claim, record:

- the command, inspection, or user-visible action;
- why its scope covers the impact and rollback boundary;
- its exit status or equivalent result;
- the relevant observed signal, count, or output.

For a bug fix, rerun the original reproducer after the latest edit and run regression coverage for the affected behavior. Do not substitute an unrelated passing suite for the symptom that was fixed.

Treat delegated worker reports as inputs, not final proof. No worker can make
the product completion claim. The root coordinator inspects the integrated
tree and reruns the checks needed to support its own completion claim; affected
integration or broad shared suites run once after integration rather than once
per worker.

For visual, interaction, output-format, or compatibility claims, compare against the approved baseline named by the user or parent contract. An implementation-generated screenshot, fixture, or snapshot may detect regression but cannot prove fidelity. Passing a narrower work-unit check does not satisfy omitted parent acceptance criteria.

If a required tool, credential, platform, service, or deterministic environment is unavailable, state the exact limitation. Do not turn a skipped, flaky, partial, or unexecuted check into success.

## Inspect the integrated diff

Review the final intended diff and status for unintended files, debug statements, temporary artifacts, accidental generated output, secrets, and changes outside the authorized scope. Confirm that the actual rollback unit still matches the chosen verification level.

## Gate the report

Use a compact claim-evidence summary when several claims exist. Mark work complete only when every immediate and inherited claim has fresh supporting evidence and no blocking limitation remains. A passed task or rollback unit cannot complete a narrower slice of the approved outcome.

For a tracked workflow, read
[`../../references/outcome-lock.md`](../../references/outcome-lock.md), stay in
`phase=verify`, and create one Verification Record artifact. Include every
active `OUT-###`, every required `FID-###`, explicit fidelity evidence paths,
blocking evidence, and independent work-unit compliance, approved-outcome
fidelity, and code-quality verdicts. A valid `fail` or `blocked` record is
useful recovery evidence; do not rewrite it as pass. Preserve distinct attempt
files. A lawful repair may return to execution or normal plan review without
first passing acceptance; it cannot bypass approval or completion gates.

Record it before completion:

```bash
<python> <state-cli> --root <project-root> record-verification \
  --workflow <id> --expect-revision <revision> \
  --artifact <verification.md>
```

Use the returned revision. Then run `complete`; its fresh aggregate gate reports
all remaining contract, coverage, baseline, evidence, verdict, and blocker
failures without advancing a rejected revision.

Report the selected scope and rationale, exact checks and observed results, diff inspection, and unresolved limitations. Use narrower language when evidence is narrower than the requested outcome.

## Execution efficiency

When execution efficiency was used, load [execution efficiency](../../references/execution-efficiency.md) and verify check IDs/coverage, all critical findings, full evidence and required visuals, pending-event recovery, real timeout/cancellation and the original notification agreement. Separate measured new text/images, actual model requests, wall/tool costs, setup/recovery and context/compaction evidence; unavailable host measurements stay unknown. Local fixtures do not certify every host.
