# CI Quality Gate & HTTP Test Contract

**Feature**: `006-testing-pyramid-and-quality-gate`  
**Date**: 2026-11-28

## 1. Contrato de Pipeline CI/CD (`jenkins/Jenkinsfile`)

Orden obligatorio de etapas:
1. `Build Docker Image`
2. `Test` (Quality Gate obligatorio):
   - Ejecuta `PYTHONPATH=. pytest tests/ -v` con `requirements-dev.txt` instalado.
   - Si el código de salida es distinto de `0`, el pipeline falla y **no** ejecuta `Deploy Application`.
3. `Deploy Application`

## 2. Contrato HTTP Validado en Pruebas de Integración

- **`GET /hello`** → `200 OK` con `{"status": "active", ...}`.
- **`POST /generate-kb`** (payload válido) → `200 OK` con claves exactas:
  - `pipelineId`, `pmid`, `events`, `synonyms`, `aligned` (`aligned`, `no_aligned`, `aligned_as`, `aligned_objs: {"items": [], "count": 0}`, `no_aligned_objs: {"items": [], "count": 0}`), `biotypes`.
- **`POST /generate-kb`** (payload malformado / campos faltantes) → `422 Unprocessable Entity`.
- **`POST /generate-kb`** (`pipelineId` o `pmid` vacío) → `400 Bad Request`.
