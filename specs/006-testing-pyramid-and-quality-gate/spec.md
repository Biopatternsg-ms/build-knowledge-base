# Feature Specification: Pirámide de Pruebas Automatizadas y Puerta de Calidad en Entrega Continua

**Feature Branch**: `006-testing-pyramid-and-quality-gate`

**Created**: 2026-11-28

**Status**: Draft

**Input**: User description: "/speckit-specify basado en /home/yacson/Proyectos/biopatternsg-ms/SDD/build_knowledge_base/006-testing-pyramid-and-quality-gate"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Cobertura de Pruebas Unitarias por Capas y Reglas de Negocio (Priority: P1)

Como equipo de ingeniería del microservicio, necesito una pirámide completa de pruebas unitarias deterministas y aisladas que validen los modelos de dominio, cada servicio de generación de base de conocimiento y la orquestación de casos de uso, reemplazando cualquier prueba marcador sin valor real, para detectar regresiones funcionales de forma inmediata sin depender de servicios externos ni de red.

**Why this priority**: Las pruebas unitarias deterministas constituyen la base de la pirámide de calidad y protegen las reglas críticas de normalización biológica, extracción de eventos, agregación de sinónimos y orquestación.

**Independent Test**: Se puede verificar ejecutando la suite de pruebas unitarias de forma aislada y sin conexión a red, confirmando que todos los escenarios de dominio, servicios y casos de uso (incluidos casos borde y parametrizados) se ejecutan y aprueban en segundos.

**Acceptance Scenarios**:

1. **Given** los modelos de dominio, catálogos de biotipos y excepciones del servicio, **When** se ejecutan las pruebas unitarias de dominio, **Then** se verifica su inmutabilidad, valores válidos y jerarquía de errores.
2. **Given** las reglas de negocio de normalización de entidades, extracción de eventos, agregación de sinónimos y reporte de alineamiento, **When** se ejecutan los casos parametrizados con múltiples entradas, **Then** se validan relaciones simétricas y direccionales, escape de caracteres especiales, selección de oraciones con respaldo al resumen completo y documentos sin eventos.
3. **Given** los casos de uso de consulta de estado y generación de base de conocimiento, **When** se ejecutan con colaboradores simulados, **Then** se verifica la orquestación correcta y el rechazo explícito de documentos inválidos.

---

### User Story 2 - Pruebas de Integración de Endpoints y Adaptadores (Priority: P2)

Como desarrollador e integrador de la plataforma, necesito pruebas de integración automatizadas que verifiquen el comportamiento real de los puntos de entrada HTTP del servicio (verificación de estado y generación de base de conocimiento) y de los adaptadores de procesamiento lingüístico, para garantizar que los contratos de entrada/salida y el mapeo de errores hacia los consumidores se mantengan intactos.

**Why this priority**: Asegura que la capa de exposición y los adaptadores externos cumplen exactamente el contrato esperado por los servicios consumidores (`pubmed-integration`) y traducen fallos correctamente.

**Independent Test**: Se puede verificar ejecutando las pruebas de integración de endpoints y adaptadores en un entorno aislado, confirmando respuestas exitosas con el esquema esperado, códigos de error ante entradas inválidas y manejo controlado de fallos de tokenización.

**Acceptance Scenarios**:

1. **Given** una solicitud válida de generación de base de conocimiento o una consulta de estado, **When** ingresa por el punto de entrada HTTP en pruebas de integración, **Then** el servicio responde con éxito y retorna la estructura completa de campos esperada por los consumidores.
2. **Given** una solicitud con estructura inválida o un error de validación de negocio, **When** se procesa en pruebas de integración, **Then** el servicio responde con el código HTTP de error correspondiente sin exponer fallos internos no controlados.
3. **Given** el adaptador de segmentación de oraciones ante texto válido, texto vacío o ausencia de recursos lingüísticos, **When** se ejecuta la prueba de integración del adaptador, **Then** segmenta correctamente o traduce la falla en un error de dominio explícito.

---

### User Story 3 - Dependencias de Verificación Declaradas y Puerta de Calidad en CI/CD (Priority: P3)

Como operador de integración y despliegue continuo, necesito que las dependencias requeridas para ejecutar la suite de pruebas estén declaradas explícitamente y que el flujo de automatización ejecute obligatoriamente todas las pruebas antes de desplegar el servicio, abortando el despliegue ante cualquier fallo, para impedir que regresiones lleguen a producción.

