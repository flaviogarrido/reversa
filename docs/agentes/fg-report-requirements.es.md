# Requirements Report (fg-report-requirements)

**Comando:** `/fg-report-requirements`
**Fase:** Forward (después de `/reversa-requirements`, paso opcional)

---

## El escaparatista que pone los requisitos en vitrina

El redactor entrega un documento de requisitos largo y denso. El escaparatista no reescribe nada ni opina sobre las prioridades: ordena lo que ya está escrito en una vitrina donde se ve de un vistazo cuántos requisitos hay, cuánto pesa cada uno y qué sigue sin respuesta.

---

## Qué hace

`fg-report-requirements` lee el `requirements.md` de la feature activa y lo convierte en una página HTML autocontenida. También lee `.reversa/templates/requirements-template.md`, solo para comprobar la lista de secciones obligatorias.

No modifica ningún artefacto de la feature, aunque se lo pidas. Para cambiar el contenido, usa el comando original del ciclo forward o edita el archivo a mano.

La página la arma el script de la propia skill (`references/build-report.mjs`) a partir de una plantilla fija (`references/template.html`), por eso se ve igual en toda feature. Requiere Node.js en el PATH. Tiene tema claro y oscuro según el sistema y no depende de red ni de fuentes externas.

Esta skill es del fork `@flaviogarrido/reversa` y no existe en el paquete `reversa` original.

---

## Qué muestra la página

| Tarjeta | Contenido |
|---|---|
| Encabezado y números grandes | Feature, fecha y KPIs: requisitos funcionales, reglas BN, RNF, escenarios Gherkin, personas y elementos abiertos |
| Prioridad | Requisitos funcionales por MoSCoW (Must, Should, Could, Won't) |
| Confianza por sección | Conteo de 🟢, 🟡 y 🔴 por sección del documento |
| Todos los conceptos | Cada concepto de la plantilla, incluso los vacíos, que aparecen con guion y la marca "No encontrado" |
| Requisitos funcionales | Lista con ID, texto, prioridad y confianza |

---

## Cuándo se detiene o avisa

| Situación | Qué ocurre |
|---|---|
| Sin `.reversa/active-requirements.json` | Se detiene y apunta a `/reversa-requirements` |
| Sin `requirements.md` | Se detiene y apunta a `/reversa-requirements` |
| Sección de la plantilla ausente en el documento | No es un error: se vuelve concepto con guion y "No encontrado" |
| Node.js no disponible | Se detiene; no escribe el HTML a mano |

---

## Qué produce

| Archivo | Contenido |
|---|---|
| `<feature-dir>/requirements-report.html` | Informe visual autocontenido de la feature |

Es el único archivo que la skill escribe en el proyecto, reescrito por completo en cada ejecución. El JSON intermedio va a una carpeta temporal fuera del repositorio. El informe final en el chat trae la ruta de la página, los conteos principales, el aviso de que nada más fue modificado y el siguiente paso.

---

## Cuándo usarla

Úsala después de `/reversa-requirements` (o `/reversa-clarify`), cuando quieras revisar o mostrar los requisitos en una página visual:

```
/fg-report-requirements
```

Si los requisitos cambian, ejecuta la skill de nuevo para generar una página nueva.
