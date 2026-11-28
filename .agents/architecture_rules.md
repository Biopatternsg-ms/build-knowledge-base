# Architecture & Design Rules

This document defines the **mandatory and non-negotiable architectural rules** for developing, extending, and maintaining microservices following **Hexagonal Architecture (Ports & Adapters)** and **Domain-Driven Design (DDD)**. Any AI coding agent or software engineer contributing to the codebase **must** adhere to these principles.

---

## 1. The Dependency Rule (Hexagonal / Clean Architecture)

Dependencies must point **strictly inward**:

```
Infrastructure (Delivery, Adapters, Config) ──▶ Application (Use Cases, Services) ──▶ Domain (Models, Ports, Exceptions)
```

### ✅ DO:
- Keep `src/domain/` completely free of framework, HTTP, database, or third-party SDK imports.
- Depend on abstractions (Domain Ports) rather than concrete infrastructure implementations.
- Map external payloads (HTTP DTOs, DB records, third-party API responses) into Domain Models at the infrastructure boundary.

### ❌ DO NOT:
- Never import FastAPI, SQLAlchemy, HTTP clients, or cloud SDKs inside `src/domain/` or `src/application/`.
- Never leak infrastructure DTOs or raw ORM/database documents into domain entities or application services.

---

## 2. Core Application Rule: Use Cases vs. Services

```
┌────────────────────────────────────────────────────────────────────────┐
│                          APPLICATION LAYER                             │
│                                                                        │
│   ┌────────────────────────────────────────────────────────────────┐   │
│   │ USE CASES (src/application/use_cases/)                         │   │
│   │                                                                │   │
│   │  • Pure High-Level Orchestrators (~50–100 LOC).                │   │
│   │  • Validate high-level inputs and preconditions.               │   │
│   │  • Call Services and Ports in a readable, sequential flow.     │   │
│   │  • ZERO complex business algorithms or parsing logic.          │   │
│   └───────────────────────────────┬────────────────────────────────┘   │
│                                   │ coordinates                        │
│                                   ▼                                    │
│   ┌────────────────────────────────────────────────────────────────┐   │
│   │ SERVICES (src/application/services/<context>/)                 │   │
│   │                                                                │   │
│   │  • Encapsulate complex domain and application logic.           │   │
│   │  • Organized strictly by bounded context subdirectories.       │   │
│   │  • Single Responsibility Principle (SRP): 1 class = 1 job.     │   │
│   │  • Isolated, deterministic, and easily unit-tested.            │   │
│   └────────────────────────────────────────────────────────────────┘   │
└────────────────────────────────────────────────────────────────────────┘
```

### ✅ DO:
- **Keep Use Cases thin**: A use case's `execute(...)` method should read like an executive summary of the business workflow.
- **Group Services by Bounded Context**: Place business logic inside a dedicated subdirectory under `src/application/services/<context>/`.
- **Enforce SRP**: Each service class should own a single, well-defined responsibility or strategy.
- **Inject Dependencies via Constructor**: Use cases and services must receive their collaborating services and ports via `__init__`, enabling trivial mocking in unit tests.

### ❌ DO NOT:
- **Never put complex logic in a Use Case**: No parsing algorithms, complex transformations, multi-stage branching logic, or direct I/O calls inside a use case implementation.
- **Never create flat, unstructured service folders**: Do not dump unrelated service files directly under `src/application/services/` without a context subdirectory.
- **Never put business logic in Controllers**: Delivery handlers (`src/infrastructure/delivery/`) must only deserialize request DTOs, invoke the use case, and serialize response DTOs.
- **Never put business logic in Ports or Adapters**: Driven adapters (`src/infrastructure/adapters/`) only handle I/O, retries/timeouts, and protocol translation.

---

## 3. Ports & Adapters Boundaries

- **Outbound Ports (`src/domain/ports/`)**: Define abstract contracts (`ABC` or `Protocol`) describing *what* the application needs from external systems (repositories, external APIs, message brokers, object storage, AI providers), never *how* it is implemented.
- **Outbound Adapters (`src/infrastructure/adapters/`)**: Implement domain ports for specific technologies. If multiple interchangeable providers exist for the same port, encapsulate selection behind a Factory.
- **Resilience & Fallbacks**: External calls must define timeouts and translate transport/SDK errors into explicit domain exceptions or safe fallback behaviors.

