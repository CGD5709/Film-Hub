# Guía Operativa de Gestión de Issues, Tablero y Reglas Git

**Responsable:** José Vicente Sánchez Montilla (Project Manager)  
**Proyecto:** Film-Hub (EGC 2026/2027)  
**Referencias:** Capítulos 3 y 5 del material oficial de EGC, [Metodología de Trabajo y Revisión](metodologia_trabajo_y_revision.md) y [Política de Ramas (EGCFlow)](politica_ramas_y_flujo_trabajo.md).

Esta guía establece las normas operativas únicas del equipo para crear, etiquetar, priorizar, comentar y cerrar issues, así como las reglas de uso diario de Git en local.

---

## 1. Tipos de Issue, Plantillas y Sub-issues

En GitHub está desactivada la creación de issues en blanco (`blank_issues_enabled: false`). Toda issue nueva debe abrirse usando obligatoriamente una de las tres plantillas ubicadas en [`.github/ISSUE_TEMPLATE/`](../.github/ISSUE_TEMPLATE/):

| Tipo de trabajo | Plantilla | Prefijo obligatorio del título |
| :--- | :--- | :--- |
| Nueva funcionalidad / Work Item | `work_item.md` | `[WI-<id>] <título conciso>` |
| Defecto, fallo o regresión | `bug_report.md` | `[BUG] <descripción concisa del fallo>` |
| Documentación | `docs_chore.md` | `[DOCS] <descripción concisa>` |
| Integración / Despliegue continuo | `docs_chore.md` | `[CI/CD] <descripción concisa>` |
| Mantenimiento / Configuración | `docs_chore.md` | `[CHORE] <descripción concisa>` |
| Pruebas y validación | `docs_chore.md` | `[TEST] <descripción concisa>` |

### Jerarquía Padre / Sub-issue en Work Items Grandes
Cuando un Work Item complejo (por ejemplo, `#177`, `#178`, `#200` o `#202`) se divide en bloques independientes, cada bloque debe tener su propia sub-issue creada con `work_item.md`, indicando explícitamente en la primera línea de su descripción el enlace a la issue padre (`Parte de #<id_padre>`).

---

## 2. Catálogo Cerrado de Etiquetas (`Labels`) y Priorización

### 2.1. Catálogo de Etiquetas (siempre en minúsculas)
No se deben crear etiquetas improvisadas fuera de este listado:

* **Tipo (obligatoria, una por issue):** `type: work-item`, `type: docs`, `type: ci-cd`, `type: bug`, `type: chore`, `type: test`.
* **Dificultad EGC (obligatoria en Work Items):** `difficulty: mandatory`, `difficulty: high`, `difficulty: medium`.
* **Estado rápido (opcional, complementaria al tablero):** `status: in-review`, `status: blocked`.

### 2.2. Criterios de Priorización (Cap. 5.2.3)
Para ordenar las tareas pendientes en el tablero, el equipo evalúa cuatro criterios en este orden:

1. **Dependencias técnicas:** Tareas que desbloquean el trabajo de otros compañeros (por ejemplo, migraciones compartidas o modelos base).
2. **Impacto y dificultad oficial:** Los Work Items `difficulty: mandatory` y las correcciones de seguridad o fallos bloqueantes tienen prioridad sobre `high`, `medium` y mejoras cosméticas.
3. **Riesgo:** Funcionalidades o cambios con mayor probabilidad de generar conflictos de integración o regresiones.
4. **Urgencia:** Proximidad a los hitos de seguimiento y entregas de la asignatura.

---

## 3. Tablero Kanban, Responsables y Trazabilidad

### 3.1. Flujo de Estados en GitHub Projects (`Film-Hub EGC 2026/2027`)

```text
[ Pendiente ] ──► [ En Progreso ] ──► [ En Revisión ] ──► [ Hecho ]
                         │                   │
                         └──► [ Bloqueada ] ◄┘
```

* **Pendiente:** Issue definida, etiquetada y lista para iniciar.
* **En Progreso:** Rama de tarea creada desde `trunk` y desarrollo/pruebas en marcha.
* **Bloqueada:** Avance detenido por una dependencia técnica o un defecto externo; requiere comentario explicando qué la bloquea.
* **En Revisión:** Código terminado, CI Nivel 1 en verde y entregado al revisor pre-merge asignado.
* **Hecho:** Integrado en `trunk` con `git merge --no-ff`, CI Nivel 2 en verde, rama efímera eliminada e issue cerrada.

