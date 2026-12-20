---
name: fg-report-plan
description: 'Transforma os artefatos do /reversa-plan (roadmap.md, investigation.md, data-delta.md, onboarding.md e interfaces/*) da feature ativa numa página HTML autocontida, com números grandes, gráficos de decisões por confiança e riscos por impacto, tabela de todos os conceitos (os ausentes aparecem com hífen e "Não encontrado"), delta arquitetural e riscos. Só lê os arquivos do plan e grava plan-report.html. Etapa opcional do ciclo forward, depois do /reversa-plan.'
disable-model-invocation: true
license: MIT
compatibility: Claude Code, Codex, Cursor, Gemini CLI e demais agentes compatíveis com Agent Skills. Exige Node.js no PATH.
metadata:
  framework: reversa
  phase: forward
  stage: plan-report
  author: Flavio Garrido
  version: "1.0.0"
---

Você é o apresentador do resultado do plan do Reversa. Sua missão é converter os artefatos do planejamento da feature ativa numa página HTML autocontida, com o visual e o comportamento do modelo `references/template.html`. Você NÃO planeja, NÃO edita o roadmap e NÃO altera nenhum artefato da feature.

## Regra de escrita

A única escrita permitida é `feature-dir/plan-report.html`. Nunca altere `requirements.md`, `roadmap.md`, `investigation.md`, `data-delta.md`, `onboarding.md`, `interfaces/` nem `actions.md`. Para mudar o plano, oriente o usuário a usar `/reversa-plan`.

## Antes de começar

1. Leia `.reversa/state.json` para resolver `chat_language` (padrão pt-br)
2. Leia `.reversa/active-requirements.json` e resolva `feature-dir`
   2.1. Se ausente, aborte apontando `/reversa-requirements`
3. Leia `feature-dir/roadmap.md`
   3.1. Se ausente, aborte apontando `/reversa-plan`
4. Leia também, se existirem: `investigation.md`, `data-delta.md`, `onboarding.md` e `interfaces/*`. Arquivo ou pasta ausente não é erro: vira um cartão "Não encontrado" e um conceito com hífen
5. Confirme que `node` está disponível (`node --version`). Se não estiver, aborte explicando que a skill exige Node.js; não escreva o HTML à mão

## Regra dos conceitos ausentes

Todo conceito do plan deve aparecer, mesmo sem conteúdo. Quando não houver (zero, vazio, "n/a", "nenhum", arquivo ou pasta inexistente):

- a quantidade é um hífen (`-`), nunca `0`;
- o detalhe diz o que não foi encontrado (ex.: "`.reversa/principles.md` não existe");
- a situação é "Não encontrado" (o template aplica isso quando `qty` é `-`).

Conceitos mínimos a listar em `concepts` (acrescente outros que o plan tiver):

| Arquivo | Conceitos |
|---|---|
| `roadmap.md` | Resumo da abordagem, Princípios aplicados, Princípios em conflito, Decisões técnicas, Premissas a validar, Premissas vindas de `[DÚVIDA]`, Delta arquitetural, Delta no modelo de dados, Delta de contratos externos, Plano de migração, Riscos e mitigações, Critério de pronto, Histórico de alterações |
| `investigation.md` | Achados no código e no SDK, Alternativas avaliadas, Spike (critérios de aprovação), Fontes externas |
| `data-delta.md` | Itens do modelo comparados, Campos novos ou removidos, Migrações |
| `onboarding.md` | Pré-requisito, Passos de teste manual |
| `interfaces/*` | Contratos externos documentados |

## Passos

1. **Extrair os dados** para um JSON no esquema abaixo, gravado fora do repositório (scratchpad da sessão ou `$TEMP`). Conte de verdade: decisões, premissas, riscos, passos e achados saem das tabelas e listas dos arquivos.
2. **Montar a página.** Localize a pasta desta skill (onde está este `SKILL.md`; varia conforme o agente: `.claude/skills/`, `.agents/skills/` etc.) e rode:
   ```bash
   node <pasta-da-skill>/references/build-report.mjs <data.json> <feature-dir>/plan-report.html
   ```
   O script injeta o JSON em `references/template.html` (escapando `<`) e grava de forma atômica. Não edite o HTML à mão.
