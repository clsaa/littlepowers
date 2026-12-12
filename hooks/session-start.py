#!/usr/bin/env python3
"""Inject bounded recovery facts into a supported host."""

from __future__ import annotations

import json
import stat
import sys
from pathlib import Path


# QODER_PLUGIN_ROOT and CLAUDE_PLUGIN_ROOT locate the launcher. Once loaded,
# import only the state implementation shipped alongside this hook.
PLUGIN_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PLUGIN_ROOT / "scripts"))

from littlepowers_state import (  # noqa: E402
    StateError,
    load_state,
    render_context,
    render_prompt_reminder,
    render_worker_context,
)


def automatic_recovery_root(cwd: Path) -> Path | None:
    """Stop at the nearest checkout or ledger, independent of inherited Git settings."""
    base = cwd.resolve()
    for candidate in (base, *base.parents):
        try:
            mode = (candidate / ".git").lstat().st_mode
        except FileNotFoundError:
            # A non-Git manager ledger also separates unrelated workspaces.
            try:
                (candidate / ".littlepowers").lstat()
            except FileNotFoundError:
                continue
            return None
        return candidate if stat.S_ISDIR(mode) or stat.S_ISREG(mode) else None
    return None


def main() -> int:
    if sys.argv[1:] == ["--check-python"]:
        print(".".join(map(str, sys.version_info[:3])))
        return 0
    try:
        event = json.load(sys.stdin)
        if not isinstance(event, dict):
            raise ValueError("hook input must be an object")
        source = event.get("source")
        cwd = event.get("cwd")
        if source in ("fork", "new") and (
            not isinstance(cwd, str) or not Path(cwd).is_absolute() or not Path(cwd).is_dir()
        ):
            return 0
        root = automatic_recovery_root(Path(cwd) if cwd else Path.cwd())
        if root is None:
            return 0
        state = load_state(root, missing_ok=True)
        if not state:
            return 0
        event_name = event.get("hook_event_name") or event.get("hookEventName")
        if event_name == "UserPromptSubmit":
            context = render_prompt_reminder(state, root=root)
        elif event_name == "SubagentStart":
            context = render_worker_context(state, root=root)
        else:
            event_name = "SessionStart"
            context = render_context(state, root=root, session_source=source)
        if not context:
            return 0
        output = {
            "hookSpecificOutput": {
                "hookEventName": event_name,
                "additionalContext": context,
            }
        }
        print(json.dumps(output, ensure_ascii=False))
    except (OSError, TypeError, ValueError, json.JSONDecodeError, StateError) as exc:
        print(f"littlepowers recovery hook skipped: {exc}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
