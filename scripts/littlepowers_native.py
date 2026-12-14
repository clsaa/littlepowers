#!/usr/bin/env python3
"""Read-only exchange of planned checks and observations with a native workflow."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, BinaryIO

import littlepowers_state as ledger


HOSTS = ("antigravity-workflow", "codex-persistent", "claude-workflow", "qoder-forge", "opencode")
MAX_REPORT_BYTES = 256 * 1024


def read_report(stream: BinaryIO) -> dict[str, Any]:
    """Bound input and avoid echoing untrusted fields or observation text."""
    data = stream.read(MAX_REPORT_BYTES + 1)
    if len(data) > MAX_REPORT_BYTES:
        raise ledger.StateError("native report exceeds 256 KiB")
    try:
        report = json.loads(data.decode("utf-8"), object_pairs_hook=ledger._json_without_duplicate_keys)
    except (ValueError, RecursionError, ledger.StateError) as exc:
        raise ledger.StateError("expected unique-key UTF-8 JSON") from exc
    if not isinstance(report, dict) or report.keys() != {"binding", "checks"}:
        raise ledger.StateError("expected only binding and checks in the returned report")
    return report


def brief(args: argparse.Namespace) -> dict[str, Any]:
    root = Path(args.root)
    if not root.is_absolute() or str(root.resolve()) != args.root:
        raise ledger.StateError("supply the canonical absolute workspace root")
    state = ledger.load_state(root)
    ledger._check_writer(args, state)
    if state["review"]["gate"]:
        raise ledger.StateError("an open review gate blocks native work")
    if state["status"] != "active" or state["phase"] != "execute":
        raise ledger.StateError("native checks require an active execution checkpoint")
    if state["current_task"] != args.task or args.task in state["completed"]:
        raise ledger.StateError("expected the current unfinished checkpoint task")
    lock = state["outcome_lock"]
    if lock["mode"] != "artifact":
        raise ledger.StateError("native checks require an approved Plan Map")
    ledger.current_gate_contract(root, state)
    plan = lock["plan"]
    content = ledger.read_markdown_file(root, plan["artifact"], label="Outcome Plan Map")
    mapping = ledger.parse_outcome_plan_map(content)
    if ledger.protocol_digest(mapping) != plan["semantic_digest"]:
        raise ledger.StateError("Plan Map changed during handoff")
    checks = [
        {"outcome": row["outcome"], "evidence": token, "status": "unknown", "observation": None}
        for row in mapping["mappings"] if args.task in row["tasks"]
        for token in row["evidence"]
    ]
    if not checks or len(checks) > ledger.MAX_PROTOCOL_EVIDENCE:
        raise ledger.StateError("task must map to 1..500 approved checks")

    # The coordinator supplies the paths on both calls. No path from stdin is read.
    inputs = ledger.capture_verification_inputs(root, files=args.file, absent=args.absent)
    ledger._check_writer(args, ledger.load_state(root))
    scope = {
        "workflow_id": state["workflow_id"],
        "revision": state["revision"],
        "host": args.host,
        "task": args.task,
        "inputs": inputs,
        "ledger_access": "read-only",
    }
    binding = ledger.protocol_digest({
        **scope, "root": str(root), "contract": lock["contract"]["semantic_digest"],
        "plan": plan["semantic_digest"],
    })
    return {**scope, "return_template": {"binding": binding, "checks": checks}}


def review(current: dict[str, Any], report: dict[str, Any]) -> dict[str, Any]:
    expected = current["return_template"]
    if report["binding"] != expected["binding"]:
        raise ledger.StateError("stale or mismatched workflow, revision, task, host, plan or inputs")
    remaining = {(row["outcome"], row["evidence"]) for row in expected["checks"]}
    checks = ledger._record_list(
        report["checks"], "checks", maximum=ledger.MAX_PROTOCOL_EVIDENCE
    )
    failed, unknown = [], []
    for row in checks:
        if not isinstance(row, dict) or row.keys() != {"outcome", "evidence", "status", "observation"}:
            raise ledger.StateError("invalid check fields")
        pair = row["outcome"], row["evidence"]
        if not all(isinstance(value, str) for value in pair) or pair not in remaining:
            raise ledger.StateError("unexpected or duplicate outcome and evidence pair")
        remaining.remove(pair)
        status = ledger._record_enum(row["status"], {"pass", "fail", "unknown"}, "status")
        observation = row["observation"]
        if status != "unknown" or observation is not None:
            ledger._validate_text(observation, "observation", maximum=1024)
        if status != "pass":
            target = failed if status == "fail" else unknown
            target.append({"outcome": pair[0], "evidence": pair[1]})
    return {
        "status": "incomplete" if remaining or failed or unknown else "needs_root_verification",
        "accepted": False,
        "binding": expected["binding"],
        "checked": len(checks),
        "failed": failed,
        "unknown": unknown,
        "missing": [{"outcome": key, "evidence": token} for key, token in sorted(remaining)],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("command", choices=("brief", "review"))
    parser.add_argument("--root", required=True, help="Canonical absolute workspace root")
    ledger._add_writer_arguments(parser)
    parser.add_argument("--host", choices=HOSTS, required=True)
    parser.add_argument("--task", required=True, help="Exact current task in the validated Plan Map")
    parser.add_argument("--file", action="append", default=[], help="Explicit relative input to check")
    parser.add_argument("--absent", action="append", default=[], help="Explicit path that must stay absent")
    args = parser.parse_args()
    try:
        # Read potentially slow stdin before inspecting the current ledger or files.
        report = read_report(sys.stdin.buffer) if args.command == "review" else None
        current = brief(args)
        result = review(current, report) if report is not None else current
    except (ledger.StateError, OSError, ValueError, RuntimeError) as exc:
        print(f"littlepowers-native: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 1 if result.get("status") == "incomplete" else 0


if __name__ == "__main__":
    raise SystemExit(main())
