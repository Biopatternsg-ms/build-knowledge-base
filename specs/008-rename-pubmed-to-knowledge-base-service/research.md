# Research: Synchronize Documentation for Consumer Service Rename (`knowledge-base-service`)

**Feature**: `008-rename-pubmed-to-knowledge-base-service`
**Date**: 2026-12-30

---

## 1. Repository Audit of `pubmed-integration` Occurrences

A full case-insensitive repository search (excluding `.git/` and historical `specs/001..007` directories) identified **8 exact occurrences across 4 active files**:

| File | Line(s) | Current Reference | Replacement |
|---|---|---|---|
| `README.md` | 31 | `invoked concurrently by \`pubmed-integration\` via \`POST /generate-kb\`` | `knowledge-base-service` |
| `README.md` | 258 | `integration with \`pubmed-integration\` and MongoDB.` | `knowledge-base-service` |
| `documentation/architecture.md` | 5 | `el servicio consumidor (\`pubmed-integration\`)` | `knowledge-base-service` |
| `documentation/architecture.md` | 13 | `subgraph PI["pubmed-integration (Java / Quarkus)"]` | `subgraph KBS["knowledge-base-service (Java / Quarkus)"]` |
| `documentation/flow.md` | 5 | `resultado JSON estructurado a \`pubmed-integration\`` | `knowledge-base-service` |
| `documentation/flow.md` | 10 | `participant PI as pubmed-integration` | `participant KBS as knowledge-base-service` |
| `documentation/flow.md` | 46 | `\| \`POST\` \| \`/generate-kb\` \| ... \| \`pubmed-integration\` \|` | `knowledge-base-service` |
| `.agents/use_cases/GENERATE_KB.md` | 11 | `serializarse como JSON hacia \`pubmed-integration\`` | `knowledge-base-service` |

Zero occurrences were found in `src/`, `tests/`, `Dockerfile`, `jenkins/`, `pyproject.toml`, `requirements*.txt`, or any other file under `.agents/`.

---

## 2. Design Decisions

### Decision 1: Mermaid Diagram Alias Naming (`PI` → `KBS`)
- **Decision**: Rename the Mermaid diagram node/participant alias from `PI` (and `UC_PI` in `documentation/architecture.md`) to `KBS` (and `UC_KBS`), updating every edge referencing `PI`/`UC_PI` within the same Mermaid block.
- **Rationale**: Keeps diagram internal identifiers consistent with the renamed service (`knowledge-base-service`) while preserving valid Mermaid `graph TB` and `sequenceDiagram` syntax.
- **Alternatives considered**: Keeping `PI` as an internal alias while only changing the display label. Rejected because leaving `PI` inside the diagram source leaves an outdated abbreviation of `pubmed-integration` in the documentation.

### Decision 2: Preservation of Domain Identifiers (`PubMed`, `pmid`, `pubmedIds`, `pubmed_results`)
- **Decision**: Preserve all references to the external scientific literature database (`PubMed`), article identifiers (`pmid`, `pubmedIds`), and MongoDB collection names (`pubmed_results`, `pubtator_results`).
- **Rationale**: These represent domain concepts and external database/collection names, not the renamed microservice.
- **Alternatives considered**: Broad search-and-replace of `pubmed`. Rejected because it would corrupt domain terminology, API fields, and MongoDB collection documentation.

### Decision 3: Scope Boundary for Historical Feature Specs (`specs/001..007`)
- **Decision**: Do not modify historical planning/specification records under `specs/001-hexagonal-domain-layer` through `specs/007-documentation-zero-drift-sync`.
- **Rationale**: Completed feature directories are immutable historical records of past work; only active documentation (`README.md`, `documentation/`, `.agents/`) is synchronized under Zero-Drift governance.
- **Alternatives considered**: Retroactively editing closed specs. Rejected because it alters historical audit trails unnecessarily.
