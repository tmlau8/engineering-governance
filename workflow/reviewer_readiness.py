"""Check recorded reviewer-route evidence before guarded design review begins."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from workflow.review_handoff import plan
from guarded_task import bytes_of
from repository_policy import identity, registry, remote_repository, git, worktrees
from review_records import load_requirements, loads


ROUTE_KEYS = {'kind', 'reviewer', 'role', 'dispatch_ref', 'owner_decision_ref',
              'valid_until', 'evidence_path', 'evidence_sha256'}
SAFE_ROLE = re.compile(r'[a-z][a-z0-9_-]{0,47}\Z')
HEX = re.compile(r'[0-9a-f]{64}\Z')


def requested_roles(handoff, specialists):
    roles = set()
    for entry in handoff['path_based_assignments']:
        role = entry['role']
        name = f"specialist:{entry['trigger']}" if role == 'specialist' else role
        roles.add(name if entry['slot'] == 1 else f"{name}#{entry['slot']}")
    for item in specialists:
        if not SAFE_ROLE.fullmatch(item):
            raise ValueError('INVALID_ADDITIONAL_SPECIALIST')
        roles.add('specialist:' + item)
    if specialists:
        for role, count in load_requirements()['all_triggered'].items():
            roles.add(role)
            roles.update(f'{role}#{slot}' for slot in range(2, count + 1))
    return roles


def valid_evidence(root, route, now):
    if not isinstance(route, dict) or set(route) != ROUTE_KEYS:
        return 'REVIEWER_ROUTE_FIELDS_INVALID'
    if any(not isinstance(value, str) or not value.strip() or len(value) > 512 for value in route.values()):
        return 'REVIEWER_ROUTE_FIELDS_INVALID'
    if route['kind'] not in {'independent_human', 'review_only_service'}:
        return 'REVIEWER_ROUTE_KIND_INVALID'
    try:
        valid_until = dt.datetime.fromisoformat(route['valid_until'].replace('Z', '+00:00'))
    except ValueError:
        return 'REVIEWER_ROUTE_EXPIRY_INVALID'
    if valid_until.tzinfo is None or valid_until <= now:
        return 'REVIEWER_ROUTE_STALE'
    evidence = Path(route['evidence_path'])
    path = root / evidence
    if (evidence.is_absolute() or '..' in evidence.parts or path.parent != root
            or evidence.name == 'reviewer-routes.json' or not HEX.fullmatch(route['evidence_sha256'])):
        return 'REVIEWER_ROUTE_EVIDENCE_REFERENCE_INVALID'
    try:
        if hashlib.sha256(bytes_of(path)).hexdigest() != route['evidence_sha256']:
            return 'REVIEWER_ROUTE_EVIDENCE_CHANGED'
    except (OSError, ValueError):
        return 'REVIEWER_ROUTE_EVIDENCE_UNAVAILABLE'
    return None


def assess(binding, roles, location, now):
    """Report recorded evidence. Actual isolation and reviewer quality need inspection."""
    slots = {role: {'status': 'route_missing'} for role in sorted(roles)}
    if not roles:
        return slots
    path = location / 'reviewer-routes.json'
    try:
        raw = loads(bytes_of(path))
    except FileNotFoundError:
        return slots
    if not isinstance(raw, dict) or set(raw) != {'schema_version', 'binding', 'routes'} or type(raw['schema_version']) is not int or raw['schema_version'] != 1:
        raise ValueError('REVIEWER_ROSTER_INVALID')
    if raw['binding'] != binding:
        raise ValueError('REVIEWER_ROSTER_BINDING_CHANGED')
    routes = raw['routes']
    if not isinstance(routes, list) or len(routes) > 64:
        raise ValueError('REVIEWER_ROSTER_INVALID')
    for route in routes:
        if not isinstance(route, dict) or not isinstance(route.get('role'), str):
            raise ValueError('REVIEWER_ROSTER_INVALID')
        role = route['role']
        if role not in slots:
            continue
        if slots[role]['status'] != 'route_missing':
            raise ValueError('DUPLICATE_REVIEWER_ROUTE_ROLE')
        reason = valid_evidence(location, route, now)
        slots[role] = ({'status': 'blocked', 'reason': reason} if reason else
                       {'status': 'evidence_recorded', 'reviewer': route['reviewer'],
                        'dispatch_ref': route['dispatch_ref']})
    return slots


def preflight(workspace, registry_path, handoff_path, specialists):
    root, common = identity(workspace)
    if any(Path(path).resolve().is_relative_to(root) for path in (registry_path, handoff_path)):
        raise ValueError('TRUSTED_REVIEW_INPUT_MUST_BE_EXTERNAL')
    repo = remote_repository(root)
    entries = [entry for entry in registry(registry_path) if entry['repository'].casefold() == repo]
    if len(entries) != 1 or not any(item['root'] == root and item['common_dir'] == common
                                   and not item['missing'] for item in worktrees(entries[0]).values()):
        raise ValueError('REVIEW_REPOSITORY_NOT_REGISTERED')
    entry = entries[0]
    adapter = git(root, 'config', '--local', '--get', 'governance.project-adapter').decode().strip()
    path = Path(adapter)
    if not path.is_absolute():
        raise ValueError('TRUSTED_EXTERNAL_ADAPTER_REQUIRED')
    subject = loads(bytes_of(handoff_path))
    expected = plan(root, path, subject['task'], subject['head_sha'], subject['default_branch'],
                    subject['spec'], subject['writable'], registry_path, subject.get('additional_triggers', ()),
                    subject.get('required_specialists', ()))
    if subject != expected:
        raise ValueError('REVIEW_HANDOFF_CHANGED_REPLAN')
    if entry['policy_version'] != expected['policy_version']:
        raise ValueError('REVIEW_POLICY_VERSION_CHANGED')
    roles = requested_roles(expected, [*specialists, *expected.get('required_specialists', [])])
    evidence = Path(git(root, 'config', '--local', '--get', 'governance.review-evidence-dir').decode().strip())
    if not evidence.is_absolute() or evidence.resolve().is_relative_to(root) or evidence.is_symlink():
        raise ValueError('PRIVATE_EVIDENCE_DIRECTORY_REQUIRED')
    info = evidence.stat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o700:
        raise ValueError('PRIVATE_EVIDENCE_DIRECTORY_REQUIRED')
    if expected.get('review_mode')=='solo_agent':
        if set(specialists)-set(expected['required_specialists']):
            raise ValueError('REVIEW_HANDOFF_CHANGED_REPLAN')
        return {'status': 'agent_review_dispatch_required' if roles else 'reviewer_roles_not_inferred',
                'review_mode': 'solo_agent', 'checkpoint': 'guarded_prebuild_design_review',
                'head_sha': expected['head_sha'], 'task': expected['task'],
                'review_scope_sha256': expected['review_scope_sha256'],
                'slots': {name: {'status': 'dispatch_agent'} for name in sorted(roles)},
                'next_owner': 'orchestrator', 'build_authority': 'none'}
    # Each project maintains its own roster inside the private task evidence root.
    location = evidence / repo.partition('/')[0] / repo.partition('/')[2]
    if location.resolve() != location or (location.exists() and not location.is_dir()):
        raise ValueError('REVIEWER_ROSTER_PATH_INVALID')
    binding = {'repository_id': entry['repository_id'], 'repository': repo,
               'policy_source_revision': entry['policy_source_revision'],
               'policy_manifest_sha256': entry['manifest_sha256'],
               'controller_sha256': expected['controller_sha256'],
               'adapter_sha256': expected['adapter_sha256']}
    slots = assess(binding, roles, location, dt.datetime.now(dt.timezone.utc))
    blocked = any(slot['status'] != 'evidence_recorded' for slot in slots.values())
    status = 'reviewer_roles_not_inferred' if not roles else (
        'reviewer_setup_blocked' if blocked else 'reviewer_route_evidence_recorded')
    return {'status': status,
            'checkpoint': 'guarded_prebuild_design_review', 'head_sha': expected['head_sha'],
            'task': expected['task'], 'binding': binding, 'slots': slots,
            'next_owner': 'orchestrator', 'build_authority': 'none',
            'assurance': 'recorded_evidence_bytes_only_inspect_actual_authority'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workspace', type=Path, required=True)
    parser.add_argument('--registry', type=Path, required=True)
    parser.add_argument('--handoff', type=Path, required=True)
    parser.add_argument('--specialist', action='append', default=[])
    args = parser.parse_args()
    try:
        result = preflight(args.workspace, args.registry, args.handoff, args.specialist)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        reason = str(error)
        result = {'status': 'reviewer_setup_blocked', 'next_owner': 'orchestrator',
                  'reason': reason if re.fullmatch(r'[A-Z0-9_]{1,80}', reason) else 'REVIEW_ROUTE_INPUT_UNAVAILABLE',
                  'build_authority': 'none'}
    print(json.dumps(result, indent=2))
    return 0 if result['status'] in ('reviewer_route_evidence_recorded', 'agent_review_dispatch_required') else 1


if __name__ == '__main__':
    raise SystemExit(main())
