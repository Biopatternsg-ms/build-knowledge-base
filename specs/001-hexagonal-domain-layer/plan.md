# Implementation Plan: Capa de Dominio Pura y Estructura Hexagonal

**Branch**: `001-hexagonal-domain-layer` | **Date**: 2026-11-28 | **Spec**: [spec.md](file:///home/yacson/Proyectos/biopatternsg-ms/services/build-knowledge-base/specs/001-hexagonal-domain-layer/spec.md)

**Input**: Feature specification from `/specs/001-hexagonal-domain-layer/spec.md`

## Summary

Establecer la capa de dominio pura bajo `src/domain/` (`models/`, `ports/`, `exceptions/`) completamente desacoplada de frameworks externos (`fastapi`, `pydantic`, `nltk`, `minio`), migrando los modelos existentes desde `src/model/` hacia `@dataclass(frozen=True)` e incorporando los nuevos modelos tipados de base de conocimiento (`Biotype`, `KbRelation`, `KbEvent`, `AlignmentCollection`, `AlignmentResult`, `KnowledgeBaseResult`), los puertos abstractos (`SentenceTokenizerPort`, `HelloRepositoryPort`) y la jerarquía de excepciones (`DomainError`, `InvalidDocumentError`, `TokenizationError`). Asimismo, actualizar los consumidores en `src/application/` y `src/infrastructure/` (incluyendo el mapeo de DTO Pydantic en la frontera HTTP de `routes.py`) y eliminar `src/model/`.

## Technical Context

**Language/Version**: Python 3.10.12 (entorno local) / Python 3.11-slim (`Dockerfile`), usando anotaciones compatibles con Python 3.10+ (`str | None`, `tuple[...]`, `dict[...]`)  
**Primary Dependencies**: Librería estándar de Python únicamente en `src/domain/` (`dataclasses`, `enum`, `abc`); `fastapi`, `pydantic`, `nltk`, `minio` permanecen restringidos a `src/infrastructure/`  
**Storage**: N/A para la capa de dominio (MinIO en infraestructura no se modifica en este alcance)  
**Testing**: `pytest` (`PYTHONPATH=. pytest tests/ -v`)  
**Target Platform**: Linux server (contenedor Docker `python:3.11-slim`)  
**Project Type**: Microservicio web (FastAPI) con Arquitectura Hexagonal  
**Performance Goals**: Cero sobrecarga adicional en tiempo de ejecución; instanciación ligera de dataclasses inmutables  
**Constraints**: `src/domain/` debe tener 0 importaciones de `fastapi`, `pydantic`, `nltk`, `minio`, `src.application` o `src.infrastructure`; sin argumentos mutables por defecto  
**Scale/Scope**: 3 subpaquetes en `src/domain/`, ~7 módulos de dominio, actualización de 5 archivos consumidores existentes y eliminación de `src/model/`

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principio | Estado Pre-Design | Estado Post-Design | Notas |
|-----------|-------------------|--------------------|-------|
| **I. Hexagonal & Clean Architecture Boundaries** | PASS | PASS | `src/domain/` tiene cero dependencias de frameworks. `routes.py` mapeará el payload HTTP mediante DTO Pydantic en la frontera hacia `PubTatorDocument`. |
| **II. Thin Use Cases & Bounded-Context Services** | PASS | PASS | Se actualizan importaciones en `generate_kb_use_case.py` y `get_hello_message.py` sin introducir lógica compleja en casos de uso. |
| **III. Single Composition Root & Cross-Cutting** | PASS | PASS | Sin cambios que rompan el wiring existente; la composición centralizada completa corresponde a un requerimiento posterior. |
| **IV. Python Type Safety, Immutability & Hygiene** | PASS | PASS | Todos los modelos usan `@dataclass(frozen=True)` o `Enum`, colecciones inmutables (`tuple[...]`), anotaciones completas y sin defaults mutables. |
| **V. Explicit Error Handling & Safe I/O** | PASS | PASS | Se introduce `DomainError`, `InvalidDocumentError` y `TokenizationError` para propagación explícita de errores de negocio. |
| **VI. Testing Pyramid & Zero-Regression Gate** | PASS | PASS | Se añaden pruebas unitarias en `tests/unit/domain/` siguiendo patrón AAA y se valida `PYTHONPATH=. pytest tests/ -v`. |

## Project Structure

### Documentation (this feature)

```text
specs/001-hexagonal-domain-layer/
├── plan.md              # This file (/speckit-plan command output)
├── research.md          # Phase 0 output (/speckit-plan command)
├── data-model.md        # Phase 1 output (/speckit-plan command)
├── quickstart.md        # Phase 1 output (/speckit-plan command)
├── contracts/           # Phase 1 output (/speckit-plan command)
│   └── domain-ports.md
└── tasks.md             # Phase 2 output (/speckit-tasks command - NOT created by /speckit-plan)
```

### Source Code (repository root)

```text
src/
├── domain/
│   ├── __init__.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── pubtator.py          # Location, PubTatorObject, PubTatorEvent, PubTatorDocument
│   │   ├── knowledge_base.py    # Biotype, KbRelation, KbEvent, AlignmentCollection, AlignmentResult, KnowledgeBaseResult
│   │   └── hello.py             # HelloMessage
│   ├── ports/
│   │   ├── __init__.py
│   │   ├── sentence_tokenizer_port.py  # SentenceTokenizerPort
│   │   └── hello_repository_port.py    # HelloRepositoryPort
│   └── exceptions/
│       ├── __init__.py
│       └── domain_exceptions.py # DomainError, InvalidDocumentError, TokenizationError
├── application/
│   ├── generate_kb_use_case.py  # Actualizar importación a src.domain.models.pubtator
│   └── get_hello_message.py     # Actualizar importaciones a src.domain.*
├── infrastructure/
│   ├── api/
│   │   └── routes.py            # DTO Pydantic de entrada + mapeo a domain.PubTatorDocument
│   ├── generator/
│   │   └── pubtator_kb_adapter.py # Actualizar importación a src.domain.models.pubtator
│   └── repositories/
│       └── mock_hello_repository.py # Actualizar importaciones a src.domain.*
└── model/                       # ELIMINAR tras completar la migración

tests/
└── unit/
    └── domain/
        ├── test_pubtator_models.py
        ├── test_knowledge_base_models.py
        ├── test_hello_model.py
        └── test_domain_exceptions_and_ports.py
```

**Structure Decision**: Se adopta la estructura hexagonal estándar definida en la Constitución (`src/domain/{models,ports,exceptions}/`, `src/application/`, `src/infrastructure/` y `tests/unit/domain/`), retirando `src/model/` al finalizar la migración.

## Complexity Tracking

> No se detectan violaciones a la Constitución que requieran justificación.
