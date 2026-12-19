---
name: fg-diagram-component
description: Gera o diagrama de arquitetura na visão de componentes (C4 nível 3) do sistema do projeto, em SVG vetorial e PNG de alta resolução, a partir do código real e das specs do Reversa. Monta uma spec JSON e a renderiza com um motor de layout próprio, sem desenhar coordenadas à mão. Só lê o projeto; grava apenas na pasta de diagramas da saída do Reversa.
disable-model-invocation: true
license: MIT
compatibility: Claude Code, Codex, Cursor, Gemini CLI e demais agentes compatíveis com Agent Skills. Exige Python 3.8+ e Pillow; o PNG usa Chrome, Edge ou Chromium.
metadata:
  framework: reversa
  phase: documentation
  stage: component-diagram
  author: Flavio Garrido
  version: "1.0.0"
---

# Diagrama de componentes (fg-diagram-component)

Produz um diagrama **fiel ao código**, **legível em tela cheia** e **pronto para documentação**, em dois arquivos:

- `<nome>.svg`: vetorial, escalável, com `<title>`/`<desc>` para acessibilidade.
- `<nome>.png`: raster em escala 2× (nitidez retina), recortado exatamente no tamanho do diagrama.

O trabalho se divide em **entender o sistema** (você) e **desenhar** (o motor `scripts/render_diagram.py`). Nunca escreva SVG nem coordenadas manualmente: descreva o sistema numa spec JSON e deixe o motor medir texto, quebrar linhas, equalizar alturas e rotear setas.

## Regra de escrita

Esta skill só **lê** o projeto. Grava apenas em `<output_folder>/diagramas/` (padrão `_reversa_sdd/diagramas/`): a spec JSON, o `.svg` e o `.png`. Arquivos temporários (recortes de zoom) vão para uma pasta temporária fora do repositório. Nunca altere código, specs, `.reversa/state.json` nem `.reversa/reversa-config.json`. Se o usuário pedir outra pasta de destino fora da saída do Reversa, leia `.reversa/reversa-config.json` e respeite a política de escrita (`allowLegacyEdits`/`allowedPaths`) antes de gravar.

## Quando usar

Quando o usuário quiser o mapa visual dos módulos, camadas, integrações e dados do sistema (ou de uma parte dele). Serve para qualquer stack (.NET, Java, Node, Python, Go, front-ends SPA, monólitos modulares, microsserviços, legados). Não serve para diagramas de sequência, ER, fluxograma de processo ou BPMN.

## Antes de começar

1. Leia `.reversa/state.json` para resolver `output_folder` (padrão `_reversa_sdd`) e `chat_language` (padrão pt-br). Escreva os textos do diagrama e a resposta nesse idioma.
2. Se existirem, leia `<output_folder>/architecture.md` e `c4-components.md`, `c4-containers.md`, `dependencies.md` como **ponto de partida e conferência**. Eles podem estar defasados: confirme tudo no código.
3. Confirme o ambiente: `python --version` (3.8+; no Windows pode ser `py`) e `python -c "import PIL"`. Se Pillow faltar, avise que o layout fica aproximado e sugira `pip install pillow`; só instale se o usuário pedir. O PNG precisa de Chrome, Edge ou Chromium (ou `CHROME_PATH`); sem navegador, entregue só o SVG (`--no-png`) e diga por quê.
4. Resolva o caminho do motor a partir da pasta onde esta SKILL.md está instalada (ela muda conforme o agente; não presuma `.agents/skills/` nem outro caminho fixo). Abaixo, `<pasta-desta-skill>` é essa pasta.

## Fluxo de trabalho (siga na ordem)

### 1. Alinhar o escopo (rápido)

Se o repositório tem mais de um sistema (por exemplo, legado + versão nova), defina **qual** será desenhado e se o outro entra apenas como sistema em coexistência. Pergunte ao usuário só se a ambiguidade mudar o diagrama de forma relevante; caso contrário, escolha o sistema ativo/mais novo e diga a escolha na resposta final.

### 2. Descobrir a arquitetura a partir do código

Leia `references/discovery-playbook.md` e extraia **fatos verificáveis**, não suposições. Em resumo:

| O que levantar | Onde procurar |
|---|---|
| Processos/deploy (API, worker, SPA, jobs) | `Dockerfile*`, `docker-compose*`, manifests K8s, `Program.cs`/`main`/`app.ts`, CI |
| Módulos e camadas | solução/`pom.xml`/`package.json`/pastas de módulos, `ProjectReference`, imports |
| Endpoints por módulo | arquivos de rota/controller/`Map*`/`@RequestMapping` |
| Portas e contratos entre módulos | interfaces compartilhadas (kernel/shared/contracts) e quem as implementa e consome |
| Adaptadores de saída | repositórios, clientes HTTP, mensageria, e-mail, storage, telemetria |
| Dados e serviços externos | connection strings/options (sem segredos), migrations, `docker-compose` |
| Regras de dependência | testes de arquitetura (ArchUnit, NetArchTest, dependency-cruiser) |
| Estado real do projeto | docs de status, ADRs, README: o que está validado e o que **não** está |

Regras de honestidade:
- Só desenhe o que existe no código. Se algo é plano futuro, marque como tal ou deixe de fora.
- Registre limitações conhecidas em **badges** (ex.: "banco legado real ainda não validado"). Isso é parte da qualidade do diagrama.
- **Nunca** inclua segredos, senhas, connection strings ou tokens.

