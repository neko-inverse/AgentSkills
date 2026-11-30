# Architecture Decision Guide

Use this reference to make tradeoffs explicit. It is a catalog of decision tests, not a checklist of components to add.

## 1. Turn quality attributes into scenarios

Do not accept “high performance,” “scalable,” “reliable,” or “easy to maintain” as sufficient requirements. For each important attribute, record:

- **Source/stimulus:** who or what causes the event.
- **Environment:** normal load, peak load, degraded dependency, deployment, or recovery.
- **Artifact:** the affected request, data, process, or team activity.
- **Response:** observable system behavior.
- **Measure:** threshold, percentile, duration, error budget, recovery target, or change cost.

Example:

> During the confirmed 100-request/second launch peak, an enrolled student submits a duplicate request after a client timeout. The enrollment remains unique, at least 99% of successful requests complete within 500 ms, and the client receives the original result when retrying with the same idempotency key.

If numbers are unavailable, state the needed behavior qualitatively and mark the threshold open. Do not invent an enterprise-grade target.

Prioritize scenarios by business damage and likelihood. A small internal tool may need only correctness and a backup; a payment path needs stronger consistency, audit, and recovery analysis.

## 2. Establish the baseline and complexity budget

Start with the simplest credible deployment and code organization:

- One process and one deployable.
- One primary transactional store.
- Direct function or module calls.
- Synchronous request/response for interactive operations.
- Deterministic code for deterministic rules.
- Existing platform capabilities before new infrastructure.

The baseline is not always the recommendation. Its purpose is to expose exactly why additional complexity is necessary.

For every addition, answer:

1. Which observed fact or explicit requirement demands it?
2. What simpler option was ruled out, and by what evidence?
3. What new state, failure mode, deployment duty, security surface, and cognitive load does it add?
4. What test or measurement demonstrates its value?
5. What condition would allow removal or require reconsideration?

“Best practice,” “future scale,” “clean code,” and “the team might need it” are not evidence.

## 3. Choose boundaries that earn their cost

### Capability modules

Useful when business rules, transactions, or change reasons form a coherent group. Give each module a small public contract and hide its data/details where useful.

Do not split solely into `models/`, `services/`, `utils/`, or one folder per entity. These can be valid local conventions, but they do not establish business boundaries. Avoid cycles and shared “common” modules that become a dumping ground.

### Domain/application/adapter separation

Consider when business rules are non-trivial, need fast isolated tests, have multiple entry points, or must survive changing infrastructure.

- Domain code expresses stable business rules without transport or vendor concerns.
- Application/use-case code orchestrates a business operation and owns the ports it needs.
- Adapters implement databases, HTTP, messaging, model providers, clocks, and file formats; translate external errors at this boundary.
- The composition root wires implementations.

Do not create this structure for a thin CRUD wrapper, one-off script, or trivial internal tool unless another driver justifies it. Do not create an interface for every class or mock every collaborator. A concrete dependency is acceptable when substitution and isolation provide no real benefit.

### Separate deployable services

Require drivers such as genuinely independent scaling, availability isolation, data ownership/regulation, incompatible runtime needs, or autonomous teams with independent delivery. A module boundary alone is not a reason for a network boundary.

Account for distributed transactions, partial failure, versioning, observability, local development, deployment coordination, and operational skill. Prefer a modular monolith when it meets the same drivers with less operational cost. Do not build a “monolith now” whose modules share tables and call each other arbitrarily, then claim later extraction will be easy.

### Plugins or an extension platform

Consider when extensions must be installed independently, developed by external parties, enabled per tenant, or isolated behind a stable host contract. Otherwise use ordinary modules and dependency inversion locally. A plugin system adds discovery, compatibility, lifecycle, security, and versioning obligations.

## 4. Choose communication and data mechanisms

### Asynchronous queue or stream

