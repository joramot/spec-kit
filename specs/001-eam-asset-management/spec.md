# Feature Specification: Gestión de Activos Industriales (EAM)

**Feature Branch**: `001-eam-asset-management`  
**Created**: 2026-03-08  
**Status**: Draft  
**Input**: User description: "Contexto de la Aplicación: Sistema de Gestión de Activos Industriales (EAM)..."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Registrar y estructurar activos de planta (Priority: P1)

Un administrador de mantenimiento necesita registrar todos los activos físicos de
la planta (sitios, áreas, equipos y componentes) en un árbol jerárquico que
refleje la realidad operacional y permita trazabilidad bajo ISO 55000 e
ISO 14224.

**Why this priority**: Sin un registro maestro bien estructurado no se puede
hacer planificación, análisis de fallas ni reporting fiable; es la base del
sistema EAM.

**Independent Test**: Se puede configurar desde cero el árbol de activos de una
planta piloto y consultar la información completa de un activo específico
directamente desde el sistema, sin necesidad de otros módulos.

**Acceptance Scenarios**:

1. **Given** que el administrador define un nuevo Sitio/Planta con al menos un
   Área/Línea, **When** registra un Equipo Padre y varios Sub-equipos/
   Componentes dentro del mismo árbol, **Then** el sistema muestra la
   jerarquía completa en forma de árbol y permite navegar desde el sitio hasta
   el componente más granular.
2. **Given** que existe un activo con Tag Único, Nombre, Categoría y ficha
   técnica con atributos específicos (por ejemplo Voltaje para un motor),
   **When** el administrador consulta la ficha del activo, **Then** el sistema
   muestra todos los datos maestros y los atributos dinámicos correspondientes
   a su familia.

---

### User Story 2 - Planificar y ejecutar mantenimiento preventivo/correctivo (Priority: P2)

Un planificador de mantenimiento necesita definir planes preventivos por tiempo,
uso o condición para equipos críticos, y gestionar solicitudes de mantenimiento
correctivo desde la detección de la falla hasta el cierre de la orden de
trabajo.

**Why this priority**: La reducción de fallas inesperadas y la correcta gestión
del backlog de mantenimiento dependen de contar con planes y flujos de trabajo
estructurados.

**Independent Test**: Se puede configurar un plan preventivo para un equipo
crítico, generar automáticamente las órdenes planeadas y registrar la atención
de una orden correctiva con sus pasos básicos de diagnóstico y cierre.

**Acceptance Scenarios**:

1. **Given** que existe un equipo con plan de mantenimiento preventivo basado
   en días y horas de operación, **When** se alcanza el umbral definido,
   **Then** el sistema genera una orden de trabajo preventiva asociada al
   equipo con fecha objetivo y lista en el cronograma anual.
2. **Given** que un técnico registra una solicitud de trabajo correctivo para
   un equipo con descripción de la falla, **When** el planificador la evalúa
   y asigna un nivel de criticidad usando una matriz Impacto x Probabilidad,
   **Then** la orden queda priorizada y visible en la cola de trabajo según su
   criticidad.

---

### User Story 3 - Consultar historial, KPIs y costos de activos (Priority: P3)

Un auditor o gerente de confiabilidad necesita analizar el desempeño histórico
de los activos (modos de falla, MTBF, MTTR) y los costos acumulados de mano de
obra y repuestos para tomar decisiones de reemplazo, rediseño o cambios en la
estrategia de mantenimiento.

**Why this priority**: La mejora continua en confiabilidad y costos requiere
indicadores consolidados y reportes que aprovechen la trazabilidad del sistema.

**Independent Test**: Sin necesidad de modificar planes o registrar nuevas
órdenes, el usuario puede filtrar un activo, ver su historial de fallas y
reparaciones, revisar los KPIs calculados y descargar un reporte de costos
acumulados en un período dado.

**Acceptance Scenarios**:

1. **Given** que existen órdenes de trabajo históricas con fechas, tiempos de
   paro y de reparación, **When** el auditor consulta el tablero de
   disponibilidad y confiabilidad de planta, **Then** el sistema muestra MTBF y
   MTTR calculados para los activos seleccionados junto con su disponibilidad.
