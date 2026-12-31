# Flujo del Sistema KB — Build Knowledge Base

## Flujo Principal: Generación Stateless de Base de Conocimiento

El servicio opera de forma **100% stateless**: recibe un documento PubTator por HTTP (`POST /generate-kb`), procesa entidades, eventos, sinónimos y alineaciones en memoria, y devuelve el resultado JSON estructurado a `knowledge-base-service` para su consolidación y almacenamiento en **MongoDB**.

```mermaid
sequenceDiagram
    autonumber
    participant KBS as knowledge-base-service
    participant CTRL as kb_controller (POST /generate-kb)
    participant UC as GenerateKbUseCaseImpl
    participant NORM as EntityNormalizationService
    participant EVT as EventExtractionService
    participant SYN as SynonymAggregationService
    participant ALN as AlignmentReportService
    participant MONGO as MongoDB

    KBS->>MONGO: Lee pubmed_results y pubtator_results por pipelineId
    loop Por cada documento PubTator
        KBS->>CTRL: POST /generate-kb (PubTatorDocumentRequest)
        CTRL->>CTRL: Valida DTO y convierte a PubTatorDocument
        CTRL->>UC: execute(document)
        UC->>UC: Valida pipeline_id y pmid no vacíos
        UC->>NORM: normalize(document, abstract)
        NORM-->>UC: NormalizedEntitiesResult
        UC->>EVT: extract(document, abstract, normalized) + to_kb_events()
        EVT-->>UC: tuple[KbEvent, ...]
        UC->>SYN: aggregate(normalized, records)
        SYN-->>UC: dict[str, tuple[str, ...]]
        UC->>ALN: build()
        ALN-->>UC: AlignmentResult
        UC-->>CTRL: KnowledgeBaseResult
        CTRL-->>KBS: HTTP 200 (GenerateKbResponseDto JSON)
        KBS->>MONGO: Persiste KB consolidado del pipeline
    end
```

---

## Endpoints Activos

| Método | Ruta | Descripción | Consumidor |
|---|---|---|---|
| `GET` | `/hello` | Verificación de estado del servicio (`status: "active"`) | Monitoreo / Gateway |
| `POST` | `/generate-kb` | Genera la Base de Conocimiento JSON para un documento PubTator | `knowledge-base-service` |

---

## Reglas de Negocio

1. **`pipelineId` y `pmid` obligatorios**: Si alguno llega vacío o solo con espacios, `GenerateKbUseCaseImpl` lanza `InvalidDocumentError` (mapeado a `HTTP 400`).
2. **Normalización y escape**: Los nombres estándar y menciones escapan comillas simples (`'` → `\'`) y se normalizan a mayúsculas.
3. **Mapeo de biotipos**: `gene → protein`, `chemical → ligand`, `disease → disease`, `variant → variant`, `species → species`, `cellline → cellline`.
4. **Relaciones simétricas**: `positive_correlation` y `negative_correlation` generan el evento directo y su inverso `(second, relation, first)`. Las relaciones direccionales generan un único evento.
5. **Selección de oraciones y respaldo**: Si ninguna oración contiene simultáneamente sujeto y objeto, se utiliza el `abstract` completo (`title + "\n" + text`) como respaldo.
6. **Sinónimos**: Solo se incluyen en `synonyms` las entidades que participan en al menos un evento extraído.

---

## Estructura de Directorios del Proyecto

```text
build-knowledge-base/
├── documentation/
│   ├── architecture.md               # Arquitectura hexagonal del servicio
│   └── flow.md                       # Flujo stateless y reglas de negocio
├── .agents/
│   └── use_cases/
│       └── GENERATE_KB.md            # Especificación viva del caso de uso principal
├── src/
│   ├── domain/
│   │   ├── exceptions/
│   │   ├── models/
│   │   └── ports/
│   ├── application/
│   │   ├── services/knowledge_base/
│   │   └── use_cases/
│   └── infrastructure/
│       ├── adapters/nlp/
│       ├── config/
│       │   └── interceptors/
│       ├── container.py
│       ├── delivery/rest/
│       │   ├── controllers/
│       │   └── dtos/
│       └── repositories/
├── tests/
│   ├── unit/
│   └── integration/
├── jenkins/Jenkinsfile               # Pipeline: Build -> Test -> Deploy
├── Dockerfile
├── main.py
├── pyproject.toml
├── requirements.txt
└── requirements-dev.txt
```
