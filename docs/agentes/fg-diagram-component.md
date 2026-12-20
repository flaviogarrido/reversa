# Component Diagram (fg-diagram-component)

**Command:** `/fg-diagram-component`
**Phase:** Documentation (any time after discovery; also works on systems without Reversa)

---

## 🗺️ The cartographer who draws the map of the solution

The cartographer does not invent the territory: they walk the code, note what really exists and only then draw. Every box, route and integration on the map has a source file. Anything not yet validated is marked right on the drawing, so nobody mistakes a plan for reality.

---

## What it does

`fg-diagram-component` generates the architecture diagram of your system in the component view (C4 level 3), as two files: a vector **SVG** and a 2× **PNG**.

The work is split in two. The agent **discovers** the architecture by reading the code and the Reversa artifacts (`architecture.md`, `c4-components.md`, `dependencies.md`) and describes the system in a JSON spec. The skill's engine (`scripts/render_diagram.py`) **draws**: it measures text, wraps lines, aligns layers and routes arrows. The agent never writes SVG or coordinates by hand.

It only reads the project. It does not change code, specs or Reversa configuration.

This skill belongs to the `@flaviogarrido/reversa` fork and does not exist in the original `reversa` package.

---

## What the diagram shows

| Region | Content |
|--------|---------|
| Actors and external systems | Users, identity provider and coexisting systems |
| Client | Front end with one card per feature, plus Core and UI Kit |
| Backend | One frame per process (API, worker), with the pipeline, shared contracts and layered modules |
| Outbound adapters | One box per integration technology |
| Data and external services | Databases, queues, volumes, e-mail, colored by system type |
| Footer | Legend, dependency rules and run and CI modes |

Mocked or unvalidated items appear with a dashed chip or an orange badge. Secrets, passwords and connection strings never enter the drawing.

---

## What it produces

| File | Content |
|------|---------|
| `_reversa_sdd/diagramas/arquitetura-componentes.json` | The spec, the editable source of the diagram |
| `_reversa_sdd/diagramas/arquitetura-componentes.svg` | Vector diagram, with title and description for screen readers |
| `_reversa_sdd/diagramas/arquitetura-componentes.png` | High-resolution image, cropped to the exact size of the diagram |

The output folder follows `output_folder` in `.reversa/state.json`. Existing files are rewritten in full. To regenerate after editing the spec, run the engine again; the final report shows the command.

---

## Requirements

| Item | Purpose |
|------|---------|
| Python 3.8 or newer | Runs the engine |
| Pillow (`pip install pillow`) | Measures text with the real font. Without it the layout is approximate and the engine warns |
| Chrome, Edge or Chromium | Produces the PNG. Alternatives: `cairosvg`, `rsvg-convert` or `inkscape`. The `CHROME_PATH` variable points to the browser |

The skill installs nothing on its own. Without a browser it delivers only the SVG and the spec, and says why.

---

## How it works

1. Resolves the output folder and language, and reads the Reversa artifacts, if any, as a starting point.
2. Collects verifiable facts from the code: processes, modules, routes, ports, adapters, data and the real state of the project.
3. Writes the JSON spec from `assets/template-minimo.json`.
4. Renders with `--strict`: any layout warning (truncated chip, overlapping labels, unknown id) becomes an error and is fixed in the spec.
5. Opens the PNG and checks the overview and zoomed crops against `references/quality-checklist.md`.
6. Delivers the paths, what the diagram covers, what was left out and the caveats marked on it.

---

## When it stops or warns

| Situation | What happens |
|-----------|--------------|
| Python below 3.8 or missing | Stops and explains what is missing |
| Pillow missing | Warns that the layout will be approximate and suggests installing it; does not install it itself |
| No browser or rasterizer | Delivers the SVG and the spec (`--no-png`) and says the PNG was not produced |
| More than one system in the repository | Picks the active one and states the choice; asks only if the doubt changes the diagram significantly |
| Request to write outside the output folder | Reads `.reversa/reversa-config.json` and honors `allowLegacyEdits`; without permission, refuses and offers the diagrams folder |

---

## When to use

Use it when you want the visual map of the system's modules, layers, integrations and data:

```
/fg-diagram-component
```

It is not meant for sequence diagrams, ER, process flowcharts or BPMN.
