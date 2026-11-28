---

description: "Task list for 003-delivery-container-and-settings implementation"
---

# Tasks: Capa Delivery REST, Composition Root (`container.py`) y Configuración Tipada (`BaseSettings`)

**Input**: Design documents from `/specs/003-delivery-container-and-settings/`
**Prerequisites**: `plan.md` (required), `spec.md` (required), `research.md`, `data-model.md`, `contracts/rest-delivery.md`, `quickstart.md`

**Tests**: Included per Constitution Principle VI (*Testing Pyramid & Zero-Regression Quality Gate*) and `quickstart.md`.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., `US1`, `US2`, `US3`)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Initialize config, interceptors, delivery REST packages, and dependency manifest

- [X] T001 Create package directories and `__init__.py` files with Apache 2.0 license headers in `src/infrastructure/config/__init__.py`, `src/infrastructure/config/interceptors/__init__.py`, `src/infrastructure/delivery/__init__.py`, `src/infrastructure/delivery/rest/__init__.py`, `src/infrastructure/delivery/rest/dtos/__init__.py`, `src/infrastructure/delivery/rest/controllers/__init__.py`, `tests/integration/__init__.py`, and `tests/integration/infrastructure/__init__.py`
- [X] T002 [P] Add `pydantic-settings>=2.0.0` to `requirements.txt`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Centralized typed settings and Composition Root required by REST delivery and application startup

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T003 Implement `Settings(BaseSettings)` (`app_name`, `app_version`, `app_port`, `log_level`, `nltk_auto_download=False`) in `src/infrastructure/config/settings.py` and export in `src/infrastructure/config/__init__.py`
- [X] T004 Implement single Composition Root (`Settings` → Adapters → Services → Use Cases + FastAPI `Depends` providers) in `src/infrastructure/container.py` (depends on T003)

**Checkpoint**: Foundation ready — user story implementation can now begin

---

## Phase 3: User Story 1 - Separación de Controladores REST y Esquemas de Transporte (Priority: P1) 🎯 MVP

**Goal**: Separar DTOs y controladores delgados bajo `src/infrastructure/delivery/rest/{dtos,controllers}/` manteniendo intactos `GET /hello` y `POST /generate-kb` y retirando `src/infrastructure/api/routes.py`.

**Independent Test**: Verificar mapeos DTO ↔ Dominio en `tests/unit/infrastructure/test_kb_dtos.py` y confirmar que los controladores solo delegan a casos de uso inyectados desde `container.py`.

### Tests for User Story 1

- [X] T005 [P] [US1] Create AAA unit tests for `PubTatorDocumentRequest.to_domain()`, `GenerateKbResponseDto.from_domain()`, and `HelloResponseDto.from_domain()` in `tests/unit/infrastructure/test_kb_dtos.py`

### Implementation for User Story 1

- [X] T006 [P] [US1] Create `HelloResponseDto` with `from_domain()` mapper in `src/infrastructure/delivery/rest/dtos/health_dtos.py`
- [X] T007 [P] [US1] Create `LocationDto`, `PubTatorObjectDto`, `PubTatorEventDto`, `PubTatorDocumentRequest`, `KbRelationDto`, `KbEventResponseDto`, `AlignedResponseDto`, `GenerateKbResponseDto`, and `UploadKbResponseDto` with explicit domain mappers in `src/infrastructure/delivery/rest/dtos/kb_dtos.py` and export in `src/infrastructure/delivery/rest/dtos/__init__.py`
- [X] T008 [P] [US1] Create thin `health_controller.py` (`GET /hello` using `Depends(get_hello_use_case)`) in `src/infrastructure/delivery/rest/controllers/health_controller.py`
- [X] T009 [P] [US1] Create thin `kb_controller.py` (`POST /generate-kb` + `[DEPRECATED]` storage routes using `Depends(...)` from `container.py`) in `src/infrastructure/delivery/rest/controllers/kb_controller.py` and export routers in `src/infrastructure/delivery/rest/controllers/__init__.py`
- [X] T010 [US1] Remove legacy `src/infrastructure/api/routes.py` and `src/infrastructure/api/` directory (depends on T008, T009)

**Checkpoint**: User Story 1 is complete and independently testable

---

## Phase 4: User Story 2 - Punto Único de Composición y Configuración Tipada (Priority: P2)

**Goal**: Validar el cableado del `container.py` y `Settings`, y refactorizar `main.py` para usar `lifespan` y `logging` estructurado sin descargas globales ni `print()`.

**Independent Test**: Verificar en `tests/unit/infrastructure/test_settings_and_container.py` los valores por defecto de `Settings`, sobrescritura por entorno y resolución de dependencias en `container.py`.

### Tests for User Story 2

- [X] T011 [P] [US2] Create AAA unit tests for `Settings` defaults/env overrides and `container.py` dependency resolution in `tests/unit/infrastructure/test_settings_and_container.py`

### Implementation for User Story 2

- [X] T012 [US2] Refactor `main.py` to use FastAPI `lifespan`, structured `logging.getLogger(__name__)`, zero import-time `nltk.download`, zero `print()`, and include `health_controller` + `kb_controller` routers (depends on T004, T010)

**Checkpoint**: User Stories 1 and 2 are complete

---

## Phase 5: User Story 3 - Manejo Transversal de Errores de Dominio y Recursos Preempaquetados (Priority: P3)

**Goal**: Registrar interceptores globales para traducir `InvalidDocumentError` (`400`), `TokenizationError` (`500`) y `DomainError` (`422`), mantener compatibilidad servicio-a-servicio y pre-descargar `punkt` y `punkt_tab` en `Dockerfile`.

**Independent Test**: Verificar el mapeo HTTP de excepciones en `tests/integration/infrastructure/test_rest_delivery.py` y confirmar `punkt punkt_tab` en `Dockerfile`.

### Tests for User Story 3

- [X] T013 [P] [US3] Create integration/unit tests for domain exception handlers (`InvalidDocumentError`->400, `TokenizationError`->500, `DomainError`->422) and REST controllers in `tests/integration/infrastructure/test_rest_delivery.py`

### Implementation for User Story 3

- [X] T014 [US3] Implement `register_exception_handlers(app)` and correlation ID middleware (whitelisting `/hello`, `/docs`, `/openapi.json`, `OPTIONS` and preserving internal `POST /generate-kb` calls) in `src/infrastructure/config/interceptors/exception_handlers.py` and export in `src/infrastructure/config/interceptors/__init__.py`
- [X] T015 [US3] Register `register_exception_handlers(app)` and correlation middleware in `main.py` (depends on T012, T014)
- [X] T016 [P] [US3] Update `Dockerfile` to pre-download both `punkt` and `punkt_tab` (`RUN python -m nltk.downloader punkt punkt_tab`)

**Checkpoint**: All user stories are complete

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Final validation checks and full test execution

- [X] T017 [P] Run `quickstart.md` checks: verify `src/infrastructure/api/routes.py` is removed, zero `print()` in `main.py` and `src/infrastructure/`, and `punkt punkt_tab` present in `Dockerfile`
- [X] T018 Run `python3 -m py_compile` across all modified/created files and execute `PYTHONPATH=. python3 -m unittest discover -s tests -v`

---

## Dependencies & Execution Order

- **Phase 1 (Setup)** → **Phase 2 (Foundational)** → **Phase 3 (US1)** → **Phase 4 (US2)** → **Phase 5 (US3)** → **Phase 6 (Polish)**
- Within **US1**: `T005`–`T009` can run in parallel before `T010`.
- Within **US3**: `T013`, `T014`, `T016` can run in parallel before `T015`.
