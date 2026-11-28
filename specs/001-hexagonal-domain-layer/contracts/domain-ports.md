# Domain Contracts: Puertos y Excepciones (`src/domain/ports/` & `src/domain/exceptions/`)

**Feature**: `001-hexagonal-domain-layer` | **Date**: 2026-11-28

Este documento especifica los contratos internos expuestos por la capa de dominio hacia la capa de aplicación e implementados por los adaptadores de infraestructura.

---

## 1. Puertos de Salida (`src/domain/ports/`)

### `SentenceTokenizerPort` (`src/domain/ports/sentence_tokenizer_port.py`)

Contrato abstracto para la segmentación de texto científico en oraciones.

```python
class SentenceTokenizerPort(ABC):
    @abstractmethod
    def tokenize(self, text: str) -> list[str]:
        """Segmenta un texto en una lista ordenada de oraciones."""
```

- **Precondiciones**: `text` es una cadena (`str`). Si `text` está vacío o solo contiene espacios, debe retornar `[]`.
- **Postcondiciones**: Retorna una lista de oraciones (`list[str]`).
- **Errores**: Si el motor subyacente falla al segmentar, el adaptador debe traducir el error a `TokenizationError` preservando la causa original (`raise TokenizationError(...) from exc`).

### `HelloRepositoryPort` (`src/domain/ports/hello_repository_port.py`)

Contrato abstracto migrado desde `src/model/hello_repository.py` (`HelloRepositoryInterface`).

```python
class HelloRepositoryPort(ABC):
    @abstractmethod
    def get_hello_message(self) -> HelloMessage:
        """Obtiene el objeto HelloMessage de estado."""
```

- **Postcondiciones**: Retorna una instancia inmutable de `src.domain.models.hello.HelloMessage`.

---

## 2. Excepciones de Dominio (`src/domain/exceptions/domain_exceptions.py`)

```text
Exception
└── DomainError
    ├── InvalidDocumentError
    └── TokenizationError
```

- **`DomainError`**: Excepción base para todos los errores de negocio del dominio.
- **`InvalidDocumentError`**: Se lanza cuando un `PubTatorDocument` carece de datos obligatorios o viola invariantes de negocio.
- **`TokenizationError`**: Se lanza cuando falla la segmentación de texto en oraciones a través de `SentenceTokenizerPort`.