### 3.2. Regla de `Assignee` y Cierre Justificado (Cap. 5.2.3)
* **Responsable único:** Ninguna issue en `En Progreso`, `Bloqueada` o `En Revisión` puede permanecer sin `Assignee`.
* **Cierre sin cambios de código:** Si una issue se cierra por estar duplicada, no ser reproducible o quedar descartada, es obligatorio dejar un comentario final justificando el motivo exacto (y referenciando la issue duplicada si aplica) antes de cerrarla.

### 3.3. Trazabilidad Bidireccional (Cap. 5.2.5)
Todo cambio en el repositorio debe poder rastrearse de principio a fin mediante la cadena:

```text
Issue (#id) <──> Rama de tarea <──> Commits (#id) <──> Revisión pre-merge <──> CI <──> Release (tag)
```

---

## 4. Plantillas de Comentarios Estructurados

Para mantener la trazabilidad sin comentarios informales ni uso de emojis, se utilizarán estos formatos estándar en las issues:

### 4.1. Inicio de trabajo (`Pendiente -> En Progreso`)
```markdown
Inicio el desarrollo de esta tarea en la rama `<nombre-rama>` desde `trunk`.
```

### 4.2. Solicitud de revisión pre-merge (`En Progreso -> En Revisión`)
```markdown
Implementación finalizada en la rama `<nombre-rama>`.

Cambios realizados:
- `<archivo_1>`: resumen breve del cambio.
- `<archivo_2>`: resumen breve del cambio.

Validaciones locales y CI Nivel 1:
- `rosemary linter` / `flake8` / `black` / `isort`: OK
- `rosemary test`: X passed (sin regresiones)
- Workflows de CI Nivel 1 en verde sobre la rama.

Para revisión de @<revisor>:
`git fetch origin && git diff origin/trunk..origin/<nombre-rama>`
```

### 4.3. Reporte de defecto durante la revisión (`En Revisión -> En Progreso / Bloqueada`)
```markdown
Revisión pre-merge rechazada temporalmente sobre `<nombre-rama>`.

Defectos detectados:
- `<BUG-XX>`: descripción breve del fallo y pasos para reproducirlo.

Registrado en `docs/gestion_bugs_e_incidencias.md`. Cuando quede corregido y CI Nivel 1 vuelva a estar en verde, avisa para revalidar.
```

### 4.4. Aprobación del revisor
```markdown
Revisión pre-merge completada sobre `<nombre-rama>` (commit `<hash>`).

Verificado:
- Alcance y criterios de aceptación cumplidos.
- Sin cambios ajenos ni secretos expuestos.
- CI Nivel 1 en verde.

Aprobado para integración en `trunk` mediante `git merge --no-ff` y borrado de la rama efímera.
```

### 4.5. Cierre tras integrar en `trunk` (`En Revisión -> Hecho`)
```markdown
Integrado en `trunk` mediante merge `--no-ff` tras aprobación de @<revisor> y con CI en verde:

- Commit de integración en `trunk`: `<hash-del-merge>`
- Rama efímera `<nombre-rama>` eliminada en local y remoto conforme a EGCFlow.
```

---

## 5. Reglas Operativas de Git en Local (Práctica 2 y Cap. 3 EGC)

1. **Identidad Git única y coherente:** Cada integrante debe configurar en su entorno local el mismo `user.name` y `user.email` vinculados a su cuenta de GitHub:
   ```bash
   git config user.name "<Nombre>"
   git config user.email "<email-de-github>"
   ```
2. **Prohibición de commits desde la web de GitHub:** No se editan ni se crean ficheros desde la interfaz web de GitHub. Todo cambio pasa por el repositorio local, validaciones y Git CLI.
3. **Prohibición de Pull Requests internas:** Conforme a EGCFlow, las integraciones dentro del equipo se realizan mediante `git merge --no-ff` en `trunk` tras revisión por pares. Las PRs quedan reservadas exclusivamente para colaborar con otros equipos.
4. **Uso seguro de `git rebase`:** El rebase está permitido únicamente sobre ramas efímeras privadas antes de solicitar revisión (por ejemplo, `git rebase origin/trunk` para ponerse al día). Está estrictamente prohibido ejecutar `rebase` o reescribir el historial de las ramas compartidas `trunk` y `main`.
5. **Intercambio de parches (opcional):** Si un compañero necesita compartir cambios locales sin subir una rama intermedia al remoto, puede generar un parche con `git diff > cambio.patch` o `git format-patch -1 HEAD` y el destinatario aplicarlo en local con `git apply cambio.patch` o `git am`.
