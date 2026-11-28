# Data Model: Pirámide de Pruebas Automatizadas

**Feature**: `006-testing-pyramid-and-quality-gate`  
**Date**: 2026-11-28

Esta característica no modifica modelos de dominio ni esquemas de negocio; define la **taxonomía de capas de prueba** y los **escenarios parametrizados** requeridos:

## Capas de la Pirámide (`tests/`)

| Capa | Directorio | Dobles de Prueba | Cobertura Clave |
|---|---|---|---|
| **Domain Unit** | `tests/unit/domain/` | Ninguno | Inmutabilidad (`FrozenInstanceError`), `Biotype`, jerarquía `DomainError`, contratos `ABC` |
| **Service Unit** | `tests/unit/application/services/knowledge_base/` | Mock de `SentenceTokenizerPort` | Normalización de entidades y todos los biotipos, escape `'`, extracción de eventos simétricos/direccionales, fallback al abstract, documentos sin eventos, agregación de sinónimos |
| **Use Case Unit** | `tests/unit/application/` | Mocks de servicios y puertos | Orquestación `GenerateKbUseCase` y `GetHelloUseCase`, validaciones de `InvalidDocumentError` |
| **Infrastructure Unit & Integration** | `tests/unit/infrastructure/`, `tests/integration/infrastructure/` | `TestClient(app)`, mock de `nltk.sent_tokenize` para error | `GET /hello` (`200`), `POST /generate-kb` (`200` contrato completo, `422` payload inválido, `400` error dominio), `404` rutas retiradas, `NltkSentenceTokenizerAdapter` |
