---

description: "Task list for 002-kb-application-services-refactor implementation"
---

# Tasks: Refactorización de Lógica KB hacia Servicios por Bounded Context

**Input**: Design documents from `/specs/002-kb-application-services-refactor/`
**Prerequisites**: `plan.md` (required), `spec.md` (required), `research.md`, `data-model.md`, `contracts/application-use-cases.md`, `quickstart.md`

**Tests**: Included per Constitution Principle VI (*Testing Pyramid & Zero-Regression Quality Gate*) and `quickstart.md`.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., `US1`, `US2`, `US3`)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Initialize package structure for bounded-context services, use cases, NLP adapters, and unit tests

- [X] T001 Create package directories and `__init__.py` files with Apache 2.0 license headers in `src/application/services/__init__.py`, `src/application/services/knowledge_base/__init__.py`, `src/application/use_cases/__init__.py`, `src/application/use_cases/impl/__init__.py`, `src/infrastructure/adapters/__init__.py`, `src/infrastructure/adapters/nlp/__init__.py`, `tests/unit/application/__init__.py`, `tests/unit/application/services/__init__.py`, `tests/unit/application/services/knowledge_base/__init__.py`, and `tests/unit/infrastructure/__init__.py`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Define typed immutable intermediate models shared across the `knowledge_base` services

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T002 Create `@dataclass(frozen=True)` intermediate models `EntityMention`, `NormalizedEntitiesResult`, and `ExtractedEventRecord` in `src/application/services/knowledge_base/models.py`

**Checkpoint**: Foundation ready — user story implementation can now begin

---

## Phase 3: User Story 1 - Separación de la Lógica de Negocio en Servicios Especializados (Priority: P1) 🎯 MVP

**Goal**: Extraer normalización de entidades, extracción de eventos, agregación de sinónimos y reporte de alineamiento a cuatro servicios SRP bajo `src/application/services/knowledge_base/` con 100% de paridad funcional.

**Independent Test**: Ejecutar pruebas unitarias aisladas para cada uno de los cuatro servicios en `tests/unit/application/services/knowledge_base/` (usando un `SentenceTokenizerPort` en memoria para `EventExtractionService`).

### Tests for User Story 1

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T003 [P] [US1] Create AAA unit tests for `EntityNormalizationService` (uppercase + single-quote escaping, `accession_to_name`, mention slicing from `abstract[offset:offset+length]`, `biotype` mapping `gene->protein`/`chemical->ligand`/etc.) in `tests/unit/application/services/knowledge_base/test_entity_normalization_service.py`
- [X] T004 [P] [US1] Create AAA unit tests for `EventExtractionService` (injected `SentenceTokenizerPort`, sentence matching, abstract fallback, deduplication, symmetric relations `positive_correlation`/`negative_correlation`) in `tests/unit/application/services/knowledge_base/test_event_extraction_service.py`
- [X] T005 [P] [US1] Create AAA unit tests for `SynonymAggregationService` (unique synonyms `std_name`/`ID`/`text` only for event participants) in `tests/unit/application/services/knowledge_base/test_synonym_aggregation_service.py`
- [X] T006 [P] [US1] Create AAA unit tests for `AlignmentReportService` (`AlignmentResult` default structure matching `aligned.pl`) in `tests/unit/application/services/knowledge_base/test_alignment_report_service.py`

### Implementation for User Story 1

- [X] T007 [P] [US1] Implement `EntityNormalizationService` in `src/application/services/knowledge_base/entity_normalization_service.py`
- [X] T008 [P] [US1] Implement `EventExtractionService` (injecting `SentenceTokenizerPort` via `__init__`) in `src/application/services/knowledge_base/event_extraction_service.py`
- [X] T009 [P] [US1] Implement `SynonymAggregationService` in `src/application/services/knowledge_base/synonym_aggregation_service.py`
- [X] T010 [P] [US1] Implement `AlignmentReportService` in `src/application/services/knowledge_base/alignment_report_service.py`
- [X] T011 [US1] Export all services and intermediate models in `src/application/services/knowledge_base/__init__.py` (depends on T007, T008, T009, T010)

**Checkpoint**: User Story 1 is complete and independently testable

---

## Phase 4: User Story 2 - Orquestación Delgada y Contratos de Casos de Uso (Priority: P2)

**Goal**: Definir interfaces de caso de uso (`GenerateKbUseCase`, `GetHelloUseCase`) e implementaciones delgadas (`GenerateKbUseCaseImpl`, `GetHelloUseCaseImpl`) bajo `src/application/use_cases/`.

**Independent Test**: Verificar mediante pruebas unitarias en `tests/unit/application/` la validación de precondiciones (`InvalidDocumentError`), la orquestación secuencial en `GenerateKbUseCaseImpl` y el comportamiento de `GetHelloUseCaseImpl`.

