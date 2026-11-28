---

description: "Task list for 006-testing-pyramid-and-quality-gate"
---

# Tasks: Pirámide de Pruebas Automatizadas y Puerta de Calidad en CI

**Input**: Design documents from `/specs/006-testing-pyramid-and-quality-gate/`

**Prerequisites**: `plan.md` (required), `spec.md` (required), `research.md`, `data-model.md`, `contracts/ci-quality-gate-contract.md`, `quickstart.md`

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., `US1`, `US2`, `US3`)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Preparar manifiesto de dependencias de desarrollo y eliminar la prueba marcador obsoleta.

- [X] T001 [P] Crear `requirements-dev.txt` en la raíz del servicio con `pytest>=8.0.0` y `httpx>=0.27.0`
- [X] T002 [P] Eliminar `tests/test_dummy.py`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Verificar que las pruebas base existentes pasan antes de ampliar la cobertura.

- [X] T003 Verificar la línea base de ejecución de `tests/unit/` y `tests/integration/` sin `tests/test_dummy.py`

**Checkpoint**: Entorno de pruebas limpio y línea base verificada.

---

## Phase 3: User Story 1 - Cobertura de Pruebas Unitarias por Capas y Reglas de Negocio (Priority: P1) 🎯 MVP

**Goal**: Completar los casos parametrizados en los servicios de aplicación para cubrir todos los biotipos, relaciones simétricas vs direccionales, roles desconocidos y documentos sin eventos.

**Independent Test**: Ejecutar `PYTHONPATH=. python3 -m unittest discover -s tests/unit -p "test_*.py" -v` (o `pytest tests/unit/ -v`) sin red y en menos de 5 segundos.

### Implementation for User Story 1

- [X] T004 [P] [US1] Agregar pruebas parametrizadas con `subTest` para todos los biotipos (`gene`→`protein`, `chemical`→`ligand`, `disease`, `variant`, `species`, `cellline` y biotipo desconocido) en `tests/unit/application/services/knowledge_base/test_entity_normalization_service.py`
- [X] T005 [P] [US1] Agregar pruebas parametrizadas con `subTest` para `negative_correlation` (simétrica), relaciones direccionales (sin inversión), roles desconocidos y documentos sin eventos (`events=()`) en `tests/unit/application/services/knowledge_base/test_event_extraction_service.py`

**Checkpoint**: Pirámide unitaria completa (`domain`, `services`, `use_cases`, `adapters`) con casos parametrizados y deterministas.

---

## Phase 4: User Story 2 - Pruebas de Integración de Endpoints y Adaptadores (Priority: P2)

**Goal**: Cubrir por completo los endpoints activos `GET /hello` y `POST /generate-kb` (200 con contrato exacto, 422 payload inválido, 400 error de dominio y 404 en rutas retiradas).

**Independent Test**: Ejecutar `tests/integration/infrastructure/` con `TestClient(app)` verificando los contratos HTTP de `contracts/ci-quality-gate-contract.md`.

### Implementation for User Story 2

- [X] T006 [P] [US2] Crear `tests/integration/infrastructure/test_health_controller.py` validando `GET /hello` (`200 OK`, `status == "active"`, campos `service` y `version`)
- [X] T007 [P] [US2] Crear `tests/integration/infrastructure/test_kb_controller.py` validando `POST /generate-kb` (`200 OK` con esquema JSON completo `pipelineId`, `pmid`, `events`, `synonyms`, `aligned`, `biotypes`; `422` ante payload inválido; `400` ante `pipelineId` vacío; `404` en `/pipeline/p1/kb/kBase.pl`)

**Checkpoint**: Capa de integración REST completamente cubierta por contrato HTTP.

---

## Phase 5: User Story 3 - Dependencias de Verificación Declaradas y Puerta de Calidad en CI/CD (Priority: P3)

**Goal**: Incorporar la etapa obligatoria `Test` en `jenkins/Jenkinsfile` previa al despliegue.

**Independent Test**: Inspeccionar `jenkins/Jenkinsfile` confirmando `stage('Test')` entre `Build Docker Image` y `Deploy Application` ejecutando `PYTHONPATH=. pytest tests/ -v`.

### Implementation for User Story 3

- [X] T008 [US3] Agregar `stage('Test')` previo a `stage('Deploy Application')` en `jenkins/Jenkinsfile` ejecutando `docker run --rm ${imageName} sh -c "pip install --no-cache-dir -r requirements-dev.txt && PYTHONPATH=. pytest tests/ -v"`

**Checkpoint**: Pipeline de CI/CD protegido con Quality Gate obligatorio.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Validación final de la pirámide completa, tipado AST y `quickstart.md`.

- [X] T009 Ejecutar las validaciones de `specs/006-testing-pyramid-and-quality-gate/quickstart.md` y auditoría AST de tipos en `tests/`
- [X] T010 Ejecutar la suite completa (`PYTHONPATH=. python3 -m unittest discover -s tests -p "test_*.py" -v` y `pytest` si está disponible) confirmando 0 fallos

---

## Dependencies & Execution Order

- **Setup (Phase 1)** (`T001`, `T002` en paralelo) → **Foundational (Phase 2)** (`T003`) → **US1** (`T004`, `T005` en paralelo) / **US2** (`T006`, `T007` en paralelo) / **US3** (`T008`) → **Polish** (`T009`, `T010`).

---

## Parallel Example: User Stories 1 & 2

```bash
Task: "Parametrizar todos los biotipos en tests/unit/application/services/knowledge_base/test_entity_normalization_service.py"
Task: "Parametrizar relaciones simétricas/direccionales y sin eventos en tests/unit/application/services/knowledge_base/test_event_extraction_service.py"
Task: "Crear tests/integration/infrastructure/test_health_controller.py"
Task: "Crear tests/integration/infrastructure/test_kb_controller.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Completar Phase 1 (`requirements-dev.txt`, eliminar `test_dummy.py`) y Phase 2.
2. Completar Phase 3 (US1: parametrización completa de servicios de aplicación).
3. Completar Phase 4 (US2: controladores REST) y Phase 5 (US3: `Jenkinsfile` Quality Gate).
4. Ejecutar Phase 6 (validación final).
