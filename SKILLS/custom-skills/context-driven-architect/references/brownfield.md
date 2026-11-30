# Brownfield Review and Incremental Migration

Use this for an existing codebase, a “messy project,” an architecture review, or a migration. The running system is evidence. Do not replace it in imagination with a clean greenfield diagram.

## 1. Build a fact map before prescribing

Start narrow, then follow the execution paths relevant to the request. Inspect as applicable:

- Entry points: HTTP, CLI, jobs, consumers, UI, scheduled tasks.
- Runtime and deployment: processes, configuration, environments, startup, dependencies.
- Business flows: primary use case, consequential rules, cross-module calls.
- State: schemas, migrations, files, caches, queues, external systems, write locations.
- Dependency direction and import/call cycles; shared globals and implicit singletons.
- Tests, fixtures, CI, observability, runbooks, and known failure handling.
- Security and trust boundaries: authn/authz, secrets, tenant separation, privileged actions.
- Change evidence: recent bug/fix areas, coupled edits, slow tests, incident-prone paths if available.

Distinguish:

- **Observed:** directly confirmed in code, configuration, tests, logs, or measurements.
- **Reported:** supplied by maintainers or documentation but not independently confirmed.
- **Inferred:** a likely explanation that still needs verification.

Do not claim a directory exists, a function is called, or a dependency points somewhere without checking. Do not recommend a wholesale scan when a targeted path can answer the decision.

## 2. Diagnose the actual problem

Classify before choosing a remedy:

| Symptom | Possible root cause to test | Do not assume |
|---|---|---|
| Hard to find code | Capability ownership or naming is unclear | More layers will fix it |
| Small edits touch many files | Business rule fragmentation or cyclic dependencies | Microservices will reduce coupling |
| Business rules hard to test | Rules are entangled with I/O or global state | Every class needs an interface |
| Slow endpoint | Query, serialization, resource, or downstream bottleneck | A cache or queue is required |
| Duplicate side effects | Retry without idempotency or non-atomic state/effect commit | Exactly-once infrastructure is available |
| Fragile deployment | Hidden coupling, configuration, schema, or release ordering | Splitting repositories will help |
| Giant files | Mixed responsibilities, or simply cohesive but unsectioned code | File size alone proves bad boundaries |

Prefer evidence from a concrete failing change, test, incident, or measured path. Separate correctness and operational risks from aesthetic preferences.

## 3. Review output: findings before redesign

Order findings by impact and confidence. For each material finding, provide:

1. Severity and affected quality attribute.
2. Concrete evidence: file/symbol, call path, configuration, test, log, or measurement.
3. Failure mechanism and plausible trigger.
4. Smallest effective correction.
5. Verification method.

Mark speculative improvements separately. Do not bury a confirmed data-loss or authorization problem beneath folder-layout suggestions. If no serious issue is found, say so; do not manufacture findings.

## 4. Establish a safety net around the change

Use the smallest tests that preserve the behavior at risk:

- Characterization tests around current observable behavior when requirements are unclear.
- Business-rule tests before extracting entangled logic.
- Contract tests at external boundaries before replacing adapters.
- Concurrency, duplicate, and recovery tests where state or side effects are involved.
- A baseline performance/resource measurement only when performance motivates the change.

A characterization test records current behavior; it does not prove that behavior is correct. Note unresolved product questions instead of codifying an obvious bug without comment.

## 5. Select the smallest migration strategy

### Local extraction or redirection

Use when the dependency is contained and callers are few. Extract a cohesive rule or module, update callers, and run the relevant tests. Avoid introducing a repository-wide abstraction for one local problem.

### Branch by Abstraction

Use when many callers depend on an implementation that must change incrementally:

1. Introduce an abstraction at the existing consumption boundary only when substitution is genuinely needed.
2. Migrate callers in small slices.
3. Add the new implementation behind the same contract.
4. Verify behavior, remove the old path, then remove the abstraction if it no longer earns its cost.

Do not leave permanent toggles and duplicate paths without an owner and removal condition.

### Strangler-style migration

Use when a whole capability or runtime path can be moved incrementally:

1. Put routing at an existing edge.
2. Move one complete capability, including its state and failure behavior.
3. Verify and observe it before expanding traffic.
4. Remove the old path and routing complexity when finished.

The hard part is often data ownership, not routing requests. Specify writes, schema compatibility, cutover, rollback/roll-forward, and reconciliation.

### Parallel run or shadow verification

Use when outputs can be compared safely. Prevent the shadow path from causing real side effects, define mismatch handling and sampling, and account for extra load and sensitive-data exposure. A parallel run is a verification tool, not a permanent architecture.

### Big-bang rewrite

Do not recommend by default. Require evidence that incremental change is more dangerous or impossible, a clear cutover/data plan, and explicit acceptance of lost continuous delivery. “The code is messy” is not sufficient.

## 6. Sequence implementation in verifiable slices

A useful plan typically:

1. Fixes immediate correctness/security exposure separately from cosmetic cleanup.
2. Adds the minimum characterization or contract checks.
3. Clarifies one capability and its state ownership.
4. Redirects one real caller or flow end to end.
5. Verifies, removes dead paths, and repeats only if evidence supports it.

Each slice should preserve a working system and have its own verification and rollback/roll-forward approach. Do not scaffold all layers first and integrate business behavior last.

Respect existing conventions unless they are the problem. Keep compatibility shims visible, temporary, owned, and scheduled for removal by a condition rather than forgotten.

## 7. Finish with an evidence update

After an actual change, report only what was run and observed. Update the dependency/state map and any relevant ADR. If tests were not run or runtime was not exercised, state the remaining verification; do not label the migration complete.
