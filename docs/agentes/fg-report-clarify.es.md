# Clarify Report (fg-report-clarify)

**Comando:** `/fg-report-clarify`
**Fase:** Forward (después de `/reversa-clarify`, paso opcional)

---

## El cronista que cuenta lo que quedó decidido

Después de varias rondas de preguntas y respuestas, nadie recuerda bien qué se decidió. El cronista no hace preguntas nuevas ni cambia una coma del texto: cuenta, sesión por sesión, qué se preguntó, qué se decidió y qué aún debe llegar a los otros documentos.

---

## Qué hace

`fg-report-clarify` lee las secciones Esclarecimientos, Lagunas e Historial del `requirements.md` de la feature activa y las convierte en una página HTML autocontenida. También lee la existencia y el estado de `roadmap.md`, `actions.md` y `audit/requirements-audit.md`, solo para la tabla de pendientes.

No modifica ningún artefacto de la feature, aunque se lo pidas. Para cambiar el contenido, usa el comando original del ciclo forward o edita el archivo a mano.

La página la arma el script de la propia skill (`references/build-report.mjs`) a partir de una plantilla fija (`references/template.html`), por eso se ve igual en toda feature. Requiere Node.js en el PATH. Tiene tema claro y oscuro según el sistema y no depende de red ni de fuentes externas.

Esta skill es del fork `@flaviogarrido/reversa` y no existe en el paquete `reversa` original.

---

## Qué muestra la página

| Tarjeta | Contenido |
|---|---|
| Números grandes | Preguntas respondidas, marcadores `[DÚVIDA]` restantes, hallazgos tratados y decisiones asumidas (nunca sumadas a las preguntas) |
| Preguntas por tema | Una barra por tema de la taxonomía del clarify |
| Resolución de los hallazgos | Franja que separa lo que decidió el usuario del ajuste mecánico |
| Línea de tiempo | Una sesión por tarjeta, en orden |
| Efecto en otros artefactos | Tabla de lo que el roadmap y las acciones aún no reflejan de las decisiones |

---

## Cuándo se detiene o avisa

| Situación | Qué ocurre |
|---|---|
| Sin `.reversa/active-requirements.json` | Se detiene y apunta a `/reversa-requirements` |
| `requirements.md` sin la sección `## Esclarecimentos` | Se detiene, dice que no hay sesión de clarify y apunta a `/reversa-clarify` |
| Todo ya propagado a los otros artefactos | Lo marca `ok`; no inventa pendientes |
| Node.js no disponible | Se detiene; no escribe el HTML a mano |

---

## Qué produce

| Archivo | Contenido |
|---|---|
| `<feature-dir>/clarify-report.html` | Informe visual autocontenido de la feature |

Es el único archivo que la skill escribe en el proyecto, reescrito por completo en cada ejecución. El JSON intermedio va a una carpeta temporal fuera del repositorio. El informe final en el chat trae la ruta de la página, los conteos principales, el aviso de que nada más fue modificado y el siguiente paso.

---

## Cuándo usarla

Úsala después de `/reversa-clarify`, cuando quieras revisar qué se decidió y qué falta propagar:

```
/fg-report-clarify
```

Si queda algún `[DÚVIDA]`, la página sugiere otra ronda de `/reversa-clarify`; si no queda ninguno, `/reversa-plan`.
