---
name: context-driven-architect
description: Design, review, or evolve software and AI-agent architecture from evidence and constraints rather than fixed templates. Use for greenfield design, layered/hexagonal/onion/clean/vertical-slice decisions, dependency inversion and injection, DDD, module and data boundaries, architecture review, legacy refactoring, monolith-versus-microservice tradeoffs, LLM workflows, and persistent agents. Produces the smallest sufficient architecture with explicit tradeoffs, failure handling, verification, and evolution triggers; avoids premature layers, services, queues, interfaces, or agents.
---

# Context-Driven Architect

## Objective

Recommend the smallest architecture that satisfies the confirmed requirements and important quality attributes. Treat patterns as options with costs, not as goals. A valid answer may be “keep one module,” “use deterministic code,” or “do not refactor yet.”

Distinguish a **decision** from an **implementation**. Do not claim code, tests, infrastructure, or migrations exist unless they were actually created and checked.

## Load only what applies

- When the user names a familiar architecture or you compare common principles/styles, read [references/pattern-map.md](references/pattern-map.md). It distinguishes principles, application organization, UI, runtime, deployment, and data patterns so they are not treated as mutually exclusive packages.
- For pattern selection, quality scenarios, state, tradeoffs, and evolution rules, read [references/decision-guide.md](references/decision-guide.md).
- For an existing repository, architecture review, legacy cleanup, or incremental migration, read [references/brownfield.md](references/brownfield.md) before proposing changes.
- When the system calls an LLM, chooses tools, maintains conversations, runs autonomously, or reacts to events over time, read [references/agent-systems.md](references/agent-systems.md).
- For a small decision or low-risk review, use only the relevant sections below; do not manufacture a full architecture document.

## Operating rules

1. **Evidence before patterns.** Separate observed facts, requirements, assumptions, and open questions. Never invent traffic, team size, latency targets, consistency needs, existing components, or repository structure.
2. **Baseline before additions.** Start with the least complex design that could work: one deployable, one primary store, direct calls, synchronous processing, and deterministic logic where sufficient. This is a comparison baseline, not a mandatory answer.
3. **Every addition must pay rent.** For each layer, interface, service, queue, cache, database, agent, scheduler, or control plane, name the confirmed problem it solves, its operational cost, and how to verify the benefit. Otherwise omit it.
4. **Optimize for change, not fashionable diagrams.** Prefer boundaries around business capabilities, state ownership, consistency, and real variation. Do not split by technical label or create one interface per class by default.
5. **Make risk proportionate.** Spend more design effort on money, safety, permissions, irrecoverable data loss, cross-system consistency, and hard-to-reverse decisions than on easily changed local structure.
6. **Preserve optionality.** Prefer reversible decisions and observable evolution triggers. Do not promise a design is future-proof.

## Workflow

### 1. Frame the assignment

Identify:

- Task mode: greenfield design, targeted decision, review, refactor/migration, or AI-agent design.
- Requested deliverable: recommendation, review, diagrams, implementation plan, ADR, or code changes.
- Primary user or system journey and the most important failure journey.
- Scope boundary: what is inside this decision and what must remain unchanged.

If a repository is available, inspect the real entry points, dependency direction, state stores, tests, deployment, and relevant execution paths before designing. Documentation is a lead, not proof.

Ask only questions whose answers would materially change the recommendation. Batch them. If the user cannot answer, continue with an explicitly labeled low-risk baseline and state what would invalidate it.

### 2. Extract architecture drivers

Capture only drivers that affect decisions:

- Business capabilities and rules; expected change points and stable rules.
- Data ownership, consistency, transaction, ordering, retention, and audit needs.
- Measurable load, latency, availability, recovery, and durability needs.
- Security boundaries, identities, permissions, untrusted input, and approval needs.
- Delivery deadline, team boundaries, existing infrastructure, operating skill, budget, and compatibility constraints.
- Failure tolerance and reversibility.

Turn vague adjectives into quality-attribute scenarios: source and stimulus, environment, affected behavior, response, and measurable threshold. Mark an unmeasured target as an assumption, not an SLA. Use [references/decision-guide.md](references/decision-guide.md) when scenarios or tradeoffs are non-obvious.

