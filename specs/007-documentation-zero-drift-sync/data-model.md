# Data Model: Artefactos Documentales Sincronizados

**Feature**: `007-documentation-zero-drift-sync`  
**Date**: 2026-11-28

Esta característica actualiza exclusivamente artefactos documentales sin modificar entidades de dominio ni código productivo:

| Documento | Acción | Alcance Sincronizado |
|---|---|---|
| `README.md` | Actualizar | Propósito *stateless*, `Settings` env vars, puertos (`8000` contenedor / `8007` host), `uvicorn` y Docker, `pytest`, ejemplos reales `GET /hello` y `POST /generate-kb` |
| `documentation/architecture.md` | Actualizar | Diagrama Mermaid Hexagonal *stateless*, tablas de capas (`domain`, `application`, `infrastructure`), `container.py`, interceptores, `Settings`, tecnologías reales |
| `documentation/flow.md` | Actualizar | Flujo único *stateless* `pubmed-integration` -> `build-knowledge-base` -> MongoDB, reglas de negocio reales, estructura de directorios actualizada |
| `.agents/use_cases/GENERATE_KB.md` | Crear | Objetivo de negocio, Request/Response DTOs, diagrama de orquestación, 4 servicios de aplicación, simetría/fallback, errores y pruebas |