2. **Given** que las órdenes de trabajo registran horas de mano de obra y
   repuestos consumidos, **When** el usuario genera un reporte de costos por
   activo en un rango de fechas, **Then** el sistema presenta el costo total
   por activo y permite desglosar por mano de obra vs repuestos.

---

### Edge Cases

- ¿Qué ocurre cuando un activo cambia de ubicación (Área/Línea) o se mueve de
  una planta a otra? El sistema debe mantener trazabilidad histórica de la
  ubicación anterior y evitar pérdida de historial.
- Los activos dados de baja o reemplazados se marcan con estado **Baja/Inactivo**
  (soft-deactivation). El sistema NO permite crear nuevas órdenes de trabajo
  sobre activos inactivos, pero preserva todo el historial existente y los
  mantiene visibles en modo solo-lectura para auditoría. El borrado físico de
  activos con historial queda prohibido.
- ¿Qué pasa si dos activos intentan registrarse con el mismo Tag Único?
- ¿Cómo se comporta el árbol de activos cuando un nivel intermedio (por
  ejemplo Área/Línea) se elimina o fusiona con otra área?
- ¿Qué ocurre si un mantenimiento programado coincide con una parada mayor de
  planta o shutdown general?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: El sistema MUST permitir definir y mantener un árbol de activos
  con al menos cuatro niveles: Sitio/Planta, Área/Línea, Equipo Padre y
  Sub-equipo/Componente.
- **FR-002**: Cada activo MUST contar con un registro maestro que incluya, como
  mínimo, Tag Único, Nombre descriptivo, Categoría (Rotativo, Estático,
  Eléctrico, Instrumentación) y su posición en el árbol. El campo Tag Único
  es inmutable una vez creado el activo; el resto de campos del registro
  maestro son editables por el Administrador.
- **FR-003**: El sistema MUST soportar fichas técnicas dinámicas por familia de
  activo, permitiendo configurar atributos específicos (por ejemplo Voltaje,
  Potencia, PSI) sin afectar a otras familias.
- **FR-004**: El sistema MUST permitir adjuntar documentación digital relevante
  a cada activo (manuales, planos, certificados), con capacidad de consulta y
  descarga desde la ficha del activo.
- **FR-005**: El sistema MUST permitir definir listas de materiales (BOM) para
  cada equipo, vinculando repuestos específicos con cantidades y unidades.
- **FR-006**: El sistema MUST soportar control de existencias mínimas y
  máximas para repuestos, generando alertas cuando se alcance el umbral
  definido.
- **FR-007**: El sistema MUST permitir que un mismo repuesto esté referenciado
  en el BOM de múltiples activos sin duplicar su definición maestra.
- **FR-008**: El sistema MUST permitir definir planes de mantenimiento
  preventivo por tiempo (días), uso (horas/ciclos) o condición medible, y
  asociarlos a activos específicos.
- **FR-009**: El sistema MUST generar órdenes de trabajo preventivas de forma
  automática cuando se cumplan las condiciones de disparo de los planes.
- **FR-010**: El sistema MUST permitir registrar solicitudes de trabajo
  correctivo con información mínima: activo afectado, descripción de la falla,
  fecha/hora de reporte y solicitante.
- **FR-011**: El sistema MUST proporcionar un flujo básico de gestión de
  órdenes correctivas incluyendo: registro, diagnóstico de causa, ejecución de
  trabajos y cierre con resultados. Para órdenes correctivas, el registro de
  al menos un Modo de Falla es OBLIGATORIO antes de que la orden pueda
  transicionar al estado `completada`. Una vez que una orden alcanza el estado
  `cerrada`, todos sus campos quedan bloqueados y no pueden modificarse.
- **FR-012**: El sistema MUST ofrecer una matriz de criticidad (Impacto x
  Probabilidad) configurable para clasificar y priorizar órdenes de trabajo.
- **FR-013**: El sistema MUST registrar modos de falla y causas raíz asociados
  a activos y órdenes de trabajo para análisis posterior. Los modos de falla
  se registran como texto libre (descripción + causa raíz opcional); no se
  requiere catálogo predefinido en el alcance inicial. Para órdenes
  correctivas, al menos un modo de falla MUST registrarse antes del cierre
  (ver FR-011).
