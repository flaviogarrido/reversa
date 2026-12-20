# Requirements Report (fg-report-requirements)

**Comando:** `/fg-report-requirements`
**Fase:** Forward (depois do `/reversa-requirements`, etapa opcional)

---

## O vitrinista que põe os requisitos na vitrine

O redator entrega um documento de requisitos longo e denso. O vitrinista não reescreve nada nem opina sobre as prioridades: arruma o que já está escrito numa vitrine em que dá para ver, de relance, quantos requisitos existem, o quanto cada um é prioritário e o que ainda está sem resposta.

---

## O que faz

O `fg-report-requirements` lê o `requirements.md` da feature ativa e o transforma numa página HTML autocontida. Lê também o `.reversa/templates/requirements-template.md`, só para conferir a lista de seções obrigatórias.

Ela não altera nenhum artefato da feature, nem que você peça. Para mudar o conteúdo, use o comando original do ciclo forward ou edite o arquivo à mão.

A página é montada pelo script da própria skill (`references/build-report.mjs`) a partir de um modelo fixo (`references/template.html`), por isso tem o mesmo visual em toda feature. Exige Node.js no PATH. Tem tema claro e escuro conforme o sistema e não depende de rede nem de fontes externas.

Esta skill é do fork `@flaviogarrido/reversa` e não existe no pacote `reversa` original.

---

## O que a página mostra

| Cartão | Conteúdo |
|---|---|
| Cabeçalho e números grandes | Feature, data e KPIs: requisitos funcionais, regras BN, RNF, cenários Gherkin, personas e os itens em aberto |
| Prioridade | Requisitos funcionais por MoSCoW (Must, Should, Could, Won't) |
| Confiança por seção | Contagem de 🟢, 🟡 e 🔴 por seção do documento |
| Todos os conceitos | Cada conceito do template, inclusive os sem conteúdo, que aparecem com hífen e a marca "Não encontrado" |
| Requisitos funcionais | Lista com ID, texto, prioridade e confiança |

---

## Quando ela para ou avisa

| Situação | O que acontece |
|---|---|
| Sem `.reversa/active-requirements.json` | Para e aponta o `/reversa-requirements` |
| Sem `requirements.md` | Para e aponta o `/reversa-requirements` |
| Seção do template ausente no documento | Não é erro: vira conceito com hífen e "Não encontrado" |
| Node.js indisponível | Para; não escreve o HTML à mão |

---

## O que ela produz

| Arquivo | Conteúdo |
|---|---|
| `<feature-dir>/requirements-report.html` | Relatório visual autocontido da feature |

É o único arquivo que a skill escreve no projeto, reescrito por inteiro a cada execução. O JSON intermediário vai para uma pasta temporária fora do repositório. O relatório final no chat traz o caminho da página, as contagens principais, o aviso de que nada mais foi alterado e o próximo passo.

---

## Quando usar

Use depois do `/reversa-requirements` (ou do `/reversa-clarify`), quando quiser revisar ou mostrar os requisitos numa página visual:

```
/fg-report-requirements
```

Se o requirements mudar, rode a skill de novo para gerar uma página nova.
