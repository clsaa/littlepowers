#!/usr/bin/env python3
"""Exercise a four-step user journey and compare actual check executions."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from delivery_fixture import context, delivery, milliseconds, now, read, write


STATE_CLI = Path(__file__).resolve().parents[1] / "scripts" / "littlepowers_state.py"
STEPS = ["entry", "supplemental-input", "handoff", "readback"]
RESULT_PATH = "docs/result.md"
SUPPLEMENT = "Include the pending decision alongside the historical note."
HISTORY = "Historical note retained from the first session."


def state(cli: Path, root: Path, *arguments: str) -> str:
    completed = subprocess.run(
        [sys.executable, str(cli), "--root", str(root), *arguments],
        encoding="utf-8", capture_output=True, check=False, timeout=10,
    )
    if completed.returncode:
        raise RuntimeError(f"{arguments[0]} exited {completed.returncode}: {completed.stderr.strip()}")
    return completed.stdout


def mutation(cli: Path, root: Path, command: str, snapshot: dict, *arguments: str) -> dict:
    return json.loads(state(cli, root, command, "--workflow", snapshot["workflow_id"],
                            "--expect-revision", str(snapshot["revision"]), *arguments))


def result_inputs(target: Path) -> dict:
    return json.loads(state(STATE_CLI, target, "verification-inputs", "--file", RESULT_PATH))


def record_result(target: Path, current: dict, inputs: dict, artifact_path: str) -> dict:
    evidence = ["interaction:result"]
    record = {
        "inputs": inputs,
        "work_unit": {"status": "pass", "evidence": evidence},
        "outcome_fidelity": {"status": "pass", "evidence": evidence},
        "code_quality": {"required": False, "status": "not_required", "evidence": []},
        "blocking_evidence": [],
        "outcomes": [{"outcome": "OUT-001", "status": "pass", "evidence": evidence}],
        "fidelity": [],
    }
    (target / artifact_path).write_text(
        "[Read the saved result](result.md)\n\n<!-- littlepowers:verification:v1 -->\n```json\n"
        + json.dumps(record, indent=2) + "\n```\n<!-- /littlepowers:verification -->\n",
        encoding="utf-8",
    )
    return mutation(STATE_CLI, target, "record-verification", current, "--artifact", artifact_path)


def create_journey(root: Path, baseline_cli: Path) -> tuple[Path, dict]:
    source, target = root / "source", root / "target"
    subprocess.run(["git", "init", "-q", str(source)], check=True, timeout=10)
    subprocess.run(
        ["git", "-C", str(source), "-c", "user.name=Littlepowers Fixture", "-c",
         "user.email=fixture@example.invalid", "-c", "commit.gpgsign=false",
         "commit", "-q", "--allow-empty", "-m", "fixture"],
        check=True, timeout=10,
    )
    subprocess.run(["git", "-C", str(source), "worktree", "add", "-q", "--detach", str(target)],
                   check=True, timeout=10)
    for worktree in (source, target):
        (worktree / "docs").mkdir()

    (source / "docs/history.md").write_text(HISTORY, encoding="utf-8")
    entry = json.loads(state(baseline_cli, source, "start", "--phase", "brainstorm",
                             "--objective", "Recover the synthetic meeting note",
                             "--artifact", "brainstorm=docs/history.md"))
    entry = mutation(baseline_cli, source, "checkpoint", entry, "--progress", "Historical note saved")
    recovered = state(STATE_CLI, source, "context")
    assert entry["workflow_id"] in recovered and json.dumps(str(source)) in recovered
    legacy_artifact = mutation(STATE_CLI, source, "read-artifact", entry, "--key", "brainstorm")
    assert legacy_artifact["content"] == HISTORY
    write(root, "entry.json", {"recovered_same_project": True, "history": legacy_artifact["content"]})

    updated = mutation(STATE_CLI, source, "checkpoint", entry, "--progress", SUPPLEMENT)
    supplemented = json.loads(state(STATE_CLI, source, "show", "--json"))
    assert supplemented["workflow_id"] == entry["workflow_id"] and supplemented["revision"] == updated["revision"]
    write(root, "supplemental-input.json", {"persisted_user_input": supplemented["progress"]})

    target_shape = target / "docs/shape.md"
    target_shape.write_text(
        "<!-- littlepowers:contract:v1 -->\n```json\n"
        '{"route":"compact","sources":[],"scope_delta":{"status":"none","consequences":[]},'
        '"baseline":{"requirement":"not_applicable","source_ids":[]},'
        '"review":{"code_quality_required":false},"outcomes":[{"id":"OUT-001",'
        '"title":"Retain the historical note and pending decision in the result","disposition":"active"}],'
        '"fidelity":[]}\n```\n<!-- /littlepowers:contract -->\n'
        "<!-- littlepowers:plan-map:v1 -->\n```json\n"
        '{"mappings":[{"outcome":"OUT-001","tasks":["T1"],"evidence":["interaction:result"]}]}\n'
        "```\n<!-- /littlepowers:plan-map -->\n",
        encoding="utf-8",
    )
    destination = json.loads(state(
        baseline_cli, target, "start", "--phase", "shape", "--review-policy", "blocking",
        "--objective", "Continue the synthetic note in the target worktree", "--artifact", "shape=docs/shape.md",
    ))
    destination = mutation(baseline_cli, target, "checkpoint", destination, "--completed", "shape")
    waiting = mutation(baseline_cli, target, "park-review", destination, "--artifact-key", "shape",
                       "--scope-delta", "none", "--unresolved-questions", "0")
    before_handoff = state(STATE_CLI, target, "show", "--json")
    mutation(STATE_CLI, source, "handoff", updated, "--target-root", str(target),
             "--target-workflow", waiting["workflow_id"], "--target-revision", str(waiting["revision"]))
    pointer = json.loads(state(STATE_CLI, source, "show", "--json"))["handoff"]
    status = json.loads(state(STATE_CLI, target, "review-status", "--workflow", waiting["workflow_id"],
                              "--gate-revision", str(waiting["review"]["gate"]["opened_revision"]), "--json"))
    assert pointer["target_root"] == str(target) and pointer["target_workflow_id"] == waiting["workflow_id"]
    assert pointer["validated_revision"] == waiting["revision"]
    assert before_handoff == state(STATE_CLI, target, "show", "--json")
    write(root, "handoff.json", {"matched_target": True, "review_status": status["status"]})

    approved = mutation(STATE_CLI, target, "resolve-review", waiting, "--kind", "explicit_approval")
    bound = mutation(STATE_CLI, target, "bind-contract", approved, "--artifact", "docs/shape.md",
                     "--approval-kind", "review-gate")
    planned = mutation(STATE_CLI, target, "validate-plan", bound, "--artifact", "docs/shape.md")
    write(target, RESULT_PATH, {"title": "Meeting note", "history": HISTORY, "decision": SUPPLEMENT})
    executed = mutation(STATE_CLI, target, "checkpoint", planned, "--phase", "execute")
    verification = mutation(STATE_CLI, target, "checkpoint", executed, "--phase", "verify")
    inputs = result_inputs(target)
    assert read(target, RESULT_PATH) == {"title": "Meeting note", "history": HISTORY, "decision": SUPPLEMENT}
    return target, record_result(target, verification, inputs, "docs/verification.md")


def check(root: Path, target: Path, current: dict, step: str) -> dict:
    if step == "readback":
        artifact = mutation(STATE_CLI, target, "read-artifact", current, "--key", "evidence")
        assert artifact["workflow_id"] == current["workflow_id"]
        assert artifact["content"].startswith("[Read the saved result](result.md)")
        data = read(target, RESULT_PATH)
        assert data["history"] == HISTORY, "the readback lost the historical note"
        assert data.get("decision") == SUPPLEMENT, "the readback lost the user's added requirement"
        return data
    facts = read(root, f"{step}.json")
    expected = {
        "entry": {"recovered_same_project": True, "history": HISTORY},
        "supplemental-input": {"persisted_user_input": SUPPLEMENT},
        "handoff": {"matched_target": True, "review_status": "waiting"},
    }
    assert facts == expected[step], f"unexpected user-visible result for {step}"
    return facts


def run_attempts(root: Path, target: Path, current: dict, profile: dict, receipts: dict,
                 selected: list[str], observed: dict, attempt: str) -> None:
    for step in selected:
        started = now()
        timing = time.perf_counter_ns()
        try:
            result, output = "pass", check(root, target, current, step)
        except AssertionError as exc:
            result, output = "fail", str(exc)
        reference = f"evidence/{attempt}-{step}.json"
        write(root, reference, {"step": step, "result": result, "observed": output})
        evidence_hash = hashlib.sha256((root / reference).read_bytes()).hexdigest()
        previous = receipts.get(step)
        receipts[step] = dict(receipt_version=1, project_id=profile["project_id"],
            workflow_id=observed["workflow_id"], check_id=step, attempt_id=f"{attempt}:{step}",
            fingerprint=observed["current"][step], captured_at=observed["now"], started_at=started,
            finished_at=now(), result=result, exit_code=int(result == "fail"),
            duration_ms=round(milliseconds(timing)), supersedes=[previous["attempt_id"]] if previous else [],
            evidence=[dict(ref=reference, sha256=f"sha256:{evidence_hash}", saved=True, upstream_complete=True)])


def run_journey(baseline_cli: Path) -> dict:
    with tempfile.TemporaryDirectory(prefix="littlepowers-journey-") as directory:
        root = Path(directory).resolve()
        (root / "evidence").mkdir()
        (root / "checker.py").write_bytes(Path(__file__).read_bytes())
        target, current = create_journey(root, baseline_cli.resolve())
        profile = dict(profile_version=1, project_id="workflow-journey", revision=0, improvements=[],
            boundaries=[dict(id=step, consumers=[], complete=True) for step in STEPS], checks=[])
        for step in STEPS:
            inputs = [f"target/{RESULT_PATH}", "target/docs/verification.md"] if step == "readback" else [f"{step}.json"]
            profile["checks"].append(dict(id=step, version="1", command=f"verify {step}", covers=[step],
                boundaries=[step], requires=["python"], mandatory=step == "handoff", live=False,
                max_age_seconds=None, samples_ms=[], stages=["development"], inputs=inputs + ["checker.py"]))

        def observe(receipts: dict, changed: list[str]) -> dict:
            snapshot = context(root, profile, receipts, changed, claims=STEPS, data="synthetic note")
            snapshot["fresh_checks"] = ["handoff"]
            return snapshot

        receipts: dict = {}
        run_attempts(root, target, current, profile, receipts, STEPS, observe(receipts, []), "initial")
        assert all(row["result"] == "pass" for row in receipts.values())
        updated = read(target, RESULT_PATH) | {"title": "Approved meeting note"}
        write(target, RESULT_PATH, updated)
        observed = observe(receipts, ["readback"])
        comparison = dict(receipts)
        run_attempts(root, target, current, profile, comparison, STEPS, observed, "all")

        # This iteration requires a fresh handoff check even with unchanged inputs.
        candidate_receipts = [row for step, row in receipts.items() if step != "handoff"]
        selected = delivery.select(profile, observed, candidate_receipts)
        assert selected["status"] == "ready" and not selected["coverage_missing"], selected
        for step in selected["reuse_candidates"]:
            assert delivery.reuse(profile, observed, receipts[step])["reusable"]
        run_attempts(root, target, current, profile, receipts, selected["run"], observed, "selective")
        assert all(receipts[step]["result"] == comparison[step]["result"] == "pass" for step in STEPS)
        merged = delivery.merge_inputs(list(receipts.values()))

        previous_pass = receipts["readback"]
        write(target, RESULT_PATH, {"title": updated["title"], "history": updated["history"]})
        run_attempts(root, target, current, profile, receipts, ["readback"],
                     observe(receipts, ["readback"]), "defect")
        assert receipts["readback"]["result"] == "fail"
        write(target, RESULT_PATH, updated)
        restored = observe(receipts, [])
        stale = delivery.reuse(profile, restored, previous_pass)
        assert not stale["reusable"] and stale["reason"] == "latest_attempt_unknown_or_different"
        final_inputs = result_inputs(target)
        run_attempts(root, target, current, profile, receipts, ["readback"], restored, "repair")
        assert receipts["readback"]["result"] == "pass"
        verified = record_result(target, current, final_inputs, "docs/verification-final.md")
        finished = mutation(STATE_CLI, target, "complete", verified)
        assert finished["status"] == "complete" and check(root, target, finished, "readback") == updated

        return {
            "evidence_level": "local CLI journey with synthetic data and user interactions",
            "coverage": {"passed": len(STEPS), "required": len(STEPS), "steps": STEPS},
            "user_interventions": {"supplemental_input": 1, "approval": 1, "extra": 0},
            "rechecks": {"run_all": len(comparison), "selective": len(selected["run"]),
                         "ran": selected["run"], "reused": selected["reuse_candidates"]},
            "defect_detected": True, "stale_pass_rejected": stale["reason"],
            "verification_inputs": merged,
            "evidence": {path.name: read(root, f"evidence/{path.name}")
                         for path in sorted((root / "evidence").glob("*.json"))},
        }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline-state-cli", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("output must be a new path to preserve prior attempts")
    report = run_journey(args.baseline_state_cli)
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
    print(json.dumps({key: report[key] for key in ("coverage", "user_interventions", "rechecks")}))


if __name__ == "__main__":
    main()