- **FR-014**: El sistema MUST calcular automáticamente KPIs de confiabilidad
  como MTBF y MTTR a partir del historial de órdenes y eventos de falla,
  usando la siguiente fórmula canónica: inicio de falla = `reported_at` de la
  OT correctiva; fin de reparación = `completed_at` de la misma OT; MTTR =
  promedio de (`completed_at` − `reported_at`) por OT correctiva completada;
  MTBF = promedio de la brecha entre `completed_at` de una OT y `reported_at`
  de la siguiente OT correctiva para el mismo activo. Solo se incluyen OTs de
  tipo correctivo en estado completada o cerrada. Los KPIs se suprimen para
  activos con menos de 3 fallas registradas.
- **FR-015**: El sistema MUST proporcionar una interfaz móvil que permita
  consultar la ficha del equipo escaneando códigos QR o etiquetas NFC en
  campo, mostrando al menos datos maestros, estado y próximas intervenciones.
- **FR-016**: El sistema MUST generar alertas de vencimiento de garantías o
  mantenimientos críticos, visibles en el tablero de control Y enviadas por
  correo electrónico a los responsables definidos. Las notificaciones push
  móviles quedan fuera del alcance inicial. Las alertas de vencimiento de
  garantía se disparan cuando `warranty_expiry ≤ hoy + 30 días calendario`.
  Para evitar spam, el sistema NO debe re-disparar una alerta del mismo tipo
  para la misma entidad si ya existe una alerta activa (no reconocida) de ese
  tipo generada en las últimas 24 horas.
- **FR-017**: El sistema MUST implementar un modelo de seguridad basado en
  roles al menos para: Administrador, Técnico y Auditor, con diferentes
  permisos de lectura/edición sobre activos, órdenes y reportes. El historial
  de auditoría (cambios sobre activos y órdenes de trabajo) es consultable
  únicamente por Administrador y Auditor; el rol Técnico no tiene acceso a
  los registros de auditoría.
- **FR-018**: Los auditores MUST poder acceder en modo solo lectura a
  configuraciones y reportes, sin capacidad de modificar datos operacionales.
  Los auditores MUST poder descargar reportes de costos en formato CSV (junto
  con Administrador y Técnico); la descarga de reportes no se considera
  operación de escritura.
- **FR-019**: El sistema MUST ofrecer un tablero de control con indicadores de
  disponibilidad de planta y estado de las órdenes de trabajo (abiertas, en
  ejecución, cerradas) por período.
- **FR-020**: El sistema MUST generar reportes de costos acumulados por activo
  considerando mano de obra y repuestos consumidos dentro de un rango de
  fechas seleccionable. La fórmula de costo es:
  `Costo total = Σ(LaborEntry.horas × tarifa_hora) + Σ(SparePartUsage.cantidad × costo_unitario_al_uso)`.
  No se incluyen impuestos, costos indirectos ni overhead en el alcance
  inicial. El reporte está disponible en formato JSON y CSV para todos los
  roles (Administrador, Técnico y Auditor).
- **FR-021**: El sistema MUST ofrecer un cronograma anual de mantenimiento en
  formato calendario o vista tipo Gantt que muestre las intervenciones
  preventivas planificadas y las correctivas programadas.
- **FR-022**: El sistema MUST mantener trazabilidad suficiente para soportar
  auditorías alineadas con ISO 55000 e ISO 14224. Las entidades sujetas a
  historial de versiones son: Planta, Área, Activo, Orden de Trabajo, Plan de
  Mantenimiento y Repuesto. Cada registro de versión MUST capturar: usuario
  que realizó el cambio, fecha/hora UTC y los valores anterior y posterior de
  los campos modificados. Los registros de auditoría MUST conservarse durante
  un mínimo de 7 años y no pueden ser modificados ni eliminados por ningún
  rol.
- **FR-023**: El sistema MUST registrar y permitir consultar un historial de
  cambios relevantes en el árbol de activos (altas, bajas, movimientos entre
  ubicaciones).
