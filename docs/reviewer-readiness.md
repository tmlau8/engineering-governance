# Establish the reviewer route before guarded development

The route rehearsal below describes independent-authority mode. For [solo
agent review](solo-agent-review.md), the command reports the required agent
dispatches. Establish readiness by observing the distinct assignments and their
returned review records.

The project orchestrator owns reviewer setup and records it during onboarding.
Provision access through an independent identity and exercise the real route
before declaring guarded development ready.

| Checkpoint | Evidence and owner |
|---|---|
| Project onboarding | The governance operator identifies a qualified independent human or approved review-only service. The orchestrator proves an actual dispatch and return on a synthetic task, including separately controlled identity, approved access and independent custody. |
| Go-ahead | The owner authorises work on the task. The orchestrator dispatches standing reviews and resolves findings under this decision, retaining it across in-scope revisions. |
| Guarded pre-build design review | At the clean design revision, specialists inspect scope, constraints and feasibility. Adversarial and Quality review challenge the design and test plan. The guarded pilot uses the triggered merge-review role minima for this design subject. |
| Exact build permit | After inspecting qualified design review evidence, the owner approves the exact revision and writable scope from the owner terminal. |
| Before merge | Review the implemented diff and test evidence on the actual merge candidate. Collect fresh applicable records at that revision. Principal review of the owner-facing update remains separate. |

When a route is missing, the orchestrator inventories approved routes, investigates
availability and prepares a concrete setup option. Bounded analysis with unknown
separation can provide findings, with limits recorded. Keep the missing route in
the project onboarding record. Ask the owner only for a specific capability or
decision they control, with the proposed principal or reviewer workflow, artifact
scope and reason. Carry forward the recorded go-ahead.

## Exercise a route and retain its evidence

1. Select a qualified human independent of the builder, or a review-only service
   with separately controlled credentials. Verify that an agent route cannot
   exercise builder, acceptance, merge or release authority. Record observed
   scopes and who controls them. A second client or login alone proves neither
   separation nor permitted data handling. Keep secret values out of all records.
2. Send an approved synthetic revision and a bounded review question through the
   real route. Inspect the returned revision, reviewed material, independent
   reviewer origin and access scope. Verify an expected denial for a forbidden
   action if the route is a service. A synthetic task with a real reviewer can
   establish route evidence. A fixture with invented identities checks tooling.
3. Try an unavailable or revoked route and verify that readiness remains blocked
   with an accountable operator. Retain the evidence bytes and owner decision.
   Rehearse again when reviewer, authority, access or configuration changes.
   The operator sets the evidence validity date.

## Check a project's recorded routes

From the approved external checkout, after creating the exact task handoff, run
the read-only check. Include relevant property-based reviewers that path matching
cannot infer.

```sh
python3 -B workflow/reviewer_readiness.py --workspace /path/to/repository \
  --registry /trusted/repositories.json --handoff /private/handoff.json \
  --specialist architecture
```

The command derives path-based design review roles from the live matching
revision. It reads `reviewer-routes.json` under `OWNER/REPOSITORY` in the private
external `governance.review-evidence-dir` configured during adoption. Use the
printed `binding` as the roster's `binding` field. Record the per-role reason
and `next_owner` in the handoff when blocked. `reviewer_roles_not_inferred`
requires applicability analysis of any project property-based reviews.

The roster has `schema_version: 1`, `binding`, and a `routes` array. Each approved
slot has one entry. Use `specialist:<name>`, `adversarial` or `quality` as `role`;
if the policy requires extra slots for a role, use the numbered keys printed by
the check for those slots.
An entry contains `kind` (`independent_human` or `review_only_service`), the
`reviewer`'s stable identifier, `dispatch_ref` to the approved procedure,
`owner_decision_ref`, ISO 8601 `valid_until` with time zone, and `evidence_path`
and `evidence_sha256` for retained origin and scope evidence. Evidence is stored
beside the roster. The dispatch reference is metadata for an operator to consult.

`reviewer_route_evidence_recorded` means the binding and supplied evidence bytes
match. The operator still examines origin, qualification and credential separation.
Run this check at onboarding with the real rehearsal and on an affected task or
after a route change. Actual reviews must still clear on the task revision. This
check issues no review clearance or permit.

The orchestrator keeps explicit property-based assignments in the private
handoff/status record. During permit inspection, present it alongside the
runner's packet and compare the base and head, specification hash, and exact
writable paths with the evidence the reviewer actually inspected. Re-review a
scope change even when the path triggers stay the same.
The runner validates path-triggered records and write scope; the owner inspects
the supplemental assignments and actual reviewer authority. Recheck access through the approved
route before dispatch; the local check cannot detect a provider revocation until
it is reflected in the private roster, evidence expires, or a review attempt fails.
