# Architecture & Technical Blueprint for AI Agents

This document provides a generic architectural reference for microservices structured with **Hexagonal Architecture (Ports & Adapters)** and **Domain-Driven Design (DDD)**. It is intended for both software engineers and autonomous AI agents.

---

## 1. Architectural Layers

```
Layer: Delivery (src/infrastructure/delivery/)
  │   - Inbound Controllers / Routers (REST, gRPC, Consumers)
  │   - Request/Response DTOs (Serialization & Schema Validation)
  │   - Middlewares / Interceptors (Auth, Headers, Error Mapping)
  ▼
Layer: Application (src/application/)
  │   - Use Case Interfaces & Thin Orchestrators (use_cases/)
  │   - Bounded-Context Domain Services (services/<context>/)
  ▼
Layer: Domain (src/domain/)
  │   - Entities, Value Objects, Aggregates & Enums (models/)
  │   - Driven (Outbound) Ports / Abstract Contracts (ports/)
  │   - Domain Exceptions (exceptions/)
  ▲
  │ implements
Layer: Infrastructure Adapters (src/infrastructure/adapters/)
      - Outbound implementations (HTTP clients, Databases, Storage, Brokers, External APIs)
      - Composition Root / Dependency Injection (src/infrastructure/container.py)
      - Typed Configuration / Settings (src/infrastructure/config/settings.py)
```

> **Dependency Direction:** Inner layers (`domain`) never depend on outer layers (`application`, `infrastructure`). Outer layers depend inward via interfaces (Dependency Inversion Principle).

---

## 2. Standard Directory Layout

```
src/
├── domain/                          # 1. CORE DOMAIN (Zero external/framework dependencies)
│   ├── models/                      # Entities, value objects, aggregates, enums
│   ├── ports/                       # Abstract outbound contracts (ABC / Protocol)
│   └── exceptions/                  # Domain-specific business exceptions
│
├── application/                     # 2. APPLICATION LAYER (Orchestration & business workflows)
│   ├── use_cases/                   # Use case interfaces and thin orchestrator implementations
│   │   ├── <feature>_use_case.py
│   │   └── impl/
│   │       └── <feature>_use_case_impl.py
│   └── services/                    # Specialized services grouped by bounded context
│       └── <context>/
│           ├── __init__.py
│           └── <strategy>_service.py
│
└── infrastructure/                  # 3. INFRASTRUCTURE LAYER (Frameworks, I/O & wiring)
    ├── adapters/                    # Concrete implementations of domain ports
    │   └── <integration>/
    ├── config/                      # Settings, logging, middlewares, interceptors
    │   ├── settings.py
    │   └── interceptors/
    ├── delivery/                    # Inbound delivery mechanisms
    │   └── rest/
    │       ├── controllers/         # Thin HTTP route handlers
    │       └── dtos/                # Inbound/outbound Pydantic schemas
    └── container.py                 # Single Composition Root (Dependency Injection)

tests/
├── unit/
│   ├── domain/
│   └── application/
│       └── services/<context>/
└── integration/
    └── infrastructure/
```

---

## 3. Layer Responsibilities

### Domain Layer (`src/domain/`)
- Defines the core business vocabulary: entities, value objects, enums, and domain invariants.
- Declares **Ports** (abstract interfaces) for any external capability required by the application (persistence, external microservices, object storage, messaging, third-party APIs).
- Defines explicit **Domain Exceptions** representing business rule violations.

### Application Layer (`src/application/`)
- **Use Cases (`use_cases/`)**: Act strictly as thin orchestrators (~50–100 LOC). They validate high-level inputs and coordinate domain services and ports in a clear sequence.
- **Services (`services/<context>/`)**: Encapsulate focused algorithms, multi-step transformations, and domain rules following the Single Responsibility Principle (SRP).

### Infrastructure Layer (`src/infrastructure/`)
- **Delivery (`delivery/`)**: Translates external transport protocols (e.g., HTTP/JSON via FastAPI) into use case calls and maps domain results/exceptions back into transport responses.
- **Adapters (`adapters/`)**: Implement domain ports using concrete libraries/protocols (HTTP clients, database drivers, object storage SDKs, etc.) and translate external schemas into domain models.
- **Configuration & Interceptors (`config/`)**: Centralizes typed settings and cross-cutting request middlewares (header validation, authentication, request tracing, CORS).
- **Composition Root (`container.py`)**: Wires concrete adapters, services, and use cases in one place so no other layer instantiates concrete dependencies.

---

## 4. Inbound Request Lifecycle & Interception Pattern

```
Incoming Request
  │
  ▼
Middleware / Interceptor (src/infrastructure/config/interceptors/)
  │  • Validates required security/context headers (skips whitelisted public routes)
  │  • Attaches sanitized context (e.g., user/tenant/correlation ID) to request state
  ▼
Controller (src/infrastructure/delivery/rest/controllers/)
  │  • Deserializes & validates request DTO
  │  • Resolves Use Case from Composition Root (container.py)
  │  • Invokes use_case.execute(...)
  ▼
Use Case Orchestrator -> Context Services -> Outbound Ports (Adapters)
  │
  ▼
Controller serializes Domain result -> Response DTO (HTTP 2xx / mapped error)
```

---

## 5. How to Extend a Service

### Adding a New Use Case
1. Define or update domain models, ports, and exceptions in `src/domain/`.
2. Create a bounded-context folder `src/application/services/<new_context>/` and implement focused SRP services.
3. Define the use case interface (`src/application/use_cases/<name>_use_case.py`) and thin orchestrator (`src/application/use_cases/impl/<name>_use_case_impl.py`).
4. Wire dependencies in `src/infrastructure/container.py`.
5. Add DTOs and controller routes under `src/infrastructure/delivery/rest/` and register the router in the entrypoint.
6. Add unit and integration tests under `tests/`.

### Adding a New Service into an Existing Context
1. Add the service class under `src/application/services/<context>/` (one clear responsibility).
2. Export it in `src/application/services/<context>/__init__.py`.
3. Wire it into `src/infrastructure/container.py` and inject it into the orchestrating use case.
4. Add dedicated unit tests under `tests/unit/application/services/<context>/`.

### Adding a New Outbound Adapter / Provider
1. Implement the corresponding domain port from `src/domain/ports/` inside `src/infrastructure/adapters/<integration>/`.
2. If multiple providers implement the same port, register the new adapter in its corresponding Factory.
3. Add required environment variables to `src/infrastructure/config/settings.py`.
4. Wire the adapter in `src/infrastructure/container.py`.