### 3. Escrever a spec JSON

Parta de `assets/template-minimo.json` (pequeno, genérico). O formato está em `references/spec-reference.md`. Estrutura:

```
meta     título, subtítulo, descrição (acessibilidade), largura, textos do cabeçalho
theme    (opcional) paleta e tons nomeados (ex.: "db", "leg", "mq")
layout   árvore: stack/row/frame com actor, card, module, strip, band, datastore, legend, panel
edges    conexões entre ids (setas, rótulos, estilo tracejado, bidirecional)
```

Composição recomendada, de cima para baixo (a leitura natural de um diagrama de componentes):

1. **Atores e sistemas externos** (usuário, IdP, sistema legado) em uma linha.
2. **Cliente / front-end** como `frame` com `card` por feature, mais Core e UI Kit.
3. **Backend** como `frame` contendo o host (strip de pipeline), os contratos compartilhados (strip) e os **módulos** lado a lado em camadas, mais o(s) processo(s) secundário(s) (worker) ao lado.
4. **Banda de adaptadores de saída** (uma caixa por tecnologia de integração).
5. **Dados e serviços externos** (`datastore` com cor por tipo de sistema).
6. **Rodapé**: legenda, regras de dependência, modos de execução/CI.

### 4. Renderizar e validar

```bash
python <pasta-desta-skill>/scripts/render_diagram.py <output_folder>/diagramas/arquitetura-componentes.json --out <output_folder>/diagramas/arquitetura-componentes --strict
```

- `--strict` transforma avisos de layout (chip truncado, rótulos sobrepostos, id inexistente) em falha: corrija até zerar.
- `--check` valida e mede sem gravar arquivos.
- `--scale 3` para PNG ainda maior; `--no-png` para só SVG.
- O PNG é produzido por Chrome/Edge/Chromium headless (cairosvg, rsvg-convert e inkscape são alternativas). O script confere o tamanho final do PNG e falha se a imagem sair vazia ou truncada.

### 5. Inspecionar a imagem de verdade (obrigatório)

Abra o PNG com a ferramenta de leitura de imagens e confira, nesta ordem: **(a)** visão geral, **(b)** recortes em zoom das regiões densas (módulos, rodapé, setas). Use a lista de `references/quality-checklist.md`. Se algo estiver errado (texto cortado, rótulo sobre outro elemento, seta atravessando card, bloco vazio demais), ajuste a spec e renderize de novo. Repita até passar. Não entregue sem olhar.

Para recortar em zoom com Pillow:

```python
from PIL import Image
im = Image.open("arq.png"); im.crop((0, 1800, 2600, 3300)).save("zoom.png")
```

### 6. Entregar

Grave em `<output_folder>/diagramas/`: `arquitetura-componentes.json` (a spec, fonte editável), `.svg` e `.png`. Se já existirem, reescreva por inteiro. Na resposta final, informe: caminhos dos arquivos, o que o diagrama cobre, o que ficou fora, as ressalvas marcadas no próprio diagrama e o comando para regenerar a partir da spec.

## Princípios de qualidade (resumo)

1. **Fidelidade**: cada caixa, rota e porta existe no código. Contagens e nomes exatos.
2. **Hierarquia**: ator → cliente → backend → adaptadores → dados, de cima para baixo; processos como molduras; módulos como colunas.
3. **Camadas alinhadas**: módulos lado a lado têm as mesmas linhas (API, Aplicação, Domínio, Infra) na mesma altura; o motor equaliza.
4. **Cor com significado**: um tom por tipo de sistema (banco, legado, arquivos, e-mail, telemetria), repetido em chips, adaptadores, setas e cartões de dados. Legenda explica.
5. **Setas poucas e rotuladas**: protocolo e autenticação no rótulo; tracejado para coexistência/legado; bidirecional quando há ida e volta.
6. **Honestidade visual**: o que é mock, simulado ou não validado fica evidente (chip tracejado, badge laranja).
7. **Densidade sob controle**: agrupe chips por camada; use `note` curtas; nada de parágrafos.
8. **Acessibilidade**: `meta.description` descritiva, contraste alto, texto nunca menor que 10 px.

## Arquivos da skill

- `scripts/render_diagram.py`: motor (spec JSON → SVG + PNG). Requer Python 3.8+ e Pillow; PNG usa Chrome/Edge/Chromium.
- `references/spec-reference.md`: todos os tipos de nó, campos, atalhos de chip e conexões.
- `references/discovery-playbook.md`: como extrair a arquitetura do código, por stack.
- `references/quality-checklist.md`: checklist visual e de conteúdo, e problemas comuns com correção.
- `assets/template-minimo.json`: ponto de partida genérico.

## Dependências e ambiente

- Pillow: `pip install pillow` (mede o texto com a fonte real; sem ele o layout é aproximado e o motor avisa).
- Fontes: o motor usa Segoe UI/Consolas quando existem e cai para Helvetica/Arial/Liberation/DejaVu. A medição e a renderização usam a mesma família; um aviso é emitido se a fonte padrão não for encontrada.
- Variável opcional `CHROME_PATH` aponta para o navegador usado no PNG.
- Linux como root: o motor adiciona `--no-sandbox` automaticamente.
