---

description: "Task list for 004-legacy-cleanup-and-security-hygiene"
---

# Tasks: Limpieza de Código Legado, Endpoints Deprecados e Higiene de Seguridad

**Input**: Design documents from `/specs/004-legacy-cleanup-and-security-hygiene/`

**Prerequisites**: `plan.md` (required), `spec.md` (required), `research.md`, `data-model.md`, `contracts/rest-api-retirement.md`, `quickstart.md`

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., `US1`, `US2`, `US3`)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Verification Baseline)

**Purpose**: Confirmar el estado inicial del repositorio y las precondiciones de retiro.

- [X] T001 Confirmar ausencia de consumidores activos de `/pipeline/{pipeline_id}/kb/{filename}` en `services/biopatternsg-ui/src` y `services/krakend-gateway/` según `specs/004-legacy-cleanup-and-security-hygiene/research.md`
- [X] T002 Verificar que `main.py` no contiene `PathwaysRequest` ni importaciones sin uso (`os`, `shutil`, `Path`, `HTTPException`)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Validar que las capas base de la arquitectura hexagonal están listas antes de ejecutar la limpieza.

- [X] T003 Verificar la línea base de pruebas existentes en `tests/unit/` y `tests/integration/` antes de iniciar la eliminación de módulos

**Checkpoint**: Línea base verificada; se puede iniciar la ejecución por historia de usuario.

---

## Phase 3: User Story 1 - Eliminación de Credenciales Hardcodeadas y Riesgos de Seguridad (Priority: P1) 🎯 MVP

**Goal**: Eliminar por completo las credenciales literales embebidas en el cliente y adaptador de almacenamiento MinIO.

**Independent Test**: Inspeccionar y escanear `src/`, `tests/`, `Dockerfile` y `jenkins/Jenkinsfile` verificando cero coincidencias de `"minio-user"` o `"+h361R&_85Ac"`.

### Implementation for User Story 1

- [X] T004 [P] [US1] Eliminar `src/infrastructure/storage/minio_client.py` (credenciales literales `"minio-user"` y `"+h361R&_85Ac"`)
- [X] T005 [P] [US1] Eliminar `src/infrastructure/storage/kb_storage_adapter.py` y el directorio `src/infrastructure/storage/`

**Checkpoint**: Cero credenciales hardcodeadas en el código fuente.

---

## Phase 4: User Story 2 - Retiro de Endpoints y Flujos de Almacenamiento Obsoletos (Priority: P2)

**Goal**: Retirar `GET /pipeline/{pipeline_id}/kb/{filename}` y `PUT /pipeline/{pipeline_id}/kb/{filename}`, sus casos de uso, su DTO de respuesta y su cableado en el contenedor de dependencias.

**Independent Test**: Verificar que las rutas `/pipeline/{pipeline_id}/kb/{filename}` ya no existen en el router de `src/infrastructure/delivery/rest/controllers/kb_controller.py`, mientras `GET /hello` y `POST /generate-kb` responden normalmente.

### Implementation for User Story 2

- [X] T006 [P] [US2] Eliminar `src/application/download_kb_use_case.py`
- [X] T007 [P] [US2] Eliminar `src/application/upload_kb_use_case.py`
- [X] T008 [P] [US2] Eliminar `UploadKbResponseDto` en `src/infrastructure/delivery/rest/dtos/kb_dtos.py` y su exportación en `src/infrastructure/delivery/rest/dtos/__init__.py`
- [X] T009 [US2] Eliminar `download_kb_file`, `upload_kb_file`, `VALID_KB_FILES` e importaciones huérfanas (`io`, `File`, `HTTPException`, `UploadFile`, `StreamingResponse`, `DownloadKbUseCase`, `UploadKbUseCase`, `get_download_kb_use_case`, `get_upload_kb_use_case`, `UploadKbResponseDto`) en `src/infrastructure/delivery/rest/controllers/kb_controller.py`
- [X] T010 [US2] Eliminar `get_storage_adapter`, `get_download_kb_use_case`, `get_upload_kb_use_case` y las importaciones de `DownloadKbUseCase`, `UploadKbUseCase` y `KbStorageAdapter` en `src/infrastructure/container.py`

**Checkpoint**: Endpoints deprecados y casos de uso de almacenamiento retirados sin romper `GET /hello` ni `POST /generate-kb`.

---

## Phase 5: User Story 3 - Limpieza de Código Muerto, Dependencias y Configuración de Despliegue (Priority: P3)

