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
