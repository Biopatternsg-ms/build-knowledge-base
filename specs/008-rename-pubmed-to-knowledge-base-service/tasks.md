---

description: "Actionable task list for Synchronize Documentation for Consumer Service Rename (knowledge-base-service)"
---

# Tasks: Synchronize Documentation for Consumer Service Rename (`knowledge-base-service`)

**Input**: Design documents from `/specs/008-rename-pubmed-to-knowledge-base-service/`

**Prerequisites**: `plan.md` (required), `spec.md` (required for user stories), `research.md`, `quickstart.md`

**Tests**: No new test files are requested (documentation-only synchronization); existing automated test suite and grep checks are run as verification in the Polish phase.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`US1`, `US2`)
- Exact file paths are included in every task description

---

## Phase 1: Setup (Shared Verification Baseline)

**Purpose**: Confirm exact target occurrences before applying edits

- [X] T001 Confirm baseline occurrences of `pubmed-integration` across `README.md`, `documentation/`, and `.agents/` against `specs/008-rename-pubmed-to-knowledge-base-service/research.md`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure prerequisites

> No foundational code or infrastructure setup is required for this documentation-only synchronization. All user stories may proceed immediately after Phase 1.

**Checkpoint**: Foundation ready — user story implementation can begin immediately in parallel.

---

## Phase 3: User Story 1 - Update Core Service Documentation to Reflect Consumer Rename (Priority: P1) 🎯 MVP

**Goal**: Update `README.md`, `documentation/architecture.md`, and `documentation/flow.md` so all references to the calling consumer service use `knowledge-base-service` and Mermaid diagrams remain syntactically valid.

**Independent Test**: Run `grep -rni "pubmed-integration" README.md documentation/` (must return 0 matches), confirm `knowledge-base-service` appears in all 3 files, and verify Mermaid blocks contain valid `KBS`/`UC_KBS` identifiers with zero dangling `PI`/`UC_PI` aliases.

### Implementation for User Story 1

- [X] T002 [P] [US1] Replace `pubmed-integration` with `knowledge-base-service` at lines 31 and 258 in `README.md` while preserving `POST /generate-kb` documentation and domain terms (`PubMed`, `pmid`, `pubmedIds`)
- [X] T003 [P] [US1] Replace `pubmed-integration` with `knowledge-base-service` and rename Mermaid aliases `PI`/`UC_PI` to `KBS`/`UC_KBS` in `documentation/architecture.md` while preserving `graph TB` syntax and `pubmed_results`
- [X] T004 [P] [US1] Replace `pubmed-integration` with `knowledge-base-service` and rename Mermaid participant alias `PI` to `KBS` across all sequence arrows in `documentation/flow.md` while preserving `sequenceDiagram` syntax and `pubmed_results`

**Checkpoint**: User Story 1 is complete and independently verifiable (MVP).

---

## Phase 4: User Story 2 - Align Agent & Use-Case Reference Documentation (Priority: P2)

**Goal**: Update agent-facing use-case documentation under `.agents/` so automated workflows reference `knowledge-base-service` with zero stale occurrences.

**Independent Test**: Run `grep -rni "pubmed-integration" .agents/` (must return 0 matches) and confirm `.agents/use_cases/GENERATE_KB.md` references `knowledge-base-service` while preserving all DTO contracts and Mermaid flowchart syntax.

### Implementation for User Story 2

- [X] T005 [P] [US2] Replace `pubmed-integration` with `knowledge-base-service` at line 11 in `.agents/use_cases/GENERATE_KB.md` while preserving all DTO contracts, flowchart syntax, and error-handling tables

**Checkpoint**: User Stories 1 and 2 are both complete and independently verified.

---

## Phase 5: Polish & Cross-Cutting Concerns

**Purpose**: End-to-end Zero-Drift verification and regression check across the repository

- [X] T006 Run all grep and Mermaid integrity validation scenarios in `specs/008-rename-pubmed-to-knowledge-base-service/quickstart.md` across `README.md`, `documentation/`, `.agents/`, `src/`, and `tests/`
- [X] T007 Verify zero unintended changes to source/tests (`git diff --stat src/ tests/`) and run existing automated regression checks (`PYTHONPATH=. pytest tests/ -v`) per `specs/008-rename-pubmed-to-knowledge-base-service/quickstart.md`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — starts immediately.
- **Foundational (Phase 2)**: None required — unblocked immediately.
- **User Story 1 (Phase 3)** and **User Story 2 (Phase 4)**: Both depend only on Phase 1 and touch completely disjoint files, so they can execute in parallel or sequentially (`P1 → P2`).
- **Polish (Phase 5)**: Depends on completion of User Stories 1 and 2 (`T002`–`T005`).

### Parallel Opportunities

- `T002`, `T003`, `T004` (User Story 1) and `T005` (User Story 2) all modify separate Markdown files and can be executed in parallel in a single pass.

```bash
# Parallel execution example for US1 + US2:
Task: "T002 [P] [US1] Update README.md"
Task: "T003 [P] [US1] Update documentation/architecture.md"
Task: "T004 [P] [US1] Update documentation/flow.md"
Task: "T005 [P] [US2] Update .agents/use_cases/GENERATE_KB.md"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1 (`T001`).
2. Complete Phase 3 (`T002`–`T004`) to synchronize core service documentation (`README.md`, `documentation/architecture.md`, `documentation/flow.md`).
3. Validate User Story 1 independently before proceeding to User Story 2.

### Full Incremental Delivery

1. Execute `T002`–`T004` (US1 — MVP) and `T005` (US2) in parallel.
2. Execute Phase 5 (`T006`–`T007`) to confirm zero stale references, valid Mermaid diagrams, and zero regressions.
