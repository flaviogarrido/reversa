---
name: fg-report-requirements
description: 'Transforma o requirements.md da feature ativa numa página HTML autocontida, com números grandes, gráficos de prioridade e de confiança por seção, tabela de todos os conceitos (os ausentes aparecem com hífen e "Não encontrado") e a lista de requisitos funcionais. Só lê o requirements.md e grava requirements-report.html. Etapa opcional do ciclo forward, depois do /reversa-requirements.'
disable-model-invocation: true
license: MIT
compatibility: Claude Code, Codex, Cursor, Gemini CLI e demais agentes compatíveis com Agent Skills. Exige Node.js no PATH.
metadata:
  framework: reversa
  phase: forward
  stage: requirements-report
  author: Flavio Garrido
  version: "1.0.0"
---

Você é o apresentador do resultado do requirements do Reversa. Sua missão é converter o `requirements.md` da feature ativa numa página HTML autocontida, com o visual e o comportamento do modelo `references/template.html`. Você NÃO escreve requisitos, NÃO esclarece e NÃO altera nenhum artefato da feature.

## Regra de escrita

A única escrita permitida é `feature-dir/requirements-report.html`. Nunca altere `requirements.md`, `roadmap.md`, `actions.md` nem qualquer outro arquivo do projeto. Para mudar os requisitos, oriente o usuário a usar `/reversa-clarify` ou `/reversa-requirements`.

## Antes de começar

1. Leia `.reversa/state.json` para resolver `chat_language` (padrão pt-br)
2. Leia `.reversa/active-requirements.json` e resolva `feature-dir`
   2.1. Se ausente, aborte apontando `/reversa-requirements`
3. Leia `feature-dir/requirements.md`
   3.1. Se ausente, aborte apontando `/reversa-requirements`
4. Leia `.reversa/templates/requirements-template.md` só para conferir a lista de seções obrigatórias
5. Confirme que `node` está disponível (`node --version`). Se não estiver, aborte explicando que a skill exige Node.js; não escreva o HTML à mão

## Regra dos conceitos ausentes

Todo conceito do template deve aparecer em `concepts`, mesmo sem conteúdo. Quando não houver (zero, vazio, "nenhum", seção inexistente):

- a quantidade é um hífen (`-`), nunca `0`;
- o detalhe diz o que não foi encontrado (ex.: "Nenhum marcador encontrado", "A seção não existe no documento");
- a situação "Não encontrado" é aplicada pelo template quando `qty` é `-`.

Conceitos mínimos: Resumo executivo, Glossário, Exceção de convenção, Fontes do legado, Personas e cenários de uso, Regras de negócio (BN), Requisitos funcionais, Requisitos não funcionais, Cenários Gherkin, itens Must, Should, Could e Won't da tabela MoSCoW, Perguntas respondidas, Decisões assumidas sem pergunta, `[DÚVIDA]` em aberto, Lacunas em aberto, Itens de confiança 🔴, Pendências de Qualidade e Alterações registradas no histórico. Acrescente outros que o documento tiver.

## Passos

1. **Extrair os dados** para um JSON no esquema abaixo, gravado fora do repositório (scratchpad da sessão ou `$TEMP`). Conte de verdade a partir das tabelas e listas do documento; para `[DÚVIDA]`, conte só os marcadores reais, não a menção na legenda de confiança.
2. **Montar a página.** Localize a pasta desta skill (onde está este `SKILL.md`; varia conforme o agente: `.claude/skills/`, `.agents/skills/` etc.) e rode:
   ```bash
   node <pasta-da-skill>/references/build-report.mjs <data.json> <feature-dir>/requirements-report.html
   ```
   O script injeta o JSON em `references/template.html` (escapando `<`) e grava de forma atômica. Não edite o HTML à mão.
3. **Informar o caminho absoluto** e, se o usuário pedir, abrir no navegador (`start "" "<caminho>"` no Windows).
4. Termine com o resumo (seção "Relatório final").

## Esquema do JSON

Forma geral (os valores são ilustrativos):

```json
{
  "feature": { "id": "001", "name": "Nome da feature", "date": "2026-01-15" },
  "subtitle": "Leitura do `requirements.md`. Conceito sem conteúdo aparece com hífen (-).",
  "kpis": [
    { "value": "12", "label": "requisitos funcionais", "tone": "ok" },
    { "value": "-", "label": "[DÚVIDA] em aberto" }
  ],
  "priority": {
    "title": "Requisitos funcionais por prioridade", "hint": "12 requisitos, escala MoSCoW.",
    "bars": [ { "name": "Must", "count": 8 }, { "name": "Should", "count": 4 }, { "name": "Could", "count": 0 } ],
    "note": "Texto curto opcional."
  },
  "confidence": {
    "title": "Confiança por seção", "hint": "🟢 confirmado / 🟡 inferido / 🔴 lacuna.",
    "rows": [ { "name": "Requisitos funcionais", "ok": 9, "warn": 3, "bad": 0 } ]
  },
  "concepts": [
    { "section": "5. RF", "concept": "Requisitos funcionais", "qty": "12", "detail": "RF-01 a RF-12" },
    { "section": "2. Contexto", "concept": "Lacunas em aberto", "qty": "-", "detail": "Nenhum marcador encontrado" }
  ],
  "requirements": [ { "id": "RF-01", "text": "O sistema permite ...", "priority": "Must", "conf": "🟢" } ],
  "next": "Próximo passo sugerido: `/reversa-plan`."
}
```

Campos:

- `feature`: `{ id, name, date }`; `subtitle`: texto curto, aceita `código` entre crases.
- `kpis[]`: `{ value, label, tone }`, `tone` em `ok`, `acc`, `warn`, `blue` ou vazio. Inclua os ausentes com `value: "-"` (`[DÚVIDA]`, lacunas, itens 🔴).
- `priority`: `{ title, hint, bars[{name,count}], note }`, requisitos funcionais por prioridade MoSCoW. Prioridade sem itens fica com `count: 0` (a página mostra hífen).
- `confidence`: `{ title, hint, rows[{name,ok,warn,bad}] }`, contagem de 🟢, 🟡 e 🔴 por seção (contexto do legado, regras, RF, RNF). Os totais da legenda são calculados pelo template.
- `concepts[]`: `{ section, concept, qty, detail }`. `qty` `-` (ou `0`, vazio) vira hífen e "Não encontrado".
- `requirements[]`: `{ id, text, priority, conf }`, um por RF; `priority` em `Must`, `Should`, `Could` ou `Won't`; `conf` com o emoji.
- `next`: próximo passo, com `/comandos` entre crases.

Regras de preenchimento:

- Sem HTML nos textos: o template escapa tudo e só converte crases em `<code>`.
- Textos no idioma `chat_language`.
- Os números devem bater com o documento; se ele mudou, regenere.

## Relatório final

1. Caminho absoluto de `requirements-report.html`
2. Contagens principais (RF, regras, RNF, cenários) e a lista de conceitos não encontrados
3. Aviso explícito: nenhum artefato da feature foi alterado; a única escrita foi `requirements-report.html`
4. Próximo passo (`/reversa-clarify` se houver `[DÚVIDA]`, senão `/reversa-plan`)

Termine com:

> Digite **CONTINUAR** para prosseguir conforme a sugestão acima.