Consider for work that need not block the caller, bursty workloads, availability decoupling, or explicit event distribution. A queue is not automatically more reliable.

Specify:

- Delivery semantics actually provided; normally design for duplicates.
- Idempotency/deduplication key and result lookup.
- Ordering scope and behavior when ordering is violated.
- Retry limit, backoff, poison/dead-letter handling, and replay.
- Lag/age monitoring, backpressure, retention, and capacity.
- What the caller knows before enqueue is durable.

If a database state change and message publication must agree, consider a transactional outbox or equivalent atomic mechanism. Do not pretend two independent commits are atomic.

### Cache

Require measured or clearly predicted read pressure and an acceptable staleness policy. Define source of truth, key ownership, TTL/invalidation, stampede control, and behavior on cache failure. Do not cache to conceal an unexamined query or model problem.

### Separate read/write models (CQRS)

Consider when read and write workloads or representations genuinely differ and the added synchronization is acceptable. It does not require events, multiple databases, or a service split. Avoid for ordinary CRUD.

### Event sourcing

Consider only when the append-only history itself is a business requirement and the team can handle projections, schema evolution, replay, snapshots, privacy correction, and operational recovery. An audit log or outbox is not automatically event sourcing.

### Additional stores or search/index infrastructure

Require a workload the primary store demonstrably cannot serve well. Define ownership, synchronization, reconciliation, staleness, backup, and failure behavior. Avoid storing the same mutable truth in multiple places without a reconciliation design.

## 5. Make state and failure explicit

For each important state machine or record, answer:

- What is the authoritative representation and who may write it?
- Which transitions are legal, and how are invalid transitions rejected?
- What is atomic, and across which resources?
- How do concurrent writers interact: transaction, lock, compare-and-swap, or queue serialization?
- What happens on timeout, duplicate request, retry, restart, and partial completion?
- Which operations are idempotent and which require compensation or human repair?
- What is retained, archived, deleted, audited, or migrated?

Design failure handling at the same boundary that owns the state. Retries without idempotency can multiply side effects. A “successful” HTTP response is not proof that downstream work completed.

## 6. Compare options without fake precision

A useful option comparison contains:

| Option | Driver fit | Main cost/risk | Reversibility | Cheapest validation |
|---|---|---|---|---|
| Baseline | What it satisfies and where it breaks | Usually concentration or coupling | Usually high | Small prototype or direct walkthrough |
| Addition | Specific scenario it improves | New operations and failures | Varies | Spike, measurement, or failure test |

Avoid numeric scores with arbitrary weights. If a decision is close, prefer the reversible option or run the cheapest discriminating experiment. Record the actual uncertainty.

## 7. Verify the architecture

Choose tests proportional to the risk:

- Pure business-rule tests for consequential rules and transitions.
- Use-case/contract tests for orchestration and adapters.
- Concurrency and duplicate-request tests for shared state.
- Timeout, dependency outage, restart, replay, and recovery exercises for distributed or asynchronous paths.
- Load or resource measurement only for an identified bottleneck or scaling claim.
- Authorization and untrusted-input tests at trust boundaries.
- Migration rehearsal and rollback/roll-forward checks for data or deployment changes.

A diagram review cannot prove runtime behavior. State which claims remain unverified.

## 8. Define evolution triggers

Good triggers are observable and tied to a decision:

- “Split this workload only after measured resource contention persists after query and batching fixes, and independent scaling would remove it.”
- “Introduce a queue when the caller need not wait and delayed processing is explicitly acceptable, or when measured bursts exceed safe synchronous capacity.”
- “Extract a service after module ownership and data ownership are stable and independent delivery/scaling provides a measured benefit.”
- “Add a second datastore only after the primary store fails an agreed scenario under realistic data and query shape.”

Also define removal triggers for compensating mechanisms that exist only for a temporary platform, model, or migration limitation. Revisit important ADRs when the triggering facts change; mark superseded decisions rather than deleting history.
