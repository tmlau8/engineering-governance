"""Print review assignments for an authorised task before a build permit exists."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tooling"))

from guarded_task import bytes_of, code_digest, digest, safe_path, source
from repository_policy import git, remote_repository
from review_records import SHA, load_requirements
from load_policy import load_policy
from check_gate import matches


def plan(workspace, adapter, task, head, default_branch, spec, writable):
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", task) or not SHA.fullmatch(head):
        raise ValueError("INVALID_TASK_OR_REVISION")
    snapshot = source(workspace, default_branch)
    if snapshot["head"] != head:
        raise ValueError("REVIEW_REVISION_CHANGED")
    root = Path(snapshot["root"])
    adapter = Path(adapter).resolve()
    if adapter.is_relative_to(root):
        raise ValueError("TRUSTED_EXTERNAL_ADAPTER_REQUIRED")
    adapter_hash = hashlib.sha256(bytes_of(adapter)).hexdigest()
    controller_hash = code_digest()
    config = load_policy(project_path=adapter)
    if config["pilot_repository"].lower() != remote_repository(root):
        raise ValueError("ADAPTER_REPOSITORY_MISMATCH")
    if adapter_hash != hashlib.sha256(bytes_of(adapter)).hexdigest():
        raise ValueError("ADAPTER_CHANGED")
    safe_path(root, spec)
    if spec not in snapshot["files"]:
        raise ValueError("SPEC_NOT_IN_REVIEWED_SNAPSHOT")
    paths = sorted(set(writable))
    if not paths or len(paths) > 64 or spec in paths:
        raise ValueError("INVALID_WRITE_SCOPE")
    if any(PurePosixPath(path) in PurePosixPath(other).parents
           for path in paths for other in paths):
        raise ValueError("CONFLICTING_FILE_SCOPE")
    for name in paths:
        path = safe_path(root, name)
        if path.exists() and (not path.is_file() or name not in snapshot["files"]):
            raise ValueError("EXISTING_TRACKED_FILE_SCOPE_REQUIRED")
    triggers = {}
    for trigger in config["triggers"]:
        matched = [path for path in paths if any(matches(path, pattern) for pattern in trigger["paths"])]
        if matched:
            triggers[trigger["id"]] = matched
    required = load_requirements()
    assignments = []
    if triggers:
        for trigger in sorted(triggers):
            for number in range(required["per_detected_trigger"]["specialist"]):
                assignments.append({"role": "specialist", "trigger": trigger, "slot": number + 1})
        for role, count in sorted(required["all_triggered"].items()):
            for number in range(count):
                assignments.append({"role": role, "slot": number + 1})
    packet = {
        "repository": config["pilot_repository"], "task": task, "head_sha": head,
        "base_sha": git(root, "merge-base", head, "refs/heads/" + default_branch).decode().strip(),
        "default_branch": default_branch, "policy_version": config["version"],
        "controller_sha256": controller_hash, "adapter_sha256": adapter_hash,
        "spec": spec, "spec_sha256": snapshot["files"][spec], "writable": paths,
        "detected_triggers": triggers, "path_based_assignments": assignments,
    }
    return {**packet, "handoff_digest": digest(packet), "state": "review_planned",
            "build_authority": "none", "reviewer_authority": "unverified"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("workspace", "adapter", "task", "head", "default-branch", "spec"):
        parser.add_argument("--" + field, required=True)
    parser.add_argument("--write", action="append", required=True)
    args = parser.parse_args()
    try:
        result = plan(args.workspace, args.adapter, args.task, args.head,
                      args.default_branch, args.spec, args.write)
    except (OSError, ValueError, KeyError) as error:
        reason = str(error)
        print(json.dumps({"state": "review_planning_blocked", "reason": reason
                          if re.fullmatch(r"[A-Z0-9_]{1,80}", reason) else "REVIEW_INPUT_UNAVAILABLE"}))
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
