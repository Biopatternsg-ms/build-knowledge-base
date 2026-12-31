# Feature Specification: Synchronize Documentation for Consumer Service Rename (`knowledge-base-service`)

**Feature Branch**: `008-rename-pubmed-to-knowledge-base-service`

**Created**: 2026-12-30

**Status**: Draft

**Input**: User description: "basado en /home/yacson/Proyectos/biopatternsg-ms/SDD/build_knowledge_base/008-rename-pubmed-to-knowledge-base-service"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Update Core Service Documentation to Reflect Consumer Rename (Priority: P1)

As a platform engineer or stakeholder consulting the `build-knowledge-base` documentation, I need all references to the calling consumer service to consistently use its new name (`knowledge-base-service`) instead of the retired name (`pubmed-integration`) so that onboarding, system diagrams, and operational guides accurately reflect the current ecosystem.

**Why this priority**: The main service overview, architecture overview, and request flow guides are the primary entry points for understanding how `build-knowledge-base` interacts with the rest of the platform. Outdated service names cause confusion during integration, debugging, and cross-team coordination.

**Independent Test**: Can be fully verified by inspecting the service overview, architecture guide, and flow guide to confirm every reference to the consumer service uses `knowledge-base-service`, zero occurrences of `pubmed-integration` remain, and all visual diagrams and endpoint documentation remain valid and readable.

**Acceptance Scenarios**:

1. **Given** the service overview, architecture guide, and flow guide currently refer to `pubmed-integration` as the calling service, **When** the documentation synchronization is applied, **Then** every mention of the consumer service in prose, tables, and diagrams displays `knowledge-base-service` instead of `pubmed-integration`.
2. **Given** the architecture and flow guides include visual workflow diagrams and endpoint reference sections, **When** the consumer service name is updated, **Then** all diagram syntax remains valid and renderable and all documented service capabilities and contracts remain unchanged.

---

### User Story 2 - Align Agent & Use-Case Reference Documentation (Priority: P2)

As an autonomous agent or engineer relying on internal agent guides and use-case specifications, I need all agent-facing documentation within `build-knowledge-base` to reference `knowledge-base-service` so that automated planning, specification, and code-review workflows never propagate the obsolete service name.

**Why this priority**: Agent-facing specifications guide future automated changes; leaving stale references in use-case documentation causes drift to re-enter new plans and pull requests.

**Independent Test**: Can be fully verified by searching all agent-facing documentation files in the repository and confirming zero references to `pubmed-integration` remain while all use-case contracts and rules stay intact.

**Acceptance Scenarios**:

1. **Given** internal use-case documentation references `pubmed-integration` as the consumer of generated knowledge bases, **When** the agent-facing documentation is updated, **Then** all such references use `knowledge-base-service` with no unintended alterations to business rules or contracts.
2. **Given** all other agent governance and rule guides are intended to remain service-agnostic, **When** the repository is audited for `pubmed-integration`, **Then** zero occurrences exist across the entire `.agents/` directory.

---

### Edge Cases

- What happens if case variations (such as `PubMed-Integration` or `PUBMED-INTEGRATION`) or diagram participant aliases (such as `PI`) appear alongside the consumer service name? Case-insensitive verification must confirm no stale consumer service names remain, while diagram participant labels remain readable and valid.
- What happens to mentions of the external scientific database "PubMed" or "PubMed IDs" (`pmid`, `pubmedIds`)? These refer to the external literature domain and data fields—NOT the renamed consumer microservice—and MUST NOT be modified.
- What happens to historical specification records in previously archived/completed feature directories? Historical spec records document past decisions and are outside the scope of active documentation synchronization.
- What happens to `build-knowledge-base`'s own service identity, capabilities, or runtime behavior? None of its own names, contracts, or behaviors may change as a side effect of this documentation update.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Active service documentation (`README.md`, `documentation/architecture.md`, and `documentation/flow.md`) MUST replace every reference to the consumer microservice `pubmed-integration` with `knowledge-base-service`.
- **FR-002**: All agent-facing documentation under `.agents/` (including `.agents/use_cases/GENERATE_KB.md`) MUST replace every reference to `pubmed-integration` with `knowledge-base-service`.
- **FR-003**: All visual diagrams in architecture and flow documentation MUST retain valid diagram structure and renderability after the rename.
- **FR-004**: All documented service contracts, payloads, and endpoint descriptions for `build-knowledge-base` MUST remain accurate and unchanged in behavior.
- **FR-005**: Domain references to the external PubMed literature source and identifiers (`PubMed`, `pmid`, `pubmedIds`) MUST be preserved untouched.
- **FR-006**: The service's own name (`build-knowledge-base`), runtime behavior, and existing automated test suite MUST remain completely unaffected with zero regressions.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A case-insensitive search across all active service documentation and `.agents/` files returns `0` occurrences of `pubmed-integration`.
- **SC-002**: 100% of consumer-service references across `README.md`, `documentation/`, and `.agents/` consistently display `knowledge-base-service`.
- **SC-003**: 100% of existing visual diagrams in active documentation remain syntactically valid with zero broken labels or malformed blocks.
- **SC-004**: 100% of existing automated verification checks pass with zero regressions after the documentation changes are applied.

## Assumptions

- This change is strictly a coordinated documentation synchronization (`REQ-BKB-RENAME-01`) paired with the consumer service rename (`REQ-KBS-RENAME-01`) in the ecosystem.
- `build-knowledge-base` is stateless and maintains no outbound runtime configuration pointing to `knowledge-base-service`; therefore, no runtime configuration or source code modifications are required.
- Historical feature folders under `specs/` (prior to `008`) are preserved as historical records and are out of scope for renaming.
- Renaming `build-knowledge-base` itself or altering its public contract is explicitly out of scope.
