---

description: "Task list for 001-hexagonal-domain-layer implementation"
---

# Tasks: Capa de Dominio Pura y Estructura Hexagonal

**Input**: Design documents from `/specs/001-hexagonal-domain-layer/`
**Prerequisites**: `plan.md` (required), `spec.md` (required), `research.md`, `data-model.md`, `contracts/domain-ports.md`, `quickstart.md`

**Tests**: Included per Constitution Principle VI (*Testing Pyramid & Zero-Regression Quality Gate*) and `quickstart.md` validation scenarios.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., `US1`, `US2`, `US3`)
- Include exact file paths in descriptions

## Path Conventions

- Single project layout: `src/`, `tests/` at repository root

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Initialize hexagonal domain package structure and test directories

- [X] T001 Create domain package directories and `__init__.py` files with Apache 2.0 license headers in `src/domain/__init__.py`, `src/domain/models/__init__.py`, `src/domain/ports/__init__.py`, `src/domain/exceptions/__init__.py`, and `tests/unit/domain/__init__.py`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Verify baseline test execution before beginning domain implementation

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T002 Verify baseline test suite execution (`PYTHONPATH=. pytest tests/ -v`) and ensure `pytest` is available in the active environment

**Checkpoint**: Foundation ready — user story implementation can now begin

---

## Phase 3: User Story 1 - Entidades de Dominio Inmutables e Independientes (Priority: P1) 🎯 MVP

**Goal**: Establecer todas las entidades y objetos de valor del dominio como modelos inmutables (`@dataclass(frozen=True)` y `Enum`) completamente desacoplados de frameworks externos.

**Independent Test**: Instanciar todas las entidades en `tests/unit/domain/`, verificar que lanzar una mutación falla (`FrozenInstanceError`), confirmar colecciones inmutables (`tuple`) y comprobar que `src/domain/models/` no importa `pydantic`, `fastapi`, `nltk` ni `minio`.

### Tests for User Story 1

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T003 [P] [US1] Create AAA unit tests for `Location`, `PubTatorObject`, `PubTatorEvent`, and `PubTatorDocument` (immutability, `tuple` collections, zero external dependencies) in `tests/unit/domain/test_pubtator_models.py`
- [X] T004 [P] [US1] Create AAA unit tests for `Biotype`, `KbRelation`, `KbEvent`, `AlignmentCollection`, `AlignmentResult`, and `KnowledgeBaseResult` (immutability, `Biotype` enum values) in `tests/unit/domain/test_knowledge_base_models.py`
- [X] T005 [P] [US1] Create AAA unit tests for `HelloMessage` immutability and attributes in `tests/unit/domain/test_hello_model.py`

### Implementation for User Story 1

- [X] T006 [P] [US1] Create `@dataclass(frozen=True)` models `Location` (`length: int`, `offset: int`), `PubTatorObject` (`locations: tuple[Location, ...]`, `normalized_id: str`), `PubTatorEvent` (`relation_type: str`, `role1: str`, `role2: str`), and `PubTatorDocument` (`pipeline_id: str`, `pmid: str`, `title: str`, `text: str`, `objects: tuple[PubTatorObject, ...]`, `events: tuple[PubTatorEvent, ...]`) without Pydantic in `src/domain/models/pubtator.py`
- [X] T007 [P] [US1] Create `Biotype` (`str, Enum`: `PROTEIN="protein"`, `LIGAND="ligand"`, `DISEASE="disease"`, `VARIANT="variant"`, `SPECIES="species"`, `CELLLINE="cellline"`) and `@dataclass(frozen=True)` models `KbRelation`, `KbEvent`, `AlignmentCollection`, `AlignmentResult`, and `KnowledgeBaseResult` in `src/domain/models/knowledge_base.py`
- [X] T008 [P] [US1] Create `@dataclass(frozen=True)` model `HelloMessage` (`message: str`, `version: str`, `status: str`) in `src/domain/models/hello.py`
- [X] T009 [US1] Export all domain models in `src/domain/models/__init__.py` (depends on T006, T007, T008)

**Checkpoint**: User Story 1 is complete and independently testable via `PYTHONPATH=. pytest tests/unit/domain/ -v`

---

## Phase 4: User Story 2 - Contratos Abstractos de Salida y Excepciones de Negocio (Priority: P2)

**Goal**: Definir los puertos abstractos (`SentenceTokenizerPort`, `HelloRepositoryPort`) y la jerarquía explícita de excepciones de dominio (`DomainError`, `InvalidDocumentError`, `TokenizationError`).

**Independent Test**: Verificar en `tests/unit/domain/test_domain_exceptions_and_ports.py` que los puertos no pueden instanciarse directamente, aceptan implementaciones en memoria y que las excepciones heredan de `DomainError`.

### Tests for User Story 2

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T010 [P] [US2] Create AAA unit tests for `DomainError`, `InvalidDocumentError`, `TokenizationError`, `SentenceTokenizerPort`, and `HelloRepositoryPort` in `tests/unit/domain/test_domain_exceptions_and_ports.py`

### Implementation for User Story 2

- [X] T011 [P] [US2] Create `DomainError(Exception)`, `InvalidDocumentError(DomainError)`, and `TokenizationError(DomainError)` in `src/domain/exceptions/domain_exceptions.py` and export them in `src/domain/exceptions/__init__.py`
- [X] T012 [P] [US2] Create `SentenceTokenizerPort(ABC)` with `@abstractmethod def tokenize(self, text: str) -> list[str]` in `src/domain/ports/sentence_tokenizer_port.py`
- [X] T013 [P] [US2] Create `HelloRepositoryPort(ABC)` with `@abstractmethod def get_hello_message(self) -> HelloMessage` importing `src.domain.models.hello.HelloMessage` in `src/domain/ports/hello_repository_port.py`
- [X] T014 [US2] Export `SentenceTokenizerPort` and `HelloRepositoryPort` in `src/domain/ports/__init__.py` (depends on T012, T013)

