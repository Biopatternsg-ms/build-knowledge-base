# Implementation Plan: Sincronización de Documentación Viva (Zero-Drift)

**Branch**: `007-documentation-zero-drift-sync` | **Date**: 2026-11-28 | **Spec**: [spec.md](file:///home/yacson/Proyectos/biopatternsg-ms/services/build-knowledge-base/specs/007-documentation-zero-drift-sync/spec.md)

**Input**: Feature specification from `/specs/007-documentation-zero-drift-sync/spec.md`

## Summary

Sincronizar al 100% toda la documentación viva del servicio con la arquitectura hexagonal *stateless* implementada: reescribir `README.md` (eliminando `/generate-pathways` y documentando `GET /hello`, `POST /generate-kb`, `Settings`, puertos `8000`/`8007`, Docker y `pytest`), actualizar `documentation/architecture.md` y `documentation/flow.md` (eliminando MinIO y flujos `.pl` retirados), y crear `.agents/use_cases/GENERATE_KB.md`.

## Technical Context

**Language/Version**: Markdown / Mermaid (documentación sincronizada con Python 3.11 / FastAPI)  
**Primary Dependencies**: N/A (solo documentación)  
**Storage**: N/A  
**Testing**: Validación por `grep` de cero referencias obsoletas y verificación de existencia de documentos  
**Target Platform**: Repositorio Git / GitHub / Agentes SDD  
**Project Type**: Documentación viva de microservicio  
**Performance Goals**: N/A  
**Constraints**: Cero drift respecto al código fuente, DTOs y `Settings` vigentes; preservar cabecera Apache 2.0 en `README.md`  
**Scale/Scope**: 3 archivos actualizados (`README.md`, `documentation/architecture.md`, `documentation/flow.md`) + 1 archivo creado (`.agents/use_cases/GENERATE_KB.md`)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I–VI & Living Documentation (Zero-Drift Rule)**: PASS — Esta entrega materializa directamente la regla *Zero-Drift Documentation* de la Constitución, alineando `README.md`, `documentation/` y `.agents/use_cases/` con el código refactorizado.

*Post-Phase 1 Re-check*: Sin violaciones.

## Project Structure

### Documentation (this feature)

```text
specs/007-documentation-zero-drift-sync/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── documentation-sync-contract.md
└── tasks.md
```

### Target Files (repository root)

```text
README.md                               # ACTUALIZAR: propósito stateless, Settings, puertos 8000/8007, pytest, GET /hello, POST /generate-kb
documentation/
├── architecture.md                     # ACTUALIZAR: arquitectura hexagonal stateless sin MinIO
└── flow.md                             # ACTUALIZAR: flujo stateless hacia MongoDB en pubmed-integration
.agents/
└── use_cases/
    └── GENERATE_KB.md                  # CREAR: especificación completa del caso de uso GenerateKb
```

**Structure Decision**: Se mantienen las ubicaciones estándar del repositorio (`README.md`, `documentation/`, `.agents/use_cases/`) y se consolida el flujo en `documentation/flow.md`.

## Complexity Tracking

No aplica: no existen violaciones a la constitución.