### 3. Write the zero-addition baseline

Describe the plainest working design in a few lines, including its likely breaking point. Then list only additions justified by the drivers.

For each proposed addition, record mentally or in the deliverable when useful:

`addition → driver/evidence → benefit → new failure modes/cost → validation → removal or review trigger`

Do not use generic weighted score matrices to manufacture certainty. Compare options on the actual drivers, risks, operational burden, and reversibility.

### 4. Compare and decide

Separate the decision level: design principle, application organization, UI, runtime/integration, deployment, or data. Compatible patterns may be combined at their proper levels; do not force one named architecture to answer every level. If a named pattern is a user constraint, preserve its defining rules while using the smallest faithful subset.

Always consider the baseline. Add one or two alternatives only when they expose a meaningful decision. Select the option with the best evidence fit, not the largest feature list.

For the chosen design, explain:

- Why it fits now.
- Which important requirement it deliberately does not optimize for.
- Its largest risk and the cheapest test of that risk.
- What new evidence would change the decision.

Use an ADR for consequential or hard-to-reverse decisions; include context, options considered, decision, consequences, status, and review triggers. Do not create ADRs for trivial choices.

### 5. Specify the architecture to the needed depth

Cover only applicable areas:

- **Modules:** business capability, responsibility, public contract, and dependency direction. Keep business rules independent of transport/vendor details when that isolation earns its cost. Ports belong to their consumer; adapters translate external errors and formats at boundaries.
- **Directories:** make the dependency boundaries visible, but do not confuse folders with decoupling. A small project can stay flat. A growing project can group by capability before adding architectural layers.
- **State:** source of truth, write owner, transaction boundary, concurrency, idempotency, retry, ordering, consistency, retention, and migration. Every piece of mutable shared state needs an owner.
- **Runtime:** processes, external systems, synchronous/asynchronous paths, deployment, configuration, and resource limits.
- **Failure:** expected failures, propagation, timeout/retry policy, duplicate handling, recovery, compensation, and human intervention.
- **Security:** trust boundaries, least privilege, secret location, input validation, authorization, audit, and approval for high-impact actions.
- **Observability and tests:** signals tied to user/system outcomes, critical traces or logs, and the smallest test set that can falsify the design assumptions.

Use C4-style context/container/component views only when they clarify the answer. Use a sequence walkthrough for a critical interaction or failure. Do not require every diagram level.

### 6. Validate before delivery

Walk through at least the primary path and the highest-impact failure path. Check that:

- The recommendation traces to facts and drivers; assumptions are visible.
- The baseline was considered and each complexity addition is justified.
- No responsibility or mutable state has ambiguous ownership.
- External failures, duplicates, timeouts, and unauthorized actions are handled at the appropriate boundary.
- The design can be tested and operated by the actual team.
- Proposed file changes match the real repository and follow existing conventions.
- Verification is executable where possible: tests, a spike, load measurement, failure injection, or a migration rehearsal.
- Evolution triggers are observable conditions, not dates or guesses such as “when it gets big.”

If validation exposes a missing driver or unjustified component, revise the architecture rather than adding explanatory prose.

## Output shape

Match depth to risk and request. For a full design, use this order and omit irrelevant sections:

1. **Recommendation** — the decision and why, first.
2. **Facts, assumptions, and decision-changing unknowns** — concise.
3. **Minimal architecture** — modules/runtime and one useful interaction; include the baseline comparison.
4. **Data, failure, and security boundaries** — only consequential details.
5. **Tradeoffs and risks** — include what was rejected and why.
6. **Verification and evolution** — tests/measurements, rollout or migration if applicable, and review triggers.

For a review, lead with findings ordered by severity and cite concrete files, flows, or runtime evidence; distinguish confirmed defects from speculative improvements. For implementation, propose vertical, independently verifiable slices rather than scaffolding every layer first. Never generate a repository template unless requested.

## Stop conditions

Stop redesigning when the requirements are met and remaining choices are easily reversible. Do not add a second recommended architecture “for completeness,” preemptively scale unmeasured bottlenecks, or turn optional hardening into launch blockers without evidence.
