# Acta de Reunión

**Fecha**: 30 de noviembre de 2026  
**Hora**: Sesión de diagnóstico técnico y planificación pre-Seguimiento 3  

## Asistentes
- José Vicente Sánchez Montilla - josevi585@gmail.com - Project Manager
- Juan Felipe Pardo Carrillo - jfpardo05@gmail.com - Responsable de Calidad (QA)
- Luis Lucena Prieto - luislucenap05@gmail.com - Responsable de Despliegue (DevOps) y Desarrollador Backend
- Adrián Muñoz Aradilla - adrmunara@gmail.com - Diseñador UI/UX / Frontend

---

## 1. Orden del Día
- Auditoría integral del repositorio **Film-Hub** frente a los criterios de evaluación del **Seguimiento 3** (*Automatización de pruebas y workflows de CI/CD*).
- Revisión del estado de los Work Items y de las tareas `T0`-`T10`, estableciendo como **prioridad crítica (P0)** el desbloqueo del despliegue continuo en **Render.com** y la actualización de la rama `main` a fecha `30/11/2026`-`01/12/2026`.
- Definición formal, justificación de origen y reparto equilibrado con fechas objetivo de las nuevas tareas atómicas no contempladas previamente (`T11`-`T15`).

---

## 2. ¿Qué hemos hecho desde la última reunión?
- Se han integrado y cerrado en `trunk`:
  - **#1 (`[WI-177]` Fakenodo)** (`994e5ce`) con 37 pruebas nuevas en `fakenodo` y 4 en `zenodo`.
  - **#4 (`[WI-178-UI]` Interfaz y vistas de Film-Hub)** (`f6c31fa`) con 4 pruebas E2E Selenium aisladas y no-regresión UVL.
  - **#7 (`[WI-213]` Insignia dinámica embebible)** (`ce415b5`) con 13 pruebas nuevas en `dataset`.
  - **#10 (`T0` Planificación unificada)** (`e78bde6`), **#14 (`T7` Plantillas, `AGENTS.md` y registro `BUG-01..03`)** (`b9e11a5`) y **#15 (`T8` `CI_security.yml` con Gitleaks + `pip-audit` y subida del umbral de cobertura `--cov-fail-under=80` sobre cobertura real del `83%` y `369 passed`)** (`6e05009`).
- Se encuentran completadas y aprobadas en revisión pre-merge (pendientes de cierre o integración inmediata en `trunk` el `30/11/2026`): **#11 (`T1`)**, **#12 (`T2`)**, **#13 (`T3`)** y **#16 (`T4`)**.
- El repositorio ha sido transferido a la organización de GitHub **`Egc-FilmHub/Film-Hub`**.
- **Hallazgos críticos detectados en la auditoría pre-Seguimiento 3 (`30/11/2026`)**:
  1. **CD en Render al `0%` (`CD_render.yml` 0/1, `skipped`) y `CI_full.yml` al `0%` (`e2e-selenium` 0/1, `failure`)**: el job `e2e-selenium` ejecuta `pytest -v -m e2e` sin arrancar la aplicación Flask, sin ejecutar `flask db upgrade` ni `rosemary db:seed -y`, y sin navegador/grid Selenium disponible en el runner, bloqueando todo despliegue en Render.
  2. **Rama `main` congelada en `fafcc47` (`21/11/2026`)**: aún no incorpora ninguno de los Work Items integrados en `trunk`, no registra cambios en `docker/` desde el fork base ni cuenta con tags o Releases SemVer (`0` releases).
  3. **Ajustes necesarios en Docker y configuración de Render**: `docker/entrypoints/render_entrypoint.sh` fija Gunicorn en el puerto `80` en lugar de usar `${PORT:-80}`, existe contradicción entre `docs/entornos_despliegue_cicd.md` (uso de `fakenodo` en producción) y `pyproject.toml` (`fakenodo` declarado únicamente en `features_dev`), y falta documentar la inicialización de datos/usuario administrador en Render.
  4. **Huecos de cobertura de pruebas para el Seguimiento 3**: los módulos `#188` (`/admin/users`) y `#213` (modal `Embed badge`) carecen de pruebas E2E Selenium específicas, y `app/features/filmdataset/tests/locustfile.py` solo incluye una petición simple `GET /filmdataset` con `print()` en vez de `catch_response=True`, sin evidencias de carga ejecutadas.
  5. **Efectos de la migración a `Egc-FilmHub/Film-Hub` e identidades Git**: es necesario actualizar los remotos locales y enlaces de `.github/ISSUE_TEMPLATE/config.yml` y `docs/`, unificar identidades Git locales en `git shortlog` y añadir los checks de `CI_branches.yml` y `CI_security.yml` al Ruleset `Protect main`.

