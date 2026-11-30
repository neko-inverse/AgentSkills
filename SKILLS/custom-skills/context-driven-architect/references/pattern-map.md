# Classic Architecture Principles and Pattern Map

Use this when the user names a familiar architecture, when comparing common styles, or when the internal structure is non-trivial. These ideas operate at different levels and can be composed. Do not present them as mutually exclusive architecture packages, and do not select one by popularity.

## 1. Classify before comparing

| Level | Examples | Main question |
|---|---|---|
| Design principles | Separation of concerns, high cohesion/low coupling, DIP, IoC | What should depend on what, and why? |
| Application organization | Layered, hexagonal, onion, clean, vertical slice, DDD tactical patterns | How is one application/module organized? |
| UI organization | MVC, MVP, MVVM | How are presentation state and interaction separated? |
| Runtime/integration | Pipes and filters, event-driven, web-queue-worker, broker | How do executing parts communicate? |
| Deployment/decomposition | Monolith, modular monolith, microservices, SOA | What is deployed and owned independently? |
| Data patterns | Repository, Unit of Work, CQRS, event sourcing | How are state, reads/writes, and history represented? |

A valid design might be a **modular monolith**, divided into **business capabilities**, with **vertical slices** for simple features, **ports and adapters** around one volatile external integration, and **dependency injection** at its composition root. That is not a contradictory mixture.

Do not use a pattern name as a substitute for specifying the actual boundaries, dependency rules, state ownership, and tradeoffs.

## 2. Cross-cutting design principles

### Separation of concerns; high cohesion and low coupling

Group behavior that changes for the same reason and expose a small contract. Judge coupling by the impact of changes and hidden assumptions, not by file count or import count alone. A large cohesive module can be healthier than many tiny, tightly coupled modules.

### KISS and YAGNI

Prefer the simplest design that handles confirmed requirements. Do not implement hypothetical scale, substitution, or extension points. This does not justify ignoring known correctness, security, or recovery requirements.

### DRY

Avoid duplicate representations of the same business rule or authoritative knowledge. Do not merge merely similar code that evolves for different reasons; premature shared abstractions can increase coupling.

### Dependency Inversion Principle (DIP)

High-level policy should not depend on low-level implementation details; both depend on abstractions, and details depend on those abstractions. At an architectural boundary, the abstraction should be owned by the consumer/high-level policy so the source dependency points toward it.

DIP concerns **source-code dependency direction**, not the direction of runtime control. Runtime control can cross a boundary in the opposite direction through polymorphism or another mechanism.

Use it where changing a detail should not force a policy change, or where policy must be tested in isolation. Do not infer “every concrete class needs an interface.” Stable local helpers and thin CRUD paths may remain concrete.

### Inversion of Control (IoC) and Dependency Injection (DI)

IoC moves some control—such as object assembly or callback invocation—to an external framework/composition mechanism. DI supplies a required collaborator from outside, commonly through a constructor. A DI container is optional.

DI is not synonymous with DIP: injecting a concrete implementation does not by itself invert a source dependency toward a consumer-owned abstraction. Prefer explicit composition; avoid hidden global service lookup unless its tradeoff is deliberate.

### Other SOLID principles

Treat SRP, OCP, LSP, and ISP as local design diagnostics, not a mandatory five-step architecture process. Use them when responsibilities, substitution contracts, extension points, or oversized consumer interfaces are actual problems. Do not create speculative class hierarchies to satisfy them.

## 3. Application and module organization

### Traditional layered / N-layer architecture

Separate presentation, application/business logic, domain where present, and persistence/infrastructure. Traditional dependencies often point downward; relaxed layers may permit bypasses. **Logical layers are not physical tiers**: three layers can run in one process, while N-tier usually implies deployment separation.

Useful when responsibilities are well understood, the existing system already uses layers, and the boundaries can be enforced. Costs include business changes crossing many layers, logic leakage, transitive coupling to persistence, and excessive pass-through code. Do not assume layers alone protect business rules.

### Hexagonal architecture / Ports and Adapters

Put the application inside and external actors/technology outside. A driving adapter (HTTP, UI, test, CLI) calls an application port; the application calls a driven port implemented by a driven adapter (database, external API, device). Translate external formats/errors at adapters.

The original pattern does **not** require six ports, fixed internal layers, or a particular directory tree. Its central test is whether the application can be driven and tested independently of UI, database, and runtime devices.

