# Plan Report (fg-report-plan)

**Command:** `/fg-report-plan`
**Phase:** Forward (after `/reversa-plan`, optional step)

---

## The architect who shows the scale model of the plan

The planning is scattered across several files: roadmap, investigation, data, test script, contracts. The architect does not redesign the plan: they build the scale model with everything that exists and leave the missing pieces marked "Not found", so nobody assumes they are there.

---

## What it does

`fg-report-plan` reads `roadmap.md`, `investigation.md`, `data-delta.md`, `onboarding.md` and `interfaces/*` of the active feature and turns them into a self-contained HTML page. Only `roadmap.md` is required; any other missing file becomes a "Not found" card.

It does not change any feature artifact, even if you ask. To change the content, use the original forward-cycle command or edit the file by hand.

The page is built by the skill's own script (`references/build-report.mjs`) from a fixed template (`references/template.html`), so it looks the same for every feature. Requires Node.js on the PATH. It has light and dark themes following the system and needs no network or external fonts.

This skill belongs to the `@flaviogarrido/reversa` fork and does not exist in the original `reversa` package.

---

## What the page shows

| Card | Content |
|---|---|
| Big numbers | Technical decisions, assumptions, risks, new components, test steps and missing items with a hyphen |
| Decisions by confidence | Count of 🟢, 🟡 and 🔴 |
| Risks by impact | High, medium and low |
| Files read | One card per plan file, found or not |
| All concepts | Every concept of every file, the missing ones with a hyphen and "Not found" |
| Architectural delta and risks | New or changed components and the risk table with impact and probability |

---

## When it stops or warns

| Situation | What happens |
|---|---|
| No `.reversa/active-requirements.json` | Stops and points to `/reversa-requirements` |
| No `roadmap.md` | Stops and points to `/reversa-plan` |
| `investigation.md`, `data-delta.md`, `onboarding.md` or `interfaces/` missing | Not an error: becomes a "Not found" card and concept |
| Node.js unavailable | Stops; does not write the HTML by hand |

---

## What it produces

| File | Content |
|---|---|
| `<feature-dir>/plan-report.html` | Self-contained visual report of the feature |

It is the only file the skill writes in the project, rewritten in full on every run. The intermediate JSON goes to a temporary folder outside the repository. The final chat report gives the page path, the main counts, a notice that nothing else was changed and the next step.

---

## When to use

Use it after `/reversa-plan`, when you want to review or present the plan on a visual page:

```
/fg-report-plan
```

The suggested next step is `/reversa-to-do`.