---

## 3. ¿Qué haremos a continuación?

### Responsabilidad del Despliegue Continuo en Render.com
- **Ejecución técnica y despliegue (DevOps Lead — Luis Lucena Prieto, `@LuisLucena5`)**: asume la reparación de `CI_full.yml` y `docker/entrypoints/render_entrypoint.sh` (`T11`), el alta y configuración de los servicios **PRE** (`trunk`) y **PROD** (`main`) en Render junto con la base de datos MariaDB externa (`T6 / #17`), la configuración del secreto `RENDER_DEPLOY_HOOK_URL`, la implementación de `_reusable_setup.yml` + `CD_release.yml` + publicación de `v1.0.0` en `main` (`T5`) y la ejecución/aprobación inicial de `CD_render.yml`.
- **Gobernanza en `Egc-FilmHub` y validación (`@CGD5709`, PM / Owner)**: configura el entorno protegido `production` con revisor obligatorio, completa los Rulesets (`T12`) y valida `T6` (`#17`).
- **Control de calidad (`@jfpaardoo`, QA Lead)**: realiza la revisión pre-merge técnica de `T11` y `T5` y consolida las evidencias finales en `T15`.

### Cronograma por Hitos y Fechas Objetivo
- **Hito 1 — `30/11/2026` (Desbloqueo de CI Nivel 2 y PRE en Render)**:
  - Integración y cierre inmediato en `trunk` de `#11` (`T1`), `#12` (`T2`), `#13` (`T3`) y `#16` (`T4`).
  - **T14 (`@jfpaardoo`, revisor `@CGD5709`)**: publicación de esta acta y ampliación del plan maestro (`T11`-`T15`).
  - **T11 (`@LuisLucena5`, revisor `@jfpaardoo`)**: reparación de `e2e-selenium` en `CI_full.yml`, adaptación de `render_entrypoint.sh` (`${PORT:-80}`) y alineación de `fakenodo` en Render.
  - **T6 / `#17` (`@LuisLucena5`, revisor `@CGD5709`)**: despliegue operativo del entorno PRE (`trunk`) en Render.
- **Hito 2 — `01/12/2026` (Producción en Render, Release `v1.0.0` y Cobertura E2E/Carga)**:
  - **T5 (`@LuisLucena5`, revisor `@jfpaardoo`)**: workflow reutilizable (`_reusable_setup.yml`), `CD_release.yml` (SBOM con Syft + licencias), sincronización `trunk -> main` y tag/Release `v1.0.0`.
  - **Cierre de T6 / `#17`**: aprobación manual de `CD_render.yml` en el entorno `production` y verificación en vivo de PROD en Render.
  - **T12 (`@CGD5709`, revisor `@LuisLucena5`)**: actualización de URLs a `Egc-FilmHub/Film-Hub`, unificación de identidades/remotos Git y actualización del Ruleset `Protect main`.
  - **T13 (`@adriaradillam`, revisor `@jfpaardoo`)**: pruebas E2E Selenium para `#188` y `#213` y mejora de `app/features/filmdataset/tests/locustfile.py`.
- **Hito 3 — `02/12/2026` (Cierre Documental y Dossier Seguimiento 3)**:
  - **T9 y T10 (`@adriaradillam`)**: alineación documental de `docs/Metodologia_CI-CD.md` y `docs/README.md`, validación del DevContainer y captura de métricas reales de `rosemary locust`.
  - **T15 (`@jfpaardoo`, revisor `@adriaradillam`)**: elaboración del dossier técnico con métricas definitivas, ratios CI/CD, diagrama completo del pipeline, incongruencias y lecciones aprendidas para la presentación del Seguimiento 3.

---

## 4. Conclusiones
- La puesta en producción en **Render.com** desde `main` con `CI_full.yml` y `CD_render.yml` en verde constituye el camino crítico entre el `30/11/2026` y el `01/12/2026`, liderado operativamente por el responsable de DevOps (`@LuisLucena5`).
- Todas las nuevas tareas (`T11`-`T15`) nacen de hallazgos verificables de la auditoría frente a la plantilla del Seguimiento 3 y quedan especificadas con fecha objetivo, responsable, revisor cruzado, rama y criterios de aceptación en `docs/plan_accion_mejoras.md`.
