from __future__ import annotations

import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

import test_outcome_gates as fixtures
import littlepowers_state as ledger


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/littlepowers_native.py"
HOSTS = ("antigravity-workflow", "codex-persistent", "claude-workflow", "qoder-forge", "opencode")


class NativeWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.fixture = fixtures.OutcomeGateTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.tearDown)
        self.root = self.fixture.root.resolve()
        plan = fixtures.plan_map()
        plan["mappings"][0]["evidence"].append("inspection:boundary")
        self.fixture.plan_path.write_text(fixtures.block("plan-map", plan), encoding="utf-8")
        self.state = self.fixture.state

    def ready(self):
        planned = self.fixture.validate_plan(self.fixture.bind())
        self.state = self.fixture.checkpoint(planned, phase="execute", current_task="Task 1")

    def call(self, command="brief", *, host=HOSTS[0], task="Task 1", report=None,
             more=(), expected=0, revision=None, workflow=None, scope=None):
        if scope is None:
            scope = ["--file", "implementation.py", "--absent", "old.py"]
        args = [
            sys.executable, "-B", str(SCRIPT), command, "--root", str(self.root),
            "--host", host, "--task", task,
            "--workflow", workflow or self.state["workflow_id"],
            "--expect-revision", str(revision or self.state["revision"]), *scope, *more,
        ]
        before = {str(p): p.read_bytes() for p in (self.root / ".littlepowers").rglob("*") if p.is_file()}
        result = subprocess.run(
            args, text=True, capture_output=True, timeout=8, check=False,
            input=report if isinstance(report, str) else json.dumps(report),
        )
        after = {str(p): p.read_bytes() for p in (self.root / ".littlepowers").rglob("*") if p.is_file()}
        self.assertEqual(before, after)
        self.assertEqual(result.returncode, expected, result.stderr + result.stdout)
        self.assertNotIn("Traceback", result.stderr)
        self.assertNotIn("CANARY", result.stderr + result.stdout)
        if expected == 2:
            self.assertIn("littlepowers-native:", result.stderr)
        return json.loads(result.stdout) if expected != 2 else result.stderr

    def passing(self, host=HOSTS[0]):
        brief = self.call(host=host)
        self.assertEqual(brief["workflow_id"], self.state["workflow_id"])
        self.assertEqual(brief["revision"], self.state["revision"])
        self.assertEqual(brief["host"], host)
        self.assertEqual(brief["task"], "Task 1")
        self.assertEqual(brief["ledger_access"], "read-only")
        self.assertEqual(brief["inputs"], ledger.capture_verification_inputs(
            self.root, files=["implementation.py"], absent=["old.py"]
        ))
        report = brief["return_template"]
        self.assertEqual({(x["outcome"], x["evidence"]) for x in report["checks"]},
                         {("OUT-001", "inspection:boundary"), ("OUT-001", "test:primary-behavior")})
        for check in report["checks"]:
            self.assertEqual(check["status"], "unknown")
            check.update(status="pass", observation="CANARY: one check completed")
        return report

    def test_host_brief_and_review_are_read_only_and_never_grant_acceptance(self):
        self.ready()
        for host in HOSTS:
            with self.subTest(host=host):
                report = self.passing(host)
                report["checks"].reverse()
                outcome = self.call("review", host=host, report=report)
                self.assertEqual(outcome["status"], "needs_root_verification")
                self.assertEqual(outcome["checked"], 2)
                self.assertFalse(outcome["accepted"])
                self.assertNotIn("OUT-002", json.dumps(outcome))
        with self.assertRaises(ledger.StateError):
            ledger.command_finish(self.fixture.writer(self.state), self.root, "complete")

    def test_missing_unknown_and_failed_checks_are_not_success(self):
        self.ready()
        report = self.passing()
        for status, field in (("fail", "failed"), ("unknown", "unknown")):
            report["checks"][0]["status"] = status
            outcome = self.call("review", report=report, expected=1)
            self.assertEqual(outcome["status"], "incomplete")
            self.assertEqual(len(outcome[field]), 1)
            self.assertFalse(outcome["accepted"])
        removed = report["checks"].pop(0)
        missing = self.call("review", report=report, expected=1)["missing"]
        self.assertEqual(missing, [{"outcome": removed["outcome"], "evidence": removed["evidence"]}])

    def test_untrusted_reports_cannot_introduce_a_path_action_or_new_requirement(self):
        self.ready()
        report = self.passing()
        check = report["checks"][0]
        for invalid in (
            {"path": "../CANARY"}, {"outcome": "OUT-002"}, {"observation": None},
            {"evidence": "test:CANARY"}, {"status": "approved"}, {"status": []},
            {"observation": " "}, {"observation": "x" * 1025}, {"outcome": {}},
        ):
            altered = copy.deepcopy(report)
            altered["checks"][0].update(invalid)
            self.call("review", report=altered, expected=2)
        for malformed in (
            " " * 262145, '{"binding":1,"binding":1}', "[" * 1500, [],
            report | {"checks": [check, check]}, report | {"checks": "CANARY"},
            report | {"command": "CANARY"}, report | {"binding": "stale"},
        ):
            self.call("review", report=malformed, expected=2)

    def test_replay_after_correction_new_revision_or_host_switch_is_refused(self):
        self.ready()
        report = self.passing()
        self.call("review", report=report, host=HOSTS[1], expected=2)
        self.call("review", report=report, task="Task 2", expected=2)
        self.call("review", report=report, workflow="other", expected=2)
        prior = self.state["revision"]
        self.state = self.fixture.checkpoint(self.state, progress="User changed the approach")
        self.call("review", report=report, revision=prior, expected=2)
        self.call("review", report=report, expected=2)
        self.state = ledger.command_pause(self.fixture.writer(self.state), self.root)
        self.call(expected=2)
        self.call("review", report=report, expected=2)

    def test_unknown_or_completed_task_and_terminal_workflows_are_refused(self):
        self.ready()
        self.state = self.fixture.checkpoint(self.state, current_task="Other")
        self.call(task="Other", expected=2)
        self.state = self.fixture.checkpoint(self.state, current_task="Task 1", completed=["Task 1"])
        self.call(expected=2)
        self.state = ledger.command_finish(self.fixture.writer(self.state), self.root, "cancelled")
        self.call(expected=2)

    def test_scope_drift_and_changed_or_missing_files_are_refused(self):
        self.ready()
        report = self.passing()
        self.call("review", report=report, scope=["--file", "implementation.py"], expected=2)
        self.call("review", report=report, more=["--file", "../outside"], expected=2)
        self.call(scope=[], expected=2)
        for path in ("old.py", "implementation.py", "docs/product/prd.md", "docs/plans/plan.md"):
            target = self.root / path
            original = target.read_bytes() if target.exists() else None
            target.write_bytes((original or b"") + b"\n# changed\n")
            self.call("review", report=report, expected=2)
            if original is None:
                target.unlink()
            else:
                target.write_bytes(original)
        (self.root / "implementation.py").unlink()
        self.call("review", report=report, expected=2)

    def test_open_review_never_exports_a_task(self):
        self.state = self.fixture.checkpoint(
            self.state, artifact=["plan=docs/plans/plan.md"], completed=["plan"], current_task="Task 1"
        )
        self.state = ledger.command_park_review(
            self.fixture.writer(self.state, artifact_key="plan", scope_delta="none",
                                unresolved_questions=0, replace=False), self.root
        )
        self.assertIn("review", self.call(expected=2).lower())

    def test_direct_work_does_not_acquire_an_implicit_plan(self):
        self.state = ledger.command_start(
            self.fixture.writer(self.state, objective="A direct fix", replace=True,
                                phase="execute", direct_lock=True, current_task="Task 1",
                                next_action="Check the direct fix"),
            self.root,
        )
        self.state = self.fixture.checkpoint(self.state, current_task="Task 1")
        self.assertIn("Plan Map", self.call(expected=2))

    def test_compact_end_to_end_with_real_state_cli_and_handoff(self):
        self.root = self.root / "project"
        self.root.mkdir()
        target = self.root / "target"
        target.mkdir()
        contract = fixtures.contract_record() | {"route": "compact", "sources": []}
        plan = fixtures.plan_map()
        for row in plan["mappings"]:
            row["tasks"] = ["Task 1"]
        (self.root / "shape.md").write_text(
            fixtures.block("contract", contract) + fixtures.block("plan-map", plan), encoding="utf-8"
        )
        (self.root / "implementation.py").write_text("assert 2 + 2 == 4\n", encoding="utf-8")

        def change(command, *options, root=None):
            bound = [] if command == "start" else [
                "--workflow", self.state["workflow_id"], "--expect-revision", str(self.state["revision"])
            ]
            cli = [sys.executable, "-B", str(SCRIPT.with_name("littlepowers_state.py")),
                   "--root", str(root or self.root), command, *bound, *options]
            result = subprocess.run(cli, capture_output=True, text=True, timeout=8)
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)

        self.state = change("start", "--phase", "shape", "--objective", "Verify the approved change")
        self.state = change("checkpoint", "--artifact", "shape=shape.md", "--completed", "shape")
        self.state = change("park-review", "--artifact-key", "shape", "--scope-delta", "none",
                            "--unresolved-questions", "0")
        self.assertIn("review", self.call(expected=2))
        self.state = change("resolve-review", "--kind", "explicit_approval")
        self.state = change("bind-contract", "--artifact", "shape.md", "--approval-kind", "review-gate")
        self.state = change("validate-plan", "--artifact", "shape.md")
        self.state = change("checkpoint", "--phase", "execute", "--current-task", "Task 1")
        report = self.call()["return_template"]
        self.assertEqual({item["outcome"] for item in report["checks"]}, {"OUT-001", "OUT-002"})
        for item in report["checks"]:
            item.update(status="pass", observation="Fixture check completed")
        self.assertEqual(self.call("review", report=report)["status"], "needs_root_verification")
        other = change("start", "--phase", "execute", "--direct-lock", "--objective", "Next", root=target)
        self.state = change("handoff", "--target-root", str(target), "--target-workflow", other["workflow_id"],
                            "--target-revision", str(other["revision"]))
        self.assertIn("active execution", self.call("review", report=report, expected=2))


if __name__ == "__main__":
    unittest.main()