- **FR-024**: El sistema SHOULD soportar múltiples plantas/sitios dentro de una
  misma organización (empresa única) manteniendo segregación lógica de la
  información por planta. El modelo multi-empresa (multi-tenant estricto) queda
  fuera del alcance inicial. La segregación se implementa como garantía de
  acceso: cualquier solicitud de un usuario con planta asignada que referencie
  recursos de una planta diferente MUST recibir respuesta HTTP 403. Los
  usuarios sin planta asignada (nivel organización) pueden acceder a datos de
  todas las plantas.
- **FR-025**: La interfaz móvil MUST funcionar en modo solo-online. Ante pérdida
  de conectividad, MUST mostrar un mensaje de error claro y reintentar la
  operación cuando la red se restablezca. El soporte offline completo con
  sincronización posterior queda fuera del alcance inicial.

### Key Entities *(include if feature involves data)*

- **Sitio/Planta**: Representa una instalación industrial física donde se
  encuentran los activos. Agrupa áreas y líneas de producción.
- **Área/Línea**: Representa una zona o línea de proceso dentro de una planta
  (por ejemplo Línea de Envasado). Contiene equipos padre asociados al proceso.
- **Equipo Padre**: Activo principal dentro de un área (por ejemplo Prensa
  Hidráulica). Es la unidad sobre la que se planifican mantenimientos y se
  consolidan indicadores.
- **Sub-equipo/Componente**: Parte integrante del equipo padre (por ejemplo
  Motor principal, Unidad de potencia). Permite un nivel de detalle mayor en
  el mantenimiento y en el BOM.
- **Activo**: Entidad genérica que representa cualquiera de los niveles del
  árbol; agrupa Tag Único, Nombre, Categoría, atributos dinámicos y
  documentación. Incluye un campo de estado con valores: Activo | Baja/Inactivo.
- **Familia de Activo**: Clasificación que define qué atributos dinámicos
  aplican a un grupo de activos (por ejemplo Motores eléctricos, Bombas,
  Instrumentos).
- **Repuesto**: Ítem de almacén que puede estar presente en el BOM de uno o
  más activos, con niveles de stock mínimo/máximo y costos asociados.
- **BOM de Equipo**: Relación entre un equipo y sus repuestos, incluyendo
  cantidades, unidades y posibles equivalentes.
- **Plan de Mantenimiento**: Definición de actividades preventivas asociadas a
  un activo, con frecuencia basada en tiempo, uso o condición.
- **Orden de Trabajo**: Registro de trabajos de mantenimiento preventivo o
  correctivo con estado, prioridad, actividades realizadas, recursos
  consumidos y resultado.
- **Modo de Falla**: Descripción estructurada de la forma en que falla un
  activo, asociada a causas raíz registradas.
- **Usuario**: Persona que interactúa con el sistema, asociada a uno o varios
  roles (Administrador, Técnico, Auditor).
- **Rol**: Conjunto de permisos de acceso y edición sobre activos, órdenes,
  configuraciones y reportes.
- **Evento de Alerta**: Representa una notificación generada por vencimiento de
  garantía, mantenimiento crítico o condición de stock.

### Scale Assumptions

- **Activos**: Hasta ~1 000 activos por planta (centenas en el caso típico).
- **Órdenes de trabajo**: Hasta ~10 000 órdenes/año por planta.
- **Usuarios concurrentes**: Decenas (no se anticipa carga masiva simultánea).
- Estos límites orientan decisiones de indexación y archival; volúmenes mayores
  requieren revisión de arquitectura.

## Clarifications

### Session 2026-03-09

- Q: ¿El alcance inicial contempla una sola planta/empresa o un entorno multi-planta/multi-empresa con segregación estricta de datos? → A: Single company, multiple plants — segregación lógica por planta dentro de una sola organización; multi-empresa fuera de alcance.
- Q: ¿Se requiere soporte offline completo en la app móvil o basta con funcionamiento solo-online? → A: Online-only con degradación elegante — mensajes de error claros y reintento automático; offline completo fuera de alcance.
- Q: ¿Qué canales deben usar las alertas de vencimiento/mantenimiento crítico? → A: Tablero de control + correo electrónico; push móvil fuera de alcance.
- Q: ¿Cómo maneja el sistema activos dados de baja o reemplazados? → A: Soft-deactivation (estado Baja/Inactivo) — sin nuevas órdenes, historial completo en solo-lectura; borrado físico prohibido.
- Q: ¿Cuál es la escala de datos esperada (activos, órdenes de trabajo)? → A: Escala media — centenas de activos y miles de órdenes/año por planta.

