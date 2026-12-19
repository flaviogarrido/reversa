# Component Diagram (fg-diagram-component)

**Comando:** `/fg-diagram-component`
**Fase:** Documentação (qualquer momento depois da descoberta; também serve para sistemas sem Reversa)

---

## 🗺️ O cartógrafo que desenha o mapa da solução

O cartógrafo não inventa o território: percorre o código, anota o que existe de verdade e só então desenha. Cada caixa, rota e integração do mapa tem um arquivo de origem. O que ainda não foi validado aparece marcado no próprio desenho, para ninguém confundir plano com realidade.

---

## O que faz

O `fg-diagram-component` gera o diagrama de arquitetura na visão de componentes (C4 nível 3) do seu sistema, em dois arquivos: um **SVG** vetorial e um **PNG** em escala 2×.

O trabalho se divide em duas partes. O agente **descobre** a arquitetura lendo o código e os artefatos do Reversa (`architecture.md`, `c4-components.md`, `dependencies.md`) e descreve o sistema numa spec JSON. O motor da skill (`scripts/render_diagram.py`) **desenha**: mede o texto, quebra linhas, alinha as camadas e roteia as setas. O agente nunca escreve SVG nem coordenadas à mão.

Ele só lê o projeto. Não altera código, specs nem a configuração do Reversa.

Esta skill é do fork `@flaviogarrido/reversa` e não existe no pacote `reversa` original.

---

## O que o diagrama mostra

| Região | Conteúdo |
|--------|----------|
| Atores e sistemas externos | Usuários, provedor de identidade e sistemas em coexistência |
| Cliente | Front-end com um cartão por feature, mais Core e UI Kit |
| Backend | Um quadro por processo (API, worker), com o pipeline, os contratos compartilhados e os módulos em camadas |
| Adaptadores de saída | Uma caixa por tecnologia de integração |
| Dados e serviços externos | Bancos, filas, volumes, e-mail, com cor por tipo de sistema |
| Rodapé | Legenda, regras de dependência e modos de execução e CI |

Itens mockados ou não validados aparecem com chip tracejado ou selo laranja. Segredos, senhas e connection strings nunca entram no desenho.

---

## O que ela produz

| Arquivo | Conteúdo |
|---------|----------|
| `_reversa_sdd/diagramas/arquitetura-componentes.json` | A spec, fonte editável do diagrama |
| `_reversa_sdd/diagramas/arquitetura-componentes.svg` | Diagrama vetorial, com título e descrição para leitores de tela |
| `_reversa_sdd/diagramas/arquitetura-componentes.png` | Imagem em alta resolução, do tamanho exato do diagrama |

A pasta de saída segue o `output_folder` do `.reversa/state.json`. Se os arquivos já existirem, são reescritos por inteiro. Para regenerar depois de editar a spec, rode o motor de novo; o relatório final mostra o comando.

---

## Requisitos

| Item | Para quê |
|------|----------|
| Python 3.8 ou mais novo | Roda o motor |
| Pillow (`pip install pillow`) | Mede o texto com a fonte real. Sem ele o layout é aproximado e o motor avisa |
| Chrome, Edge ou Chromium | Gera o PNG. Alternativas: `cairosvg`, `rsvg-convert` ou `inkscape`. A variável `CHROME_PATH` aponta o navegador |

A skill não instala nada sozinha. Sem navegador, ela entrega só o SVG e a spec, e diz o motivo.

---

## Como ela trabalha

1. Resolve a pasta de saída e o idioma e lê os artefatos do Reversa, se existirem, como ponto de partida.
2. Levanta fatos verificáveis no código: processos, módulos, rotas, portas, adaptadores, dados e estado real do projeto.
3. Escreve a spec JSON a partir de `assets/template-minimo.json`.
4. Renderiza com `--strict`: qualquer aviso de layout (chip truncado, rótulos sobrepostos, id inexistente) vira erro e é corrigido na spec.
5. Abre o PNG e confere a visão geral e os recortes em zoom, com a lista de `references/quality-checklist.md`.
6. Entrega os caminhos, o que o diagrama cobre, o que ficou de fora e as ressalvas marcadas nele.

---

## Quando ela para ou avisa

| Situação | O que acontece |
|----------|----------------|
| Python abaixo de 3.8 ou ausente | Para e explica o que falta |
| Pillow ausente | Avisa que o layout fica aproximado e sugere instalar; não instala sozinha |
| Sem navegador nem rasterizador | Entrega o SVG e a spec (`--no-png`) e diz que o PNG não saiu |
| Mais de um sistema no repositório | Escolhe o ativo e diz a escolha; pergunta só se a dúvida mudar o diagrama de forma relevante |
| Pedido para gravar fora da pasta de saída | Lê `.reversa/reversa-config.json` e respeita `allowLegacyEdits`; sem permissão, recusa e oferece a pasta de diagramas |

---

## Quando usar

Use quando quiser o mapa visual dos módulos, camadas, integrações e dados do sistema:

```
/fg-diagram-component
```

Não serve para diagramas de sequência, ER, fluxograma de processo ou BPMN.
