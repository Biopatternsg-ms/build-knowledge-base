# REST API Contract: Retiro de Endpoints Deprecados

**Feature**: `004-legacy-cleanup-and-security-hygiene`  
**Date**: 2026-11-28

## Endpoints Retirados (Eliminados del Router)

Tras confirmar la ausencia de consumidores activos en `biopatternsg-ui` y `krakend-gateway`, se retiran permanentemente:

1. `GET /pipeline/{pipeline_id}/kb/{filename}` (`deprecated=True`)
2. `PUT /pipeline/{pipeline_id}/kb/{filename}` (`deprecated=True`)

Cualquier invocación futura a estas rutas retornará `404 Not Found` estándar de FastAPI.

## Endpoints Activos Preservados (Sin Cambios de Contrato)

| Método | Ruta | Caso de Uso | Descripción |
|---|---|---|---|
| `GET` | `/hello` | `GetHelloUseCase` | Verificación de estado del servicio (`status: "active"`) |
| `POST` | `/generate-kb` | `GenerateKbUseCase` | Generación *stateless* de base de conocimiento en JSON a partir de `PubTatorDocumentRequest` |
