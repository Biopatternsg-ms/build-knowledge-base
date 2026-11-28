# Python Language & Coding Rules

This document defines the **mandatory Python language-level standards** for developing and maintaining Python microservices. Any developer or AI coding agent contributing Python code **must** adhere to these rules.

---

## 1. Type Safety & Annotations

- **Mandatory Type Hints**: Every function, method, parameter, return type, and class attribute must include explicit type annotations.
- **Modern Typing Syntax**: Prefer Python 3.10+ built-in generics and union syntax (`list[str]`, `dict[str, int]`, `str | None`) over legacy `typing.List`, `typing.Dict`, or `typing.Optional` when targeting Python 3.10+.
- **Avoid `Any`**: Do not use `Any` unless interfacing with genuinely untyped third-party payloads, and narrow types as early as possible at system boundaries.
- **Explicit Return Types**: Always annotate `-> None` on procedures and `__init__` methods.

---

## 2. Code Style & Naming Conventions (PEP 8)

- **Naming**:
  - Modules & packages: `snake_case` (e.g., `order_service.py`)
  - Functions, methods & variables: `snake_case` (e.g., `calculate_total`)
  - Classes, Exceptions & TypeAliases: `PascalCase` (e.g., `OrderNotFoundError`)
  - Constants: `UPPER_SNAKE_CASE` (e.g., `DEFAULT_TIMEOUT_SECONDS`)
  - Internal/private helpers: leading underscore (`_parse_payload`)
- **Import Ordering**: Group imports cleanly in three blocks separated by a blank line:
  1. Standard library (`os`, `logging`, `pathlib`, ...)
  2. Third-party libraries (`fastapi`, `pydantic`, `httpx`, ...)
  3. Local application imports (`src.domain...`, `src.application...`)
- **No Wildcard Imports**: Never use `from module import *`.
- **No Unused Code**: Remove unused imports, dead variables, commented-out code blocks, and unreferenced helper classes before committing.

---

## 3. Data Structures & Immutability

- **Structured Models Over Raw Dicts**: Represent domain entities, value objects, and DTOs with `@dataclass` or Pydantic `BaseModel` rather than passing untyped `dict` objects across layers.
- **Prefer Immutability**: Use `@dataclass(frozen=True)` or frozen Pydantic models for value objects and configuration objects to prevent accidental state mutation.
- **No Mutable Default Arguments**: Never use mutable objects (`[]`, `{}`, `set()`) as default parameter values. Use `None` or `dataclasses.field(default_factory=...)`.
  ```python
  # ❌ Bad
  def append_item(item: str, items: list[str] = []) -> list[str]: ...

  # ✅ Good
  def append_item(item: str, items: list[str] | None = None) -> list[str]:
      result = list(items) if items is not None else []
      result.append(item)
      return result
  ```

---

## 4. Functions, Control Flow & Readability

- **Single Responsibility**: Keep functions focused and concise. If a function exceeds ~40–50 lines or handles multiple levels of abstraction, decompose it into well-named helpers.
- **Guard Clauses / Early Returns**: Prefer early returns over deeply nested `if/else` blocks.
- **Explicit Over Implicit**: Avoid magic strings and magic numbers; extract them into named constants or `Enum` classes.
- **Docstrings**: Document public classes, interfaces/ports, and non-trivial methods clearly describing intent, parameters, return values, and raised exceptions. Avoid redundant comments that merely restate the code.

---

## 5. Error Handling & Exceptions

- **Specific Exceptions Only**: Never use bare `except:` clauses. Catch the most specific exception type possible.
- **No Silent Swallowing**: Never catch an exception with `pass` unless explicitly documented why ignoring it is safe.
- **Preserve Cause Chains**: When catching a low-level error and raising a domain or application exception, always chain the original cause using `raise DomainError(...) from exc`.
- **Fail Fast**: Validate invariants and preconditions at boundaries before executing core logic.

---

## 6. Logging & Observability

- **Use the Standard `logging` Module**: Define a module-level logger (`logger = logging.getLogger(__name__)`). Never use `print()` in production code.
- **Lazy Formatting**: Pass variables as positional `%s`/`%d` arguments (`logger.info("Processed %s", item_id)`) rather than eagerly formatted f-strings.
- **Prevent Log Injection (CWE-117)**: Never log raw user-controlled values (path/query parameters, headers, request body fields, uploaded filenames, or `request.url.path`) directly. Always strip CR/LF characters (`value.replace("\r", "").replace("\n", "")`, or via a dedicated `_sanitize_for_log(...)` helper) before passing external input to any `logger.*` call.
- **Appropriate Log Levels**:
  - `DEBUG`: Detailed diagnostic data useful during development.
  - `INFO`: Key lifecycle events and high-level operation summaries.
  - `WARNING`: Recoverable anomalies, fallbacks, or deprecated usage.
  - `ERROR` / `EXCEPTION`: Failures requiring attention (use `logger.exception(...)` or `exc_info=True` inside `except` blocks).
- **Never Log Secrets or Sensitive Data**: Do not log API keys, passwords, auth tokens, or raw credentials.

---

## 7. Resource Management, I/O & Concurrency

- **Context Managers**: Always use `with` / `async with` when handling files, HTTP clients, database connections, streams, or locks so resources are deterministically released.
- **Async vs. Sync Discipline**:
  - Do not execute blocking I/O (synchronous HTTP calls, blocking DB drivers, `time.sleep`) inside `async def` functions; either use async-native libraries or define synchronous `def` handlers so the framework offloads them to a thread pool.
- **Timeouts on External I/O**: Every outbound network/HTTP call must specify explicit connection and read timeouts.

---

## 8. Configuration & Security Hygiene

- **Centralized Configuration**: Load environment variables through a single typed configuration class (e.g., Pydantic `BaseSettings`) rather than scattering `os.environ.get(...)` across business logic.
- **No Hardcoded Secrets**: Never commit API keys, passwords, tokens, or production credentials into source files.
- **Safe Input Handling**: Avoid `eval()`, `exec()`, untrusted `pickle.loads()`, or string-concatenated queries/commands.

---

## 9. Testing Standards (`pytest`)

- **Arrange-Act-Assert (AAA)**: Structure every test cleanly into setup, execution, and assertion phases.
- **Deterministic & Isolated**: Unit tests must not depend on external network calls, wall-clock timing, random seeds, or execution order.
- **Descriptive Test Names**: Name tests to describe behavior and expected outcome (e.g., `test_calculate_total_raises_error_when_items_empty`).
- **Fixtures & Parametrization**: Use `@pytest.fixture` for shared setup and `@pytest.mark.parametrize` to cover edge cases without duplicating test code.

---

## 10. Licensing & Repository Hygiene

- **License Headers**: Preserve or include the repository's configured license header (e.g., Apache 2.0 from `.github/license-template.tmpl`) in all Python source and test files when required by the repository.
- **Deterministic Dependencies**: Keep `requirements.txt` / `pyproject.toml` clean—remove unused packages and pin compatible version ranges.
