# Feature Specification: Capa de Dominio Pura y Estructura Hexagonal

**Feature Branch**: `001-hexagonal-domain-layer`

**Created**: 2026-11-28

**Status**: Draft

**Input**: User description: "/speckit-specify basado en /home/yacson/Proyectos/biopatternsg-ms/SDD/build_knowledge_base/001-hexagonal-domain-layer"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Entidades de Dominio Inmutables e Independientes (Priority: P1)

Como equipo de ingeniería y mantenimiento del servicio de construcción de bases de conocimiento, necesito que los conceptos centrales del negocio (documentos científicos anotados, resultados de base de conocimiento, biotipos y mensajes de estado) estén definidos como modelos inmutables independientes de cualquier marco tecnológico externo, para garantizar que las reglas del negocio permanezcan estables, portables y verificables de forma aislada.

**Why this priority**: Constituye la base estructural sobre la cual operan todas las capacidades del servicio; sin un modelo de dominio puro e inmutable, las capas superiores siguen acopladas a detalles de transporte y serialización.

**Independent Test**: Se puede verificar de forma independiente instanciando todas las entidades del dominio, intentando modificar sus atributos tras la creación (confirmando inmutabilidad) y validando que el módulo de dominio se carga sin requerir dependencias externas de red, almacenamiento o interfaz web.

**Acceptance Scenarios**:

1. **Given** un documento científico con identificador de pipeline, identificador PubMed, título, texto, objetos anotados y eventos de relación, **When** se construye la entidad de documento de dominio, **Then** todas sus propiedades y colecciones quedan encapsuladas de forma inmutable sin permitir alteraciones accidentales posteriores.
2. **Given** el resultado de generación de una base de conocimiento con eventos, sinónimos, alineamientos y biotipos clasificados, **When** se representa mediante las entidades tipadas del dominio, **Then** cada elemento (relación, evento, colección de alineamiento y biotipo) posee una estructura explícita y tipada en lugar de diccionarios genéricos sin esquema.
3. **Given** el entorno de ejecución del núcleo de dominio, **When** se importan y utilizan los modelos de dominio, **Then** no se requiere ninguna librería externa de exposición web, validación de esquemas externos, procesamiento lingüístico ni almacenamiento de objetos.

---

### User Story 2 - Contratos Abstractos de Salida y Excepciones de Negocio (Priority: P2)

Como arquitecto del servicio, necesito contar con contratos abstractos para la segmentación de texto en oraciones y la obtención de mensajes de estado, junto con una taxonomía explícita de errores de dominio, para desacoplar la lógica central de los proveedores externos concretos y comunicar fallos de negocio de forma consistente.

**Why this priority**: Permite invertir las dependencias entre el núcleo del servicio y los proveedores de procesamiento de texto o repositorios, además de estandarizar el manejo de errores de negocio antes de refactorizar los casos de uso.

**Independent Test**: Se puede verificar creando implementaciones simuladas (en memoria) que cumplan con los contratos abstractos de segmentación y repositorio, y comprobando que los errores de validación de documento o segmentación se expresan mediante las excepciones de dominio definidas.

**Acceptance Scenarios**:

1. **Given** la necesidad de segmentar un texto científico en oraciones, **When** el núcleo define el contrato de segmentación, **Then** cualquier proveedor externo o de prueba puede sustituirse sin modificar la definición del contrato ni el resto del dominio.
2. **Given** un documento inválido o un fallo durante la segmentación de texto, **When** se detecta la condición anómala en el dominio, **Then** el sistema dispone de excepciones de negocio específicas derivadas de una excepción base común de dominio.
3. **Given** el contrato heredado para obtener el mensaje de estado del servicio, **When** se traslada a los contratos del dominio, **Then** mantiene su capacidad de entregar el mensaje de saludo de dominio sin depender de la ubicación heredada.

---

### User Story 3 - Migración Completa y Retiro de Modelos Heredados (Priority: P3)

Como desarrollador del servicio, necesito que todas las capas consumidoras utilicen exclusivamente los nuevos modelos y contratos de dominio y que la ubicación heredada de modelos sea eliminada, para evitar duplicidad de definiciones y ambigüedad sobre la fuente de verdad del negocio.

**Why this priority**: Completa la transición limpia eliminando deuda técnica y asegurando que no coexistan dos definiciones paralelas de las mismas entidades.

**Independent Test**: Se puede verificar comprobando que ninguna parte del sistema ni de las pruebas hace referencia a la ubicación heredada de modelos, que dicha ubicación ya no existe y que toda la suite de pruebas existente continúa operando sin regresiones.

**Acceptance Scenarios**:

1. **Given** los módulos existentes de aplicación, infraestructura y pruebas que consumían los modelos heredados, **When** se actualizan sus referencias hacia los nuevos modelos y contratos de dominio, **Then** todas las operaciones existentes conservan su comportamiento funcional esperado.
2. **Given** que todas las referencias han sido migradas, **When** se elimina el directorio heredado de modelos, **Then** el sistema arranca y supera las pruebas automatizadas sin errores de importación ni regresiones.

---

### Edge Cases

