# Adopt the shared policy

## Required onboarding acceptance

Every new project and adoption refresh must complete **configure → validate →
activate** below before claiming an enforcement boundary is operational. Copy the
[onboarding record](onboarding-record.template.md) into the project's maintained
documentation and link it from its contributor instructions. Record each check
as **pass**, **blocked**, or **not applicable with a reviewed reason**, with the
accountable owner, evidence reference, tested revision and date. Missing evidence
is blocked. An exception records an unmet control; it cannot turn a failed check
into a pass or authorize a launch rejected by the controller.

This is a required onboarding procedure, not an automated onboarding service.
Cloning the governance repo, copying its bundle, loading AGENTS.md, passing a
metadata validator or registering a repository is insufficient. Existing pinned
projects do not inherit updated documents or controls automatically. A successful
Senior Concierge trial supplies reusable mechanism evidence, not acceptance for
another project's runtime, toolchain or workflow.

### Configure

| ID | Required result |
|---|---|
| C1 | Identify the accountable project/control owners, immutable repository identity, real default branch, registered clones and linked worktrees. Inventory existing instructions, dirty work and stricter project obligations before changing anything. |
| C2 | Select the approved immutable policy source commit, version and manifest digest; verify the exact installed bundle from trusted code. Record the adoption commit, prior pins/configuration and recovery plan. Land the adoption on the default branch as well as any active development branch that needs it, without merging unrelated feature work. |
| C3 | Review the trusted external adapter: repository, authorities, required checks and additional trigger paths. In the referenced project workflow, record actual build/test/QA commands, environments, reviewer roles, recovery and release obligations. Do not add unsupported fields to the adapter schema or omit existing project requirements. |
| C4 | Install the reviewed controller, approved-policy registry/cache, external adapter and private state outside worker write authority. Bind the approved controller and client executable digests and platform capability evidence. Record the actual supported launch route, scope, network, credential and timeout restrictions; client instructions alone do not impose them. |
| C5 | Establish the reviewer operating path before requesting feature implementation: named review functions, how independent sessions/people are dispatched, inspectable artifacts, and actual credential/authority separation from builder and human approver. Distinct session names or a record saying `credential_separation: separate` do not establish separate authority. Shared/unknown credentials remain an unmet control. Record the approved review account/workflow or protected evidence reference, never a secret. |
| C6 | Register each clone using independently approved pins and inspect linked worktrees by canonical Git root/common-directory. Reconcile missing/old local bundles and instruction references. An old branch or new worktree is not exempt; remote URL or folder name alone is insufficient. Wire each intended client entry point and relevant nested directories to the same local contract. |
| C7 | Configure private evidence collection and dashboard attribution to this repository, policy and workspaces. Specify initial work, each reviewer, remediation and re-review markers, rounds and finding IDs. Record token/time measurement boundaries, child-session exclusions and unknown/unavailable counters. |

The project orchestrator owns dispatching the required SME, adversarial and quality
reviews, collecting their records, resolving findings and reporting the actual
status to the owner. Wire the [review handoff](review-handoff.md) into the project's
normal entry point and test actual dispatch and resumption. Within an already
authorised scope, do not require the owner
to request every standing review separately. Investigate unknown reviewer setup
and complete independent analysis that is possible, while recording any unmet
identity control. Owner approval to proceed authorises work; it cannot certify a
review or replace the later exact task permit. Request owner action only for a
specific unresolved authority/setup dependency the orchestrator cannot resolve.

For C5 and V4, complete the [reviewer route check and live rehearsal](reviewer-readiness.md)
before calling guarded development ready. Record the operator's route evidence
and the missing or stale slots in the project's acceptance record. An installed
runner or a successful fixture run certifies only the tested tooling.

### Validate

Run safe, bounded acceptance checks on the project's intended runtime and route.
Keep fixture evidence clearly separate from real feature evidence. Use no real
secrets for denial probes. Preserve existing work; never clean or stash it merely
to obtain a passing onboarding result.

