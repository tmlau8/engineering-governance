"""Install or verify the same review handoff guide in any adopting repository."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile

SOURCE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SOURCE / 'tooling'))
from repository_policy import git, identity


GUIDE = 'docs/review-handoff.md'
LOCAL_GUIDE = '.governance/review-handoff.md'
RECEIPT = '.governance/review-workflow.json'
BEGIN = b'<!-- shared-governance-review-handoff:begin -->'
END = b'<!-- shared-governance-review-handoff:end -->'
BLOCK = BEGIN + b"""

## Review handoff

Read [the adopted review handoff](.governance/review-handoff.md) at the start
of every governed task and when resuming. Resolve the existing record by this
repository and task. A revised specification starts a new review round in
the same turn. Dispatch and record every required assignment or its specific
blocker before reporting status. The exact build permit comes after clearance.

""" + END


def read_file(root, name):
    path = root / name
    if path.parent.is_symlink():
        raise ValueError(f'Expected a regular adoption file: {name}')
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        return None
    with os.fdopen(fd, 'rb') as handle:
        info = os.fstat(handle.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > 1024 * 1024:
            raise ValueError(f'Expected a bounded regular adoption file: {name}')
        return handle.read(1024 * 1024)


def write_file(path, content, existed):
    mode = stat.S_IMODE(path.stat().st_mode) if existed else 0o644
    fd, temporary = tempfile.mkstemp(prefix='.' + path.name + '-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as handle:
            os.fchmod(handle.fileno(), mode)
            handle.write(content)
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def instructions(raw):
    raw = raw or b'# Contributor instructions\n'
    if BEGIN not in raw and END not in raw:
        separator = b'' if raw.endswith(b'\n\n') else b'\n' if raw.endswith(b'\n') else b'\n\n'
        return raw + separator + BLOCK + b'\n'
    if raw.count(BEGIN) != 1 or raw.count(END) != 1:
        raise ValueError('Expected one shared review handoff block in AGENTS.md')
    first = raw.index(BEGIN)
    last = raw.index(END) + len(END)
    if raw[first:last] != BLOCK:
        raise ValueError('Review and reconcile the existing shared AGENTS.md block first')
    return raw


def adopt(project, commit, apply=False, require_committed=False):
    if not re.fullmatch(r'[0-9a-f]{40}', commit):
        raise ValueError('Supply an independently selected full governance commit SHA')
    root, _ = identity(project)
    source, _ = identity(SOURCE)
    if source == root or source.is_relative_to(root):
        raise ValueError('Use the trusted external governance checkout')
    if git(source, 'rev-parse', '--verify', commit + '^{commit}').decode().strip() != commit:
        raise ValueError('The source pin must resolve to the exact commit')
    guide = git(source, 'show', commit + ':' + GUIDE)
    digest = hashlib.sha256(guide).hexdigest()
    receipt = {'schema_version': 1, 'source_commit': commit, 'source_path': GUIDE,
               'local_path': LOCAL_GUIDE, 'guide_sha256': digest}
    desired = {LOCAL_GUIDE: guide, RECEIPT: (json.dumps(receipt, indent=2) + '\n').encode()}
    existing = {name: read_file(root, name) for name in desired}
    before = read_file(root, 'AGENTS.md')
    desired['AGENTS.md'] = instructions(before)
    existing['AGENTS.md'] = before
    differences = [name for name in desired if desired[name] != existing[name]]
    if differences and not apply:
        raise ValueError('Adoption differs from the selected source: ' + ', '.join(differences))
    if apply:
        for name in (LOCAL_GUIDE, RECEIPT):
            if existing[name] is not None and existing[name] != desired[name]:
                raise ValueError('Review the existing trial pins in an adoption update before replacing them')
        (root / '.governance').mkdir(exist_ok=True)
        for name in differences:
            write_file(root / name, desired[name], existing[name] is not None)
    if require_committed:
        for name, value in desired.items():
            if git(root, 'show', 'HEAD:' + name) != value:
                raise ValueError('Adoption differs from the committed project copy: ' + name)
    return {'status': 'workflow_copy_verified', **receipt}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path, required=True)
    parser.add_argument('--source-commit', required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--apply', action='store_true', help='Install the guide and contributor reference')
    mode.add_argument('--require-committed', action='store_true', help='Verify the same bytes are tracked at HEAD')
    args = parser.parse_args()
    try:
        print(json.dumps(adopt(args.project, args.source_commit, args.apply, args.require_committed)))
    except (OSError, ValueError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
