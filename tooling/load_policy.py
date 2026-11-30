"""Compose the immutable baseline with an explicitly selected project adapter."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEAM_REVIEW = "independent_authority"
SOLO_REVIEW = "solo_agent"


def load_policy(policy_path=None, project_path=None):
    default_path = ROOT / "policy/gates.yaml"
    raw = Path(policy_path or default_path).read_bytes()
    baseline = json.loads(raw)
    if baseline.get("review_requirements") != "review-requirements.json":
        raise ValueError("Unknown/missing review requirement contract")
    from review_records import load_requirements
    load_requirements()
    result = compose(baseline, project_path)
    if result['review_mode'] == SOLO_REVIEW and raw != default_path.read_bytes():
        raise ValueError('SOLO_POLICY_BYTES_CHANGED')
    return result


def load_observation_policy(policy_path, project_path):
    """Read approved data only; never load candidate review contracts or code.

    Compatibility permits risk observations, not execution of an older evaluator
    or certification using the semantics of a newer one.
    """
    baseline = json.loads(Path(policy_path).read_text())
    if baseline.get("version") not in ("1.0.0-rc.1", "1.1.0-rc.1", "1.1.0-rc.2"):
        raise ValueError("Unsupported approved observation policy")
    policy = compose(baseline, project_path)
    policy["observation_only"] = True
    return policy


def compose(baseline, project_path):
    if project_path is None:
        raise ValueError("An explicit trusted project adapter is required")
    raw = Path(project_path).read_bytes()
    project = json.loads(raw)
    allowed = {"schema_version", "repository", "human_authorities", "required_checks", "trigger_paths"}
    if not isinstance(project, dict) or not allowed <= set(project) or set(project) - allowed - {"review_mode"}:
        raise ValueError("Project adapter has missing/unknown fields; baseline overrides are forbidden")
    if project["schema_version"] != 1 or not isinstance(project["repository"], str):
        raise ValueError("Unsupported project adapter")
    if not project["human_authorities"] or not all(isinstance(x, str) and x for x in project["human_authorities"]):
        raise ValueError("Named acceptance authorities are required")
    mode = project.get("review_mode", TEAM_REVIEW)
    if mode not in (TEAM_REVIEW, SOLO_REVIEW) or (
            mode == SOLO_REVIEW and not baseline.get("solo_enabled_profiles")):
        raise ValueError("Unsupported project review mode for this policy version")
    checks = project["required_checks"]
    if not isinstance(checks, list) or not checks:
        raise ValueError("At least one required check is required")
    for check in checks:
        if set(check) != {"name", "producer", "workflow", "dependency_paths"} or not all(isinstance(check[x], str) and check[x] for x in ("name", "producer", "workflow")) or not isinstance(check["dependency_paths"], list) or not all(isinstance(x, str) and x for x in check["dependency_paths"]):
            raise ValueError("Required check identity needs name, producer, workflow and dependency paths")
    triggers = project["trigger_paths"]
    if set(triggers) != {t["id"] for t in baseline["triggers"]}:
        raise ValueError("Every baseline trigger needs an explicit project path mapping")
    for trigger in baseline["triggers"]:
        paths = triggers[trigger["id"]]
        if not isinstance(paths, list) or not all(isinstance(x, str) and x for x in paths):
            raise ValueError("Trigger paths must be string lists")
        trigger["paths"] = list(dict.fromkeys(baseline["mandatory_paths"].get(trigger["id"], []) + paths))
    baseline.update({"pilot_repository": project["repository"], "human_authorities": project["human_authorities"],
                     "required_checks": checks, "review_mode": mode,
                     "project_adapter_sha256": hashlib.sha256(raw).hexdigest()})
    return baseline