### Session 2026-03-09 (compliance review)

- Q: ¿Qué entidades requieren historial de versiones (Continuum)? → A: Planta, Área, Activo, Orden de Trabajo, Plan de Mantenimiento, Repuesto.
- Q: ¿Cuál es el período de retención de registros de auditoría? → A: Mínimo 7 años; inmutables para todos los roles.
- Q: ¿Qué roles pueden consultar el historial de auditoría? → A: Administrador y Auditor; el Técnico no tiene acceso a registros de auditoría.
- Q: ¿Es obligatorio registrar un modo de falla antes de cerrar una OT correctiva? → A: Sí, al menos un Modo de Falla es obligatorio para transicionar a `completada`.
- Q: ¿Los modos de falla siguen un catálogo predefinido o son texto libre? → A: Texto libre (descripción + causa raíz opcional); sin catálogo en alcance inicial.
- Q: ¿Qué campos quedan bloqueados cuando una OT alcanza estado `cerrada`? → A: Todos los campos quedan bloqueados; no se permiten modificaciones posteriores.
- Q: ¿El campo Tag Único de un activo es inmutable? → A: Sí, inmutable tras la creación; el resto de campos del registro maestro son editables.
- Q: ¿La segregación multi-planta implica HTTP 403 explícito? → A: Sí, HTTP 403 para cualquier acceso cross-planta de usuario con planta asignada.
- Q: ¿Pueden los Auditores descargar reportes CSV? → A: Sí, descarga CSV disponible para los tres roles (Admin, Técnico, Auditor).
- Q: ¿Cuál es la fórmula canónica de MTBF/MTTR? → A: failure_start = reported_at; repair_end = completed_at; solo OTs correctivas completadas/cerradas; mínimo 3 fallas para mostrar KPI.
- Q: ¿Cuál es la fórmula de costo en reportes? → A: Σ(horas × tarifa) + Σ(cantidad × costo_unitario_al_uso); sin impuestos ni overhead.
- Q: ¿Con cuántos días de anticipación se dispara la alerta de vencimiento de garantía? → A: 30 días calendario antes de warranty_expiry.
- Q: ¿Existe deduplicación de alertas? → A: Sí, cooldown de 24 horas por entidad y tipo de alerta; no se re-dispara si ya existe una alerta activa no reconocida del mismo tipo en las últimas 24 horas.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Al menos el 95% de los activos críticos de la planta piloto
  pueden registrarse y ubicarse correctamente en el árbol de activos en la
  primera iteración de carga.
- **SC-002**: Los usuarios de mantenimiento pueden localizar la ficha de un
  activo específico (usando búsqueda o escaneo QR/NFC) en menos de 30 segundos
  en al menos el 90% de los casos medidos en pruebas de aceptación.
- **SC-003**: El 100% de las órdenes de trabajo preventivas requeridas por los
  planes definidos para la planta piloto se generan automáticamente dentro de la
  ventana de tiempo planificada.
- **SC-004**: Para activos con historial suficiente (por ejemplo al menos 6
  meses de datos), el sistema calcula MTBF y MTTR sin intervención manual y
  estos valores son consistentes con los cálculos de referencia realizados en
  hojas de cálculo externas (diferencia máxima del 5%).
- **SC-005**: Los reportes de costos por activo incluyen mano de obra y
  repuestos consumidos en un rango de fechas y coinciden con los datos fuente
  de órdenes de trabajo sin discrepancias superiores al 2%.
- **SC-006**: En pruebas de usuario, al menos el 80% de técnicos y planificadores
  encuestados reportan que pueden entender y usar el tablero de control de
  disponibilidad y backlog de mantenimiento sin formación adicional extensa
  (más allá de una sesión introductoria estándar).

