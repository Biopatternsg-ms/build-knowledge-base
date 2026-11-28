# Research: Capa Delivery REST, Composition Root y Configuración Tipada

**Feature**: `003-delivery-container-and-settings` | **Date**: 2026-11-28

## 1. Configuración Tipada con `pydantic-settings`

- **Decision**: Implementar `Settings(BaseSettings)` en `src/infrastructure/config/settings.py` usando `pydantic-settings>=2.0.0` (agregado a `requirements.txt`), con `app_name`, `app_version`, `app_port` (default `8000`), `log_level` (default `"INFO"`), y `nltk_auto_download` (default `False`).
- **Rationale**: Cumple el Principio V ("Configuration MUST be loaded through a centralized typed settings class (e.g., Pydantic `BaseSettings`)") y desactiva descargas automáticas de NLTK en producción por defecto.
- **Alternatives considered**:
  - *`os.environ.get` disperso o `dataclass` manual*: Descartado porque viola el Principio V y carece de validación automática de tipos/coerción desde variables de entorno.

## 2. Mapeo Transversal de Excepciones de Dominio

- **Decision**: Registrar manejadores globales de excepciones en `src/infrastructure/config/interceptors/exception_handlers.py` conectados a `FastAPI` mediante `register_exception_handlers(app)`:
  - `InvalidDocumentError` → HTTP `400 Bad Request`
  - `TokenizationError` → HTTP `500 Internal Server Error`
  - `DomainError` (cualquier otra subclase) → HTTP `422 Unprocessable Entity`
- **Rationale**: Centraliza la traducción de errores de negocio en un único lugar (Principio III), evitando `try/except` repetidos en los controllers.
- **Alternatives considered**:
  - *Capturar excepciones en cada controller*: Descartado por duplicar lógica transversal y violar el Principio III.

## 3. Política de Rutas Públicas y Compatibilidad Servicio-a-Servicio

- **Decision**: No exigir encabezados de usuario obligatorios en `/hello`, `/docs`, `/openapi.json`, `OPTIONS` ni bloquear llamadas internas servicio-a-servicio a `POST /generate-kb` (como las de `pubmed-integration`), manteniendo un middleware ligero de trazabilidad (`x-correlation-id` opcional que propaga o genera correlation ID en logs/respuesta).
- **Rationale**: Cumple la restricción de compatibilidad con `pubmed-integration` y el Principio III de whitelisting explícito de rutas públicas.
- **Alternatives considered**:
  - *Requerir `x-user-id` obligatorio en todas las rutas*: Descartado porque rompería las llamadas servicio-a-servicio desde `pubmed-integration`.

## 4. Composition Root (`container.py`) y Retiro de `routes.py`

- **Decision**: Crear `src/infrastructure/container.py` instanciando en orden estricto: `Settings` → Adaptadores (`NltkSentenceTokenizerAdapter`, `MockHelloRepository`, `KbStorageAdapter`) → Servicios (`EntityNormalizationService`, `EventExtractionService`, `SynonymAggregationService`, `AlignmentReportService`) → Use Cases (`GenerateKbUseCaseImpl`, `GetHelloUseCaseImpl`, `DownloadKbUseCase`, `UploadKbUseCase`), y exponer getters `get_*` para `FastAPI Depends`. Migrar las rutas hacia `src/infrastructure/delivery/rest/controllers/` (`kb_controller.py`, `health_controller.py`, más las rutas `[DEPRECATED]` de almacenamiento) y los DTOs hacia `src/infrastructure/delivery/rest/dtos/` (`kb_dtos.py`, `health_dtos.py`), eliminando `src/infrastructure/api/routes.py`.
- **Rationale**: Cumple el Principio III y mantiene 100% intactos los endpoints y contratos HTTP existentes.
- **Alternatives considered**:
  - *Mantener `routes.py` como alias*: Descartado porque el criterio de aceptación exige reemplazar `src/infrastructure/api/routes.py`.

## 5. Inicialización con `lifespan` en `main.py` y Pre-descarga en `Dockerfile`

- **Decision**: Reemplazar el bloque global de `nltk.download` y `print(...)` en `main.py` por un `asynccontextmanager` `lifespan(app: FastAPI)` que configure logging estructurado y solo ejecute `nltk.download` si `settings.nltk_auto_download` es `True`. Actualizar `Dockerfile` para ejecutar `RUN python -m nltk.downloader punkt punkt_tab`.
- **Rationale**: Elimina efectos secundarios al importar `main.py` y asegura que la imagen Docker contenga `punkt` y `punkt_tab` preinstalados.
- **Alternatives considered**:
  - *Mantener descarga en tiempo de importación*: Descartado porque ralentiza tests/importaciones y falla en entornos sin red.
