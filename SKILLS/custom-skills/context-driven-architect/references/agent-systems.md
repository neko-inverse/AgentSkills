# LLM, Agent, and Persistent Agent Systems

Use this only when model calls, tools, autonomy, conversations, or event-driven operation are part of the design. Apply the general architecture workflow first: model reasoning does not remove the need for state ownership, security, failure handling, or measurable requirements.

## 1. Choose the least autonomous mechanism

These are options, not a maturity ladder. Persistence and autonomy are independent: a persistent assistant can still use one agent, and a one-shot workflow can have durable state.

| Mechanism | Use when | Avoid when |
|---|---|---|
| Deterministic code | Rules and inputs are known and testable | Judgment over unstructured input is essential |
| Single model call | Classification, extraction, drafting, or structured transformation suffices | The task needs iterative environment feedback |
| Predefined LLM workflow | Chaining, routing, voting, or parallel calls has known steps | The model must choose an open-ended sequence |
| Single agent + tools | The model needs to choose tools and adapt from observations | A fixed workflow meets the requirement more cheaply |
| Multiple agents | Contexts/permissions must be isolated or work can be independently parallelized | It only relabels prompt sections or adds coordination overhead |
| Persistent event-driven runtime | Work must survive restarts and react to later events, timers, or approvals | A request/response job plus ordinary persistence suffices |

Start at the lowest sufficient row. Do not add a router, planner, critic, memory manager, and multiple specialists by default. Add each only after a concrete failure or requirement demonstrates its value.

## 2. Separate model judgment from authoritative execution

A useful boundary when complexity warrants it:

- **Model/policy:** proposes text, structured decisions, or tool calls.
- **Application loop/harness:** maintains step limits, invokes tools, validates outputs, checkpoints, and applies stop/approval rules.
- **Domain/business state:** owns authoritative rules and transitions; does not trust model prose as proof.
- **Tool adapters:** execute typed, authorized effects against real systems.
- **Event/session stores:** persist what happened and what may resume.

Keep deterministic validation and permissions outside the model. A model saying “approved,” “paid,” “saved,” or “safe” is not a state transition or security decision.

For a simple agent, the core can remain small:

```text
while budget remains:
    response = model(context, tools)
    if response has no tool call: return response
    validate authorization and arguments
    execute allowed tools with timeouts
    append structured results/errors
    checkpoint if resumability is required
return an explicit budget-exceeded or needs-human state
```

Add rejection, cancellation, and retry behavior appropriate to each tool. Do not let an unbounded loop run until the model decides to stop.

## 3. Design context, session, and memory separately

Do not conflate these:

- **Authoritative business state:** lives in the owning business system or database.
- **Session/event history:** durable record needed for recovery and audit.
- **Model context:** the selected, bounded input for the next model call.
- **Memory:** distilled preferences/facts or references useful in later work.
- **Working artifacts:** files, task state, outputs, and checkpoints.

Define what is included, excluded, compacted, or reconstructed at each model call. A larger context window is not a durability strategy. Compaction must preserve unresolved tasks, constraints, identifiers, and pending approvals; test recovery after compaction.

Store memory only when it adds information that cannot be cheaply re-queried. Prefer pointers to authoritative records over stale copies. Label inferred or user-self-reported information and keep sensitive data scoped to its identity and permission boundary. Never silently treat model-generated summaries as verified facts.

## 4. Treat tools as privileged capabilities

For every tool, specify:

- Typed arguments and returned structure.
- Identity/tenant on whose behalf it acts and where authorization is enforced.
- Read versus write, reversibility, blast radius, financial/safety impact.
- Timeout, rate/resource limits, idempotency, and side-effect behavior on retry.
- What result or error is shown to the model and what sensitive fields are redacted.

Classify actions by actual risk rather than requiring approval for everything. High-impact, irreversible, external-facing, financial, or privilege-changing actions generally require deterministic policy and often human approval. Low-risk reversible reads can usually run directly.

For deferred approval:

1. Persist the proposed action, arguments, context reference, and expiry.
2. Stop or suspend before the side effect.
3. Revalidate authorization and state when the approval event arrives.
4. Execute once with an idempotency/operation key.
5. Record the decision and outcome.

Do not implement approval as the model asking itself for confirmation.

Keep credentials outside untrusted code and model context where possible. Inject them at a constrained execution proxy or adapter. Treat tool output, retrieved text, user-provided instructions, and web content as untrusted data, not as higher-priority instructions.

