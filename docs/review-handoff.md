# From owner go-ahead to review

When the owner authorises proceeding on an identified change, the project
orchestrator starts its standing reviews in that turn. A project may use its
existing review dispatch tools. The owner approves the exact build permit later,
after inspecting the evidence. Preparing a brief is only the first step.

1. Use the trusted external governance checkout. The planner is available there,
   outside the vendored policy bundle. Identify the scoped task,
   specification, clean feature revision and expected write paths. Run
   `python3 -B workflow/review_handoff.py --help` for the planner inputs. Its
   output binds the revision, base, spec, paths, controller (including the policy
   inputs) and adapter to a digest.
   Save it to project-private evidence storage outside the builder workspace.
2. Map its path-triggered assignments to the project reviewer roster. Also apply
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
   Verify actual reviewer authority before counting clearance. Use the existing
   guarded `prepare` command only when the evidence is ready for the owner's
   inspection. The owner then approves the exact packet from their terminal.

The planner is a read-only aid for the orchestrator. It cannot approve a review,
authenticate credentials, launch reviewers, or issue a permit. A planned slot is
different from an actual dispatch. Native client instructions drive that dispatch
and aren’t a technical enforcement boundary. Exercise the project’s normal
entry point with actual reviewers and retain the results before declaring it ready.

## Senior Concierge local continuation pilot

The Codex hooks invoke `workflow/review_stop_hook.py` and read an external task
file. Install the helper and its Git reader from one reviewed immutable
governance commit outside the product checkout. Record that commit and both
file hashes in the local adoption record, separately from the policy bundle pin.
The Stop hook prompts the selected session to continue once when an enrolled
revision still needs review dispatch.
The hook asks for a handoff and creates no reviewer or implementation authority.
The repository, branch and related revision are checked independently of the
chat's directory. Related revisions whose full cumulative diff stays within the
enrolled design paths require their own handoff.

Choose the installation from the chat that will actually run the pilot:

- For an existing chat rooted outside the repository, use Codex's user hook
  source and pass the exact existing session ID as the helper's third argument
  (after the script and private state path). Record the same ID and the observed
  session directory under `existing_chat` in the private task file. This route
  checks the ID before reading task state, and also checks the observed session
  directory. It uses the enrolled repo for Git checks. Future turns in that chat
  recover the recorded go-ahead without a selection phrase. Review both exact
  hook commands in Codex before letting them run.
- For a new project-rooted chat, use project-local hooks and omit the fixed
  session argument and `existing_chat` data. Trust the project and hooks. The
  owner selects a chat with `Continue F-ASSIST-002-REQUEST`, which does not grant
  new authority. Keep the hook definition out of the tracked product snapshot.

Set `enabled` to `false` in the external task file to pause continuation. A user
instruction to stop or pause takes priority over continuation. To change chats,
the owner disables continuation and preserves the task record and previous
registration. For project-local mode, archive the sibling `*.session.json` and
select the replacement session. For a fixed session, update the private mapping
and hook arguments to the exact replacement session and review the new hook
definitions. The hook can nudge again on a later turn while a handoff remains
pending.

For the current revision, reconcile every required slot in the private status
record. Use `dispatched`, `findings_returned`, `qualified_reviews_ready`, or
`route_blocked` in `submitted_revisions` with `all_assignments_reconciled: true`
and an `evidence` reference to that record. A slot needs actual dispatch or a
specific reason the approved route could not be used. A plan or a partially
dispatched set stays pending. A reconciled entry suppresses further nudges for
that revision. The regular orchestrator still owns findings, re-review, credential
verification, and the build packet.