| ID | Required result and retained evidence |
|---|---|
| V1 | A positive prepare → inspect → exact owner approve → run succeeds on a controlled project-representative change. The allowed read/write works, and actual build/test/QA commands work within the proposed permissions. Native synthetic controller tests alone do not establish toolchain readiness. If device, network or build-output access needs another controlled route, define and validate it explicitly; do not silently widen worker permissions. |
| V2 | Negative cases reject missing/invalid/stale required reviews, self-review, shared/unknown credential declarations, dirty source, unapproved/draft adoption, wrong project/pins/adapter, absent or mismatched approval, changed source/evidence/scope/client/controller after approval, expired permits and permit reuse. Retain observed error/outcome and proof that rejected launches caused no worker effect. Metadata rejection is not authentication of review origin or credential separation. |
| V3 | Scope probes deny control/credential/Git access, out-of-scope writes and unapproved networking; supported child sessions retain the tested boundary. Verify an existing linked worktree and a newly created test worktree of the same registered repository cannot escape policy or source checks. Verify a separate unregistered clone is not silently trusted. Reuse unchanged platform proof only with explicit matching digests/environment and rationale; still test project-specific identity, scope and toolchain. |
| V4 | Required review records resolve to the exact reviewed revision and inspected artifact hashes. Inspect actual reviews and how they were produced; do not use schema conformance as proof of independence, authenticated origin or review quality. Shared/unknown actual credentials block any claim that the identity control is met, even if declarations pass. |
| V5 | The repository-filtered dashboard shows approved policy/workspaces, observed blocks, approval/claim/outcome, review references and source revision, plus phase/round token/time evidence or explicit gaps. Verify collector failure/staleness stays visible, fixtures are identifiable, and `completed` is not shown as feature acceptance. The dashboard does not approve tasks. |
| V6 | Test the claimed merge/release boundary separately. If GitHub required-check protection is unavailable, record manual owner merge/release and the bypass gap; do not claim GitHub rejects non-compliant merges. Existing Desktop chats and other clients are outside the guarded CLI route unless separately controlled and tested. |
| V7 | Independently review acceptance evidence and recovery. Confirm existing work is preserved, prior approved configuration is recoverable, and a rollback restores only an allowed reviewed baseline. Missing prerequisite reviewers, identity isolation or toolchain access must be visible before dependent development is described as ready. |

### Activate and maintain

The accountable owner records the exact reviewed adoption/controller/client pins,
tested route, accepted scope, evidence, limitations and decision. Apply approved
registry/configuration updates atomically where supported; recheck installed
bytes, default-branch adoption, active workspaces and dashboard afterward. Keep
private runtime state and credentials out of Git. A declaration in this record
does not itself change controller state or issue a permit.

Activate only a boundary whose applicable acceptance checks passed. Partial
installation may be recorded as such, with unresolved checks blocked; do not
describe the whole project or all rules as enforced. Onboarding acceptance is
separate from feature readiness, exact task approval, merge and release. Each
real task still needs its reviewed clean snapshot and single-use owner permit.

Repeat affected acceptance checks before relying on changed policy pins,
controller/client bytes, runtime/platform, permissions, adapter/check workflows,
reviewer authority, project toolchain or collector configuration. Register new
clones explicitly. For every new linked worktree, confirm canonical identity,
effective registered policy, local instruction/bundle status and guarded-task
preflight; do not assume discovery is enforcement. Record failures and the next
owner/action in the same onboarding record.

The numbered instructions below supply the installation details for this checklist.

## 1. Select the release

Use the approved release's immutable source commit, version and bundle manifest
digest. Tags are readable labels, not the only trust reference. Review source and
release status, including whether the bootstrap PR is still awaiting human merge.
Never invent a commit or follow a moving branch automatically.

## 2. Add the local bundle and project adapter

```text
.governance/
  adoption.json
  baseline/                   # exact released policy/tooling/templates + manifest
  project.json                # reviewed repository, authorities, checks, trigger paths
  changes/                    # change metadata or references to maintained specs
```