**Why this priority**: Sin dependencias de prueba reproducibles y sin una puerta de calidad automatizada en el pipeline de entrega, la suite de pruebas puede quedar sin ejecutarse antes de un despliegue.

**Independent Test**: Se puede verificar instalando las dependencias de desarrollo declaradas, ejecutando la suite completa en un entorno limpio y revisando la definición del pipeline de entrega para confirmar que la etapa de pruebas precede al despliegue y bloquea la publicación si alguna prueba falla.

**Acceptance Scenarios**:

1. **Given** un entorno limpio con las dependencias de desarrollo declaradas, **When** se ejecuta el comando estándar de pruebas del servicio, **Then** se ejecutan y aprueban todas las pruebas unitarias y de integración sin pruebas omitidas por falta de dependencias de prueba.
2. **Given** el flujo automatizado de construcción y despliegue del servicio, **When** se ejecuta el pipeline tras construir la imagen, **Then** ejecuta la suite completa de pruebas como etapa obligatoria previa al despliegue y detiene el proceso si alguna prueba falla.

---

### Edge Cases

- ¿Qué ocurre si una prueba unitaria intenta acceder a recursos externos o descargar paquetes de red en tiempo de ejecución? Las pruebas unitarias deben aislar cualquier dependencia de infraestructura mediante dobles de prueba, garantizando ejecución determinista sin red.
- ¿Qué ocurre si el archivo de prueba marcador inicial (`test_dummy`) permanece en el repositorio? Debe eliminarse por completo para que la cobertura refleje únicamente pruebas reales de valor.
- ¿Qué ocurre si falla una sola prueba durante la etapa de verificación en el pipeline de entrega continua? El pipeline debe abortar inmediatamente y no ejecutar la etapa de despliegue del contenedor.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: El repositorio MUST declarar explícitamente las dependencias necesarias para ejecutar la suite completa de pruebas automatizadas y pruebas de endpoints HTTP en un manifiesto de desarrollo separado de las dependencias de producción.
- **FR-002**: El sistema MUST eliminar la prueba marcador sin funcionalidad real y organizar la suite bajo la estructura de pirámide de pruebas por capas (dominio, servicios de aplicación, casos de uso e integración de infraestructura).
- **FR-003**: Las pruebas unitarias de dominio y aplicación MUST ser deterministas, aisladas (sin llamadas de red ni descargas externas en ejecución), seguir el patrón Arrange-Act-Assert (AAA) y cubrir mediante casos parametrizados relaciones simétricas, relaciones direccionales, escape de comillas simples, selección de oraciones con respaldo al texto completo y documentos sin eventos.
- **FR-004**: Las pruebas de integración MUST validar los endpoints activos de verificación de estado y generación de base de conocimiento (respuestas exitosas con contrato exacto, errores de validación y mapeo de excepciones de dominio), así como el adaptador de segmentación de oraciones.
- **FR-005**: El pipeline de integración y despliegue continuo MUST incorporar una etapa obligatoria de ejecución de pruebas previa al despliegue, abortando la publicación ante cualquier fallo.
- **FR-006**: El 100% de la suite de pruebas automatizadas MUST aprobarse sin regresiones en entorno local y dentro del entorno de construcción del servicio.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 0 pruebas marcador vacías en el repositorio; 100% de los módulos de dominio, servicios de aplicación, casos de uso y controladores activos cuentan con cobertura de pruebas automatizadas organizadas por capa.
- **SC-002**: 100% de las pruebas unitarias se ejecutan de forma determinista sin acceso a red externa y completan su ejecución en menos de 5 segundos.
- **SC-003**: 100% de las ejecuciones del pipeline de entrega continua validan la suite completa de pruebas antes de desplegar, bloqueando automáticamente el despliegue ante cualquier fallo (0 despliegues con pruebas fallidas).
- **SC-004**: 100% de las pruebas unitarias y de integración aprueban exitosamente en un entorno con las dependencias de desarrollo declaradas.

## Assumptions

- Los modelos de dominio, servicios de aplicación, casos de uso, controladores REST, limpieza de legado e higiene de tipado (`001`–`005`) ya están implementados.
- El entorno de construcción de contenedores cuenta con capacidad para ejecutar la suite de pruebas usando la imagen construida o un entorno equivalente con dependencias de desarrollo instaladas.
- Las pruebas unitarias que ya fueron incorporadas durante las fases previas se conservarán y completarán con los casos parametrizados y archivos de integración requeridos para cumplir íntegramente la pirámide.