**Checkpoint**: User Stories 1 and 2 are complete and independently testable

---

## Phase 5: User Story 3 - Migración Completa y Retiro de Modelos Heredados (Priority: P3)

**Goal**: Migrar todas las capas consumidoras (`src/application/` y `src/infrastructure/`) hacia `src/domain/` incluyendo el mapeo de DTO Pydantic en la frontera HTTP, y eliminar `src/model/`.

**Independent Test**: Verificar que `src/model/` no existe, que `grep -rn "src\.model" src/ tests/ main.py` no arroja coincidencias y que toda la suite de pruebas pasa sin regresiones.

### Implementation for User Story 3

- [X] T015 [P] [US3] Update `GetHelloMessageUseCase` imports from `src.model.*` to `src.domain.models.hello.HelloMessage` and `src.domain.ports.hello_repository_port.HelloRepositoryPort` in `src/application/get_hello_message.py`
- [X] T016 [P] [US3] Update `GenerateKbUseCase` import from `src.model.pubtator` to `src.domain.models.pubtator.PubTatorDocument` in `src/application/generate_kb_use_case.py`
- [X] T017 [P] [US3] Update `MockHelloRepository` imports from `src.model.*` to `src.domain.models.hello.HelloMessage` and `src.domain.ports.hello_repository_port.HelloRepositoryPort` in `src/infrastructure/repositories/mock_hello_repository.py`
- [X] T018 [P] [US3] Update `PubTatorKbAdapter` import from `src.model.pubtator` to `src.domain.models.pubtator.PubTatorDocument` and align field access (`pipeline_id`, `normalized_id`, `relation_type`) in `src/infrastructure/generator/pubtator_kb_adapter.py`
- [X] T019 [US3] Define Pydantic request DTOs (`LocationRequest`, `PubTatorObjectRequest`, `PubTatorEventRequest`, `PubTatorDocumentRequest`) with explicit `to_domain() -> PubTatorDocument` mapping at the HTTP boundary in `src/infrastructure/api/routes.py`
- [X] T020 [US3] Delete legacy `src/model/` directory (`src/model/pubtator.py`, `src/model/hello.py`, `src/model/hello_repository.py`) after all consumer imports are migrated (depends on T015, T016, T017, T018, T019)

**Checkpoint**: All user stories are complete, `src/model/` is removed, and all layers point strictly inward to `src/domain/`

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Final architectural boundary verification and full test suite gate

- [X] T021 [P] Run `quickstart.md` isolation checks: verify zero forbidden imports (`fastapi`, `pydantic`, `nltk`, `minio`, `src.application`, `src.infrastructure`) in `src/domain/` and zero residual `src.model` references across `src/`, `tests/`, and `main.py`
- [X] T022 Run full test suite (`PYTHONPATH=. pytest tests/ -v`) and verify 100% pass rate with zero regressions

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **Foundational (Phase 2)**: Depends on Phase 1 completion — blocks all user stories
- **User Story 1 (Phase 3 - P1)**: Depends on Phase 2 — no dependencies on other stories
- **User Story 2 (Phase 4 - P2)**: Depends on Phase 2 (`HelloRepositoryPort` references `HelloMessage` from T008 in US1; `DomainError` and `SentenceTokenizerPort` are independent)
- **User Story 3 (Phase 5 - P3)**: Depends on US1 (T006, T008) and US2 (T013) completion before migrating consumers and removing `src/model/`
- **Polish (Phase 6)**: Depends on all user stories (Phases 3–5) being complete

### Parallel Opportunities

- **US1**: `T003`, `T004`, `T005` (tests) can run in parallel; `T006`, `T007`, `T008` (domain models) can run in parallel.
- **US2**: `T011`, `T012`, `T013` (exceptions and ports) can run in parallel.
- **US3**: `T015`, `T016`, `T017`, `T018` (consumer import updates) can run in parallel before `T019` and `T020`.

---

## Parallel Example: User Story 1

```bash
# Launch all unit tests for User Story 1 in parallel:
Task: "T003 [P] [US1] Unit tests for pubtator models in tests/unit/domain/test_pubtator_models.py"
Task: "T004 [P] [US1] Unit tests for knowledge_base models in tests/unit/domain/test_knowledge_base_models.py"
Task: "T005 [P] [US1] Unit tests for HelloMessage in tests/unit/domain/test_hello_model.py"

# Launch all domain model implementations for User Story 1 in parallel:
Task: "T006 [P] [US1] Create pubtator models in src/domain/models/pubtator.py"
Task: "T007 [P] [US1] Create knowledge_base models in src/domain/models/knowledge_base.py"
Task: "T008 [P] [US1] Create HelloMessage in src/domain/models/hello.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1 (Setup) + Phase 2 (Foundational)
2. Complete Phase 3 (User Story 1: pure immutable domain models + unit tests)
3. **STOP and VALIDATE**: Run `PYTHONPATH=. pytest tests/unit/domain/ -v`

### Incremental Delivery

1. Setup + Foundational → Foundation ready
2. User Story 1 → Pure immutable domain models validated (MVP)
3. User Story 2 → Abstract ports & domain exception hierarchy validated
4. User Story 3 → Consumer migration, HTTP boundary DTO mapping, and removal of `src/model/`
5. Polish → Isolation checks (`quickstart.md`) + full test suite (`PYTHONPATH=. pytest tests/ -v`)