**Goal**: Eliminar código legado archivado, depurar `requirements.txt`, remover variables `MINIO_*` de `Dockerfile` y `jenkins/Jenkinsfile`, y actualizar las pruebas de infraestructura.

**Independent Test**: Confirmar ausencia de `src/legacy/` y `src/infrastructure/generator/`, `requirements.txt` minimalista, cero variables `MINIO_*` en `Dockerfile` y `jenkins/Jenkinsfile`, y suite de pruebas pasando al 100%.

### Implementation for User Story 3

- [X] T011 [P] [US3] Eliminar `src/infrastructure/generator/pubtator_kb_adapter.py` y el directorio `src/infrastructure/generator/`
- [X] T012 [P] [US3] Eliminar `src/legacy/generator/kb_generator.py` y el directorio `src/legacy/`
- [X] T013 [P] [US3] Depurar `requirements.txt` conservando únicamente `fastapi>=0.100.0`, `uvicorn>=0.20.0`, `pydantic-settings>=2.0.0` y `nltk>=3.8` (removiendo `regex`, `minio>=7.2.0`, `python-multipart>=0.0.5` y el comentario obsoleto)
- [X] T014 [P] [US3] Remover las variables `ENV MINIO_*` y su comentario en `Dockerfile`
- [X] T015 [P] [US3] Remover `-e MINIO_ENDPOINT=minio-filesystem:9000` y `-e MINIO_BUCKET=biopatternsg-kb` en `jenkins/Jenkinsfile`
- [X] T016 [P] [US3] Remover la verificación `importlib.util.find_spec("minio") is not None` en `tests/integration/infrastructure/test_rest_delivery.py` y `tests/unit/infrastructure/test_settings_and_container.py`

**Checkpoint**: Todo el código legado, dependencias obsoletas y variables `MINIO_*` han sido eliminados.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Validación integral de seguridad, estructura y cero regresiones.

- [X] T017 Ejecutar los comandos de verificación de ausencia de secretos y estructura limpia en `specs/004-legacy-cleanup-and-security-hygiene/quickstart.md`
- [X] T018 Ejecutar la suite completa de pruebas en `tests/` (`PYTHONPATH=. python3 -m unittest discover -s tests -p "test_*.py" -v`) y confirmar 100% de aprobación

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: Sin dependencias; inicia de inmediato.
- **Foundational (Phase 2)**: Depende de Phase 1.
- **User Stories (Phases 3–5)**:
  - **US1 (P1)** puede ejecutarse primero para mitigar el riesgo crítico de seguridad, pero `container.py` y `kb_controller.py` requieren completar **US2 (P2)** para que no queden importaciones rotas hacia `src/infrastructure/storage/`.
  - **US3 (P3)** es independiente en archivos de `US1` y `US2` (excepto la ejecución final de pruebas tras completar `US2`).
- **Polish (Phase 6)**: Depende de que `US1`, `US2` y `US3` estén completas.

### Parallel Opportunities

- **US1**: `T004` y `T005` pueden ejecutarse en paralelo.
- **US2**: `T006`, `T007` y `T008` pueden ejecutarse en paralelo; luego `T009` y `T010` en paralelo.
- **US3**: `T011`, `T012`, `T013`, `T014`, `T015` y `T016` pueden ejecutarse todos en paralelo.

---

## Parallel Example: User Story 3

```bash
# Ejecutar toda la limpieza de código legado, dependencias e infraestructura en paralelo:
Task: "Eliminar src/infrastructure/generator/pubtator_kb_adapter.py y src/infrastructure/generator/"
Task: "Eliminar src/legacy/generator/kb_generator.py y src/legacy/"
Task: "Depurar requirements.txt"
Task: "Remover ENV MINIO_* en Dockerfile"
Task: "Remover -e MINIO_* en jenkins/Jenkinsfile"
Task: "Remover check de minio en tests/integration/infrastructure/test_rest_delivery.py y tests/unit/infrastructure/test_settings_and_container.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 + User Story 2 Core)

1. Completar Phase 1 y Phase 2 (verificación inicial).
2. Completar Phase 3 (US1: eliminación de credenciales y `src/infrastructure/storage/`) y Phase 4 (US2: retiro de endpoints y `container.py`) para dejar el servicio seguro y libre de importaciones rotas.
3. Completar Phase 5 (US3: limpieza de `src/legacy/`, `src/infrastructure/generator/`, `requirements.txt`, `Dockerfile`, `jenkins/Jenkinsfile` y `tests/`).
4. Ejecutar Phase 6 (`quickstart.md` y suite completa de pruebas).
