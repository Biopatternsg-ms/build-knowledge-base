# Quickstart & Validation Guide: Consumer Service Rename Documentation Sync

**Feature**: `008-rename-pubmed-to-knowledge-base-service`
**Plan**: [plan.md](plan.md) | **Research**: [research.md](research.md)

---

## Prerequisites

Run all validation commands from the repository root:

```bash
cd /home/yacson/Proyectos/biopatternsg-ms/services/build-knowledge-base
```

---

## Validation Scenarios

### 1. Zero Remaining `pubmed-integration` References (SC-001)

Run a case-insensitive search across all active repository files (excluding `.git/` and historical `specs/`):

```bash
grep -rni "pubmed-integration" README.md documentation/ .agents/ src/ tests/
```

**Expected outcome**: Command exits with status `1` (zero matches found).

---

### 2. Verify `knowledge-base-service` Replacement Consistency (SC-002)

Verify all expected occurrences of `knowledge-base-service` are present across the 4 updated files:

```bash
grep -rn "knowledge-base-service" README.md documentation/ .agents/use_cases/GENERATE_KB.md
```

**Expected outcome**: Matches appear in:
- `README.md` (Service Overview + System Architecture reference)
- `documentation/architecture.md` (Visión General + Mermaid `subgraph KBS`)
- `documentation/flow.md` (Flujo Principal + Mermaid `participant KBS` + Endpoints Activos table)
- `.agents/use_cases/GENERATE_KB.md` (Objetivo de Negocio)

---

### 3. Verify Domain Terms Preserved & Mermaid Diagram Integrity (SC-003)

Confirm that `PubMed` / `pmid` / `pubmedIds` / `pubmed_results` remain intact and Mermaid blocks in `documentation/architecture.md` and `documentation/flow.md` have balanced node/participant identifiers (`KBS`, `UC_KBS`) with zero dangling `PI` or `UC_PI` references:

```bash
grep -rnE '\b(PI|UC_PI)\b' documentation/architecture.md documentation/flow.md
```

**Expected outcome**: Command exits with status `1` (no dangling `PI` or `UC_PI` aliases remain).

---

### 4. Zero Regressions in Automated Tests (SC-004)

Run the existing test suite (locally if `pytest` is installed, or via Docker):

```bash
PYTHONPATH=. pytest tests/ -v
```

**Expected outcome**: 100% of existing unit and integration tests pass and `git diff --stat src/ tests/` is empty.
