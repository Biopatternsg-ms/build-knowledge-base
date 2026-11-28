# Implementation Plan: Limpieza de Código Legado, Endpoints Deprecados e Higiene de Seguridad

**Branch**: `004-legacy-cleanup-and-security-hygiene` | **Date**: 2026-11-28 | **Spec**: [spec.md](file:///home/yacson/Proyectos/biopatternsg-ms/services/build-knowledge-base/specs/004-legacy-cleanup-and-security-hygiene/spec.md)

**Input**: Feature specification from `/specs/004-legacy-cleanup-and-security-hygiene/spec.md`

## Summary

Eliminar por completo las credenciales hardcodeadas de MinIO, retirar los endpoints deprecados de almacenamiento por pipeline (`GET`/`PUT /pipeline/{pipeline_id}/kb/{filename}`) tras haber verificado que no existen consumidores activos en `biopatternsg-ui` ni `krakend-gateway`, suprimir todo el código legado/muerto (`src/legacy/`, `src/infrastructure/storage/`, `src/infrastructure/generator/`, `download_kb_use_case.py`, `upload_kb_use_case.py`, `UploadKbResponseDto` e importaciones asociadas), y depurar `requirements.txt`, `Dockerfile` y `jenkins/Jenkinsfile` para reflejar únicamente la operación *stateless* del servicio.

## Technical Context

**Language/Version**: Python 3.11 (`python:3.11-slim` en `Dockerfile`)  
**Primary Dependencies**: `fastapi>=0.100.0`, `uvicorn>=0.20.0`, `pydantic-settings>=2.0.0`, `nltk>=3.8`  
**Storage**: N/A (servicio completamente *stateless*; se retira MinIO)  
**Testing**: `unittest` / `pytest` (`tests/unit/`, `tests/integration/`)  
**Target Platform**: Linux server / Docker container  
**Project Type**: Web service (Microservicio REST con Arquitectura Hexagonal)  
**Performance Goals**: Sin degradación sobre los endpoints activos `GET /hello` y `POST /generate-kb`  
**Constraints**: Cero credenciales o secretos literales; cero código muerto; compatibilidad 100% con consumidores activos (`POST /generate-kb`)  
**Scale/Scope**: Limpieza acotada a archivos de infraestructura, aplicación legacy, pruebas de integración/contenedor, `requirements.txt`, `Dockerfile` y `jenkins/Jenkinsfile`

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Hexagonal & Clean Architecture Boundaries**: PASS — Se eliminan adaptadores legados (`src/infrastructure/storage/`, `src/infrastructure/generator/`) y código archivado (`src/legacy/`), manteniendo `src/domain/` 100% libre de dependencias externas.
- **II. Thin Use Cases & Bounded-Context Services**: PASS — Se eliminan los casos de uso planos heredados (`download_kb_use_case.py`, `upload_kb_use_case.py`), dejando únicamente `src/application/use_cases/` y `src/application/services/knowledge_base/`.
- **III. Single Composition Root & Centralized Cross-Cutting Concerns**: PASS — `src/infrastructure/container.py` conserva únicamente los proveedores activos (`get_settings`, `get_sentence_tokenizer_adapter`, `get_hello_repository`, `get_generate_kb_use_case`, `get_hello_use_case`).
- **IV. Python Type Safety, Immutability & Language Hygiene**: PASS — Se elimina código muerto, DTOs sin uso (`UploadKbResponseDto`) e importaciones huérfanas en `kb_controller.py`.
- **V. Explicit Error Handling, Observability & Safe I/O**: PASS — Se eliminan credenciales hardcodeadas y variables de entorno `MINIO_*` obsoletas.
- **VI. Testing Pyramid & Zero-Regression Quality Gate**: PASS — Se actualizan `test_rest_delivery.py` y `test_settings_and_container.py` para eliminar la dependencia de `minio` y verificar que los flujos activos siguen pasando al 100%.

*Post-Phase 1 Re-check*: Sin violaciones ni excepciones que justificar.

## Project Structure

### Documentation (this feature)

```text
specs/004-legacy-cleanup-and-security-hygiene/
├── plan.md              # Este archivo
├── research.md          # Phase 0: verificación de consumidores e inventario de residuos
├── data-model.md        # Phase 1: artefactos retirados vs modelos activos preservados
├── quickstart.md        # Phase 1: comandos de validación post-limpieza
├── contracts/           # Phase 1: retiro de endpoints REST deprecados
│   └── rest-api-retirement.md
└── tasks.md             # Phase 2 (/speckit-tasks)
```

### Source Code (repository root)

```text
main.py                                                # Ya limpio en REQ-003 (verificar sin cambios)
requirements.txt                                       # Depurar: solo fastapi, uvicorn, pydantic-settings, nltk
Dockerfile                                             # Remover ENV MINIO_*
jenkins/Jenkinsfile                                    # Remover -e MINIO_ENDPOINT y -e MINIO_BUCKET
src/
├── domain/                                            # Intacto
├── application/
│   ├── download_kb_use_case.py                        # ELIMINAR
│   ├── upload_kb_use_case.py                          # ELIMINAR
│   ├── services/knowledge_base/                       # Intacto
│   └── use_cases/                                     # Intacto
├── infrastructure/
│   ├── adapters/nlp/                                  # Intacto
│   ├── config/                                        # Intacto
│   ├── container.py                                   # Remover providers/imports de storage y download/upload
│   ├── delivery/rest/
│   │   ├── controllers/kb_controller.py               # Remover GET/PUT /pipeline/{pipeline_id}/kb/{filename} e imports
│   │   └── dtos/
│   │       ├── __init__.py                            # Remover UploadKbResponseDto
│   │       └── kb_dtos.py                             # Remover UploadKbResponseDto
│   ├── generator/                                     # ELIMINAR directorio completo
│   ├── repositories/                                  # Intacto
│   └── storage/                                       # ELIMINAR directorio completo
└── legacy/                                            # ELIMINAR directorio completo
tests/
├── integration/infrastructure/test_rest_delivery.py   # Remover check de minio; validar 404 en rutas retiradas
└── unit/infrastructure/test_settings_and_container.py # Remover check de minio
```

**Structure Decision**: Se mantiene la arquitectura hexagonal establecida en `001`–`003`, eliminando exclusivamente los directorios y módulos legados de almacenamiento y generación anterior.

## Complexity Tracking

No aplica: no existen violaciones a la constitución.