Useful with multiple entry points, replaceable external technology, or a real need for headless/isolated tests. Costs are extra contracts and translation. Do not wrap every dependency in a port just to draw a hexagon.

### Onion architecture

Arrange concentric rings around an independent domain model; coupling points toward the center. Inner layers define behavior contracts and outer layers implement them; infrastructure, UI, and tests sit outside.

Useful for long-lived applications with complex behavior where protecting the domain model justifies the structure. Costs include interface/mapping ceremony and navigation overhead. It is not appropriate merely because a project uses a database or wants to look enterprise-grade.

### Clean Architecture

Organize policy into entities and application-specific use cases, with interface adapters and external frameworks/drivers outside. Source dependencies point inward; data crossing a boundary should not smuggle outer formats inward.

The familiar four circles are schematic, not a mandatory four-project scaffold. Useful when business rules and use cases need independence from frameworks and external agencies. Costs include mapping, DTOs, interfaces, and indirection. Apply the dependency rule to meaningful boundaries, not every function call.

### Relationship among hexagonal, onion, and clean

They overlap but are not identical vocabularies:

- Hexagonal emphasizes inside/outside interactions through driving and driven ports/adapters; it does not prescribe internal rings.
- Onion emphasizes concentric coupling toward an independent domain model.
- Clean emphasizes entities/use cases and a general inward dependency rule across schematic rings.

Choose the smallest shared idea needed—often “keep this business policy independent of that external detail”—instead of implementing all three names.

### Domain-Driven Design (DDD)

DDD is a modeling and boundary-discovery approach, not a folder layout. Use a shared domain language and distinguish strategic design from tactical implementation.

- **Bounded contexts:** separate models where meanings, rules, or ownership differ; define translations and relationships explicitly. A bounded context does not automatically equal a microservice.
- **Aggregates:** define a consistency boundary for invariants and transactions; do not make one giant aggregate per entity graph.
- **Entities/value objects/domain services:** use where they clarify identity, semantics, and rules.
- **Anti-corruption layer:** translate an external model to protect the local model when the integration risk warrants it.

Use deeper DDD modeling where business complexity is the hard part. For simple CRUD or supporting/generic capabilities, use simpler modeling. Do not force one enterprise-wide canonical model.

### Vertical Slice Architecture

Organize around a feature/request/use case from entry to persistence, minimizing coupling between slices while allowing cohesive coupling within one slice. Each slice can choose the simplest implementation appropriate to its needs.

Useful when features vary significantly and horizontal shared layers create unintended coupling or pass-through abstractions. It can coexist with domain isolation at consequential boundaries. Watch for duplicated business rules and inconsistent cross-cutting behavior; extract shared policy only when it is genuinely the same knowledge. Vertical slicing does not require full CQRS, MediatR, or separate databases.

### Package by capability versus package by layer

These are axes, not enemies. A growing system can use business capabilities at the top level and different local structures inside each capability. A small system can stay flat. Do not scatter one feature across global `controllers/services/repositories` folders solely to satisfy a layer diagram, and do not assume capability folders prevent cross-module calls without enforced contracts.

## 4. UI and interaction patterns

### MVC, MVP, and MVVM

- **MVC:** separates model, view, and controller responsibilities; exact controller/view flow varies by framework.
- **MVP:** a presenter typically mediates view/model interaction, often making presentation logic easier to test.
- **MVVM:** a view-model exposes presentation state/commands, commonly with data binding.

These are primarily UI/presentation patterns, not complete system architectures. “Model” has framework-specific meanings and does not automatically mean a rich domain model. Use the host framework's idiom unless a demonstrated problem justifies deviation.

## 5. Runtime, integration, and deployment styles

### Monolith and modular monolith

A monolith is one deployable unit, not necessarily one tangled codebase. A modular monolith gives capabilities explicit contracts and state ownership within that deployment. Enforce boundaries through code structure, review, tests, or import/dependency rules proportionate to the risk.

Prefer it when one deployment meets scale, availability, team, and delivery needs. Do not treat “monolith first” as permission for arbitrary shared tables and cross-module calls.

### Microservices and SOA

Microservices make capabilities independently deployable with clear ownership, commonly including data ownership. SOA is a broader service-oriented integration tradition; do not treat the labels as precise size measurements.

