# Feature Specification: Refactorización de Lógica de Base de Conocimiento en Servicios de Aplicación

**Feature Branch**: `002-kb-application-services-refactor`

**Created**: 2026-11-28

**Status**: Draft

**Input**: User description: "/speckit-specify basado en /home/yacson/Proyectos/biopatternsg-ms/SDD/build_knowledge_base/002-kb-application-services-refactor"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Separación de la Lógica de Negocio en Servicios Especializados (Priority: P1)

Como equipo de ingeniería del servicio de construcción de bases de conocimiento, necesito que cada etapa del procesamiento de documentos científicos (normalización de entidades, extracción de eventos, agregación de sinónimos y reporte de alineamiento) resida en un servicio especializado con una única responsabilidad, para poder evolucionar, entender y probar cada regla de negocio de forma independiente sin depender de la capa de infraestructura.

**Why this priority**: Es el núcleo del cambio de negocio; actualmente toda la transformación científica está concentrada en un único componente de infraestructura monolítico, lo que impide probar reglas individuales y acopla la lógica central a detalles externos.

**Independent Test**: Se puede verificar de forma independiente ejecutando cada servicio de negocio por separado con datos de documento de prueba (normalización de nombres y biotipos, extracción de eventos con un segmentador en memoria, consolidación de sinónimos y generación del reporte de alineamiento) y comprobando que producen exactamente los resultados esperados.

**Acceptance Scenarios**:

1. **Given** un documento científico con entidades anotadas y sus ubicaciones en el texto, **When** se ejecuta el servicio de normalización de entidades, **Then** normaliza los nombres (mayúsculas y escape de comillas simples), construye el mapeo de accesión a nombre estandarizado, extrae las menciones textuales desde el resumen y clasifica los biotipos biológicos correspondientes.
2. **Given** las entidades normalizadas, las menciones y un proveedor abstracto de segmentación de oraciones, **When** se ejecuta el servicio de extracción de eventos, **Then** resuelve los participantes de cada relación, identifica las oraciones que contienen menciones de sujeto y objeto (usando el resumen completo como respaldo si ninguna oración contiene ambos), deduplica eventos acumulando identificadores de publicación y oraciones, y genera los eventos inversos para relaciones simétricas.
3. **Given** los eventos extraídos y las entidades del documento, **When** se ejecuta el servicio de agregación de sinónimos, **Then** consolida una lista única de sinónimos exclusivamente para las entidades que participan en al menos un evento.
4. **Given** las entidades y eventos procesados, **When** se ejecuta el servicio de reporte de alineamiento, **Then** construye la estructura estándar de resultado de alineamiento equivalente al formato histórico del servicio.

---

### User Story 2 - Orquestación Delgada y Contratos de Casos de Uso (Priority: P2)

Como arquitecto del sistema, necesito que la generación de base de conocimiento y la consulta de estado estén definidas mediante contratos explícitos de caso de uso y orquestadores delgados que coordinen secuencialmente los servicios especializados y retornen un resultado tipado de dominio, para garantizar flujos legibles, predecibles y libres de lógica de transformación incrustada.

**Why this priority**: Asegura que la capa de aplicación actúe únicamente como coordinadora de alto nivel, validando precondiciones básicas y delegando el procesamiento complejo a los servicios especializados.

**Independent Test**: Se puede verificar invocando el caso de uso de generación de base de conocimiento con servicios simulados o reales, comprobando la validación de identificadores obligatorios, la secuencia de ejecución y el retorno de un resultado tipado completo equivalente al comportamiento histórico.

**Acceptance Scenarios**:

1. **Given** un documento científico válido con identificador de pipeline y de publicación no vacíos, **When** se ejecuta el caso de uso de generación de base de conocimiento, **Then** valida las precondiciones, coordina en secuencia los cuatro servicios especializados y retorna un resultado tipado de base de conocimiento.
2. **Given** un documento sin identificador de pipeline o sin identificador de publicación, **When** se invoca el caso de uso de generación de base de conocimiento, **Then** rechaza la operación con un error explícito de documento inválido sin ejecutar la transformación.
3. **Given** el caso de uso de consulta de estado del servicio, **When** se migra a la estructura de contratos e implementaciones de casos de uso, **Then** conserva exactamente su comportamiento de entrega del mensaje de estado.

---

### User Story 3 - Desacoplamiento de la Segmentación Lingüística (Priority: P3)

Como desarrollador del servicio, necesito que la segmentación de texto en oraciones esté encapsulada detrás de un adaptador dedicado en la capa de infraestructura que implemente el contrato abstracto de segmentación del dominio y traduzca fallos de recursos lingüísticos a errores de dominio, para aislar las reglas de negocio de cualquier librería de procesamiento de lenguaje natural.

**Why this priority**: Completa la inversión de dependencias para el procesamiento de texto, permitiendo sustituir o simular el motor lingüístico en pruebas y entornos sin afectar los servicios de aplicación.

**Independent Test**: Se puede verificar probando el adaptador de segmentación de forma aislada con textos reales, textos vacíos y escenarios de fallo del motor subyacente (verificando la traducción a error de segmentación de dominio).

**Acceptance Scenarios**:

1. **Given** un texto científico compuesto por múltiples oraciones, **When** se invoca el adaptador de segmentación, **Then** devuelve la secuencia ordenada de oraciones detectadas.
2. **Given** un fallo por recurso lingüístico faltante o error interno del motor de segmentación, **When** se invoca el adaptador, **Then** traduce el fallo a una excepción de segmentación de dominio preservando la causa original.

---

### Edge Cases

