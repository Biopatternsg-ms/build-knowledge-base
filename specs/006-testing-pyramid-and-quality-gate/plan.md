# Implementation Plan: Pirámide de Pruebas Automatizadas y Puerta de Calidad en CI

**Branch**: `006-testing-pyramid-and-quality-gate` | **Date**: 2026-11-28 | **Spec**: [spec.md](file:///home/yacson/Proyectos/biopatternsg-ms/services/build-knowledge-base/specs/006-testing-pyramid-and-quality-gate/spec.md)

**Input**: Feature specification from `/specs/006-testing-pyramid-and-quality-gate/spec.md`

## Summary

Completar la pirámide de pruebas automatizadas del microservicio eliminando `tests/test_dummy.py`, declarando las dependencias de desarrollo (`pytest`, `httpx`) en `requirements-dev.txt`, añadiendo casos parametrizados de cobertura completa (todos los biotipos, relaciones direccionales vs simétricas, documentos sin eventos) en los servicios de aplicación, incorporando pruebas de integración HTTP completas para `GET /hello` y `POST /generate-kb` (`test_health_controller.py` y `test_kb_controller.py`), y agregando una etapa obligatoria `Test` en `jenkins/Jenkinsfile` previa al despliegue.

## Technical Context

**Language/Version**: Python 3.11  
**Primary Dependencies**: Producción (`fastapi`, `uvicorn`, `pydantic-settings`, `nltk`); Desarrollo (`pytest>=8.0.0`, `httpx>=0.27.0` en `requirements-dev.txt`)  
**Storage**: N/A  
**Testing**: `pytest` / `unittest` (patrón AAA, determinista, sin red)  
**Target Platform**: Linux / Docker / Jenkins CI  
**Project Type**: Web service (Microservicio REST con Arquitectura Hexagonal)  
**Performance Goals**: Ejecución de pruebas unitarias en < 5 segundos  
**Constraints**: Cero llamadas de red en pruebas unitarias; aborto automático de despliegue en CI ante cualquier fallo  
**Scale/Scope**: 1 nuevo archivo `requirements-dev.txt`, eliminación de `tests/test_dummy.py`, ampliación de pruebas unitarias e integración, y actualización de `jenkins/Jenkinsfile`

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Hexagonal & Clean Architecture Boundaries**: PASS — Cada capa se prueba de forma aislada respetando puertos y adaptadores.
- **II. Thin Use Cases & Bounded-Context Services**: PASS — Servicios probados en aislamiento; casos de uso probados con dobles.
- **III. Single Composition Root & Centralized Cross-Cutting Concerns**: PASS — Pruebas de integración validan `app` cableada desde `container.py` e interceptores.
- **IV. Python Type Safety, Immutability & Language Hygiene**: PASS — Todos los nuevos archivos de prueba incluirán cabecera Apache 2.0 y anotaciones de tipo completas.
- **V. Explicit Error Handling, Observability & Safe I/O**: PASS — Se prueban mapeos de `InvalidDocumentError` y `TokenizationError`.
- **VI. Testing Pyramid & Zero-Regression Quality Gate**: PASS — Cumple íntegramente el principio al completar todas las capas y habilitar el Quality Gate en CI.

*Post-Phase 1 Re-check*: Sin violaciones.

## Project Structure

### Documentation (this feature)

```text
specs/006-testing-pyramid-and-quality-gate/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── ci-quality-gate-contract.md
└── tasks.md
```

### Source Code (repository root)

```text
requirements-dev.txt                                                                   # CREAR: pytest, httpx
jenkins/Jenkinsfile                                                                    # EDITAR: stage('Test') previo a Deploy
tests/
├── test_dummy.py                                                                      # ELIMINAR
├── unit/
│   ├── domain/                                                                        # Existente (completo)
│   ├── application/
│   │   ├── services/knowledge_base/
│   │   │   ├── test_entity_normalization_service.py                                   # EDITAR: parametrizar todos los biotipos y escape
│   │   │   └── test_event_extraction_service.py                                       # EDITAR: parametrizar direccionales vs simétricas y doc sin eventos
│   │   └── ...                                                                        # Existente
│   └── infrastructure/                                                                # Existente
└── integration/infrastructure/
    ├── test_health_controller.py                                                      # CREAR: integración GET /hello
    ├── test_kb_controller.py                                                          # CREAR: integración POST /generate-kb (200, 400, 422, 404 retirados)
    └── test_rest_delivery.py                                                          # Existente
```

**Structure Decision**: Se mantiene compatibilidad con `unittest` y `pytest` en todas las pruebas (usando `unittest.TestCase` + `self.subTest` y `fastapi.testclient.TestClient`) para que funcionen tanto en CI con `pytest` como en entornos mínimos con `python3 -m unittest`.

## Complexity Tracking

No aplica: no existen violaciones a la constitución.
