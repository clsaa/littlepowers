from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


STATE_CLI = Path(__file__).resolve().parents[1] / "scripts" / "littlepowers_state.py"


class DoctorObservationTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.scope = {"host": "qoder-cli", "version": "1.1.101", "workspace_root": str(self.root)}

    def cli(self, *arguments: str, payload: str = "") -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(STATE_CLI), "--root", str(self.root), *arguments],
            input=payload, capture_output=True, text=True, check=False, timeout=8,
        )

    def doctor(self, **rows: object) -> subprocess.CompletedProcess[str]:
        return self.cli("doctor", "--host-observations", payload=json.dumps(self.scope | rows))

    def start(self) -> dict[str, object]:
        result = self.cli("start", "--phase", "execute", "--direct-lock", "--objective", "Recover the task")
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_plain_doctor_keeps_its_health_output(self) -> None:
        result = self.cli("doctor")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("ok: ledger: absent", result.stdout)
        self.assertNotIn("host observations", result.stdout)
        self.assertNotIn("Hook launcher", result.stdout)

    def test_runtime_versions_are_evidence_not_replacement_paths(self) -> None:
        root = STATE_CLI.parents[1]
        version = json.loads((root / "package.json").read_bytes())["version"]
        runtime = {"registered": version, "loaded": version, "loaded_root": str(root)}
        for host in (
            "antigravity", "antigravity-cli", "antigravity-app", "antigravity-ide",
            "codex", "codex-cli", "codex-desktop", "claude", "claude-code", "claude-cli", "claude-desktop",
            "qoder-cli", "qoder-ide", "qoder-desktop", "opencode",
        ):
            with self.subTest(host=host):
                result = self.doctor(host=host, runtime=runtime)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("runtime identity: consistent", result.stdout)
                self.assertIn("loaded_root=matches", result.stdout)
                self.assertIn(f"script={version}", result.stdout)
        for changed in (
            {"source": "1.6.0"}, {"loaded": "1.6.0"}, {"cached": "1.7.1"},
            {"registered": "1.5.0"}, {"loaded_root": str(self.root / "other")},
        ):
            result = self.doctor(runtime=runtime | changed)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("runtime identity: conflict", result.stdout)
            if "loaded_root" in changed:
                self.assertIn("loaded_root=differs", result.stdout)
            self.assertNotIn(str(self.root / "other"), result.stdout)
        for partial in ({"registered": version}, {"loaded": version}, {}):
            result = self.doctor(runtime=partial)
            self.assertIn("runtime identity: unverified", result.stdout)
            self.assertIn("loaded_root=unknown", result.stdout)
        for bad in ({"loaded_root": "../x"}, {"cached": "1\n2"}, {"installPath": "/tmp"}):
            self.assertEqual(self.doctor(runtime=bad).returncode, 2)
        self.assertFalse((self.root / ".littlepowers").exists())

    def test_event_source_is_separate_from_evidence_source(self) -> None:
        checkpoint = self.start()
        hook = {
            "status": "injected", "event": "SessionStart", "source": "host-event",
            "workflow_id": checkpoint["workflow_id"], "revision": checkpoint["revision"],
        }
        for host, source in (("qoder-cli", "new"), ("qoder-ide", "startup"),
                             ("claude-cli", "fork"), ("codex-desktop", "compact")):
            result = self.doctor(host=host, hook_injection=hook | {"session_source": source})
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(f"host-event, SessionStart, {source}", result.stdout)
        for event in ("SubagentStart", "PostCompact", "PreInvocation"):
            self.assertEqual(self.doctor(host="antigravity-cli", hook_injection=hook | {"event": event}).returncode, 0)
        for host, event, source in (
            ("qoder-cli", "SessionStart", "fork"), ("codex", "SessionStart", "new"),
            ("antigravity-cli", "PreInvocation", "startup"),
            ("claude-cli", "UserPromptSubmit", "fork"), ("claude-cli", "SessionStart", []),
        ):
            result = self.doctor(host=host, hook_injection=hook | {"event": event, "session_source": source})
            self.assertEqual(result.returncode, 2)

    def test_transferred_checkpoint_is_not_active_recovery(self) -> None:
        source_root = self.root
        source = self.start()
        self.root = source_root / "target"
        self.root.mkdir()
        target = self.start()
        self.root = source_root
        result = self.cli(
            "handoff", "--workflow", source["workflow_id"], "--expect-revision", str(source["revision"]),
            "--target-root", str(self.root / "target"), "--target-workflow", target["workflow_id"],
            "--target-revision", str(target["revision"]),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        hook = {
            "status": "injected", "source": "host-event", "event": "SessionStart",
            "workflow_id": source["workflow_id"], "revision": json.loads(result.stdout)["revision"],
        }
        current = self.doctor(hook_injection=hook | {"session_source": "new"})
        self.assertIn("Hook handoff: injected", current.stdout)
        self.assertNotIn("Hook injection: injected", current.stdout)
        for change in ({"revision": source["revision"]}, {"workflow_id": target["workflow_id"]},
                       {"event": "UserPromptSubmit"}, {"event": "SubagentStart"}):
            result = self.doctor(hook_injection=hook | change)
            self.assertIn("Hook injection: not observed", result.stdout)
            self.assertNotIn("Hook handoff: injected", result.stdout)

    def test_launcher_check_runs_the_installed_launcher_on_request_only(self) -> None:
        result = self.cli("doctor", "--check-launcher")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Hook launcher: available (Python 3.", result.stdout)
        self.assertFalse((self.root / ".littlepowers").exists())

    @unittest.skipIf(os.name == "nt", "POSIX PATH probe")
    def test_unusable_interpreter_does_not_leak_or_change_ledger_health(self) -> None:
        stub = self.root / "python3"
        stub.write_text("#!/bin/sh\necho CANARY >&2\nexit 69\n", encoding="utf-8")
        stub.chmod(0o700)
        result = subprocess.run(
            [sys.executable, str(STATE_CLI), "--root", str(self.root), "doctor", "--check-launcher"],
            env={**os.environ, "PATH": f"{self.root}:{os.environ['PATH']}"},
            text=True, capture_output=True, timeout=8,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Hook launcher: unavailable (exit 69", result.stdout)
        self.assertNotIn("CANARY", result.stdout + result.stderr)
        self.assertFalse((self.root / ".littlepowers").exists())

    def test_registry_skill_and_blocked_hook_are_independent(self) -> None:
        result = self.doctor(
            plugin_registration={"status": "enabled", "source": "host-registry"},
            skill_discovery={"status": "visible", "source": "host-skill-invocation"},
            hook_injection={"status": "blocked", "source": "host-diagnostic", "event": "SessionStart"},
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("plugin registration: enabled (reported by host-registry)", result.stdout)
        self.assertIn("skill discovery: visible", result.stdout)
        self.assertIn("Hook injection: blocked (reported by host-diagnostic, SessionStart)", result.stdout)
        self.assertFalse((self.root / ".littlepowers").exists())

    def test_registry_does_not_imply_skill_or_hook(self) -> None:
        result = self.doctor(
            plugin_registration={"status": "enabled", "source": "host-registry"},
            skill_discovery={"status": "missing", "source": "host-skill-list"},
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("skill discovery: missing", result.stdout)
        self.assertIn("Hook injection: not observed", result.stdout)

    def test_reports_only_matching_checkpoint_injection_without_writes(self) -> None:
        checkpoint = self.start()
        state_path = Path(checkpoint["path"])
        before = state_path.read_bytes()
        hook = {
            "status": "injected", "source": "recovery-readback", "event": "SessionStart",
            "workflow_id": checkpoint["workflow_id"], "revision": checkpoint["revision"],
        }
        current = self.doctor(hook_injection=hook)
        stale = self.doctor(hook_injection=hook | {"revision": checkpoint["revision"] + 1})
        wrong_workflow = self.doctor(hook_injection=hook | {"workflow_id": "some-other-workflow"})
        self.assertEqual(current.returncode, 0, current.stderr)
        self.assertIn("Hook injection: injected (reported by recovery-readback, SessionStart)", current.stdout)
        for result in (stale, wrong_workflow):
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Hook injection: not observed", result.stdout)
        self.assertEqual(state_path.read_bytes(), before)

    def test_rejects_different_root_and_non_runtime_injection_sources(self) -> None:
        wrong_root = self.doctor(workspace_root=str(self.root / "other"))
        self.assertEqual(wrong_root.returncode, 2)
        self.assertIn("different workspace root", wrong_root.stderr)
        configured = self.doctor(hook_injection={
            "status": "injected", "source": "manifest", "event": "SessionStart",
            "workflow_id": "work", "revision": 0,
        })
        self.assertEqual(configured.returncode, 2)
        self.assertIn("invalid doctor observation source or status", configured.stderr)

    def test_rejects_duplicate_keys_and_oversized_input(self) -> None:
        for payload, message in (
            ('{"host":"codex","host":"qoder-cli"}', "unique-key UTF-8 JSON"),
            (" " * 8193, "exceed 8 KiB"),
        ):
            with self.subTest(message=message):
                result = self.cli("doctor", "--host-observations", payload=payload)
                self.assertEqual(result.returncode, 2)
                self.assertIn(message, result.stderr)


if __name__ == "__main__":
    unittest.main()
