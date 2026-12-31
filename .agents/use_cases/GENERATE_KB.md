# Use Case Specification: `GENERATE_KB`

**Use Case**: `GenerateKbUseCase` (`src/application/use_cases/generate_kb_use_case.py`)  
**Implementation**: `GenerateKbUseCaseImpl` (`src/application/use_cases/impl/generate_kb_use_case_impl.py`)  
**Endpoint**: `POST /generate-kb` (`src/infrastructure/delivery/rest/controllers/kb_controller.py`)

---

## 1. Objetivo de Negocio

Transformar un documento biomédico anotado en formato **PubTator** (`PubTatorDocument`) en una Base de Conocimiento estructurada e inmutable (`KnowledgeBaseResult`) lista para serializarse como JSON hacia `knowledge-base-service`, operando de manera completamente *stateless*.

---

## 2. Contrato de Entrada y Salida

### Request (`PubTatorDocumentRequest`)
- `pipelineId: str` (requerido, no vacío)
- `pmid: str` (requerido, no vacío)
- `title: str`
- `text: str`
- `objects: list[PubTatorObjectDto]` (`accession`, `biotype`, `identifier`, `locations`, `name`, `normalizedId`, `text`, `type`)
- `events: list[PubTatorEventDto]` (`relationType`, `role1`, `role2`)

### Response (`GenerateKbResponseDto`)
- `pipelineId: str`
- `pmid: str`
- `events: list[KbEventResponseDto]` (`event: {first, relation, second}`, `pubmedIds: list[str]`)
- `synonyms: dict[str, list[str]]`
- `aligned: AlignedResponseDto` (`aligned`, `no_aligned`, `aligned_as`, `aligned_objs: AlignedCollectionDto`, `no_aligned_objs: AlignedCollectionDto`)
- `biotypes: dict[str, str]`

---

## 3. Flujo de Orquestación

```mermaid
flowchart TD
    A["Recibe PubTatorDocument"] --> B{"pipeline_id y pmid\nno vacíos?"}
    B -- "No" --> ERR["Lanza InvalidDocumentError (HTTP 400)"]
    B -- "Sí" --> C["EntityNormalizationService.normalize()"]
    C --> D["EventExtractionService.extract()\n(usa SentenceTokenizerPort)"]
    D --> E["EventExtractionService.to_kb_events()"]
    E --> F["SynonymAggregationService.aggregate()"]
    F --> G["AlignmentReportService.build()"]
    G --> H["Retorna KnowledgeBaseResult"]
```

---

## 4. Servicios Colaboradores y Reglas de Negocio

1. **`EntityNormalizationService`**:
   - Escapa comillas simples (`'` → `\'`) y convierte tokens a mayúsculas.
   - Mapea `accession` (original y mayúsculas) a `std_name`.
   - Mapea biotipos conocidos (`gene → protein`, `chemical → ligand`, `disease`, `variant`, `species`, `cellline`).
2. **`EventExtractionService`**:
   - Tokeniza oraciones mediante `SentenceTokenizerPort` (`NltkSentenceTokenizerAdapter`).
   - Selecciona oraciones donde coexisten sujeto y objeto; si ninguna coincide, usa el abstract completo (`title + "\n" + text`) como respaldo.
   - Expande relaciones simétricas (`positive_correlation`, `negative_correlation`) generando el evento inverso.
3. **`SynonymAggregationService`**:
   - Agrega sinónimos sin duplicados (`std_name`, `identifier`, `text`) únicamente para entidades participantes en eventos.
4. **`AlignmentReportService`**:
   - Construye el `AlignmentResult` estándar.

---

## 5. Manejo de Errores

| Excepción | Causa | Código HTTP (Interceptor) |
|---|---|---|
| `InvalidDocumentError` | `pipeline_id` o `pmid` vacío | `400 Bad Request` |
| `TokenizationError` | Recurso NLTK faltante (`LookupError`) | `500 Internal Server Error` |
| `DomainError` | Otros errores de reglas de negocio | `422 Unprocessable Entity` |
| `RequestValidationError` | Payload JSON inválido | `422 Unprocessable Entity` |

---

## 6. Estrategia de Pruebas

- **Unitarias de Servicios**: `tests/unit/application/services/knowledge_base/` (parametrizadas, con `SentenceTokenizerPort` simulado).
- **Unitarias de Caso de Uso**: `tests/unit/application/test_generate_kb_use_case.py` (mocks de los 4 servicios).
- **Integración REST**: `tests/integration/infrastructure/test_kb_controller.py` y `test_rest_delivery.py` (`TestClient(app)`).
