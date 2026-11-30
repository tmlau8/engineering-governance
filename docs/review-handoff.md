# From owner go-ahead to review

When the owner authorises proceeding on an identified change, the project
orchestrator starts its standing reviews in that turn. A project may use its
existing review dispatch tools. The owner approves the exact build permit later,
after inspecting the evidence. Preparing a brief is only the first step.

**On every start or resume**, read the project instructions and locate the active
handoff by repository identity, task ID and current revision. Read the latest
private status and follow linked prior records before planning, editing or asking
for a decision. The recorded go-ahead and reviewer state travel with the task.
The same procedure applies in an existing chat, a fresh chat and a linked
worktree. If multiple tasks match, confirm the intended task before dispatch.
If current HEAD has no record yet, use the latest in-scope task record, confirm
its relationship to HEAD and the owner's scope, and open a new handoff for HEAD.
This includes revisions committed outside the current session. Preserve the old
findings and decision reference. Review clearance stays with its original revision.

1. Use the trusted external governance checkout. The planner is available there,
   outside the vendored policy bundle. Identify the scoped task,
   specification, clean feature revision and expected write paths. Run
   `python3 -B workflow/review_handoff.py --help` for the planner inputs. Its
   output binds the revision, base, spec, paths, controller (including the policy
   inputs) and adapter to a digest.
   Save it to project-private evidence storage outside the builder workspace.
2. Resolve the approved external checkout using the project's `governance.checkout`
   local Git setting. In that checkout, read `docs/reviewer-readiness.md` and run
   `workflow/reviewer_readiness.py`. The adopted local copy does not include that
   external guide or tool. In solo mode the check emits the required agent
   assignments. Dispatch them and inspect the returns. For independent-authority
   projects, investigate missing or stale authorised reviewer slots as
   reviewer setup work. Map path-triggered assignments to the project roster. Apply
   property-based requirements from the project workflow. When only semantic
   triggers apply, dispatch their specialists and the required adversarial and
   quality reviews even if the planner returns no assignments. Principal review
   of substantive updates remains separate. In the same
   turn, dispatch a distinct bounded session or authorised reviewer for each
   assignment. Give each reviewer the specification and artifacts at that
   revision, a question to examine and the evidence expected. When the approved
   route is unavailable, record the exact reason and continue any available
   independent analysis. Mark credential separation as unknown where it has not
   been established. Such analysis gives useful findings but does not clear the
   permit gate.
3. Keep one private status record per handoff digest. Record the owner's decision
   reference, each assignment, actual reviewer/session reference, dispatch and
   completion status, evidence, findings, disposition and next action. Start
   separate review/re-review usage markers where supported. On resume, read this
   record before asking the owner or starting duplicate work. If the revision,
   adapter, scope or policy changes, plan a new handoff and obtain reviews for
   the new subject. Link the previous record and carry forward the existing
   decision reference when the work remains within its authorised scope. Report
   completed work and the next blocker without revealing
   secrets or raw transcripts.
4. Resolve findings and collect the required revision-bound review records.
   Committing a revised specification after findings immediately starts another
   review round in that same workflow turn. Rebuild the handoff for the new HEAD,
   link the previous findings, and dispatch the required reviewers for the new
   revision. For work in progress, check each recorded assignment before
   dispatching it again. A principal review of an update does not replace review
   of the revised specification. Report which required reviews were dispatched,
   which findings remain, and any specifically attempted reviewer route that
   could not be used. A new brief is not evidence of a dispatch.
   Verify actual reviewer authority before counting clearance. Use the existing
   guarded `prepare` command only when the evidence is ready for the owner's
   inspection. The owner then approves the exact packet from their terminal.

The planner is a read-only aid for the orchestrator. It cannot approve a review,
authenticate credentials, launch reviewers, or issue a permit. Repository
instructions drive dispatch. The guarded runner evaluates the build permit
separately. Record actual dispatch and revision-bound results as evidence.

## Adopt and verify in a project

1. From the approved external governance checkout, install the shared copy and
   contributor reference in the project via the standard command below. The pin
   is separate from the existing policy bundle. Select the source commit
   independently of any adoption PR and remove `--apply` to verify the copy.

   ```sh
   python3 -B workflow/adopt_review_workflow.py --project /path/to/repository \
     --source-commit APPROVED_GOVERNANCE_COMMIT --apply
   ```

   Track `.governance/review-handoff.md`, `.governance/review-workflow.json`,
   and `AGENTS.md` in the adoption commit. Use the same command with
   `--require-committed` in a fresh checkout to verify the adopted bytes. For an
   upgrade, verify the current pin, then explicitly replace the guide and receipt
   in a reviewed adoption change and verify the new approved source. The installer
   refuses to overwrite a differing copy or receipt.

2. Identify the approved external planner/adapter, project reviewer roster,
   and private task evidence location. For the registered Git identity and
   common directory, the operator sets these repository-local Git keys:

   - `governance.checkout`: the approved external governance checkout for the planner.
   - `governance.project-adapter`: the path to the approved external adapter.
   - `governance.review-evidence-dir`: the private external task-record directory.

   Read them with `git -C /path/to/repository config --local --get KEY`. Resolve
   the repository separately from the chat's starting directory and confirm its
   registered identity and common directory. For a separately cloned repository,
   register its Git identity and configure its locators before use. An absent
   locator is an onboarding blocker. Record the owner's approved scope with the
   task evidence. Assign one active dispatcher per task until concurrent dispatch
   is separately tested.
   Complete the approved, live reviewer rehearsal and retain per-role route
   evidence in the private directory before calling the route operational.
3. Validate with the project's normal entry points. In one session, revise the
   specification after findings and verify dispatch for the new revision. In a
   fresh session, resolve the same repository and task, resume the required work
   and confirm that already recorded assignments are not duplicated. Exercise
   a linked worktree and an unavailable reviewer. Verify the original decision
   is reused for in-scope work and the exact build permit remains separate.

Keep an evidence reference for every required review slot. Use the task record to
show actual dispatch, returned findings, qualified clearance, or the specific
reason an attempted route was unavailable. Review dispatch is complete when
every required slot has an actual assignment or an investigated blocker. Full
clearance still requires all applicable qualified review evidence. Keep live
acceptance open until the team can observe revision re-review and fresh-session
resumption from the project's standard workflow.
