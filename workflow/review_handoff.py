"""Print review assignments for an authorised task before a build permit exists."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tooling"))

from guarded_task import bytes_of, code_digest, digest, safe_path, source
from repository_policy import git, remote_repository, verify_solo_adapter
from review_records import SHA, load_requirements, scope_digest, specialist_names
from load_policy import load_policy
from check_gate import matches


def plan(workspace, adapter, task, head, default_branch, spec, writable, registry=None, additional_triggers=(), specialists=()):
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
    if adapter_hash != config['project_adapter_sha256']:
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
    if not set(additional_triggers) <= {t['id'] for t in config['triggers']}:
        raise ValueError('UNKNOWN_ADDITIONAL_REVIEW_TRIGGER')
    for name in additional_triggers:
        triggers.setdefault(name, [])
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
    if config['review_mode']=='solo_agent':
        if not registry:
            raise ValueError('SOLO_ADOPTION_NOT_APPROVED')
        packet['review_adoption_pin']=verify_solo_adapter(registry, packet['repository'], bytes_of(adapter), config['version'], root)
        packet['review_mode']='solo_agent'
        packet['additional_triggers']=sorted(set(additional_triggers))
        packet['required_specialists']=specialist_names(specialists)
        if specialists and not triggers:
            raise ValueError('SPECIALIST_REQUIRES_REVIEW_TRIGGER')
        packet['review_scope_sha256']=scope_digest('guarded_design',packet['repository'],task,head,packet['base_sha'],paths,triggers,packet['spec_sha256'],specialists)
    elif specialists:
        raise ValueError('NAMED_SPECIALISTS_REQUIRE_SOLO_MODE')
    return {**packet, "handoff_digest": digest(packet), "state": "review_planned",
            "build_authority": "none", "reviewer_authority": "unverified"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("workspace", "adapter", "task", "head", "default-branch", "spec"):
        parser.add_argument("--" + field, required=True)
    parser.add_argument("--write", action="append", required=True)
    parser.add_argument('--registry', type=Path)
    parser.add_argument('--additional-trigger', action='append', default=[])
    parser.add_argument('--specialist', action='append', default=[])
    args = parser.parse_args()
    try:
        result = plan(args.workspace, args.adapter, args.task, args.head,
                      args.default_branch, args.spec, args.write, args.registry, args.additional_trigger, args.specialist)
    except (OSError, ValueError, KeyError) as error:
        reason = str(error)
        print(json.dumps({"state": "review_planning_blocked", "reason": reason
                          if re.fullmatch(r"[A-Z0-9_]{1,80}", reason) else "REVIEW_INPUT_UNAVAILABLE"}))
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
