<!--
Sync Impact Report
- Version change: 1.0.0 → 1.1.0 (MINOR: expanded security/observability guidance in Principle V)
- Modified principles:
  - V. Explicit Error Handling, Observability & Safe I/O (added mandatory Log Injection CWE-117 sanitization and lazy %s log formatting rules)
- Added sections: None
- Removed sections: None
- Follow-up TODOs: None
-->

# Python Microservice Constitution

## Core Principles

### I. Hexagonal & Clean Architecture Boundaries (NON-NEGOTIABLE)

All source code MUST enforce Hexagonal Architecture (Ports & Adapters) and Domain-Driven Design
(DDD) with dependencies pointing strictly inward:
`Infrastructure → Application → Domain`.

- `src/domain/` MUST have zero dependencies on web frameworks, database drivers, HTTP clients,
  or cloud SDKs.
- Outbound contracts MUST be defined as abstract interfaces (`ABC` or `Protocol`) in
  `src/domain/ports/`.
- Concrete I/O implementations MUST live in `src/infrastructure/adapters/` and MUST only handle
  transport, retries/timeouts, and protocol translation.
- External payloads (HTTP DTOs, database records, third-party API responses) MUST be mapped to
  and from domain models at the infrastructure boundary and MUST NOT leak into domain or
  application logic.

**Rationale**: Strict inward dependency boundaries keep business logic portable, isolated from
framework churn, and testable without external infrastructure.

### II. Thin Use Cases & Bounded-Context Services (NON-NEGOTIABLE)

The application layer MUST strictly separate high-level orchestration from domain algorithms:

- **Use Cases (`src/application/use_cases/`)** MUST act strictly as thin orchestrators
  (~50–100 LOC) that validate high-level preconditions and invoke collaborating services and ports
  in a readable, sequential flow. Complex parsing, transformations, or multi-stage branching logic
  MUST NOT live inside use case implementations.
- **Context Services (`src/application/services/<context>/`)** MUST encapsulate complex domain
  and application logic, grouped strictly by bounded-context subdirectories (never as flat,
  unstructured files directly under `src/application/services/`).
- Every service class MUST adhere to the Single Responsibility Principle (1 class = 1 job).
- Use cases and services MUST receive all dependencies via constructor injection (`__init__`).
- Controllers (`src/infrastructure/delivery/`) MUST NOT contain business logic; they MUST only
  deserialize request DTOs, invoke the use case, and serialize response DTOs.

**Rationale**: Thin orchestrators paired with single-responsibility context services prevent
monolithic classes and make every business rule independently testable.

### III. Single Composition Root & Centralized Cross-Cutting Concerns

Dependency wiring and inbound cross-cutting policies MUST be centralized:

- All adapters, context services, and use cases MUST be instantiated and wired in a single
  composition root (`src/infrastructure/container.py`) following the order:
  Settings → Driven Adapters → Context Services → Use Cases → Delivery Providers.
- Domain and application modules MUST NOT instantiate concrete adapters or hidden global
  singletons.
- Inbound cross-cutting HTTP concerns (authentication, mandatory context headers, correlation
  IDs, CORS, and global exception-to-HTTP mapping) MUST be enforced via middlewares or
  interceptors under `src/infrastructure/config/interceptors/`.
- Controllers MUST NOT duplicate header or authentication validation already enforced by
  interceptors. Public/operational routes (e.g., `/health`, `/docs`, `/openapi.json`, `OPTIONS`)
  MUST be explicitly whitelisted in interceptor configuration.

**Rationale**: Centralizing wiring and request interception eliminates duplicated boilerplate
and ensures uniform security enforcement across all endpoints.

### IV. Python Type Safety, Immutability & Language Hygiene (NON-NEGOTIABLE)

All Python code MUST adhere to strict static typing and PEP 8 standards as detailed in
`.agents/python_rules.md`:

- Every function, method, parameter, return type (including `-> None`), and class attribute MUST
  include explicit type annotations. Python 3.10+ built-in generics and union syntax
  (`list[str]`, `dict[str, int]`, `str | None`) SHOULD be preferred over legacy `typing` aliases.
- `Any` MUST NOT be used unless interfacing with genuinely untyped external payloads, and types
  MUST be narrowed immediately at system boundaries.
- Structured models (`@dataclass` or Pydantic `BaseModel`) MUST be used instead of untyped
  `dict` objects across layers. Value objects and configuration models SHOULD be immutable
  (`frozen=True`).
- Mutable default arguments (`[]`, `{}`, `set()`), wildcard imports (`from x import *`), and
  dead/unused code MUST NOT be committed.
- Functions SHOULD stay focused (~40–50 lines max), use guard clauses / early returns over deep
  nesting, replace magic literals with named constants or `Enum` types, and follow standard PEP 8
  naming (`snake_case`, `PascalCase`, `UPPER_SNAKE_CASE`) and 3-block import ordering (stdlib,
  third-party, local).

**Rationale**: Strict typing, immutability, and consistent style catch defects before runtime
and reduce cognitive load for both humans and autonomous agents.

### V. Explicit Error Handling, Observability & Safe I/O

Runtime reliability, debuggability, and resource safety MUST be built into every boundary:

- Bare `except:` clauses and silent exception swallowing (`except ...: pass`) are FORBIDDEN.
  Exceptions translated across boundaries MUST preserve the original cause via
  `raise DomainError(...) from exc`.
