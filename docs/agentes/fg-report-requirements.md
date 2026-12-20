# Requirements Report (fg-report-requirements)

**Command:** `/fg-report-requirements`
**Phase:** Forward (after `/reversa-requirements`, optional step)

---

## The window dresser who puts the requirements on display

The writer hands over a long, dense requirements document. The window dresser rewrites nothing and has no opinion on priorities: they arrange what is already written into a display where you can see at a glance how many requirements there are, how much each one matters and what is still unanswered.

---

## What it does

`fg-report-requirements` reads the active feature's `requirements.md` and turns it into a self-contained HTML page. It also reads `.reversa/templates/requirements-template.md`, only to check the list of required sections.

It does not change any feature artifact, even if you ask. To change the content, use the original forward-cycle command or edit the file by hand.

The page is built by the skill's own script (`references/build-report.mjs`) from a fixed template (`references/template.html`), so it looks the same for every feature. Requires Node.js on the PATH. It has light and dark themes following the system and needs no network or external fonts.

This skill belongs to the `@flaviogarrido/reversa` fork and does not exist in the original `reversa` package.

---

## What the page shows

| Card | Content |
|---|---|
| Header and big numbers | Feature, date and KPIs: functional requirements, BN rules, NFRs, Gherkin scenarios, personas and open items |
| Priority | Functional requirements by MoSCoW (Must, Should, Could, Won't) |
| Confidence by section | Count of 🟢, 🟡 and 🔴 per document section |
| All concepts | Every concept in the template, including empty ones, shown with a hyphen and the "Not found" mark |
| Functional requirements | List with ID, text, priority and confidence |

---

## When it stops or warns

| Situation | What happens |
|---|---|
| No `.reversa/active-requirements.json` | Stops and points to `/reversa-requirements` |
| No `requirements.md` | Stops and points to `/reversa-requirements` |
| Template section missing from the document | Not an error: becomes a concept with a hyphen and "Not found" |
| Node.js unavailable | Stops; does not write the HTML by hand |

---

## What it produces

| File | Content |
|---|---|
| `<feature-dir>/requirements-report.html` | Self-contained visual report of the feature |

It is the only file the skill writes in the project, rewritten in full on every run. The intermediate JSON goes to a temporary folder outside the repository. The final chat report gives the page path, the main counts, a notice that nothing else was changed and the next step.

---

## When to use

Use it after `/reversa-requirements` (or `/reversa-clarify`), when you want to review or present the requirements on a visual page:

```
/fg-report-requirements
```

If the requirements change, run the skill again to generate a new page.