---

## 4. Inbound Cross-Cutting Concerns & Security

- **Centralized Interception**: Cross-cutting HTTP concerns (authentication, required headers such as user/tenant identifiers, correlation IDs, CORS, global exception-to-HTTP mapping) must be handled in middlewares or interceptors under `src/infrastructure/config/`.
- **No Duplicated Controller Checks**: Route handlers must **not** duplicate manual header or auth validation checks already enforced by middleware/interceptors.
- **Explicit Public Exemptions**: Public/operational routes (e.g., `/health`, `/docs`, `/openapi.json`, `OPTIONS` preflight) must be explicitly whitelisted in the interceptor configuration.

---

## 5. Dependency Injection (Single Composition Root)

- **Centralized Wiring**: All adapters, domain/application services, and use cases must be instantiated and wired in a single composition root (e.g., `src/infrastructure/container.py`).
- **Instantiation Order**:
  1. Load typed configuration/settings.
  2. Instantiate driven adapters (implementations of domain ports).
  3. Instantiate context services, injecting required ports.
  4. Instantiate use cases, injecting required services and ports.
  5. Expose clean getter/provider functions for the delivery layer.
- **No Hidden Singletons in Domain/Application**: Never instantiate concrete adapters or global clients inside use cases or services.

---

## 6. Testing Pyramid & Quality Gates

Every code change must maintain **zero regressions** across all test layers:

1. **Unit Tests — Services**: Every service under `src/application/services/<context>/` must have a dedicated unit test file under `tests/unit/application/services/<context>/test_<service_name>.py`.
2. **Unit Tests — Use Cases**: Verify orchestration flow, input validation, and error handling with mocked services/ports under `tests/unit/application/`.
3. **Unit Tests — Domain**: Test domain models, invariants, and value objects under `tests/unit/domain/`.
4. **Integration Tests — Infrastructure**: Test HTTP controllers, middlewares/interceptors, and adapter serialization/deserialization under `tests/integration/infrastructure/`.
5. **Pre-Commit Verification**: Run the full test suite (`PYTHONPATH=. pytest tests/ -v`) and ensure 100% pass rate before committing or merging.

---

## 7. Living Documentation & Zero Drift

Documentation must remain synchronized with the codebase at all times:

- **Modifying a Use Case**: Any change to contracts (DTOs/endpoints), orchestration steps, or business rules must be reflected in the corresponding documentation in the same commit or pull request.
- **Creating a Use Case**: Document the business objective, input/output contracts, execution flow, and error/fallback behavior, and register it in the service's documentation index.
- **Deprecations**: When retiring endpoints or legacy adapters, mark them explicitly as deprecated and update architecture/flow documentation immediately so code and docs never diverge.

---

## 8. Checklist: Creating or Modifying a Use Case

Follow this sequence whenever adding or updating a capability:

- [ ] **Step 1**: Define or update Domain models, ports, and exceptions under `src/domain/`.
- [ ] **Step 2**: Create or update context services under `src/application/services/<context>/` (following SRP) and export them in `__init__.py`.
- [ ] **Step 3**: Define or update the use case interface in `src/application/use_cases/<use_case>_use_case.py`.
- [ ] **Step 4**: Implement the thin orchestrator in `src/application/use_cases/impl/<use_case>_use_case_impl.py` (constructor-injected dependencies, sequential execution).
- [ ] **Step 5**: Implement or update outbound adapters under `src/infrastructure/adapters/`.
- [ ] **Step 6**: Wire adapters, services, and the use case in the composition root (`src/infrastructure/container.py`).
- [ ] **Step 7**: Create or update REST controllers and DTOs under `src/infrastructure/delivery/rest/` and register the router in the application entrypoint.
- [ ] **Step 8**: Write unit tests (domain, services, use cases) and integration tests (delivery, interceptors) and verify the full suite passes.
- [ ] **Step 9**: Update relevant documentation to reflect the new or modified capability.
