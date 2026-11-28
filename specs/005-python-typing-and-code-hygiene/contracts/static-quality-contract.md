# Static Quality & Schema Contract

**Feature**: `005-python-typing-and-code-hygiene`  
**Date**: 2026-11-28

## 1. Contrato de Respuesta HTTP (`POST /generate-kb`)

El esquema JSON emitido por `AlignedResponseDto` mantiene exactamente la misma estructura externa:

```json
{
  "aligned": [],
  "no_aligned": [],
  "aligned_as": [],
  "aligned_objs": { "items": [], "count": 0 },
  "no_aligned_objs": { "items": [], "count": 0 }
}
```

## 2. Contrato de Calidad Estática (`pyproject.toml`)

- **`ruff`**:
  - `target-version = "py311"`
  - `line-length = 100`
  - Reglas habilitadas: `E`, `F`, `I` (ordenamiento de imports stdlib/third-party/local), `UP` (sintaxis Python 3.11+), `B` (bugbear).
- **`mypy`**:
  - `python_version = "3.11"`
  - `disallow_untyped_defs = true`
  - `disallow_any_explicit = true`
  - `warn_return_any = true`
  - `ignore_missing_imports = true`
