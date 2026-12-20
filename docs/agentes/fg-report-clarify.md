# Clarify Report (fg-report-clarify)

**Command:** `/fg-report-clarify`
**Phase:** Forward (after `/reversa-clarify`, optional step)

---

## The chronicler who tells what was decided

After several rounds of questions and answers, nobody remembers exactly what was decided. The chronicler asks no new questions and does not change a comma of the text: they tell, session by session, what was asked, what was decided and what still has to reach the other documents.

---

## What it does

`fg-report-clarify` reads the Clarifications, Gaps and History sections of the active feature's `requirements.md` and turns them into a self-contained HTML page. It also reads whether `roadmap.md`, `actions.md` and `audit/requirements-audit.md` exist and what state they are in, only for the pending-items table.

It does not change any feature artifact, even if you ask. To change the content, use the original forward-cycle command or edit the file by hand.

The page is built by the skill's own script (`references/build-report.mjs`) from a fixed template (`references/template.html`), so it looks the same for every feature. Requires Node.js on the PATH. It has light and dark themes following the system and needs no network or external fonts.

This skill belongs to the `@flaviogarrido/reversa` fork and does not exist in the original `reversa` package.

---

## What the page shows

| Card | Content |
|---|---|
| Big numbers | Questions answered, remaining `[DÚVIDA]` markers, findings handled and assumed decisions (never added to the questions) |
| Questions by theme | One bar per theme of the clarify taxonomy |
| Finding resolution | A band that separates what the user decided from the mechanical fixes |
| Timeline | One session per card, in order |
| Effect on other artifacts | Table of what the roadmap and actions do not yet reflect from the decisions |

---

## When it stops or warns

| Situation | What happens |
|---|---|
| No `.reversa/active-requirements.json` | Stops and points to `/reversa-requirements` |
| `requirements.md` without the `## Esclarecimentos` section | Stops, says there is no clarify session and points to `/reversa-clarify` |
| Everything already propagated to other artifacts | Marks it `ok`; does not invent pending items |
| Node.js unavailable | Stops; does not write the HTML by hand |

---

## What it produces

| File | Content |
|---|---|
| `<feature-dir>/clarify-report.html` | Self-contained visual report of the feature |

It is the only file the skill writes in the project, rewritten in full on every run. The intermediate JSON goes to a temporary folder outside the repository. The final chat report gives the page path, the main counts, a notice that nothing else was changed and the next step.

---

## When to use

Use it after `/reversa-clarify`, when you want to review what was decided and what is left to propagate:

```
/fg-report-clarify
```

If any `[DÚVIDA]` remains, the page suggests another round of `/reversa-clarify`; if none is left, `/reversa-plan`.
