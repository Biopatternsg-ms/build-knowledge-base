# Feature Specification: Capa Delivery REST, Composición Centralizada y Configuración Tipada

**Feature Branch**: `003-delivery-container-and-settings`

**Created**: 2026-11-28

**Status**: Draft

**Input**: User description: "/speckit-specify basado en /home/yacson/Proyectos/biopatternsg-ms/SDD/build_knowledge_base/003-delivery-container-and-settings"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Separación de Controladores REST y Esquemas de Transporte (Priority: P1)

Como equipo de desarrollo del servicio de construcción de bases de conocimiento, necesito que la capa de exposición web separe claramente los esquemas de entrada y salida de los controladores de rutas, y que los controladores deleguen la ejecución en los casos de uso sin instanciar dependencias ni contener lógica de negocio, para mantener los puntos de entrada simples, legibles y compatibles con los consumidores actuales.

**Why this priority**: Separa las responsabilidades de transporte HTTP del cableado interno y garantiza que los endpoints públicos existentes (`GET /hello` y `POST /generate-kb`) mantengan su contrato externo sin cambios para los clientes.

**Independent Test**: Se puede verificar probando de forma independiente el mapeo bidireccional entre los esquemas de transporte y las entidades de dominio, así como invocando los controladores con casos de uso simulados para confirmar respuestas esperadas y ausencia de instanciación directa de adaptadores.

**Acceptance Scenarios**:

1. **Given** una solicitud válida de generación de base de conocimiento con identificador de pipeline, identificador de publicación, título, texto, objetos y eventos, **When** ingresa por el controlador correspondiente, **Then** el controlador transforma la solicitud al modelo de dominio, invoca el caso de uso y devuelve la respuesta en el formato JSON esperado históricamente.
2. **Given** una solicitud de verificación de estado del servicio, **When** ingresa por el controlador de salud, **Then** invoca el caso de uso de saludo y retorna el estado estructurado del servicio.
3. **Given** cualquier controlador de la capa de exposición, **When** se inspecciona su funcionamiento, **Then** no instancia adaptadores, repositorios ni servicios directamente.

---

### User Story 2 - Punto Único de Composición y Configuración Tipada (Priority: P2)

Como operador y arquitecto del microservicio, necesito un punto único y centralizado de composición de dependencias junto con un esquema tipado y centralizado de configuración del servicio, para controlar el orden de inicialización, evitar lecturas dispersas de variables de entorno y garantizar un arranque predecible y observable.

**Why this priority**: Elimina el acoplamiento entre rutas web y construcción de objetos, y centraliza los parámetros operativos (nombre, versión, puerto, nivel de registro y descarga automática de recursos lingüísticos) en un único lugar validado.

**Independent Test**: Se puede verificar cargando la configuración con valores por defecto y sobrescritos por entorno, y solicitando al contenedor de dependencias la resolución de cada caso de uso en el orden establecido (configuración → adaptadores → servicios → casos de uso).

**Acceptance Scenarios**:

1. **Given** variables de entorno configuradas o valores por defecto de aplicación, **When** se carga la configuración centralizada, **Then** expone parámetros tipados incluyendo la desactivación por defecto de descargas automáticas de recursos lingüísticos en producción.
2. **Given** el contenedor central de dependencias, **When** se solicita cualquiera de los casos de uso del servicio, **Then** construye e inyecta las dependencias siguiendo estrictamente la cadena configuración → adaptadores → servicios → casos de uso.
3. **Given** el arranque de la aplicación principal, **When** se inicia el servicio, **Then** la inicialización ocurre dentro del ciclo de vida controlado de la aplicación usando registro estructurado en lugar de descargas globales al importar módulos o salidas por consola sin formato.

---

### User Story 3 - Manejo Transversal de Errores de Dominio y Recursos Preempaquetados (Priority: P3)

Como consumidor interno servicio-a-servicio y operador de despliegue, necesito que los errores de negocio del dominio se traduzcan de forma centralizada a respuestas HTTP coherentes sin duplicar manejo de excepciones en los controladores, y que la imagen de ejecución incluya preempaquetados todos los recursos lingüísticos requeridos, para evitar fallos en tiempo de ejecución en entornos aislados.

**Why this priority**: Asegura respuestas de error consistentes en toda la API, compatibilidad con consumidores internos existentes y arranque determinista del contenedor sin descargas en tiempo de ejecución.

**Independent Test**: Se puede verificar provocando errores de documento inválido, errores de segmentación y errores genéricos de dominio en pruebas de integración de la capa web para confirmar los códigos de estado HTTP devueltos, así como verificando el listado de recursos preempaquetados en la definición de imagen.

**Acceptance Scenarios**:

