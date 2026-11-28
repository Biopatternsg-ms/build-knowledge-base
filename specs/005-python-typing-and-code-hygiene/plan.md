# Implementation Plan: Estandarización de Tipado, Observabilidad e Higiene de Código

**Branch**: `005-python-typing-and-code-hygiene` | **Date**: 2026-11-28 | **Spec**: [spec.md](file:///home/yacson/Proyectos/biopatternsg-ms/services/build-knowledge-base/specs/005-python-typing-and-code-hygiene/spec.md)

**Input**: Feature specification from `/specs/005-python-typing-and-code-hygiene/spec.md`

## Summary

Cerrar las brechas restantes de tipado estático e higiene de código en el servicio: reemplazar `dict[str, Any]` en `AlignedResponseDto` por el modelo estructurado `AlignedCollectionDto`, completar las anotaciones de tipo faltantes en `correlation_middleware` (`exception_handlers.py`), `_FailingUseCase.execute` (`test_rest_delivery.py`) y `test_placeholder` (`test_dummy.py`), y añadir `pyproject.toml` con configuración estándar de `ruff` y `mypy` para garantizar cumplimiento continuo en local y CI.

## Technical Context

**Language/Version**: Python 3.11  
**Primary Dependencies**: `fastapi>=0.100.0`, `uvicorn>=0.20.0`, `pydantic-settings>=2.0.0`, `nltk>=3.8` (sin nuevas dependencias de runtime)  
**Storage**: N/A  
**Testing**: `unittest` / `pytest` + validación estática AST / `ruff` / `mypy`  
**Target Platform**: Linux server / Docker container  
**Project Type**: Web service (Microservicio REST con Arquitectura Hexagonal)  
**Performance Goals**: Cero impacto en rendimiento de runtime  
**Constraints**: Cero `Any` explícito en contratos; 100% funciones/métodos con anotaciones de parámetros y retorno; cabeceras Apache 2.0 en todos los `.py`  
**Scale/Scope**: 4 archivos existentes a actualizar (`kb_dtos.py`, `dtos/__init__.py`, `exception_handlers.py`, `test_rest_delivery.py`, `test_dummy.py`) + creación de `pyproject.toml`

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Hexagonal & Clean Architecture Boundaries**: PASS — Sin cambios en dependencias entre capas.
- **II. Thin Use Cases & Bounded-Context Services**: PASS — Sin lógica añadida a casos de uso o controladores.
- **III. Single Composition Root & Centralized Cross-Cutting Concerns**: PASS — Solo se añaden tipos al middleware existente en `exception_handlers.py`.
- **IV. Python Type Safety, Immutability & Language Hygiene**: PASS — Elimina el último `Any` en `kb_dtos.py`, completa el 100% de anotaciones de tipo y agrega `pyproject.toml` (`ruff` + `mypy`).
- **V. Explicit Error Handling, Observability & Safe I/O**: PASS — Mantiene `logging.getLogger(__name__)` y manejo explícito de excepciones.
- **VI. Testing Pyramid & Zero-Regression Quality Gate**: PASS — Verifica tipado completo también en `tests/` y ejecuta la suite completa sin regresiones.

*Post-Phase 1 Re-check*: Sin violaciones.

## Project Structure

### Documentation (this feature)

```text
specs/005-python-typing-and-code-hygiene/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── static-quality-contract.md
└── tasks.md
```

### Source Code (repository root)

```text
pyproject.toml                                                # CREAR: configuración ruff y mypy
src/
└── infrastructure/
    ├── config/interceptors/exception_handlers.py             # EDITAR: tipar correlation_middleware
    └── delivery/rest/dtos/
        ├── __init__.py                                       # EDITAR: exportar AlignedCollectionDto
        └── kb_dtos.py                                        # EDITAR: AlignedCollectionDto, quitar Any
tests/
├── integration/infrastructure/test_rest_delivery.py          # EDITAR: tipar _FailingUseCase.execute
└── test_dummy.py                                             # EDITAR: tipar test_placeholder -> None
```

**Structure Decision**: Cambios mínimos y quirúrgicos sobre los archivos donde la auditoría AST/grep detectó brechas reales.

## Complexity Tracking

No aplica: no existen violaciones a la constitución.
