# Checklist de qualidade (nível AAA)

Use depois de renderizar. Abra o PNG inteiro e depois recortes em zoom (regiões densas, rodapé, cruzamento de setas).

## Conteúdo

- [ ] Todo componente, rota, porta e integração desenhado existe no código (consegue citar o arquivo).
- [ ] Nada importante do escopo ficou de fora (processos, módulos, adaptadores, dados externos).
- [ ] Contagens e nomes conferem (ex.: "4 módulos", prefixos de rota, schemas).
- [ ] Mocks, simulações e itens não validados estão sinalizados (chip tracejado ou badge).
- [ ] Sistema legado/coexistente aparece com seta tracejada e rótulo do motivo.
- [ ] Nenhum segredo, senha, host interno sensível ou token no diagrama.
- [ ] Título, subtítulo e `header_right` informam escopo, origem ("gerado a partir de ...") e estado/data.
- [ ] `meta.description` descreve o diagrama para leitores de tela.

## Estrutura e leitura

- [ ] Fluxo de cima para baixo: atores → cliente → backend → adaptadores → dados.
- [ ] Cada processo implantável é uma moldura separada (API e worker não se misturam).
- [ ] Módulos irmãos têm camadas alinhadas na mesma altura.
- [ ] Contratos compartilhados (kernel/portas) aparecem acima dos módulos; `provides`/`consumes` coerentes com o código.
- [ ] Rodapé com legenda, regras de dependência e modos de execução/CI (quando existirem).

## Visual

- [ ] Nenhum texto cortado, sobreposto ou fora da caixa; nenhum chip truncado (`...`).
- [ ] Rótulos de seta legíveis, sem cobrir bordas ou outros rótulos.
- [ ] Setas não atravessam cartões nem se cruzam sem necessidade; ligações longas usam `via: margin-right/left`.
- [ ] Cores consistentes por tipo de sistema (chip, adaptador, datastore, seta) e explicadas na legenda.
- [ ] Sem grandes áreas vazias: use `grow`, `justify: between`, ajuste de `w`/`flex` ou conteúdo útil (fluxo, notas).
- [ ] Texto mínimo 10 px, contraste alto; fonte monoespaçada só para identificadores.
- [ ] O PNG tem o tamanho esperado (o motor confere) e nitidez em zoom (escala 2×).

## Problemas comuns e correção

| Sintoma | Causa provável | Correção |
|---|---|---|
| Aviso "chip truncado" | Nome maior que a coluna | Aumentar `width`, usar `w` maior no módulo ou nome mais curto; separar em dois chips |
| Aviso "rótulos sobrepostos" | Duas setas rotuladas na mesma altura | `label_at` diferente, `from_at`/`to_at`, ou mais `gap` no `stack` |
| Pílula da seta sobre a borda de uma moldura | Rótulo no ponto médio coincide com a borda | `label_at` (ex.: 0.25) para deslocar |
| Seta passa por cima de cartão | Origem/destino em colunas diferentes | `x` fixo no vão livre, ou `via` pela margem |
| Módulos com alturas diferentes entre camadas | `align_layers` desligado | Manter padrão `true` em `row` só de módulos |
| Muito espaço vazio na coluna do worker | Cartões curtos | `grow: true` no último card (ex.: fluxo numerado) |
| Frame com título e badge colidindo | Título longo | Encurtar título ou mover o texto para `subtitle` (o motor quebra em duas linhas quando falta espaço) |
| Mesma largura para blocos importantes e acessórios | Todos `flex: 1` | Dar `w` maior ao bloco principal |
| PNG com fundo cortado ou vazio | Navegador não encontrado | Definir `CHROME_PATH` ou instalar Chrome/Edge/Chromium; usar `--no-png` e rasterizar com outra ferramenta |
| Fonte diferente da esperada | Família padrão ausente | Instalar a fonte ou aceitar o fallback (medição acompanha a fonte escolhida) |

## Critério de aceite

O diagrama passa quando uma pessoa que não conhece o sistema consegue, em 2 minutos, responder: **quais processos existem, que módulos cada um tem, como conversam entre si, com que sistemas externos falam e o que ainda não está validado**.
