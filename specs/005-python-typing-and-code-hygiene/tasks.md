---

description: "Task list for 005-python-typing-and-code-hygiene"
---

# Tasks: Estandarización de Tipado, Observabilidad e Higiene de Código

**Input**: Design documents from `/specs/005-python-typing-and-code-hygiene/`

**Prerequisites**: `plan.md` (required), `spec.md` (required), `research.md`, `data-model.md`, `contracts/static-quality-contract.md`, `quickstart.md`

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., `US1`, `US2`, `US3`)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Baseline Audit)

**Purpose**: Confirmar la línea base de auditoría estática antes de aplicar cambios.

- [X] T001 Confirmar mediante auditoría AST y `grep` las brechas pendientes en `src/`, `tests/` y `main.py` según `specs/005-python-typing-and-code-hygiene/research.md`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Confirmar la estabilidad de la suite de pruebas antes de refactorizar tipos.

- [X] T002 Verificar que la suite de pruebas en `tests/` pasa en la línea base actual

**Checkpoint**: Línea base verificada; se puede iniciar la ejecución por historia de usuario.

---

## Phase 3: User Story 1 - Tipado Estricto y Estructuras de Datos Explícitas (Priority: P1) 🎯 MVP

**Goal**: Eliminar `Any` en DTOs mediante `AlignedCollectionDto` y completar el 100% de anotaciones de tipo en funciones/métodos de `src/` y `tests/`.

**Independent Test**: Ejecutar la verificación AST y `grep` de `quickstart.md` confirmando 0 funciones sin anotar y 0 usos de `Any` o alias heredados.

### Implementation for User Story 1

- [X] T003 [P] [US1] Crear `AlignedCollectionDto` (`items: list[str]`, `count: int`), reemplazar `aligned_objs: dict[str, Any]` y `no_aligned_objs: dict[str, Any]` en `AlignedResponseDto`, actualizar `from_domain` y eliminar `from typing import Any` en `src/infrastructure/delivery/rest/dtos/kb_dtos.py`
- [X] T004 [US1] Exportar `AlignedCollectionDto` en `src/infrastructure/delivery/rest/dtos/__init__.py` (depende de `T003`)
- [X] T005 [P] [US1] Agregar anotaciones explícitas (`call_next: Callable[[Request], Awaitable[Response]]` y retorno `-> Response`) en `correlation_middleware` dentro de `src/infrastructure/config/interceptors/exception_handlers.py`
- [X] T006 [P] [US1] Agregar anotaciones explícitas a `_FailingUseCase.execute(self, document: PubTatorDocument) -> KnowledgeBaseResult` en `tests/integration/infrastructure/test_rest_delivery.py`
- [X] T007 [P] [US1] Agregar anotación de retorno `-> None` a `test_placeholder` en `tests/test_dummy.py`

**Checkpoint**: 100% de anotaciones de tipo completas y cero usos de `Any` en contratos.

---

## Phase 4: User Story 2 - Estandarización de Registro de Eventos (Logging) y Manejo Explícito de Errores (Priority: P2)

**Goal**: Confirmar cumplimiento integral de `logging.getLogger(__name__)`, ausencia de `print()` y ausencia de capturas genéricas o silenciosas.

**Independent Test**: Auditoría `grep` y AST con cero ocurrencias de `print(`, `except:` o `except ...: pass`.

### Implementation for User Story 2

- [X] T008 [US2] Auditar `src/` y `main.py` para confirmar uso uniforme de `logging.getLogger(__name__)`, cero `print(`, cero `except:` genéricos y cero bloques `except ...: pass`

**Checkpoint**: Observabilidad y manejo de errores conformes con la Constitución.

---

## Phase 5: User Story 3 - Higiene de Estilo, Cumplimiento Legal y Verificación Automatizada (Priority: P3)

**Goal**: Incorporar configuración estática reproducible en `pyproject.toml` y confirmar cabeceras Apache 2.0 y ordenamiento PEP 8.

**Independent Test**: `pyproject.toml` válido en raíz y 100% de archivos `.py` con cabecera Apache 2.0.

### Implementation for User Story 3

- [X] T009 [P] [US3] Crear `pyproject.toml` en la raíz del servicio con configuración estándar para `ruff` (`target-version = "py311"`, reglas `E`, `F`, `I`, `UP`, `B`) y `mypy` (`python_version = "3.11"`, `disallow_untyped_defs = true`, `disallow_any_explicit = true`, `warn_return_any = true`, `ignore_missing_imports = true`)
- [X] T010 [P] [US3] Confirmar presencia de cabecera Apache 2.0 y ordenamiento de imports en 3 bloques en todos los archivos `.py` de `src/`, `tests/` y `main.py`

**Checkpoint**: Configuración de calidad estática y cumplimiento legal listos.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Validación integral AST, `grep` y pruebas unitarias/integración.

- [X] T011 Ejecutar las validaciones AST y `grep` de `specs/005-python-typing-and-code-hygiene/quickstart.md`
- [X] T012 Ejecutar la suite completa de pruebas (`PYTHONPATH=. python3 -m unittest discover -s tests -p "test_*.py" -v`) y confirmar 100% de aprobación sin regresiones

---

## Dependencies & Execution Order

- **Setup (Phase 1)** → **Foundational (Phase 2)** → **US1 (P1)** / **US2 (P2)** / **US3 (P3)** → **Polish (Phase 6)**.
- Dentro de **US1**: `T003`, `T005`, `T006` y `T007` pueden ejecutarse en paralelo; `T004` depende de `T003`.
- Dentro de **US3**: `T009` y `T010` pueden ejecutarse en paralelo.

---

## Parallel Example: User Story 1

```bash
Task: "Crear AlignedCollectionDto y eliminar Any en src/infrastructure/delivery/rest/dtos/kb_dtos.py"
Task: "Tipar correlation_middleware en src/infrastructure/config/interceptors/exception_handlers.py"
Task: "Tipar _FailingUseCase.execute en tests/integration/infrastructure/test_rest_delivery.py"
Task: "Tipar test_placeholder -> None en tests/test_dummy.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Completar Phase 1 y Phase 2.
2. Completar Phase 3 (US1: `AlignedCollectionDto` y anotaciones faltantes).
3. Validar con AST y `grep` que el 100% del código está tipado sin `Any`.
4. Completar US2, US3 (`pyproject.toml`) y Phase 6 (validación final).
