from __future__ import annotations

import json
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
