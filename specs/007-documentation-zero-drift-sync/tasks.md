---

description: "Task list for 007-documentation-zero-drift-sync"
---

# Tasks: Sincronización de Documentación Viva (Zero-Drift)

**Input**: Design documents from `/specs/007-documentation-zero-drift-sync/`

**Prerequisites**: `plan.md` (required), `spec.md` (required), `research.md`, `data-model.md`, `contracts/documentation-sync-contract.md`, `quickstart.md`

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., `US1`, `US2`, `US3`)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Source-of-Truth Verification)

**Purpose**: Confirmar los contratos y configuración reales antes de actualizar la documentación.

- [X] T001 Verificar contratos y parámetros reales en `src/infrastructure/config/settings.py`, `src/infrastructure/delivery/rest/dtos/kb_dtos.py`, `src/infrastructure/delivery/rest/dtos/health_dtos.py` y `src/infrastructure/container.py`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Confirmar que el código y las pruebas base están estables.

- [X] T002 Confirmar ausencia de cambios de código productivo pendientes antes de sincronizar la documentación

**Checkpoint**: Fuente de verdad verificada; todas las historias documentales pueden ejecutarse en paralelo.

---

## Phase 3: User Story 1 - Guía Principal de Uso, Configuración y Ejecución Actualizada (Priority: P1) 🎯 MVP

**Goal**: Sincronizar `README.md` con el servicio *stateless* real, puertos, `Settings`, `pytest` y ejemplos de `GET /hello` y `POST /generate-kb`.

**Independent Test**: Verificar ausencia de `/generate-pathways` y exactitud de puertos (`8000`/`8007`), variables de `Settings`, comandos de `pytest` y ejemplos JSON en `README.md`.

### Implementation for User Story 1

- [X] T003 [US1] Actualizar `README.md` (preservando cabecera Apache 2.0) con propósito *stateless*, configuración `Settings`, ejecución local (`uvicorn`) y Docker (`8007:8000`), pruebas (`PYTHONPATH=. pytest tests/ -v`) y ejemplos reales de `GET /hello` y `POST /generate-kb`, eliminando `/generate-pathways`

**Checkpoint**: `README.md` 100% alineado con el servicio actual.

---

## Phase 4: User Story 2 - Documentación de Arquitectura y Flujos Alineada al Comportamiento Stateless (Priority: P2)

**Goal**: Sincronizar `documentation/architecture.md` y `documentation/flow.md` con la arquitectura hexagonal *stateless* sin referencias a MinIO ni archivos `.pl`.

**Independent Test**: `grep` sobre `documentation/` retorna 0 coincidencias de `MinIO`, `MINIO_`, `routes.py`, `kb_storage_adapter` o `/pipeline/*/kb/*`.

### Implementation for User Story 2

- [X] T004 [P] [US2] Actualizar `documentation/architecture.md` con diagrama Mermaid Hexagonal *stateless*, inventario real de `src/domain/`, `src/application/` e `src/infrastructure/`, `container.py`, interceptores y `Settings`
- [X] T005 [P] [US2] Actualizar `documentation/flow.md` con el flujo único *stateless* `pubmed-integration` → `POST /generate-kb` → MongoDB, reglas de negocio reales y estructura de directorios vigente

**Checkpoint**: Documentación arquitectónica y de flujos sin contradicciones ni residuos de MinIO.

---

## Phase 5: User Story 3 - Especificación Viva del Caso de Uso Principal (Priority: P3)

**Goal**: Crear `.agents/use_cases/GENERATE_KB.md` sincronizado con el caso de uso `GenerateKbUseCaseImpl` y sus 4 servicios.

**Independent Test**: Verificar existencia de `.agents/use_cases/GENERATE_KB.md` y correspondencia exacta con `GenerateKbUseCaseImpl` y sus servicios colaboradores.

### Implementation for User Story 3

- [X] T006 [US3] Crear `.agents/use_cases/GENERATE_KB.md` documentando objetivo de negocio, contrato Request/Response (`POST /generate-kb`), diagrama de flujo del orquestador y servicios (`EntityNormalizationService`, `EventExtractionService`, `SynonymAggregationService`, `AlignmentReportService`), reglas de simetría/fallback, errores (`InvalidDocumentError`, `TokenizationError`) y estrategia de pruebas

**Checkpoint**: Especificación viva del caso de uso principal creada y sincronizada.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Validación *Zero-Drift* integral sobre toda la documentación.

- [X] T007 Ejecutar las validaciones de `specs/007-documentation-zero-drift-sync/quickstart.md` (`grep` de cero referencias obsoletas y verificación `DOCS_OK`)

---

## Dependencies & Execution Order

- **Setup (Phase 1)** (`T001`) → **Foundational (Phase 2)** (`T002`) → **US1** (`T003`), **US2** (`T004`, `T005`) y **US3** (`T006`) pueden ejecutarse en paralelo → **Polish** (`T007`).

---

## Parallel Example: Documentation Sync

```bash
Task: "Actualizar README.md"
Task: "Actualizar documentation/architecture.md"
Task: "Actualizar documentation/flow.md"
Task: "Crear .agents/use_cases/GENERATE_KB.md"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Completar Phase 1 y Phase 2.
2. Completar `README.md` (`T003`), `documentation/architecture.md` (`T004`), `documentation/flow.md` (`T005`) y `.agents/use_cases/GENERATE_KB.md` (`T006`) en paralelo.
3. Ejecutar `quickstart.md` (`T007`) para certificar cero referencias obsoletas.