- ¿Qué ocurre si se intenta modificar un atributo o agregar elementos a una colección dentro de una entidad de dominio ya construida? El modelo debe impedir la mutación de forma explícita.
- ¿Qué ocurre si un documento carece de identificadores obligatorios (como el identificador de pipeline o de documento) o presenta contenido malformado? Debe poder representarse mediante un error explícito de documento inválido dentro de la jerarquía de errores de dominio.
- ¿Qué ocurre si una capa superior intenta importar un modelo desde la ubicación heredada tras la migración? No debe quedar ninguna referencia residual; todas las rutas consumidoras deben haber sido actualizadas antes del retiro.
- ¿Qué ocurre si un texto a segmentar está vacío o produce un fallo en el segmentador? El contrato debe devolver una lista vacía o permitir propagar un error específico de segmentación de dominio según corresponda.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: El sistema MUST organizar los artefactos del núcleo de negocio en tres áreas diferenciadas dentro del dominio: modelos de negocio, contratos abstractos (puertos) y excepciones de dominio.
- **FR-002**: El sistema MUST representar las entidades de documentos científicos (`Location`, `PubTatorObject`, `PubTatorEvent`, `PubTatorDocument`) como estructuras inmutables con colecciones inmutables y sin dependencias hacia validadores o marcos externos.
- **FR-003**: El sistema MUST definir modelos tipados e inmutables para la salida de construcción de la base de conocimiento, incluyendo la clasificación de biotipos (`Biotype`: proteína, ligando, enfermedad, variante, especie y línea celular), relaciones (`KbRelation`), eventos (`KbEvent`), colecciones y resultados de alineamiento (`AlignmentCollection`, `AlignmentResult`) y el resultado integral (`KnowledgeBaseResult`).
- **FR-004**: El sistema MUST migrar la entidad de mensaje de saludo (`HelloMessage`) como modelo inmutable dentro del dominio.
- **FR-005**: El sistema MUST definir un contrato abstracto para la segmentación de texto en oraciones (`SentenceTokenizerPort`) que reciba texto y devuelva una secuencia de oraciones.
- **FR-006**: El sistema MUST migrar el contrato abstracto de obtención del mensaje de saludo (`HelloRepositoryPort`) al conjunto de contratos del dominio.
- **FR-007**: El sistema MUST definir una jerarquía explícita de excepciones de dominio encabezada por una excepción base (`DomainError`) y excepciones especializadas para documentos inválidos (`InvalidDocumentError`) y errores de segmentación (`TokenizationError`).
- **FR-008**: El dominio MUST permanecer completamente aislado, sin importar ni depender de librerías de exposición web, validación externa, procesamiento lingüístico, almacenamiento de objetos ni módulos de capas superiores.
- **FR-009**: Todas las estructuras, atributos y contratos del dominio MUST contar con tipado estático explícito y carecer de valores por defecto mutables.
- **FR-010**: El sistema MUST actualizar todas las referencias existentes en las capas consumidoras hacia los nuevos modelos y contratos de dominio, y eliminar por completo el directorio heredado de modelos.

### Key Entities *(include if feature involves data)*

- **Location**: Representa la posición y longitud de una anotación dentro de un texto científico.
- **PubTatorObject**: Entidad biomédica anotada en un documento (accesión, biotipo, identificador, ubicaciones, nombre, identificador normalizado, texto y tipo).
- **PubTatorEvent**: Relación entre dos entidades anotadas identificada por un tipo de relación y dos roles participantes.
- **PubTatorDocument**: Documento científico completo asociado a un pipeline y a un identificador PubMed, con título, texto, objetos y eventos.
- **Biotype**: Catálogo cerrado de tipos biológicos soportados (proteína, ligando, enfermedad, variante, especie, línea celular).
- **KbRelation / KbEvent**: Representación estructurada de una relación biomédica y su evento asociado con identificadores de publicación y oraciones de respaldo.
- **AlignmentCollection / AlignmentResult**: Agrupación y resumen de términos y objetos alineados y no alineados durante el proceso de construcción.
- **KnowledgeBaseResult**: Resultado consolidado y tipado de la generación de una base de conocimiento para un documento y pipeline.
- **HelloMessage**: Mensaje estructurado de verificación de estado del servicio (mensaje, versión y estado).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: El 100% de las entidades y objetos de valor del dominio son inmutables y carecen de argumentos mutables por defecto.
- **SC-002**: El 100% de los módulos del dominio se cargan e instancian sin dependencias hacia marcos externos ni hacia capas de aplicación o infraestructura (0 importaciones prohibidas).
- **SC-003**: El 100% de las referencias al directorio heredado de modelos es eliminado del código fuente y de las pruebas, y dicho directorio deja de existir.
- **SC-004**: El 100% de las pruebas automatizadas existentes y las nuevas pruebas unitarias de dominio pasan sin regresiones tras completar la migración.

## Assumptions

- El alcance de esta especificación cubre el establecimiento de la capa de dominio pura (modelos, puertos de segmentación y saludo, y excepciones) y la actualización de importaciones desde el directorio heredado para poder eliminarlo.
- La refactorización completa de los casos de uso existentes y la creación de puertos adicionales para generación y almacenamiento de bases de conocimiento se abordarán en requerimientos posteriores que toman esta capa de dominio como base.
- Las capas externas (por ejemplo, puntos de entrada web o adaptadores de almacenamiento) seguirán encargándose de traducir sus formatos externos hacia y desde las entidades del dominio en sus propios límites.
