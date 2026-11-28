# Research: Pirámide de Pruebas Automatizadas y Puerta de Calidad en CI

**Feature**: `006-testing-pyramid-and-quality-gate`  
**Date**: 2026-11-28

## 1. Inventario de Pruebas Existentes vs Brechas REQ-006

- **Decision**: Conservar las pruebas unitarias e integración existentes creadas en `001`–`003`, eliminar `tests/test_dummy.py`, completar los casos parametrizados faltantes (biotipos, relaciones simétricas/direccionales, documentos sin eventos) y añadir pruebas de integración dedicadas para `POST /generate-kb` (contrato JSON 200 y validación 422) y `GET /hello` en `tests/integration/infrastructure/test_kb_controller.py` y `test_health_controller.py`.
- **Rationale**: Ya existen 27 casos base bajo `tests/unit/` y `tests/integration/infrastructure/test_rest_delivery.py` escritos con `unittest.TestCase` (compatible nativamente tanto con `unittest` como con `pytest`). Sin embargo, aún permanece `tests/test_dummy.py`, falta cobertura HTTP `200` completo de `POST /generate-kb` y `422` de validación Pydantic, y faltan casos parametrizados explícitos para documentos sin eventos y todos los biotipos.
- **Alternatives considered**: Reescribir todas las pruebas existentes a funciones puras `pytest`. Descartado para no descartar trabajo válido ya verificado y mantener compatibilidad dual `pytest` + `unittest` mediante `self.subTest`.

## 2. Dependencias de Desarrollo (`requirements-dev.txt`)

- **Decision**: Crear `requirements-dev.txt` con `pytest>=8.0.0` y `httpx>=0.27.0` (requerido por `fastapi.testclient.TestClient`).
- **Rationale**: Mantiene `requirements.txt` limpio para producción (Principio IV / Higiene de Dependencias) y permite instalar dependencias de prueba de forma reproducible en local y en CI.
- **Alternatives considered**: Agregar `pytest` y `httpx` a `requirements.txt`. Descartado para no engrosar la imagen de producción.

## 3. Puerta de Calidad en `jenkins/Jenkinsfile`

- **Decision**: Incorporar `stage('Test')` entre `Build Docker Image` y `Deploy Application` ejecutando `PYTHONPATH=. pytest tests/ -v` dentro de un contenedor efímero (`docker run --rm`) de la imagen recién construida tras instalar `requirements-dev.txt`.
- **Rationale**: Garantiza aislamiento del entorno del host Jenkins, prueba exactamente la imagen que se va a desplegar y aborta el pipeline automáticamente ante cualquier fallo antes de detener o reemplazar el contenedor en producción.
- **Alternatives considered**: Ejecutar `pytest` directamente en el agente Jenkins. Descartado por riesgo de inconsistencia de versión de Python/dependencias en el host.
