<!--
Copyright © 2026 biopatternsg (biopatternsg@gmail.com)

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
-->
# Build Knowledge Base Service (`build-knowledge-base`)

Microservicio **stateless** construido con **FastAPI** y **Arquitectura Hexagonal** que transforma documentos biomédicos anotados en formato **PubTator** en una Base de Conocimiento estructurada en **JSON** (eventos regulatorios, sinónimos, alineaciones y biotipos), consumida por `pubmed-integration` para su persistencia en MongoDB.

---

## Arquitectura y Documentación

- [Arquitectura del Sistema](documentation/architecture.md)
- [Flujo de Generación de Knowledge Base](documentation/flow.md)
- [Especificación del Caso de Uso `GENERATE_KB`](.agents/use_cases/GENERATE_KB.md)

---

## Configuración y Variables de Entorno (`Settings`)

La configuración se centraliza en `src/infrastructure/config/settings.py` mediante `pydantic-settings`:

| Variable | Tipo | Valor por defecto | Descripción |
|---|---|---|---|
| `APP_NAME` | `str` | `"Build Knowledge Base Service"` | Nombre de la aplicación FastAPI |
| `APP_VERSION` | `str` | `"1.0.0"` | Versión expuesta en OpenAPI y `/hello` |
| `APP_PORT` | `int` | `8000` | Puerto interno del servidor |
| `LOG_LEVEL` | `str` | `"INFO"` | Nivel de logging (`INFO`, `DEBUG`, `WARNING`, `ERROR`) |
| `NLTK_AUTO_DOWNLOAD` | `bool` | `false` | Descarga automática de `punkt`/`punkt_tab` al arrancar (en Docker ya vienen preinstalados) |

> **Puertos**: El contenedor expone internamente el puerto `8000` (`Dockerfile`). En despliegue (`jenkins/Jenkinsfile`), se publica en el puerto `8007` del host (`-p 8007:8000`).

---

## Ejecución Local

1. **Crear y activar entorno virtual**:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. **Instalar dependencias de producción y desarrollo**:
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt
   ```

3. **Descargar recursos NLTK (una sola vez en local)**:
   ```bash
   python -m nltk.downloader punkt punkt_tab
   ```

4. **Levantar el servidor**:
   ```bash
   PYTHONPATH=. uvicorn main:app --host 0.0.0.0 --port 8007 --reload
   ```

---

## Ejecución con Docker

```bash
docker build -t build-knowledge-base:latest .
docker run -d --name build-knowledge-base -p 8007:8000 build-knowledge-base:latest
```

---

## Pruebas Automatizadas

Ejecutar la pirámide completa de pruebas (unitarias e integración) con `pytest`:

```bash
PYTHONPATH=. pytest tests/ -v
```

---

## Endpoints Activos

### 1. `GET /hello`

Verifica el estado del servicio.

**Respuesta (`200 OK`)**:
```json
{
  "message": "hello",
  "version": "1.0.0",
  "status": "active"
}
```

### 2. `POST /generate-kb`

Transforma un documento PubTator en una Base de Conocimiento estructurada en JSON (sin persistencia local ni en almacenamiento de objetos).

**Solicitud (`application/json`)**:
```json
{
  "pipelineId": "pipe-123",
  "pmid": "12345",
  "title": "TP53 activates P21",
  "text": "TP53 activates P21 in cells.",
  "objects": [
    {
      "accession": "acc1",
      "biotype": "gene",
      "identifier": "7157",
      "locations": [{ "offset": 0, "length": 4 }],
      "name": "TP53",
      "normalizedId": "7157",
      "text": "TP53",
      "type": "Gene"
    },
    {
      "accession": "acc2",
      "biotype": "gene",
      "identifier": "1026",
      "locations": [{ "offset": 15, "length": 3 }],
      "name": "P21",
      "normalizedId": "1026",
      "text": "P21",
      "type": "Gene"
    }
  ],
  "events": [
    {
      "relationType": "positive_correlation",
      "role1": "acc1",
      "role2": "acc2"
    }
  ]
}
```

**Respuesta (`200 OK`)**:
```json
{
  "pipelineId": "pipe-123",
  "pmid": "12345",
  "events": [
    {
      "event": { "first": "TP53", "relation": "positive_correlation", "second": "P21" },
      "pubmedIds": ["12345"]
    },
    {
      "event": { "first": "P21", "relation": "positive_correlation", "second": "TP53" },
      "pubmedIds": ["12345"]
    }
  ],
  "synonyms": {
    "TP53": ["7157", "TP53"],
    "P21": ["1026", "P21"]
  },
  "aligned": {
    "aligned": [],
    "no_aligned": [],
    "aligned_as": [],
    "aligned_objs": { "items": [], "count": 0 },
    "no_aligned_objs": { "items": [], "count": 0 }
  },
  "biotypes": {
    "TP53": "protein",
    "P21": "protein"
  }
}
```
