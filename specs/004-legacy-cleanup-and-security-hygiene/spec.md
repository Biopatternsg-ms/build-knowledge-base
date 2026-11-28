# Feature Specification: Limpieza de Código Legado, Endpoints Deprecados e Higiene de Seguridad

**Feature Branch**: `004-legacy-cleanup-and-security-hygiene`

**Created**: 2026-11-28

**Status**: Draft

**Input**: User description: "/speckit-specify basado en /home/yacson/Proyectos/biopatternsg-ms/SDD/build_knowledge_base/004-legacy-cleanup-and-security-hygiene"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Eliminación de Credenciales Hardcodeadas y Riesgos de Seguridad (Priority: P1)

Como responsable de seguridad y mantenimiento del microservicio, necesito que se eliminen por completo todas las credenciales y secretos literales embebidos en el código fuente y que no existan valores de respaldo por defecto para accesos a almacenamiento externo, para prevenir la exposición de credenciales en el control de versiones y cumplir con los estándares de higiene de seguridad.

**Why this priority**: La presencia de credenciales literales en el repositorio constituye una vulnerabilidad crítica de seguridad que debe remediarse de forma inmediata antes de cualquier otra limpieza estructural.

**Independent Test**: Se puede verificar de forma independiente inspeccionando y escaneando todo el repositorio en busca de secretos o claves de acceso literales, confirmando cero coincidencias y verificando que ninguna ruta de código utiliza credenciales de respaldo embebidas.

**Acceptance Scenarios**:

1. **Given** el repositorio completo del servicio, **When** se realiza una inspección o escaneo de secretos sobre el código fuente, configuración y archivos de despliegue, **Then** no existe ninguna credencial, clave de acceso ni secreto literal embebido.
2. **Given** el escenario excepcional en que un flujo de almacenamiento deba permanecer temporalmente activo por un consumidor externo, **When** faltan las variables de entorno requeridas para la conexión, **Then** el servicio falla explícitamente con un error de configuración en lugar de usar valores por defecto.

---

### User Story 2 - Retiro de Endpoints y Flujos de Almacenamiento Obsoletos (Priority: P2)

Como arquitecto y operador del sistema, necesito retirar los endpoints de descarga y carga de bases de conocimiento por pipeline previamente marcados como deprecados junto con sus adaptadores y casos de uso asociados, previa confirmación de que ningún consumidor activo depende de ellos, para eliminar superficie de ataque y confusión operativa en un servicio sin estado (*stateless*).

**Why this priority**: El servicio opera de forma *stateless* retornando respuestas estructuradas directamente; mantener endpoints deprecados que no tienen datos que servir y sus adaptadores de almacenamiento acoplados introduce complejidad innecesaria y riesgo operativo.

**Independent Test**: Se puede verificar consultando los consumidores conocidos de la plataforma (interfaz web y gateway de API) para confirmar la ausencia de llamadas activas a las rutas de almacenamiento por pipeline, y comprobando posteriormente que dichas rutas y sus componentes asociados ya no existen en el servicio (o permanecen temporalmente protegidos si se detecta uso activo).

**Acceptance Scenarios**:

1. **Given** la verificación previa en la interfaz de usuario y el gateway de API confirma que no existen consumidores activos de los endpoints de descarga y carga de archivos de base de conocimiento por pipeline, **When** se ejecuta el retiro, **Then** se eliminan ambos endpoints deprecados, sus casos de uso asociados y los adaptadores/clientes de almacenamiento de objetos.
2. **Given** la verificación previa detecta al menos un consumidor activo consumiendo los endpoints de almacenamiento por pipeline, **When** se aplica la mitigación, **Then** los endpoints se conservan temporalmente sin credenciales embebidas, fallando explícitamente ante configuración faltante, y se documenta una fecha formal de retiro.

---

### User Story 3 - Limpieza de Código Muerto, Dependencias y Configuración de Despliegue (Priority: P3)

Como desarrollador y operador de infraestructura del microservicio, necesito eliminar todo código legado archivado, funciones obsoletas, definiciones e importaciones sin uso en el punto de entrada, dependencias innecesarias y variables de entorno obsoletas en las definiciones de contenedor e integración continua, para mantener el servicio minimalista, limpio y alineado con su operación real sin estado.

**Why this priority**: El código muerto, las dependencias no utilizadas y las variables de entorno huérfanas aumentan el tamaño de la imagen de despliegue, la superficie de vulnerabilidades de terceros y la carga cognitiva de mantenimiento.

**Independent Test**: Se puede verificar comprobando la ausencia de directorios y módulos legados, la limpieza del punto de entrada, la presencia exclusiva de dependencias activas en el manifiesto de paquetes, la ausencia de variables de almacenamiento obsoletas en contenedor y pipeline de CI/CD, y la ejecución exitosa de la suite completa de pruebas del servicio.

