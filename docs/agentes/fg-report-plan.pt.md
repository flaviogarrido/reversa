# Plan Report (fg-report-plan)

**Comando:** `/fg-report-plan`
**Fase:** Forward (depois do `/reversa-plan`, etapa opcional)

---

## O arquiteto que mostra a maquete do plano

O planejamento fica espalhado em vários arquivos: roadmap, investigação, dados, roteiro de teste, contratos. O arquiteto não redesenha o plano: monta a maquete com tudo o que existe e deixa as peças que faltam marcadas como "Não encontrado", para ninguém achar que estão ali.

---

## O que faz

O `fg-report-plan` lê `roadmap.md`, `investigation.md`, `data-delta.md`, `onboarding.md` e `interfaces/*` da feature ativa e os transforma numa página HTML autocontida. Só o `roadmap.md` é obrigatório; os outros arquivos ausentes viram cartão "Não encontrado".

Ela não altera nenhum artefato da feature, nem que você peça. Para mudar o conteúdo, use o comando original do ciclo forward ou edite o arquivo à mão.

A página é montada pelo script da própria skill (`references/build-report.mjs`) a partir de um modelo fixo (`references/template.html`), por isso tem o mesmo visual em toda feature. Exige Node.js no PATH. Tem tema claro e escuro conforme o sistema e não depende de rede nem de fontes externas.

Esta skill é do fork `@flaviogarrido/reversa` e não existe no pacote `reversa` original.

---

## O que a página mostra

| Cartão | Conteúdo |
|---|---|
| Números grandes | Decisões técnicas, premissas, riscos, componentes novos, passos de teste e os itens ausentes com hífen |
| Decisões por confiança | Contagem de 🟢, 🟡 e 🔴 |
| Riscos por impacto | Alto, médio e baixo |
| Arquivos lidos | Um cartão por arquivo do plan, encontrado ou não |
| Todos os conceitos | Cada conceito de cada arquivo, os ausentes com hífen e "Não encontrado" |
| Delta arquitetural e riscos | Componentes novos ou alterados e a tabela de riscos com impacto e probabilidade |

---

## Quando ela para ou avisa

| Situação | O que acontece |
|---|---|
| Sem `.reversa/active-requirements.json` | Para e aponta o `/reversa-requirements` |
| Sem `roadmap.md` | Para e aponta o `/reversa-plan` |
| Falta `investigation.md`, `data-delta.md`, `onboarding.md` ou `interfaces/` | Não é erro: vira cartão e conceito "Não encontrado" |
| Node.js indisponível | Para; não escreve o HTML à mão |

---

## O que ela produz

| Arquivo | Conteúdo |
|---|---|
| `<feature-dir>/plan-report.html` | Relatório visual autocontido da feature |

É o único arquivo que a skill escreve no projeto, reescrito por inteiro a cada execução. O JSON intermediário vai para uma pasta temporária fora do repositório. O relatório final no chat traz o caminho da página, as contagens principais, o aviso de que nada mais foi alterado e o próximo passo.

---

## Quando usar

Use depois do `/reversa-plan`, quando quiser revisar ou mostrar o plano numa página visual:

```
/fg-report-plan
```

O próximo passo sugerido é o `/reversa-to-do`.