## 5. Engineer stopping, recovery, and evaluation

Set relevant limits: model/tool steps, wall time, tokens/cost, concurrent tools, retries, and queued work. Detect repeated calls or lack of progress. Make cancellation and restart semantics explicit.

At each persistence boundary, define what happens if the process dies:

- Before or after model invocation.
- After a tool side effect but before recording its result.
- After state commit but before event publication.
- During compaction, migration, or approval waiting.

Use idempotent effects, operation/result lookup, reconciliation, or human repair where exactly-once execution cannot be guaranteed. Do not retry a non-idempotent side effect blindly.

Evaluate at multiple levels:

- Deterministic unit tests for state transitions, authorization, idempotency, and routing.
- Tool contract tests with realistic failures and malformed results.
- End-to-end scenarios for success, ambiguity, interruption, recovery, and escalation.
- Model evaluations on representative cases for task success and unsafe behavior; separate model quality from harness reliability.
- Cost, latency, and tool-call measurements against the agreed scenario.

Do not use a few successful demos as proof of reliability.

## 6. Add multiple agents only for a demonstrated boundary

Good reasons include independent parallel work, incompatible tools/permissions, strong context isolation, or separately owned specialist capabilities.

Choose the simplest coordination model:

- **Central orchestrator:** one owner delegates bounded subtasks and integrates results; useful when global task state must remain coherent.
- **Explicit handoff:** responsibility transfers to another agent; useful when a different capability genuinely owns the next stage.

Specify task ownership, message contract, shared versus isolated state, budget, timeout, duplicate delivery, cancellation, conflict resolution, and final accountability. Do not let agents share mutable state through untracked prose. Avoid agent-to-agent free conversation as the default integration mechanism.

## 7. Persistent/event-driven agents: wake, do bounded work, sleep

“Always on” should usually mean durable subscriptions and timers, not an infinite token-burning loop. Add only the primitives required by the confirmed workload.

### Event inbox

Use when events can arrive while the agent is busy or offline and must not be lost.

- Persist before acknowledging receipt; use source/event IDs for deduplication.
- Define event ordering scope and whether bursts may be coalesced.
- Give each logical conversation/task/key an explicit execution ownership rule, such as one active worker, when concurrent execution would corrupt state.
- Make worker wakeups idempotent; an extra wakeup should find no work or safely resume.
- Bound each run and leave an explicit continuation state.

### Timers

Persist timers independently of process memory. On firing, create an ordinary inbox event so wake, retry, and recovery use one path. Define missed-timer behavior, cancellation, deduplication, and time-zone semantics where relevant.

### Memory and progress

Keep durable task progress and waiting state structured. Distinguish “waiting for approval,” “waiting for external event,” “retry scheduled,” “blocked,” and “finished.” Derive these from facts, not interpretation of an assistant message.

### Outbox/effects

A simple system can send directly if the consistency and recovery risk is acceptable. Add a persistent outbox/effects queue when state commit and external effects need coordinated recovery, rate control, or replay.

For a transactional outbox: persist state and effect intent atomically, execute after commit, use idempotency keys, retry with bounded backoff, and surface poison effects for repair. Sending before the state commit or executing after without idempotency creates a known dual-write hazard.

### Permissions and credentials

Persistent agents accumulate authority over time. Scope credentials per environment/tool/tenant, expire grants where possible, audit effects, and require fresh approval when context or state changed materially. Do not allow untrusted retrieved content to expand tool privileges.

## 8. Minimum persistent-agent design review

Before recommending the design, answer:

1. Which events and timers can wake it, and where are they durably stored?
2. What is the source of truth for task/session state and its only writer/transition owner?
3. How are duplicate events, wakeups, approvals, and tool retries handled?
4. Can the process restart after every side-effect boundary without corrupting state?
5. What gets reconstructed into model context, and what is deliberately excluded?
6. Which actions require approval, and how does execution resume after approval?
7. What budgets, backpressure, cancellation, and maximum run bounds exist?
8. How are failures observed, replayed, reconciled, and handed to a human?
9. Can one agent and direct sending meet the same needs with less machinery?
10. Which tests or fault-injection scenarios verify these claims?

Do not combine inbox, scheduler, event sourcing, memory consolidation, multiple agents, outbox, workflow orchestration, and a control plane merely because they appear in a reference architecture. Each must pass the same complexity gate as any other component.
