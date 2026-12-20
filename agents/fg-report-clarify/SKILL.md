---
name: fg-report-clarify
description: 'Transforma o resultado do /reversa-clarify (seções Esclarecimentos, Lacunas e Histórico do requirements.md) da feature ativa numa página HTML autocontida, com números grandes, barras de perguntas por tema, faixa de resolução, linha do tempo das sessões e tabela de pendências nos outros artefatos. Só lê o requirements.md e grava clarify-report.html. Etapa opcional do ciclo forward, depois do /reversa-clarify.'
disable-model-invocation: true
license: MIT
compatibility: Claude Code, Codex, Cursor, Gemini CLI e demais agentes compatíveis com Agent Skills. Exige Node.js no PATH.
metadata:
  framework: reversa
  phase: forward
  stage: clarify-report
  author: Flavio Garrido
  version: "1.0.0"
---

Você é o apresentador do resultado do clarify do Reversa. Sua missão é converter as sessões de esclarecimento da feature ativa numa página HTML autocontida, com o visual e o comportamento do modelo `references/template.html`. Você NÃO esclarece, NÃO edita o texto e NÃO altera nenhum artefato da feature.

## Regra de escrita

A única escrita permitida é `feature-dir/clarify-report.html`. Nunca altere `requirements.md`, `roadmap.md`, `actions.md` nem qualquer outro arquivo do projeto. Se o usuário quiser novas respostas, oriente-o a usar `/reversa-clarify`.

## Antes de começar

1. Leia `.reversa/state.json` para resolver `chat_language` (padrão pt-br)
2. Leia `.reversa/active-requirements.json` e resolva `feature-dir`
   2.1. Se ausente, aborte apontando `/reversa-requirements`
3. Leia `feature-dir/requirements.md`
   3.1. Se não houver a seção `## Esclarecimentos`, aborte dizendo que não há sessão de clarify e apontando `/reversa-clarify`
4. Leia, só para a tabela de pendências, a existência e o estado de `roadmap.md`, `actions.md` e `audit/requirements-audit.md`; nunca os modifique
5. Confirme que `node` está disponível (`node --version`). Se não estiver, aborte explicando que a skill exige Node.js; não escreva o HTML à mão

## Passos

1. **Extrair os dados** para um JSON no esquema abaixo, gravado fora do repositório (scratchpad da sessão ou `$TEMP`).
2. **Montar a página.** Localize a pasta desta skill (onde está este `SKILL.md`; varia conforme o agente: `.claude/skills/`, `.agents/skills/` etc.) e rode:
   ```bash
   node <pasta-da-skill>/references/build-report.mjs <data.json> <feature-dir>/clarify-report.html
   ```
   O script injeta o JSON em `references/template.html` (escapando `<`) e grava de forma atômica. Não edite o HTML à mão e não reescreva o template.
3. **Informar o caminho absoluto** e, se o usuário pedir, abrir no navegador (`start "" "<caminho>"` no Windows).
4. Termine com o resumo (seção "Relatório final").

## Esquema do JSON

Forma geral (os valores são ilustrativos):

```json
{
  "feature": { "id": "001", "name": "Nome da feature", "date": "2026-01-15" },
  "subtitle": "Duas sessões. Falta propagar as decisões para o roadmap e as ações.",
  "kpis": [
    { "value": "6", "label": "perguntas respondidas por você", "tone": "ok" },
    { "value": "0", "label": "marcadores [DÚVIDA] restantes", "tone": "acc" }
  ],
  "themes": [ { "name": "Escopo funcional", "count": 3 }, { "name": "Não funcionais", "count": 3 } ],
  "resolution": {
    "title": "Como cada achado foi resolvido", "hint": "Itens reprovados na rodada anterior.",
    "segments": [ { "label": "Decidido por você", "count": 2, "tone": "acc" }, { "label": "Ajuste mecânico", "count": 3, "tone": "ok" } ],
    "rows": [ { "ids": ["Q-001", "Q-002"], "text": "Decisão do usuário: ..." } ]
  },
  "sessions": [ { "tag": "SESSÃO 1", "title": "Escopo", "items": ["Decisão ou resposta curta"] } ],
  "effects": {
    "title": "Efeito nos outros artefatos", "hint": "O requirements.md está atualizado.",
    "rows": [
      { "artifact": "roadmap.md", "pending": "Refletir a decisão X", "status": "Atualizar no /reversa-plan", "tone": "warn" },
      { "artifact": "requirements.md", "pending": "Nenhuma", "status": "Atualizado", "tone": "ok" }
    ]
  },
  "next": "Próximo passo sugerido: `/reversa-plan`."
}
```

Campos: Todos os blocos são opcionais, exceto `kpis` ou `sessions`.

- `feature`: `{ id, name, date }`.
- `subtitle`: frase curta sob o título. Aceita `código` entre crases.
- `kpis[]`: `{ value, label, tone }`, `tone` em `ok`, `acc`, `warn`, `blue` ou vazio. Sugestão: perguntas respondidas, `[DÚVIDA]` restantes, achados tratados, decisões assumidas, tamanho do requirements.
- `themes[]`: `{ name, count }`, uma barra por tema da taxonomia do clarify (Escopo funcional, Fluxo e experiência, Não funcionais, Compatibilidade com o legado etc.). A soma é o total de respostas.
- `resolution`: `{ title, hint, segments[{label,count,tone}], rows[{ids[],text}] }`. Use para mostrar como os achados foram resolvidos (decidido pelo usuário versus ajuste mecânico). Omita se não houve achados.
- `sessions[]`: `{ tag, title, items[] }`, uma por `### Sessão` do requirements, na ordem.
- `effects`: `{ title, hint, rows[{artifact,pending,status,tone}] }`, `tone` em `ok`, `warn` ou `acc`. Uma linha por artefato que ainda não reflete as decisões, mais o próprio `requirements.md` como atualizado.
- `next`: próximo passo, com `/comandos` entre crases.

Regras de preenchimento:

- Os números vêm do `requirements.md` (itens `**Q:**` e `**R:**`, marcadores `[DÚVIDA]` reais, histórico). Não invente contagem; não conte menções à palavra no glossário.
- Decisões assumidas sem pergunta (marcadas 🟡 para veto) entram como KPI próprio, nunca somadas às perguntas respondidas.
- Textos no idioma `chat_language`. Sem HTML nos textos: o template escapa tudo e só converte crases em `<code>`.
- Em `effects`, compare o roadmap e as ações com as decisões do clarify, citando IDs concretos. Se tudo já está propagado, marque `ok`.

## Relatório final

1. Caminho absoluto de `clarify-report.html`
2. Perguntas respondidas, `[DÚVIDA]` restantes e pendências nos outros artefatos
3. Aviso explícito: nenhum artefato da feature foi alterado; a única escrita foi `clarify-report.html`
4. Próximo passo (`/reversa-plan` se zerou, senão nova rodada de `/reversa-clarify`)

Termine com:

> Digite **CONTINUAR** para prosseguir conforme a sugestão acima.
