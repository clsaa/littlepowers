#!/usr/bin/env python3
"""Inject bounded recovery facts into a supported host."""

from __future__ import annotations

import json
import stat
import sys
from pathlib import Path


# PLUGIN_ROOT, QODER_PLUGIN_ROOT, and CLAUDE_PLUGIN_ROOT locate the launcher.
# Once loaded, import only the state implementation shipped alongside this hook.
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


def _antigravity_cwd(event: dict[str, object]) -> Path | None:
    """Resolve an unambiguous absolute directory from Antigravity hook metadata."""
    cwd = event.get("cwd")
    if isinstance(cwd, str) and cwd:
        path = Path(cwd)
        return path if path.is_absolute() and path.is_dir() else None
    workspaces = event.get("workspacePaths")
    if isinstance(workspaces, list) and len(workspaces) == 1:
        entry = workspaces[0]
        if isinstance(entry, str) and entry:
            path = Path(entry)
            return path if path.is_absolute() and path.is_dir() else None
    return None


def main() -> int:
    if sys.argv[1:] == ["--check-python"]:
        print(".".join(map(str, sys.version_info[:3])))
        return 0
    antigravity_mode = "--antigravity" in sys.argv[1:]
    try:
        event = json.load(sys.stdin)
        if not isinstance(event, dict):
            raise ValueError("hook input must be an object")
        event_name = event.get("hook_event_name") or event.get("hookEventName")
        if event_name == "PreInvocation":
            antigravity_mode = True
        if antigravity_mode:
            if event_name == "PreInvocation":
                invocation_num = event.get("invocationNum")
                if type(invocation_num) is not int or invocation_num != 0:
                    print("{}")
                    return 0
            elif event_name not in (None, "", "SessionStart"):
                print("{}")
                return 0
            target_cwd = _antigravity_cwd(event)
            if target_cwd is None:
                print("{}")
                return 0
            root = automatic_recovery_root(target_cwd)
            if root is None:
                print("{}")
                return 0
            state = load_state(root, missing_ok=True)
            if not state:
                print("{}")
                return 0
            if event_name == "PreInvocation":
                context = render_prompt_reminder(state, root=root)
            else:
                context = render_context(state, root=root, session_source=event.get("source"))
            if not context:
                print("{}")
                return 0
            output = {
                "injectSteps": [
                    {
                        "systemMessage": {
                            "systemMessage": context,
                        }
                    }
                ]
            }
            print(json.dumps(output, ensure_ascii=False))
            return 0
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
