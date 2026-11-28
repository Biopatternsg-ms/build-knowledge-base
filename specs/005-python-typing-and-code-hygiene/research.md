# Research: Estandarización de Tipado, Observabilidad e Higiene de Código

**Feature**: `005-python-typing-and-code-hygiene`  
**Date**: 2026-11-28

## 1. Auditoría de Tipado Estático en `src/`, `tests/` y `main.py`

- **Decision**: Eliminar el único uso restante de `Any` en `src/infrastructure/delivery/rest/dtos/kb_dtos.py` (`aligned_objs` y `no_aligned_objs` como `dict[str, Any]`) introduciendo `AlignedCollectionDto(BaseModel)` con `items: list[str]` y `count: int`, y completar las anotaciones de tipo faltantes en:
  - `src/infrastructure/config/interceptors/exception_handlers.py` (`correlation_middleware`: `call_next: Callable[[Request], Awaitable[Response]]` y retorno `-> Response`).
  - `tests/integration/infrastructure/test_rest_delivery.py` (`_FailingUseCase.execute`: `document: PubTatorDocument` y retorno `-> KnowledgeBaseResult`).
  - `tests/test_dummy.py` (`test_placeholder() -> None`).
- **Rationale**: Una inspección por AST y `grep` sobre todo el repositorio confirmó que `List`, `Dict`, `Tuple`, `Optional` ya no existen en `src/` ni `tests/`, y que las 3 funciones anteriores junto con `dict[str, Any]` en `kb_dtos.py` son las únicas brechas de tipado restantes.
- **Alternatives considered**: Mantener `dict[str, Any]` en `AlignedResponseDto`. Descartado por Principio IV de la Constitución (`Any` prohibido en contratos tipados).

## 2. Auditoría de Logging, Excepciones y Licencias

- **Decision**: No se requieren cambios adicionales en loggers ni cabeceras de licencia actuales, pero se incorporará verificación automatizada en `pyproject.toml` y `quickstart.md` para prevenir regresiones.
- **Rationale**: La auditoría confirmó que el 100% de los loggers ya usan `logging.getLogger(__name__)`, el 100% de los archivos `.py` en `src/`, `tests/` y `main.py` ya incluyen la cabecera Apache 2.0, y existen 0 ocurrencias de `print(`, `except:`, `except ...: pass` o `from ... import *`.
- **Alternatives considered**: Reescribir cabeceras o loggers existentes. Innecesario dado que ya cumplen el estándar.

## 3. Configuración Estática en `pyproject.toml`

- **Decision**: Crear `pyproject.toml` en la raíz del servicio con configuración mínima estándar para `ruff` (reglas `E`, `F`, `I`, `UP`, `B`, `SIM`, `target-version = "py311"`, orden de imports isort en 3 bloques) y `mypy` (`python_version = "3.11"`, `strict = true`, `ignore_missing_imports = true` para paquetes externos sin stubs).
- **Rationale**: Permite validar el cumplimiento continuo de la Constitución (Principios IV y V) tanto en local como en CI sin afectar las dependencias de producción (`requirements.txt`).
- **Alternatives considered**: Agregar `ruff`/`mypy` a `requirements.txt`. Descartado por Higiene de Dependencias (no contaminar la imagen de producción con herramientas de desarrollo).
