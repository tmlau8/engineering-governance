# Shared governance contributor contract

Explicitly read `policy/engineering.md`, `policy/workflow.md`, the relevant project
adapter and assigned specification before work. Preserve all applicable CODE rules.
Existing project instructions add stack-specific obligations; do not copy the
shared policy into parallel independently maintained rule lists.

For every project adoption or refresh, follow `docs/adoption.md`'s required
configure/validate/activate checklist and retain a completed onboarding record
using `docs/onboarding-record.template.md`. Missing evidence blocks the relevant
readiness claim. Do not treat copied instructions, repository registration or a
successful trial in another project as proof of operational enforcement.

Use feature branches and PRs. Human merge and explicit release authority remain
separate. Publication and merge authorisations belong to their scoped release/PR
records; none is granted by this standing contributor contract.

Triggered work requires the independent specialists, adversarial and quality
review required by the policy. Independent principal review precedes substantive
updates; append an honest contribution record. A builder's inline persona does
not satisfy an independent gate. Record unavailable reviews rather than certifying
them. Use gstack browse for web browsing; client-specific hooks do not transfer.

Never publish personal source snapshots, classified project data or credentials.
Use trusted policy and adapter configuration when evaluating candidate changes.
Install the hash-locked review-validator dependencies, then run
`PYTHONPATH=tooling:evidence python3 -B -m unittest discover -s tests` for tooling changes.
Build a fresh release bundle and verify its exact bytes before publication.