- ¿Qué ocurre si ninguna oración individual del resumen contiene simultáneamente una mención del sujeto y una del objeto de un evento? El servicio de extracción debe utilizar el resumen completo junto con el identificador de publicación como respaldo.
- ¿Qué ocurre si un evento corresponde a una relación simétrica (correlación positiva o negativa)? Debe generarse tanto el evento en sentido directo como su evento inverso correspondiente.
- ¿Qué ocurre si una entidad anotada no participa en ningún evento del documento? Sus sinónimos no deben incluirse en el consolidado final de sinónimos.
- ¿Qué ocurre si el documento de entrada carece de identificador de pipeline o de publicación? El caso de uso debe rechazarlo antes de iniciar la extracción mediante un error explícito de documento inválido.
- ¿Qué ocurre si el texto a segmentar está vacío o el motor lingüístico carece de sus datos necesarios? Debe devolver una lista vacía en el primer caso o propagar un error explícito de segmentación de dominio en el segundo.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: El sistema MUST descomponer la lógica de construcción de bases de conocimiento en cuatro servicios de responsabilidad única dentro del contexto de base de conocimiento: normalización de entidades, extracción de eventos, agregación de sinónimos y reporte de alineamiento.
- **FR-002**: El servicio de normalización de entidades MUST normalizar nombres (conversión a mayúsculas y escape de comillas simples), mapear accesiones a nombres estandarizados, extraer menciones textuales usando los desplazamientos y longitudes del documento y mapear los biotipos biológicos (incluyendo la traducción de gen a proteína y compuesto químico a ligando).
- **FR-003**: El servicio de extracción de eventos MUST recibir el contrato abstracto de segmentación de oraciones por inyección de dependencias, resolver los roles de cada evento a nombres estandarizados, asociar las oraciones de respaldo (con el resumen completo como alternativa), deduplicar eventos acumulando publicaciones y oraciones, y generar eventos inversos para relaciones simétricas (`positive_correlation` y `negative_correlation`).
- **FR-004**: El servicio de agregación de sinónimos MUST consolidar una lista sin duplicados de sinónimos (`std_name`, identificador y texto) únicamente para las entidades participantes en eventos.
- **FR-005**: El servicio de reporte de alineamiento MUST construir el resultado estructurado de alineamiento equivalente al comportamiento histórico del servicio.
- **FR-006**: Ninguno de los servicios del contexto de base de conocimiento MUST depender de librerías de procesamiento lingüístico, exposición web ni validación externa de esquemas.
- **FR-007**: El sistema MUST definir contratos abstractos de caso de uso e implementaciones dedicadas tanto para la generación de base de conocimiento como para la consulta de estado del servicio.
- **FR-008**: La implementación del caso de uso de generación de base de conocimiento MUST validar precondiciones básicas (identificadores de pipeline y publicación no vacíos), orquestar secuencialmente los cuatro servicios especializados en un flujo conciso y retornar el resultado tipado de dominio.
- **FR-009**: El sistema MUST encapsular la segmentación de texto en un adaptador dedicado de infraestructura que implemente el contrato abstracto de segmentación del dominio y traduzca fallos del motor subyacente a errores de segmentación de dominio conservando la causa original.
- **FR-010**: La salida funcional producida para un mismo documento de entrada MUST ser 100% equivalente en orden, formato de eventos, eventos simétricos, sinónimos, alineamiento y biotipos al comportamiento histórico del servicio.

### Key Entities *(include if feature involves data)*

- **Documento Científico (`PubTatorDocument`)**: Entrada principal que contiene identificadores de pipeline y publicación, título, resumen, entidades anotadas y relaciones.
- **Resultado de Base de Conocimiento (`KnowledgeBaseResult`)**: Salida tipada consolidada que agrupa eventos, sinónimos, reporte de alineamiento y biotipos.
- **Evento de Conocimiento (`KbEvent`)**: Relación normalizada entre dos entidades acompañada de los identificadores de publicación y las oraciones que la respaldan.
- **Resultado de Alineamiento (`AlignmentResult`)**: Estructura que resume términos y objetos alineados y no alineados.
- **Biotipo (`Biotype`)**: Clasificación biológica normalizada de cada entidad participante.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: El 100% de los casos de prueba equivalentes sobre un mismo documento de entrada produce exactamente la misma salida funcional (eventos, eventos simétricos, sinónimos, alineamiento y biotipos) que el comportamiento histórico previo a la refactorización.
- **SC-002**: El 100% de los servicios especializados del contexto de base de conocimiento opera de forma aislada sin ninguna importación hacia librerías lingüísticas, web o de serialización externa (0 dependencias prohibidas).
- **SC-003**: El orquestador principal de generación de base de conocimiento se mantiene conciso (entre 50 y 100 líneas en su flujo de ejecución) sin contener algoritmos de parsing, expresiones regulares ni invocaciones directas al motor lingüístico.
- **SC-004**: El 100% de los servicios, casos de uso y el adaptador de segmentación cuenta con pruebas unitarias deterministas y aisladas que pasan sin regresiones.

## Assumptions

- La capa de dominio pura (modelos inmutables, puerto de segmentación, puerto de saludo y excepciones de dominio) ya se encuentra disponible como base.
- La eliminación definitiva de adaptadores heredados monolíticos y el cableado centralizado en un contenedor único de dependencias se completarán en requerimientos posteriores si dependen de otros puertos aún no migrados (como almacenamiento), manteniendo mientras tanto la compatibilidad de los puntos de entrada HTTP existentes.
- El formato JSON externo del endpoint de generación de base de conocimiento permanece sin cambios para los clientes consumidores.