Use only for demonstrated independent scaling, availability, ownership, regulatory, runtime, or delivery needs. Account for network failures, distributed consistency, contracts, observability, deployment, and organizational maturity. Never split only by entity or technical layer.

### Event-driven architecture

Producers emit facts/notifications and consumers react asynchronously through a broker or event channel. Useful for decoupled reactions, bursts, streams, and independent processing. Specify delivery, duplicates, ordering, lag, replay, retention, and consistency.

An event notification is not automatically a durable audit log. Event-driven communication is not event sourcing.

### Web-queue-worker and background jobs

A web/front end accepts work and a worker processes it asynchronously. Useful for long-running, resource-intensive, bursty, or retryable work where the caller need not wait. Define job state, result lookup, idempotency, backpressure, and poison-job handling. Keep synchronous flows when immediate confirmed results are required.

### Pipes and filters / batch or stream pipelines

Compose staged transformations with explicit inputs/outputs. Useful for compilers, media, ETL, and data processing where stages are genuinely separable. Define backpressure, failure/replay, resource use, and intermediate state. Do not force interactive business transactions into a pipeline metaphor.

### Microkernel / plugin architecture

Keep a small stable host core and place variable capabilities behind extension contracts. Useful for independently installed extensions, external developers, or tenant-specific optional capabilities. Specify discovery, lifecycle, compatibility, isolation, and security. Otherwise ordinary modules are cheaper.

## 6. Data and persistence patterns

### Repository and Unit of Work

A repository provides a domain-appropriate persistence contract; Unit of Work coordinates a business transaction/change set. They can isolate persistence when that earns its cost, but an ORM/session may already provide enough abstraction. Avoid generic CRUD repositories over an ORM plus another service layer when they only forward calls.

### CQRS (Command Query Responsibility Segregation)

Use different models for updates and reads when one model serves both poorly or their workloads differ materially. CQRS can exist within one process and one database; it does not require events, event sourcing, separate services, or separate stores.

Specify synchronization and staleness when models/stores differ. Avoid it for ordinary CRUD because it adds risky complexity.

### Event sourcing

Represent state through an append-only sequence of domain events and derive current state/projections. Use when the event history is itself a business requirement and the team can handle evolution, replay, projections, snapshots, privacy correction, and recovery. It is not required merely because the system emits events or needs an audit log.

### Reporting/read replicas and search projections

Use specialized read infrastructure for a demonstrated query or scale need. Define the authoritative source, synchronization, staleness, reconciliation, and failure behavior. A reporting database or search index can solve a local read problem without adopting full CQRS.

## 7. Selection and composition procedure

1. Identify the level of the decision: principle, application structure, UI, runtime, deployment, or data.
2. Write the plain baseline at that level and the driver that might justify a named pattern.
3. Choose only the relevant subset; define its exact scope (whole system, one module, one feature, one integration, or one read path).
4. State dependency direction, contract/data translation, state ownership, and failure behavior explicitly.
5. Reject unnecessary companion patterns: hexagonal does not imply DDD; DDD does not imply microservices; vertical slices do not imply CQRS; CQRS does not imply event sourcing; DI does not prove DIP.
6. Verify the claimed benefit with tests, dependency checks, a spike, or measurement. Enforce boundaries that matter; diagrams alone do not enforce them.
7. Record the chosen vocabulary and deviations so the team does not mix incompatible interpretations of “layer,” “model,” “service,” “event,” or “port.”

If the user explicitly requests a named pattern, honor it as a constraint but still identify where its textbook form does not fit; offer the smallest faithful version rather than silently replacing it with a generic three-layer template.

## Primary references

- Alistair Cockburn, [Hexagonal Architecture / Ports and Adapters](https://alistair.cockburn.us/hexagonal-architecture)
- Jeffrey Palermo, [The Onion Architecture](https://jeffreypalermo.com/2008/07/the-onion-architecture-part-1/)
- Robert C. Martin, [The Clean Architecture](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)
- Martin Fowler, [Dependency Injection and IoC](https://martinfowler.com/articles/injection.html), [Bounded Context](https://martinfowler.com/bliki/BoundedContext.html), [CQRS](https://martinfowler.com/bliki/CQRS.html), and [Monolith First](https://martinfowler.com/bliki/MonolithFirst.html)
- Jimmy Bogard, [Vertical Slice Architecture](https://www.jimmybogard.com/vertical-slice-architecture/)
- Microsoft Azure Architecture Center, [Architecture styles](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/)
