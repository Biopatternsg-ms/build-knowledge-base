# Implementation Plan: Capa Delivery REST, Composition Root (`container.py`) y Configuración Tipada (`BaseSettings`)

**Branch**: `003-delivery-container-and-settings` | **Date**: 2026-11-28 | **Spec**: [spec.md](file:///home/yacson/Proyectos/biopatternsg-ms/services/build-knowledge-base/specs/003-delivery-container-and-settings/spec.md)

**Input**: Feature specification from `/specs/003-delivery-container-and-settings/spec.md`

## Summary

Reestructurar la capa de infraestructura siguiendo el blueprint hexagonal de la Constitución: introducir `Settings(BaseSettings)` en `src/infrastructure/config/settings.py`, manejadores transversales de excepciones de dominio y correlación en `src/infrastructure/config/interceptors/`, un único Composition Root en `src/infrastructure/container.py`, y separar DTOs y controladores delgados bajo `src/infrastructure/delivery/rest/{dtos,controllers}/` retirando `src/infrastructure/api/routes.py`. Además, actualizar `main.py` para usar `lifespan` y `logging` estructurado (sin `nltk.download` al importar ni `print()`) y actualizar `Dockerfile` para pre-descargar `punkt` y `punkt_tab`.

## Technical Context

**Language/Version**: Python 3.10.12 (local) / Python 3.11-slim (`Dockerfile`), tipado estático Python 3.10+  
**Primary Dependencies**: `fastapi>=0.100.0`, `uvicorn>=0.20.0`, `pydantic-settings>=2.0.0` (agregar a `requirements.txt`), `nltk>=3.8`, `minio>=7.2.0`  
**Storage**: MinIO (`KbStorageAdapter`) conservado en endpoints `[DEPRECATED]`  
**Testing**: `unittest` / `pytest` (`PYTHONPATH=. python3 -m unittest discover -s tests -v` / `PYTHONPATH=. pytest tests/ -v`)  
**Target Platform**: Linux server (contenedor Docker `python:3.11-slim`, puerto `8000`)  
**Project Type**: Microservicio web (FastAPI) con Arquitectura Hexagonal  
**Performance Goals**: Arranque limpio sin descargas bloqueantes en runtime cuando `nltk_auto_download=False`  
**Constraints**: Mantener `GET /hello` y `POST /generate-kb` exactos en puerto `8000`; cero instanciación de adaptadores/servicios en controllers; compatibilidad servicio-a-servicio con `pubmed-integration`  
**Scale/Scope**: `settings.py`, `interceptors/`, `container.py`, `delivery/rest/{dtos,controllers}/`, actualización de `main.py`, `Dockerfile`, `requirements.txt`, retiro de `src/infrastructure/api/`

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principio | Estado Pre-Design | Estado Post-Design | Notas |
|-----------|-------------------|--------------------|-------|
| **I. Hexagonal & Clean Architecture Boundaries** | PASS | PASS | DTOs Pydantic viven exclusivamente en `delivery/rest/dtos/` con mapeo explícito hacia/desde modelos de dominio. |
| **II. Thin Use Cases & Bounded-Context Services** | PASS | PASS | Controllers solo deserializan DTOs, invocan el caso de uso inyectado y serializan la respuesta. |
| **III. Single Composition Root & Cross-Cutting** | PASS | PASS | `src/infrastructure/container.py` cablea Settings → Adapters → Services → Use Cases. Excepciones de dominio mapeadas en `interceptors/`. |
| **IV. Python Type Safety, Immutability & Hygiene** | PASS | PASS | Anotaciones completas, sin `print()`, `Settings` tipado con `BaseSettings`. |
| **V. Explicit Error Handling & Safe I/O** | PASS | PASS | Configuración centralizada en `Settings`; errores de dominio traducidos a HTTP `400`/`500`/`422`. |
| **VI. Testing Pyramid & Zero-Regression Gate** | PASS | PASS | Pruebas unitarias/integración para DTOs, Settings, Container, Exception Handlers y Controllers. |

## Project Structure

### Documentation (this feature)

```text
specs/003-delivery-container-and-settings/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── rest-delivery.md
└── tasks.md             # Generado por /speckit-tasks
```

### Source Code (repository root)

```text
src/
└── infrastructure/
    ├── config/
    │   ├── __init__.py
    │   ├── settings.py                         # Settings(BaseSettings)
    │   └── interceptors/
    │       ├── __init__.py
    │       └── exception_handlers.py           # Mapeo DomainError -> HTTP + Correlation ID middleware
    ├── container.py                            # Composition Root único
    └── delivery/
        ├── __init__.py
        └── rest/
            ├── __init__.py
            ├── dtos/
            │   ├── __init__.py
            │   ├── health_dtos.py              # HelloResponseDto
            │   └── kb_dtos.py                  # Request/Response DTOs + mapeo dominio
            └── controllers/
                ├── __init__.py
                ├── health_controller.py        # GET /hello
                └── kb_controller.py            # POST /generate-kb + rutas [DEPRECATED]
    # Retirar: src/infrastructure/api/routes.py

main.py                                         # lifespan + logging + registro de routers y exception handlers
Dockerfile                                      # RUN python -m nltk.downloader punkt punkt_tab
requirements.txt                                # Agregar pydantic-settings>=2.0.0

tests/
├── unit/infrastructure/
│   ├── test_settings_and_container.py
│   └── test_kb_dtos.py
└── integration/infrastructure/
    └── test_rest_delivery.py
```

**Structure Decision**: Se adopta exactamente la estructura de infraestructura de la Constitución (`config/settings.py`, `config/interceptors/`, `container.py`, `delivery/rest/{dtos,controllers}/`), retirando `src/infrastructure/api/`.

## Complexity Tracking

> No se detectan violaciones a la Constitución que requieran justificación.