**Acceptance Scenarios**:

1. **Given** los módulos legados y código muerto identificados en el servicio (generador legado archivado, adaptador anterior reemplazado, esquema de solicitud sin uso e importaciones huérfanas en el punto de entrada), **When** se completa la limpieza, **Then** dichos archivos y símbolos han sido eliminados sin afectar los flujos activos del servicio.
2. **Given** el manifiesto de dependencias y los archivos de construcción y despliegue continuo del servicio, **When** se revisan tras la depuración, **Then** el manifiesto declara únicamente las dependencias activas requeridas por el flujo *stateless* con rangos de versión compatibles explícitos y sin comentarios obsoletos, y las definiciones de contenedor y CI/CD no declaran variables de entorno de almacenamiento de objetos sin uso.

---

### Edge Cases

- ¿Qué ocurre si durante la verificación previa en el gateway de API o la interfaz de usuario se descubre una referencia activa o ruta configurada hacia `/pipeline/{id}/kb/{filename}`? Se aplica la regla de contención: no se eliminan los endpoints de inmediato, se eliminan las credenciales hardcodeadas exigiendo configuración explícita (fallando si falta) y se registra una fecha de retiro.
- ¿Qué ocurre si alguna prueba existente o módulo activo referencia símbolos de los módulos legados eliminados? La suite de pruebas debe actualizarse para reflejar únicamente el comportamiento activo y verificar que no queden importaciones rotas ni regresiones en los endpoints activos.
- ¿Qué ocurre si el servicio arranca sin variables de entorno del antiguo almacenamiento de objetos tras la limpieza? El servicio debe iniciar y operar con total normalidad para sus flujos activos de verificación de estado y generación de base de conocimiento.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: El repositorio del servicio MUST quedar completamente libre de credenciales, claves de acceso o secretos literales hardcodeados en cualquier archivo de código fuente, configuración o despliegue.
- **FR-002**: Antes de retirar los endpoints deprecados de descarga y carga de archivos por pipeline, el equipo MUST verificar en los consumidores conocidos de la plataforma (interfaz web y gateway de API) que no existan llamadas activas hacia dichas rutas.
- **FR-003**: Si no existen consumidores activos, el sistema MUST eliminar los endpoints deprecados de descarga y carga por pipeline, junto con sus casos de uso, adaptadores de almacenamiento y cliente de almacenamiento de objetos asociados.
- **FR-004**: Si se detectara algún consumidor activo durante la verificación previa, los endpoints deprecados MUST mantenerse temporalmente sin credenciales hardcodeadas, fallando explícitamente con un error de configuración cuando falten las variables de entorno requeridas, y MUST documentarse una fecha de retiro.
- **FR-005**: El sistema MUST eliminar todo el código legado y muerto identificado: el generador legado archivado (incluyendo su directorio contenedor), el adaptador de generación anterior ya reemplazado, y las definiciones de modelos e importaciones sin uso en el punto de entrada del servicio.
- **FR-006**: El manifiesto de dependencias del servicio MUST depurarse para conservar únicamente las dependencias activas requeridas por el flujo *stateless*, con rangos de versión compatibles explícitos y sin comentarios obsoletos.
- **FR-007**: Las definiciones de empaquetado en contenedor y automatización de integración continua MUST eliminar las variables de entorno obsoletas asociadas al almacenamiento de objetos retirado.
- **FR-008**: Los flujos activos del servicio (verificación de estado y generación de base de conocimiento en formato estructurado *stateless*) MUST continuar operando sin regresiones tras la limpieza.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 0 credenciales, claves de acceso o secretos literales presentes en el código fuente, configuración de despliegue o scripts de automatización del servicio.
- **SC-002**: 100% de los endpoints deprecados sin consumidores activos y módulos legados/muertos identificados quedan retirados del servicio, sin archivos huérfanos en los directorios de almacenamiento ni de generación heredada.
- **SC-003**: El manifiesto de dependencias y las definiciones de despliegue reflejan al 100% únicamente los paquetes y variables de entorno requeridos para la operación *stateless* del servicio (0 dependencias o variables obsoletas de almacenamiento de objetos).
- **SC-004**: 100% de las pruebas automatizadas del servicio pasan exitosamente tras la limpieza, confirmando cero regresiones en los flujos activos.

## Assumptions

- Las capacidades previas de refactorización de dominio, servicios de aplicación, capa de exposición REST y configuración tipada ya se encuentran implementadas o definidas como base previa.
- El servicio opera de forma completamente *stateless* para la generación de bases de conocimiento, sin requerir persistencia en almacenamiento de objetos externo.
- Se cuenta con acceso de lectura a los repositorios consumidores (`biopatternsg-ui` y `krakend-gateway`) para ejecutar la verificación de no uso antes de eliminar los endpoints deprecados.
