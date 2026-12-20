# Clarify Report (fg-report-clarify)

**Comando:** `/fg-report-clarify`
**Fase:** Forward (depois do `/reversa-clarify`, etapa opcional)

---

## O cronista que conta o que ficou decidido

Depois de várias rodadas de perguntas e respostas, ninguém lembra direito o que foi decidido. O cronista não faz perguntas novas nem muda uma vírgula do texto: conta, sessão por sessão, o que foi perguntado, o que foi decidido e o que ainda precisa chegar aos outros documentos.

---

## O que faz

O `fg-report-clarify` lê as seções Esclarecimentos, Lacunas e Histórico do `requirements.md` da feature ativa e as transforma numa página HTML autocontida. Lê também a existência e o estado de `roadmap.md`, `actions.md` e `audit/requirements-audit.md`, só para a tabela de pendências.

Ela não altera nenhum artefato da feature, nem que você peça. Para mudar o conteúdo, use o comando original do ciclo forward ou edite o arquivo à mão.

A página é montada pelo script da própria skill (`references/build-report.mjs`) a partir de um modelo fixo (`references/template.html`), por isso tem o mesmo visual em toda feature. Exige Node.js no PATH. Tem tema claro e escuro conforme o sistema e não depende de rede nem de fontes externas.

Esta skill é do fork `@flaviogarrido/reversa` e não existe no pacote `reversa` original.

---

## O que a página mostra

| Cartão | Conteúdo |
|---|---|
| Números grandes | Perguntas respondidas, `[DÚVIDA]` restantes, achados tratados e decisões assumidas (estas nunca somadas às perguntas) |
| Perguntas por tema | Uma barra por tema da taxonomia do clarify |
| Resolução dos achados | Faixa que separa o que o usuário decidiu do ajuste mecânico |
| Linha do tempo | Uma sessão por cartão, na ordem |
| Efeito nos outros artefatos | Tabela do que o roadmap e as ações ainda não refletem das decisões |

---

## Quando ela para ou avisa

| Situação | O que acontece |
|---|---|
| Sem `.reversa/active-requirements.json` | Para e aponta o `/reversa-requirements` |
| `requirements.md` sem a seção `## Esclarecimentos` | Para, diz que não há sessão de clarify e aponta o `/reversa-clarify` |
| Tudo já propagado para os outros artefatos | Marca como `ok`; não inventa pendências |
| Node.js indisponível | Para; não escreve o HTML à mão |

---

## O que ela produz

| Arquivo | Conteúdo |
|---|---|
| `<feature-dir>/clarify-report.html` | Relatório visual autocontido da feature |

É o único arquivo que a skill escreve no projeto, reescrito por inteiro a cada execução. O JSON intermediário vai para uma pasta temporária fora do repositório. O relatório final no chat traz o caminho da página, as contagens principais, o aviso de que nada mais foi alterado e o próximo passo.

---

## Quando usar

Use depois do `/reversa-clarify`, quando quiser rever o que foi decidido e o que falta propagar:

```
/fg-report-clarify
```

Se houver `[DÚVIDA]` restante, a página sugere uma nova rodada de `/reversa-clarify`; se zerou, o `/reversa-plan`.
