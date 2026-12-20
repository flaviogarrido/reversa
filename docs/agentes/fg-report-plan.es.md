# Plan Report (fg-report-plan)

**Comando:** `/fg-report-plan`
**Fase:** Forward (después de `/reversa-plan`, paso opcional)

---

## El arquitecto que muestra la maqueta del plan

La planificación está repartida en varios archivos: roadmap, investigación, datos, guion de prueba, contratos. El arquitecto no rediseña el plan: arma la maqueta con todo lo que existe y deja las piezas que faltan marcadas como "No encontrado", para que nadie crea que están ahí.

---

## Qué hace

`fg-report-plan` lee `roadmap.md`, `investigation.md`, `data-delta.md`, `onboarding.md` e `interfaces/*` de la feature activa y los convierte en una página HTML autocontenida. Solo `roadmap.md` es obligatorio; cualquier otro archivo ausente se vuelve una tarjeta "No encontrado".

No modifica ningún artefacto de la feature, aunque se lo pidas. Para cambiar el contenido, usa el comando original del ciclo forward o edita el archivo a mano.

La página la arma el script de la propia skill (`references/build-report.mjs`) a partir de una plantilla fija (`references/template.html`), por eso se ve igual en toda feature. Requiere Node.js en el PATH. Tiene tema claro y oscuro según el sistema y no depende de red ni de fuentes externas.

Esta skill es del fork `@flaviogarrido/reversa` y no existe en el paquete `reversa` original.

---

## Qué muestra la página

| Tarjeta | Contenido |
|---|---|
| Números grandes | Decisiones técnicas, supuestos, riesgos, componentes nuevos, pasos de prueba y los elementos ausentes con guion |
| Decisiones por confianza | Conteo de 🟢, 🟡 y 🔴 |
| Riesgos por impacto | Alto, medio y bajo |
| Archivos leídos | Una tarjeta por archivo del plan, encontrado o no |
| Todos los conceptos | Cada concepto de cada archivo, los ausentes con guion y "No encontrado" |
| Delta arquitectónico y riesgos | Componentes nuevos o modificados y la tabla de riesgos con impacto y probabilidad |

---

## Cuándo se detiene o avisa

| Situación | Qué ocurre |
|---|---|
| Sin `.reversa/active-requirements.json` | Se detiene y apunta a `/reversa-requirements` |
| Sin `roadmap.md` | Se detiene y apunta a `/reversa-plan` |
| Falta `investigation.md`, `data-delta.md`, `onboarding.md` o `interfaces/` | No es un error: se vuelve tarjeta y concepto "No encontrado" |
| Node.js no disponible | Se detiene; no escribe el HTML a mano |

---

## Qué produce

| Archivo | Contenido |
|---|---|
| `<feature-dir>/plan-report.html` | Informe visual autocontenido de la feature |

Es el único archivo que la skill escribe en el proyecto, reescrito por completo en cada ejecución. El JSON intermedio va a una carpeta temporal fuera del repositorio. El informe final en el chat trae la ruta de la página, los conteos principales, el aviso de que nada más fue modificado y el siguiente paso.

---

## Cuándo usarla

Úsala después de `/reversa-plan`, cuando quieras revisar o mostrar el plan en una página visual:

```
/fg-report-plan
```

El siguiente paso sugerido es `/reversa-to-do`.