1. **Given** un fallo por documento inválido durante una petición, **When** se propaga desde el núcleo hacia la capa web, **Then** el manejador transversal lo traduce a una respuesta HTTP de error de cliente (`400`) sin lógica duplicada en el controlador.
2. **Given** un fallo interno de segmentación de texto o un error genérico de dominio, **When** se propaga hacia la capa web, **Then** el manejador transversal traduce el error de segmentación a error de servidor (`500`) y otros errores de dominio a un código de error de cliente apropiado (`422` o `400`).
3. **Given** la definición de empaquetado del servicio para despliegue, **When** se construye la imagen del servicio, **Then** descarga previamente todos los recursos lingüísticos requeridos para que el servicio opere sin descargas en tiempo de ejecución.

---

### Edge Cases

- ¿Qué ocurre si una petición llega a una ruta operativa o pública (como consulta de estado o documentación de la API) cuando existen políticas transversales de encabezados? Las rutas públicas deben quedar exentas para mantener la compatibilidad con los clientes y consumidores servicio-a-servicio existentes.
- ¿Qué ocurre si falla la carga o verificación de recursos lingüísticos durante el arranque? Debe registrarse mediante el sistema de registro estructurado del servicio sin usar salidas estándar no estructuradas.
- ¿Qué ocurre si un consumidor envía un documento con `pipelineId` o `pmid` vacío? El error de documento inválido debe traducirse automáticamente a código HTTP `400` con un mensaje descriptivo.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: El sistema MUST centralizar los parámetros operativos de la aplicación (nombre, versión, puerto, nivel de registro y bandera de descarga automática de recursos lingüísticos desactivada por defecto) en una configuración tipada y validada única.
- **FR-002**: El sistema MUST centralizar la instanciación y el cableado de dependencias en un único punto de composición siguiendo el orden: configuración → adaptadores → servicios → casos de uso.
- **FR-003**: El sistema MUST separar los esquemas de transporte de entrada/salida (DTOs con mapeo explícito hacia y desde el dominio) de los controladores de rutas web, retirando el archivo monolítico anterior de rutas.
- **FR-004**: Los controladores web MUST limitarse a recibir solicitudes, delegar al caso de uso inyectado y devolver la respuesta mapeada, sin instanciar adaptadores ni servicios directamente.
- **FR-005**: El sistema MUST mantener exactos los endpoints públicos (`GET /hello` y `POST /generate-kb`), sus formatos de carga/respuesta y la escucha en el puerto `8000` en contenedor.
- **FR-006**: El sistema MUST proveer manejo transversal centralizado de excepciones de dominio hacia respuestas HTTP coherentes (`InvalidDocumentError` → `400`, `TokenizationError` → `500`, `DomainError` genérico → `422`/`400`), manteniendo exentas las rutas públicas y la compatibilidad con llamadas internas servicio-a-servicio si se aplican políticas de encabezados.
- **FR-007**: El punto de entrada de la aplicación MUST gestionar la inicialización dentro del ciclo de vida del servidor sin efectos secundarios al importar el módulo y utilizando registro estructurado en lugar de `print()`.
- **FR-008**: La definición de construcción de imagen del servicio MUST predescargar todos los recursos lingüísticos necesarios (`punkt` y `punkt_tab`) durante la fase de construcción.

### Key Entities *(include if feature involves data)*

- **Configuración de Aplicación (`Settings`)**: Conjunto tipado de parámetros operativos cargados desde el entorno o valores por defecto.
- **Contenedor de Dependencias**: Punto único que construye y expone los casos de uso listos para inyección en los puntos de entrada.
- **DTOs de Transporte (`PubTatorDocumentRequest`, `GenerateKbResponseDto`, `HelloResponseDto`)**: Estructuras de entrada y salida de la API web con mapeo explícito hacia y desde los modelos de dominio.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: El 100% de las dependencias de los controladores web se resuelve a través del punto único de composición (0 instanciaciones directas de adaptadores o servicios en controladores).
- **SC-002**: El 100% de los endpoints públicos existentes (`GET /hello` y `POST /generate-kb`) conserva exactamente su contrato externo de entrada y salida.
- **SC-003**: El 100% de las excepciones de dominio (`InvalidDocumentError`, `TokenizationError`, `DomainError`) es traducido de forma uniforme por el manejador transversal en pruebas automatizadas.
- **SC-004**: El arranque de la aplicación y la construcción del contenedor operan sin descargas en tiempo de importación, sin llamadas a consola no estructuradas (`print()`) y con todos los recursos lingüísticos preempaquetados.

## Assumptions

- Los modelos de dominio, excepciones de dominio, servicios especializados y casos de uso ya se encuentran implementados (requerimientos 001 y 002).
- Las rutas heredadas de carga y descarga de archivos en almacenamiento externo (`upload-kb` / `download-kb`) no forman parte de los endpoints restringidos en este alcance y se mantendrán operativas si siguen registradas o se integrarán conforme al plan de almacenamiento posterior.
- Las llamadas internas servicio-a-servicio hacia `POST /generate-kb` no requieren cambios en los clientes consumidores existentes.
