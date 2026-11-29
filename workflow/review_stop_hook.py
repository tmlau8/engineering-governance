"""Ask a Senior project chat to pick up one pending review handoff before ending."""
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tooling"))
from repository_policy import git


SHA = re.compile(r"[0-9a-f]{40}\Z")
TASK = re.compile(r"[A-Za-z0-9_-]{1,80}\Z")
SESSION = re.compile(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\Z")
MAX_BYTES = 65536


def bounded_json(handle):
    data = handle.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("Review handoff input exceeds size limit")
    value = json.loads(data)
    if not isinstance(value, dict):
        raise ValueError("Review handoff expects an object")
    return value


def private_file(path):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as handle:
        info = os.fstat(handle.fileno())
        if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
                or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o600):
            raise ValueError("Review status must be a private regular file")
        return bounded_json(handle)


def enrolled_session(path, session, enrol):
    """Bind only following the user's explicit project chat selection."""
    if enrol:
        try:
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        except FileExistsError:
            pass
        else:
            with os.fdopen(fd, "w") as handle:
                json.dump({"session_id": session}, handle)
    try:
        return private_file(path).get("session_id") == session
    except FileNotFoundError:
        return False


def continuation(event, state_file, fixed_session=None):
    kind = event.get("hook_event_name")
    if kind not in {"Stop", "UserPromptSubmit"} or (kind == "Stop" and event.get("stop_hook_active") is not False):
        return {}
    session = event.get("session_id", "")
    if fixed_session is not None and session != fixed_session:
        return {}
    directory = state_file.parent.stat()
    if directory.st_uid != os.getuid() or stat.S_IMODE(directory.st_mode) != 0o700:
        raise ValueError("Review state directory must be private")
    task = private_file(state_file)
    if task.get("enabled") is not True:
        return {}
    root = Path(task["workspace"]).resolve()
    chat = task.get("existing_chat")
    if fixed_session is not None:
        if not isinstance(chat, dict) or chat.get("session_id") != fixed_session:
            return {}
        expected_cwd = Path(chat["cwd"]).resolve()
    elif chat is None:
        expected_cwd = root
    else:
        return {}
    if Path(event["cwd"]).resolve() != expected_cwd:
        return {}
    task_id = task["task"]
    start = task["enrolled_revision"]
    if not TASK.fullmatch(task_id) or not SHA.fullmatch(start) or not SESSION.fullmatch(session):
        return {}
    if not isinstance(task["decision_reference"], str) or not task["decision_reference"].strip():
        return {}
    branch = git(root, "symbolic-ref", "--quiet", "--short", "HEAD").decode().strip()
    if branch != task["branch"]:
        return {}
    head = git(root, "rev-parse", "HEAD").decode().strip()
    if not SHA.fullmatch(head):
        return {}
    if head != start:
        if git(root, "merge-base", start, head).decode().strip() != start:
            return {}
        # Restrict automatic follow-up to revisions that change the enrolled design.
        changed = set(git(root, "diff", "--no-renames", "--name-only", "-z", start, head, "--").decode().split("\0")) - {""}
        design_paths = task["design_paths"]
        if not isinstance(design_paths, list) or not changed or not changed <= set(design_paths):
            return {}
    if state_file.resolve().is_relative_to(root):
        return {}
    prompt = event.get("prompt", "")
    enrol = kind == "UserPromptSubmit" and isinstance(prompt, str) and prompt.strip() == f"Continue {task_id}"
    if fixed_session is None and not enrolled_session(state_file.with_suffix(".session.json"), session, enrol):
        return {}
    recorded = task["submitted_revisions"].get(head)
    if (isinstance(recorded, dict) and recorded.get("all_assignments_reconciled") is True
            and recorded.get("evidence") and recorded.get("state") in {
        "dispatched", "findings_returned", "qualified_reviews_ready", "route_blocked",
    }):
        return {}
    reason = (
        f"Continue the existing {task_id} review handoff for revision {head}. "
        "Respect any user instruction to pause, stop, or report status only. Otherwise read the private handoff "
        "record and project review instructions. Confirm the saved go-ahead covers this scope, "
        "dispatch required revision-bound re-reviews through the project roster, and record actual "
        "dispatch or a specific attempted-route blocker before ending this turn. Reuse "
        "reviews already dispatched for this revision. Do not count unverified reviewer "
        "authority as clearance or start app implementation. This grants no build permit. "
        f"The owner-side continuation status file is {state_file}."
    )
    if kind == "UserPromptSubmit":
        if fixed_session is None and not enrol:
            return {}
        return {"hookSpecificOutput": {"hookEventName": kind, "additionalContext": reason}}
    return {"decision": "block", "reason": reason}


def main():
    fixed_session = sys.argv[2] if len(sys.argv) == 3 else None
    try:
        if len(sys.argv) not in {2, 3} or (fixed_session is not None and not SESSION.fullmatch(fixed_session)):
            raise ValueError("Expected a private continuation status path and optional exact session ID")
        try:
            event = bounded_json(sys.stdin.buffer)
        except (ValueError, OSError):
            if fixed_session is not None:
                print('{}')
                return
            raise
        result = continuation(event, Path(sys.argv[1]), fixed_session)
    except (AttributeError, KeyError, ValueError, TypeError, OSError, subprocess.SubprocessError):
        result = {"systemMessage": "The review continuation hook could not read its task state. Check the review handoff before claiming readiness."}
    print(json.dumps(result))


if __name__ == "__main__":
    main()