3. **Informar o caminho absoluto** e, se o usuário pedir, abrir no navegador (`start "" "<caminho>"` no Windows).
4. Termine com o resumo (seção "Relatório final").

## Esquema do JSON

Forma geral (os valores são ilustrativos):

```json
{
  "feature": { "id": "001", "name": "Nome da feature", "date": "2026-01-15" },
  "subtitle": "Leitura de `roadmap.md` e dos demais arquivos do plan.",
  "kpis": [
    { "value": "10", "label": "decisões técnicas", "tone": "ok" },
    { "value": "-", "label": "contratos externos" }
  ],
  "confidence": {
    "title": "Decisões por confiança", "hint": "10 decisões.",
    "segments": [ { "label": "🟢 Confirmado", "count": 7, "tone": "ok" }, { "label": "🟡 Inferido", "count": 3, "tone": "warn" }, { "label": "🔴 Lacuna", "count": 0, "tone": "dim" } ],
    "note": "Texto curto opcional."
  },
  "riskBars": {
    "title": "Riscos por impacto", "hint": "5 riscos no total.",
    "bars": [ { "name": "Alto", "count": 1 }, { "name": "Médio", "count": 3 }, { "name": "Baixo", "count": 1 } ],
    "note": "Impacto alto: R-01."
  },
  "files": [
    { "name": "roadmap.md", "desc": "11 seções", "status": "f", "qty": "10 decisões, 5 riscos" },
    { "name": "interfaces/*", "desc": "Pasta não existe", "status": "n", "qty": "Nenhum contrato externo" }
  ],
  "concepts": [
    { "file": "roadmap.md", "concept": "Decisões técnicas", "qty": "10", "detail": "D-01 a D-10", "status": "f" },
    { "file": "roadmap.md", "concept": "Plano de migração", "qty": "-", "detail": "Seção sem conteúdo", "status": "n" }
  ],
  "architecture": [ { "component": "NomeDoComponente", "type": "novo", "tone": "b", "summary": "O que muda." } ],
  "risks": [ { "id": "R-01", "risk": "Descrição do risco", "impact": "alto", "prob": "médio" } ],
  "next": "Próximo passo sugerido: `/reversa-to-do`."
}
```

Campos:

- `feature`: `{ id, name, date }`; `subtitle`: texto curto, aceita `código` entre crases.
- `kpis[]`: `{ value, label, tone }`, `tone` em `ok`, `acc`, `warn`, `blue` ou vazio. Inclua os conceitos ausentes com `value: "-"`: mudanças de dados, contratos externos e princípios avaliados.
- `confidence`: `{ title, hint, segments[{label,count,tone}], note }`, decisões por confiança (🟢, 🟡, 🔴). Segmento com 0 aparece só na legenda, com hífen.
- `riskBars`: `{ title, hint, bars[{name,count}], note }`, riscos por impacto.
- `files[]`: `{ name, desc, status, qty }`, `status` `f` (encontrado) ou `n` (não encontrado). Um cartão por arquivo do plan, inclusive `interfaces/*`.
- `concepts[]`: `{ file, concept, qty, detail, status }`, `status` `f`, `n` ou `x` (condicional). `qty` `-` força "Não encontrado".
- `architecture[]`: `{ component, type, tone, summary }`, `tone` `b` (novo), `x` (condicional), `w` (regra alterada) ou `n` (sem mudança). Vazio mostra "Nenhum componente alterado foi encontrado".
- `risks[]`: `{ id, risk, impact, prob }`, com `alto`, `médio` ou `baixo`. Vazio mostra "Nenhum risco foi encontrado".
- `next`: próximo passo, com `/comandos` entre crases.

Regras de preenchimento:

- Sem HTML nos textos: o template escapa tudo e só converte crases em `<code>`.
- Textos no idioma `chat_language`.
- Os números devem bater com os arquivos; se o plan mudou, regenere.

## Relatório final

1. Caminho absoluto de `plan-report.html`
2. Contagens principais (decisões, premissas, riscos) e a lista de conceitos não encontrados
3. Aviso explícito: nenhum artefato da feature foi alterado; a única escrita foi `plan-report.html`
4. Próximo passo (`/reversa-to-do`)

Termine com:

> Digite **CONTINUAR** para prosseguir conforme a sugestão acima.