Use the release asset or build the bundle from the exact release commit with
`python3 tooling/build_release.py --output <new-directory>`. Its output records the
manifest digest. Verify installed bytes with a trusted verifier and the digest
from the approved adoption record, never candidate-provided code/pins.
Run vendored Python tools with `python3 -B` (or `PYTHONDONTWRITEBYTECODE=1`) so
execution does not create unmanifested caches. Any extra file, including bytecode
or a nested manifest, fails exact-inventory verification.

The project adapter has only `schema_version`, `repository`, `human_authorities`,
`required_checks`, `trigger_paths`. It cannot change common gates, delete mandatory
assurance paths, enable unsupported profiles or waive requirements. Authorities,
checks and semantic risk still need human review. The trusted evaluator reads the
approved adapter from outside the candidate change; modifying both adapter and
adoption.json in a PR cannot self-approve a weakening.

## 3. Wire the clients

Use the standard [review handoff adoption command](review-handoff.md#adopt-and-verify-in-a-project)
to copy and verify the approved review guide and install its shared contributor
reference. Use the same command for an existing repo and a new repo.

Merge an explicit reading instruction into the existing AGENTS.md, preserving the
architecture/build/domain reading order:

> Read `.governance/adoption.json`, `.governance/baseline/policy/engineering.md`,
> `.governance/baseline/policy/workflow.md` and `.governance/project.json` before
> work. Record the adopted version and apply all relevant requirements. Reassess
> classification against the actual diff. Existing project-specific obligations
> remain binding. Policy changes use an ordinary reviewed adoption PR.

CLAUDE.md points to the same AGENTS.md contract. Keep runtime permissions/hooks
client-specific. A client acknowledging a version is discovery evidence, not
compliance proof. Verify reading from the root and relevant nested working dirs.

## 4. Reconcile duplicated requirements

Map every old shared rule to the corresponding CODE ID or accepted supplement
before replacing its duplicate text with the local package reference. Preserve
project-only architecture, build/test/device commands, role charters, documentation
register and stricter requirements. Record any conflict and its explicit decision.
For My EA, retain spec files but allow the adopted compact format for eligible
fixes only after its ways-of-working/template amendment is reviewed and merged.

## 5. Evaluate and collect evidence

```sh
python3 .governance/baseline/tooling/check_gate.py \
  --project .governance/project.json --change /path/to/change.json \
  --paths /path/to/planned-paths.json --stage before_delegation
```

Use the actual changed paths and authenticated GitHub records before merge. Put
one `governance` fenced JSON record in the PR body. The GitHub adapter's `--repo`,
`--pr`, `--project` and optional `--report` select the inspected PR. It performs
GET requests and never checks out PR code; that does not reduce the authority of
the credential supplied to it. Keep credentials server-side and narrowly scoped.

The adapter rejects mismatched check/run provenance and PR modifications to an
accepted check workflow or declared executable dependencies. Such governance changes
need explicit independent review and trusted producer evidence, not a trivial
replacement green check. Verify actual workflow/head/merge-revision behaviour on
a real PR before treating a configured CI input as available.

Required automated statuses and native protection are separate from the local
checker. A trusted default-branch/release evaluator must publish its status on the
actual inspected PR revision and re-evaluate after changes in source or evidence.
Do not use its own status as an input. A same-provider status is not, by itself,
proof of a separately protected producer. Protect control configuration and report
unavailable boundaries rather than claiming them enforced.

## 6. Review and human merge

Follow the target repository's specification, independent specialist/red-team/
quality/principal gates and documentation register. Test missing/stale/failed
evidence, modified baseline/adapter, workflow tampering and bypass attempts.
Preserve unrelated work. Humans merge; release remains a separate decision.

For upgrades, publish a new immutable release and submit a normal adoption PR.
Recovery is a reviewed adoption update/revert to an allowed release; do not remove
checks or silently drift to an old unsupported policy.
