# Component Diagram (fg-diagram-component)

**Comando:** `/fg-diagram-component`
**Fase:** Documentación (en cualquier momento después del descubrimiento; también sirve para sistemas sin Reversa)

---

## 🗺️ El cartógrafo que dibuja el mapa de la solución

El cartógrafo no inventa el territorio: recorre el código, anota lo que existe de verdad y solo entonces dibuja. Cada caja, ruta e integración del mapa tiene un archivo de origen. Lo que aún no se validó aparece marcado en el propio dibujo, para que nadie confunda un plan con la realidad.

---

## Qué hace

`fg-diagram-component` genera el diagrama de arquitectura de tu sistema en la vista de componentes (C4 nivel 3), en dos archivos: un **SVG** vectorial y un **PNG** en escala 2×.

El trabajo se divide en dos partes. El agente **descubre** la arquitectura leyendo el código y los artefactos de Reversa (`architecture.md`, `c4-components.md`, `dependencies.md`) y describe el sistema en una spec JSON. El motor de la skill (`scripts/render_diagram.py`) **dibuja**: mide el texto, parte líneas, alinea las capas y enruta las flechas. El agente nunca escribe SVG ni coordenadas a mano.

Solo lee el proyecto. No modifica código, specs ni la configuración de Reversa.

Esta skill es del fork `@flaviogarrido/reversa` y no existe en el paquete `reversa` original.

---

## Qué muestra el diagrama

| Región | Contenido |
|--------|-----------|
| Actores y sistemas externos | Usuarios, proveedor de identidad y sistemas en coexistencia |
| Cliente | Front-end con una tarjeta por feature, más Core y UI Kit |
| Backend | Un marco por proceso (API, worker), con el pipeline, los contratos compartidos y los módulos en capas |
| Adaptadores de salida | Una caja por tecnología de integración |
| Datos y servicios externos | Bases de datos, colas, volúmenes, correo, con color por tipo de sistema |
| Pie | Leyenda, reglas de dependencia y modos de ejecución y CI |

Los elementos simulados o no validados aparecen con chip punteado o sello naranja. Secretos, contraseñas y connection strings nunca entran en el dibujo.

---

## Qué produce

| Archivo | Contenido |
|---------|-----------|
| `_reversa_sdd/diagramas/arquitetura-componentes.json` | La spec, fuente editable del diagrama |
| `_reversa_sdd/diagramas/arquitetura-componentes.svg` | Diagrama vectorial, con título y descripción para lectores de pantalla |
| `_reversa_sdd/diagramas/arquitetura-componentes.png` | Imagen de alta resolución, recortada al tamaño exacto del diagrama |

La carpeta de salida sigue el `output_folder` de `.reversa/state.json`. Si los archivos ya existen, se reescriben por completo. Para regenerar después de editar la spec, ejecuta el motor de nuevo; el informe final muestra el comando.

---

## Requisitos

| Elemento | Para qué |
|----------|----------|
| Python 3.8 o más reciente | Ejecuta el motor |
| Pillow (`pip install pillow`) | Mide el texto con la fuente real. Sin él el layout es aproximado y el motor avisa |
| Chrome, Edge o Chromium | Genera el PNG. Alternativas: `cairosvg`, `rsvg-convert` o `inkscape`. La variable `CHROME_PATH` indica el navegador |

La skill no instala nada por su cuenta. Sin navegador, entrega solo el SVG y la spec, y dice el motivo.

---

## Cómo trabaja

1. Resuelve la carpeta de salida y el idioma, y lee los artefactos de Reversa, si existen, como punto de partida.
2. Levanta hechos verificables en el código: procesos, módulos, rutas, puertos, adaptadores, datos y el estado real del proyecto.
3. Escribe la spec JSON a partir de `assets/template-minimo.json`.
4. Renderiza con `--strict`: cualquier aviso de layout (chip truncado, etiquetas superpuestas, id inexistente) se vuelve error y se corrige en la spec.
5. Abre el PNG y revisa la vista general y los recortes con zoom, con la lista de `references/quality-checklist.md`.
6. Entrega las rutas, lo que cubre el diagrama, lo que quedó fuera y las salvedades marcadas en él.

---

## Cuándo se detiene o avisa

| Situación | Qué ocurre |
|-----------|------------|
| Python menor que 3.8 o ausente | Se detiene y explica qué falta |
| Pillow ausente | Avisa que el layout será aproximado y sugiere instalarlo; no lo instala por su cuenta |
| Sin navegador ni rasterizador | Entrega el SVG y la spec (`--no-png`) y dice que el PNG no salió |
| Más de un sistema en el repositorio | Elige el activo y dice la elección; pregunta solo si la duda cambia el diagrama de forma relevante |
| Pedido de escribir fuera de la carpeta de salida | Lee `.reversa/reversa-config.json` y respeta `allowLegacyEdits`; sin permiso, rechaza y ofrece la carpeta de diagramas |

---

## Cuándo usarla

Úsala cuando quieras el mapa visual de los módulos, capas, integraciones y datos del sistema:

```
/fg-diagram-component
```

No sirve para diagramas de secuencia, ER, flujogramas de proceso o BPMN.
