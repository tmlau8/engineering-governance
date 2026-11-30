# Solo projects with agent review

Ask at adoption whether the project is run solo. Record the owner's decision
in the approved project adapter using `"review_mode": "solo_agent"`. An omitted
mode uses `independent_authority`. Pin the policy bundle and adapter in the
approved repository registry. A task, worktree, PR or review record cannot select
the mode. Approve upgrades through the normal adoption process.

A solo project follows the same role counts and findings process. Dispatch the
required specialists, adversarial reviewer and Quality reviewer to bounded agent
sessions with inspectable assignments. Use project specialists for properties
that filenames cannot decide. Record dispatch and return. Address findings,
request fresh reviews of the changed subject, and carry open items forward.
Principal review of the owner-facing update remains a separate agent task.

Builder and reviewer can share the model-service sign-in. A record may use
`credential_separation: shared_model_access` when only that access is shared.
Agents have no authority to approve the task, accept a PR, merge, release, or use
the owner's credentials for those actions. Shared or unknown owner authority
cannot clear. A reviewer needs a different session and identity from the builder.
The operator inspects actual dispatch and artifacts; the validator checks records
and bytes. Solo mode uses agent reviews under the ordinary policy.

1. Use the approved checkout's [review handoff](review-handoff.md). The solo
   planner and guarded preparation take `--registry` and matching
   `--additional-trigger` values when property analysis raises a defined trigger.
   Include applicable `--specialist` names in both commands. For the implemented
   diff keep a private review plan with `repository`, `change_id`, `head_sha`,
   `base_sha`, `additional_triggers` and `required_specialists`. Supply it with
   `github_gate.py --review-plan` or as `review_plan` in the owner's gate facts.
   Proposed PR metadata can add requirements without dropping that retained scope.
   Put the returned `review_scope_sha256` and revision in the review record.
   Inspect supplemental project specialist findings alongside the permit. A
   revision or scope change sends the affected work back through review.
2. Once design reviews clear, the owner inspects them and approves the exact
   build permit. After implementation, obtain fresh agent reviews of the actual
   diff and test results. The owner inspects the evidence and decides on merge.
   If GitHub cannot require the check, merge remains an owner-operated boundary.
3. Assess release readiness and recovery. Record a separate owner release
   decision for the inspected revision. `tooling/check_gate.py` evaluates
   `before_release` with operator-supplied review and release facts. The GitHub
   adapter supplies before-merge metadata. Use the operator's approved registry
   with `--registry` for either tool. Check the promoted revision and artifact
   against the release decision and reviewed test evidence. Solo supports fixes, enhancements and
   features. The tools do not deploy or infer approval from a merge.

At rollout, observe real review, remediation and re-review. Rehearse build,
implemented diff, merge and release decisions on a representative change. Verify
that missing reviews, open findings, changed scopes and stale approvals hold the
applicable gate. The dashboard reports the selected review mode and the separate
review metadata and owner decisions.
