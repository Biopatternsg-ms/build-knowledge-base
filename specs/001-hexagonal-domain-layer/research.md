# Research: Capa de Dominio Pura y Estructura Hexagonal

**Feature**: `001-hexagonal-domain-layer` | **Date**: 2026-11-28

## 1. Estrategia de Inmutabilidad y Tipado en `src/domain/models/`

- **Decision**: Utilizar `@dataclass(frozen=True)` de la librería estándar `dataclasses` y `Enum` de `enum` para todos los modelos de dominio, reemplazando colecciones mutables (`list`, `dict`) por `tuple[...]` en los campos de colección cuando corresponda, y utilizando anotaciones nativas de Python 3.10+ (`str | None`, `tuple[...]`, `dict[...]`).
- **Rationale**: Garantiza cero dependencias externas en `src/domain/` (cumpliendo el Principio I de la Constitución), impide la mutación accidental tras la instanciación (Principio IV) y es 100% compatible tanto con Python 3.10.12 (entorno local) como con Python 3.11-slim (`Dockerfile`).
- **Alternatives considered**:
  - *Mantener `pydantic.BaseModel`*: Descartado porque acopla el dominio a Pydantic y viola el Principio I de la Constitución.
  - *`NamedTuple`*: Descartado porque ofrece menor expresividad para valores por defecto, herencia o validación en `__post_init__` si se requiere en el futuro.

## 2. Mapeo en la Frontera HTTP (`routes.py`) al Retirar Pydantic del Dominio

- **Decision**: Introducir DTOs de entrada Pydantic en la capa de infraestructura (`LocationRequest`, `PubTatorObjectRequest`, `PubTatorEventRequest`, `PubTatorDocumentRequest` en `src/infrastructure/api/routes.py` o módulo de DTOs) con un método/función de mapeo explícito hacia `src/domain/models/pubtator.PubTatorDocument`, manteniendo intacto el contrato JSON externo de `POST /generate-kb`.
- **Rationale**: `src/infrastructure/api/routes.py` actualmente recibe `document: PubTatorDocument` directamente como cuerpo de petición FastAPI. Al convertir `PubTatorDocument` en un `@dataclass(frozen=True)` puro de dominio, definir un DTO Pydantic en la frontera de infraestructura cumple estrictamente el Principio I ("External payloads MUST be mapped to and from domain models at the infrastructure boundary") sin alterar la API HTTP pública.
- **Alternatives considered**:
  - *Pasar el dataclass directamente a FastAPI*: Descartado porque FastAPI delegaría en Pydantic la validación de `dataclass`, mezclando preocupaciones de validación HTTP con el modelo de dominio y dificultando la evolución independiente de los nombres de campo (`pipelineId`, `normalizedId`, `relationType`).

## 3. Contratos Abstractos de Dominio (`ABC` vs `Protocol`)

- **Decision**: Definir `SentenceTokenizerPort` y `HelloRepositoryPort` usando `abc.ABC` y `@abstractmethod` en `src/domain/ports/`.
- **Rationale**: Mantiene consistencia con el patrón existente en `src/model/hello_repository.py` (`ABC` + `@abstractmethod`), hace explícita la herencia en los adaptadores concretos (como `MockHelloRepository`) y permite verificación en tiempo de instanciación si falta implementar algún método del puerto.
- **Alternatives considered**:
  - *`typing.Protocol`*: Válido para tipado estructural estático, pero menos explícito para los desarrolladores y sin validación automática de métodos faltantes al instanciar adaptadores en tiempo de ejecución.

## 4. Jerarquía de Excepciones de Dominio

- **Decision**: Crear `src/domain/exceptions/domain_exceptions.py` con una excepción base `DomainError(Exception)` y las excepciones específicas `InvalidDocumentError(DomainError)` y `TokenizationError(DomainError)`.
- **Rationale**: Centraliza los errores de negocio en el dominio (Principio V), permite que los interceptores o controladores de infraestructura traduzcan `DomainError` a códigos HTTP apropiados sin conocer detalles internos y conserva la cadena causal mediante `raise ... from exc`.
- **Alternatives considered**:
  - *Usar `ValueError` o `RuntimeError` genéricos*: Descartado porque impide distinguir errores de negocio de fallos inesperados de programación en las fronteras de la aplicación.

## 5. Alcance de la Migración y Retiro de `src/model/`

- **Decision**: Actualizar todas las importaciones actuales de `src.model.*` en `src/application/` (`generate_kb_use_case.py`, `get_hello_message.py`) y `src/infrastructure/` (`pubtator_kb_adapter.py`, `routes.py`, `mock_hello_repository.py`), y eliminar completamente el directorio `src/model/`.
- **Rationale**: Garantiza una única fuente de verdad para los modelos y puertos del dominio sin dejar código muerto ni duplicado (Principio IV).
- **Alternatives considered**:
  - *Dejar alias de compatibilidad en `src/model/`*: Descartado porque perpetúa deuda técnica y contradice el criterio de aceptación de retiro completo de `src/model/`.
