# Data Model: Estandarización de Tipado, Observabilidad e Higiene de Código

**Feature**: `005-python-typing-and-code-hygiene`  
**Date**: 2026-11-28

## Nuevo DTO Tipado en Capa Delivery REST

### `AlignedCollectionDto` (`src/infrastructure/delivery/rest/dtos/kb_dtos.py`)

Reemplaza los campos sin esquema `dict[str, Any]` en `AlignedResponseDto`:

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| `items` | `list[str]` | Lista de identificadores de objetos alineados o no alineados | Requerido |
| `count` | `int` | Cantidad total de elementos en `items` | Requerido (`>= 0`) |

### `AlignedResponseDto` (Actualizado)

- `aligned: list[str]`
- `no_aligned: list[str]`
- `aligned_as: list[list[str]]`
- `aligned_objs: AlignedCollectionDto` (antes `dict[str, Any]`)
- `no_aligned_objs: AlignedCollectionDto` (antes `dict[str, Any]`)

**Compatibilidad JSON**: La serialización resultante (`{"items": [], "count": 0}`) es 100% idéntica al contrato HTTP previo.
