# Quickstart & Validation Guide: Estandarización de Tipado e Higiene

**Feature**: `005-python-typing-and-code-hygiene`  
**Date**: 2026-11-28

## 1. Verificación de Reglas Prohibidas y Cabeceras

```bash
grep -rnE --exclude-dir=__pycache__ "\b(List|Dict|Tuple|Optional|Any)\b|print\(|except:|import \*" src/ tests/ main.py
```
**Resultado esperado**: Sin coincidencias (código de salida `1`).

```bash
for f in $(find src tests main.py -name "*.py" | sort); do head -n 5 "$f" | grep -q "Apache License" || echo "NO_LICENSE: $f"; done
```
**Resultado esperado**: Sin salida.

## 2. Verificación AST de Anotaciones de Tipo Completas

```bash
python3 -c '
import ast, pathlib, sys
errors = 0
for p in sorted(list(pathlib.Path("src").rglob("*.py")) + list(pathlib.Path("tests").rglob("*.py")) + [pathlib.Path("main.py")]):
    tree = ast.parse(p.read_text())
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.returns is None:
                print(f"MISSING_RETURN: {p}:{node.lineno} {node.name}"); errors += 1
            for arg in node.args.args + node.args.kwonlyargs:
                if arg.arg not in ("self", "cls") and arg.annotation is None:
                    print(f"MISSING_ARG: {p}:{node.lineno} {node.name}({arg.arg})"); errors += 1
sys.exit(1 if errors else 0)
'
```
**Resultado esperado**: Código de salida `0`, sin funciones ni parámetros sin anotar.

## 3. Suite de Pruebas Automatizadas

```bash
PYTHONPATH=. python3 -m unittest discover -s tests -p "test_*.py" -v
```
**Resultado esperado**: 100% de las pruebas ejecutadas pasan sin errores.