- Production code MUST use Python's standard `logging` module with module-level loggers
  (`logging.getLogger(__name__)`), lazy `%s`/`%d` formatting, and MUST NOT use `print()`.
  Secrets, credentials, API keys, and raw tokens MUST NEVER be logged.
- **Log Injection Prevention (CWE-117)**: User-controlled or external inputs (path/query
  parameters, headers, request payload fields, uploaded filenames, or request paths) MUST be
  sanitized by stripping CR/LF characters (`.replace("\r", "").replace("\n", "")`) before being
  passed to any `logger.*` call.
- Files, connections, streams, and locks MUST be managed via context managers (`with` /
  `async with`).
- Blocking I/O MUST NOT run inside `async def` handlers; either use async-native clients or
  define synchronous `def` handlers for thread-pool offloading.
- Every outbound network/HTTP call MUST configure explicit connection and read timeouts and
  provide explicit domain error translation or safe fallback behavior.
- Configuration MUST be loaded through a centralized typed settings class (e.g., Pydantic
  `BaseSettings`), never via scattered `os.environ.get(...)` calls in domain or application code.

**Rationale**: Predictable error propagation, structured logging, bounded I/O, and typed
configuration prevent silent failures and production hangs.

### VI. Testing Pyramid & Zero-Regression Quality Gate (NON-NEGOTIABLE)

Every code change MUST pass automated verification with zero regressions:

- **Domain Unit Tests** (`tests/unit/domain/`) MUST validate models, invariants, and value
  objects.
- **Service Unit Tests** (`tests/unit/application/services/<context>/test_<service>.py`) MUST
  test each bounded-context service in isolation.
- **Use Case Unit Tests** (`tests/unit/application/`) MUST verify orchestration, validation, and
  error handling using mocked services and ports.
- **Integration Tests** (`tests/integration/infrastructure/`) MUST verify HTTP controllers,
  middlewares/interceptors, and adapter serialization/deserialization.
- Unit tests MUST follow the Arrange-Act-Assert (AAA) pattern, be deterministic and isolated
  (zero external network calls or order dependencies), and use `pytest` fixtures/parametrization.
- The full test suite (`PYTHONPATH=. pytest tests/ -v`) MUST pass 100% before committing or
  merging.

**Rationale**: Layered, deterministic tests guarantee architectural boundaries hold and prevent
regressions across rapid iterations.

## Technical Constraints & Security Standards

- **Reference Blueprint**: Services MUST follow the standard directory layout (`src/domain/`,
  `src/application/`, `src/infrastructure/`, `tests/`) documented in `.agents/ARCHITECTURE.md`.
- **Secret & Input Hygiene**: Hardcoded credentials, API keys, and tokens are FORBIDDEN in source
  control. Dynamic code execution (`eval()`, `exec()`), untrusted deserialization
  (`pickle.loads()`), and string-concatenated queries/commands are FORBIDDEN.
- **Dependency Hygiene**: Dependency manifests (`requirements.txt` / `pyproject.toml`) MUST be
  kept clean of unused packages with explicit compatible version ranges.
- **License Headers**: All Python source and test files MUST preserve or include the repository's
  configured license header (e.g., Apache 2.0 via `.github/license-template.tmpl`) when required.

## Development Workflow & Living Documentation

Every new or modified capability MUST follow this standard workflow:

1. Define or update domain models, ports, and exceptions under `src/domain/`.
2. Create or update bounded-context services under `src/application/services/<context>/` and
   export them in `__init__.py`.
3. Define or update the use case interface (`src/application/use_cases/<name>_use_case.py`) and
   thin orchestrator (`src/application/use_cases/impl/<name>_use_case_impl.py`).
4. Implement or update outbound adapters under `src/infrastructure/adapters/` (using a Factory
   when multiple providers share a port).
5. Wire all dependencies in `src/infrastructure/container.py`.
6. Create or update delivery controllers and DTOs under `src/infrastructure/delivery/rest/` and
   register routes in the application entrypoint.
7. Add or update unit and integration tests and verify 100% pass rate.
8. **Zero-Drift Documentation**: Update relevant use case, API, and architecture documentation in
   the same commit or pull request. Retired endpoints or legacy adapters MUST be explicitly marked
   deprecated and reflected in documentation immediately.

## Governance

- This constitution supersedes all ad-hoc practices and style preferences across the repository.
- All pull requests, code reviews, and autonomous agent plans MUST verify compliance with Core
  Principles I–VI before merge or implementation sign-off. Any justified exception or added
  complexity MUST be explicitly documented in the corresponding feature plan.
- **Runtime Guidance Files**: Engineers and AI agents MUST consult `.agents/ARCHITECTURE.md`,
  `.agents/architecture_rules.md`, and `.agents/python_rules.md` for detailed rules, examples,
  and checklists.
- **Amendment Policy**: Amendments to this constitution require a documented rationale, explicit
  review/approval, and semantic version increment:
  - `MAJOR`: Backward-incompatible principle removals or redefinitions.
  - `MINOR`: New principles/sections added or materially expanded governance guidance.
  - `PATCH`: Clarifications, wording improvements, or non-semantic refinements.

**Version**: 1.1.0 | **Ratified**: 2026-11-28 | **Last Amended**: 2026-11-28