### Tests for User Story 2

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T012 [P] [US2] Create AAA unit tests for `GenerateKbUseCaseImpl` (precondition validation for empty `pipeline_id`/`pmid`, sequential orchestration returning `KnowledgeBaseResult`, functional equivalence with `PubTatorKbAdapter`) in `tests/unit/application/test_generate_kb_use_case.py`
- [X] T013 [P] [US2] Create AAA unit tests for `GetHelloUseCaseImpl` in `tests/unit/application/test_get_hello_use_case.py`

### Implementation for User Story 2

- [X] T014 [P] [US2] Create `GenerateKbUseCase(ABC)` interface in `src/application/use_cases/generate_kb_use_case.py`
- [X] T015 [P] [US2] Create `GetHelloUseCase(ABC)` interface in `src/application/use_cases/get_hello_use_case.py`
- [X] T016 [US2] Implement thin orchestrator `GenerateKbUseCaseImpl(GenerateKbUseCase)` (~50–80 LOC, validating `pipeline_id`/`pmid` and coordinating the 4 services) in `src/application/use_cases/impl/generate_kb_use_case_impl.py` (depends on T011, T014)
- [X] T017 [P] [US2] Implement `GetHelloUseCaseImpl(GetHelloUseCase)` in `src/application/use_cases/impl/get_hello_use_case_impl.py` (depends on T015)
- [X] T018 [US2] Export use case interfaces and implementations in `src/application/use_cases/__init__.py` and `src/application/use_cases/impl/__init__.py` (depends on T016, T017)

**Checkpoint**: User Stories 1 and 2 are complete and independently testable

---

## Phase 5: User Story 3 - Desacoplamiento de la Segmentación Lingüística (Priority: P3)

**Goal**: Encapsular `nltk.sent_tokenize` en `NltkSentenceTokenizerAdapter(SentenceTokenizerPort)` y conectar `routes.py` con los nuevos casos de uso retirando los archivos planos obsoletos de `src/application/`.

**Independent Test**: Probar `NltkSentenceTokenizerAdapter` de forma aislada (incluyendo texto vacío y traducción de `LookupError` a `TokenizationError`) y verificar que `routes.py` compila y mapea `KnowledgeBaseResult` al DTO de respuesta HTTP sin usar los archivos obsoletos.

### Tests for User Story 3

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T019 [P] [US3] Create AAA unit tests for `NltkSentenceTokenizerAdapter` (sentence splitting, empty text handling, `LookupError` translation to `TokenizationError` preserving `__cause__`) in `tests/unit/infrastructure/test_nltk_sentence_tokenizer_adapter.py`

### Implementation for User Story 3

- [X] T020 [US3] Implement `NltkSentenceTokenizerAdapter(SentenceTokenizerPort)` translating NLTK errors to `TokenizationError` in `src/infrastructure/adapters/nlp/nltk_sentence_tokenizer_adapter.py` and export in `src/infrastructure/adapters/nlp/__init__.py`
- [X] T021 [US3] Update `src/infrastructure/api/routes.py` to wire `GenerateKbUseCaseImpl` (with `NltkSentenceTokenizerAdapter`) and `GetHelloUseCaseImpl`, mapping `KnowledgeBaseResult` to `GenerateKbResponse` with 100% JSON compatibility (depends on T018, T020)
- [X] T022 [US3] Remove obsolete flat use case files `src/application/generate_kb_use_case.py` and `src/application/get_hello_message.py` (depends on T021)

**Checkpoint**: All user stories are complete and integrated

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Final isolation checks, line-count check, and full test suite verification

- [X] T023 [P] Run `quickstart.md` checks: verify zero forbidden imports (`nltk`, `fastapi`, `pydantic`, `minio`) in `src/application/services/` and `src/application/use_cases/`, and confirm `GenerateKbUseCaseImpl` stays within ~50–100 LOC
- [X] T024 Run `python3 -m py_compile` across all modified/created modules and execute full unit test suite (`PYTHONPATH=. python3 -m unittest discover -s tests/unit -v`)

---

## Dependencies & Execution Order

- **Phase 1 (Setup)** → **Phase 2 (Foundational)** → **Phase 3 (US1)** → **Phase 4 (US2)** → **Phase 5 (US3)** → **Phase 6 (Polish)**
- Within **US1**: `T003`–`T006` (tests) can run in parallel; `T007`–`T010` (services) can run in parallel before `T011`.
- Within **US2**: `T012`–`T013` (tests) and `T014`–`T015` (interfaces) can run in parallel before `T016`–`T018`.
- Within **US3**: `T019` (test) → `T020` (`NltkSentenceTokenizerAdapter`) → `T021` (`routes.py`) → `T022` (remove obsolete files).
