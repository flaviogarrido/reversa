# Referência da spec JSON

A spec é um objeto com `meta`, `theme` (opcional), `layout` e `edges`. O motor mede e posiciona tudo; você descreve **o quê**, não **onde**.

## `meta`

| Campo | Descrição |
|---|---|
| `title` | Título do cabeçalho (obrigatório na prática) |
| `subtitle` | Linha de contexto: nível C4, tecnologias, escopo |
| `description` | Texto para leitores de tela (`<desc>` do SVG); descreva o diagrama em 1–2 frases |
| `width` | Largura em px (padrão 2600). Use 2000–2600; a altura é calculada |
| `margin` | Margem lateral (padrão 60) |
| `header_right` | Até 2 textos à direita do cabeçalho. String ou `{ "text": "...", "accent": true }` (accent = destaque colorido) |
| `provides_label` / `consumes_label` | Rótulos do rodapé dos módulos (padrão `PROVIDES`/`CONSUMES`; em português use `PROVÊ`/`CONSOME`) |

## `theme` (opcional)

Já existe um tema completo (azul-petróleo, azul, laranja, lima, teal, violeta, cinza). Personalize só se o projeto tiver identidade própria.

```json
"theme": {
  "bg": "#fbfcfd", "ink": "#002233", "muted": "#47606c",
  "header_bg": "#002233", "accent_on_dark": "#00ffd4",
  "stripe": ["#0131ff", "#00ffd4", "#d9ff65", "#ff6200", "#ffffff"],
  "tones": {
    "db":  { "base": "#0131ff" },
    "leg": { "base": "#ff6200", "dark": "#b34400" }
  }
}
```

**Tons** são nomes de cor reutilizáveis (`tone`). Embutidos: `ink`, `blue`, `orange`, `lime`, `teal`, `violet`, `gray`. Cada tom tem `base` (cor forte), `tint` (fundo suave), `dark` (texto legível sobre o tint), `stroke` (borda) e `on` (texto sobre a base). Só `base` é obrigatório; o resto é derivado. Crie tons nomeados por **tipo de sistema** (`db`, `queue`, `legacy`, `mail`) e use-os em chips (`Nome@db`), adaptadores, datastores e setas.

## `layout`: árvore de nós

Todo nó tem `type`. Campos comuns: `id` (necessário para ser alvo de conexão), `w` (largura fixa em px) ou `flex` (peso na divisão do espaço), `grow: true` (em `stack`, estica o nó para preencher a altura sobrando), `gap_before` (em filhos de `stack`: espaço acima, sobrescreve o `gap`).

### Contêineres

| type | Uso | Campos |
|---|---|---|
| `stack` | Empilha filhos na vertical | `gap` (padrão 64), `children` |
| `row` | Coloca filhos lado a lado, todos com a mesma altura | `gap` (20), `justify: "between"` (distribui sobra quando todos têm `w`), `align_layers` (padrão `true`: alinha as camadas de módulos irmãos; use `false` se misturar módulos com outros nós), `children` |
| `frame` | Moldura com título que contém um filho `row` ou `stack` | `title`, `subtitle`, `tone`, `layout` (`"row"`/`"stack"`), `gap`, `justify`, `bg` (`"tint"`, `"white"`, `"alt"`), `badge`, `style: "eyebrow"` (título pequeno em caixa-alta), `opacity`, `radius`, `sw` (espessura da borda), `pad`, `children` |

`badge` do frame: texto curto no canto superior direito (ex.: política de borda). String ou `{ "text", "tone", "style": "solid"|"outline" }`.

### Folhas

**`actor`**: pessoa, sistema externo ou legado.
`title`, `tag` (tipo: "pessoa · navegador"), `lines[]`, `tone`, `tinted` (padrão true; `false` = fundo branco), `badge` (ressalva, ex.: "não validado").

**`card`**: cartão com barra colorida (feature, serviço, worker).
`title`, `subtitle`, `tone`, `note_inline`, `blocks[]`.

**`panel`**: igual a card, sem barra (rodapés, regras).

**`legend`**: painel de legenda. Aceita `blocks[]` ou atalhos `chips`, `dots`, `edges`, `notes`.

**`module`**: componente em camadas (Clean/Hexagonal/Onion).
- `title`, `subtitle`, `pill` (rota-base, ex.: `/api/itens`).
- `layers[]`: `{ "name", "hint", "tone", "chips": [...] }`. Nomes comuns: API, Aplicação, Domínio, Infra. Módulos irmãos em `row` têm as camadas alinhadas automaticamente.
- `provides[]` / `consumes[]`: portas expostas/consumidas (rodapé verde-limão). Chips `provide` são preenchidos; `consume` têm contorno.

**`strip`**: faixa horizontal rotulada com `blocks[]` (host/pipeline, kernel, building blocks). `tone`, `neutral: true` (fundo branco, borda cinza), `title`.

**`band`**: faixa de adaptadores de saída. `title`, `tone`, `items[]`: `{ "id", "w"|"flex", "tone", "title", "subtitle" }`. Cada item é alvo de conexão (use `id`).

**`datastore`**: banco, fila, volume, SMTP, sistema externo de dados.
`title`, `subtitle`, `tone`, `blocks[]`, `badge` (ressalva no rodapé do cartão).

**`spacer`**: espaço vertical (`h`).

### `blocks[]` (dentro de card, panel, strip, datastore, legend)

| Bloco | Forma | Efeito |
|---|---|---|
| rótulo | `{ "label": "Autenticação", "tone": "blue" }` | Subtítulo em caixa-alta |
| chips | `{ "chips": ["A", "B"] }` | Etiquetas com quebra automática |
| nota | `{ "note": "texto" }` | Parágrafo curto (cinza) |
| pré-formatado | `{ "pre": "linha1\nlinha2" }` | Monoespaçado (schemas, tabelas, comandos) |
| passos | `{ "steps": ["1. ...", "2. ..."] }` | Lista numerada de fluxo |
| pares | `{ "kv": [["Chave","valor"]], "kw": 110, "mono": true }` | Tabela chave/valor; `kw` = largura da coluna da chave |
| pontos | `{ "dots": [{ "label": "Legado", "tone": "leg" }] }` | Legenda de cores de sistema |
| setas | `{ "edges": [{ "label": "...", "tone": "ink", "style": "dashed" }] }` | Legenda de tipos de seta |

### Chips

Forma curta (string) ou objeto (`{ "t", "k", "dot", "tone" }`).

| Sintaxe | Significado | Visual |
|---|---|---|
| `"ItemService"` | Classe/tipo | Branco, fonte monoespaçada |
| `"route:GET /itens"` | Rota HTTP | Azul claro |
| `"mock:InMemoryRepo"` | Adaptador mock/simulado | Tracejado, cinza |
| `"provide:IEventWriter"` | Porta provida | Preenchido verde-limão |
| `"consume:IEventWriter"` | Porta consumida | Contorno verde-limão |
| `"PgStore@db"` | Acessa o sistema do tom `db` | Ponto colorido à esquerda |
| `{ "t": "X", "tone": "orange" }` | Chip com tom próprio | Fundo e texto do tom |

Chips maiores que a coluna são truncados com `...` e geram aviso (use nomes mais curtos ou divida).

## `edges[]`: conexões

```json
{ "from": "spa", "to": "api", "label": "REST/JSON · Bearer JWT", "tone": "ink" }
```

| Campo | Descrição |
|---|---|
| `from`, `to` | `id` de qualquer nó (inclusive itens de `band`) |
| `label` | Rótulo em pílula sobre a seta (protocolo + autenticação) |
| `tone` | Cor da seta (nome de tom) |
| `style` | `"dashed"` para coexistência, legado ou caminho opcional |
| `both` | `true` = seta nas duas pontas |
| `width` | Espessura (padrão 2.2) |
| `x` | Coordenada X absoluta da seta vertical (para alinhar com algo específico) |
| `from_at` / `to_at` | Posição horizontal (0 a 1) na largura do nó de origem/destino |
| `label_at` | Posição vertical do rótulo ao longo da seta (0 a 1) |
| `via` | `"margin-right"` / `"margin-left"`: roteia pela margem da página (ligações longas sem atravessar o diagrama); com `from_at`/`to_at` = posição vertical (0 a 1) nos nós; `margin_x` ajusta o corredor; o `label` fica rotacionado ao longo da seta |

Roteamento: setas descem/sobem entre nós separados verticalmente, com cotovelos arredondados quando os centros não se alinham. Se um rótulo cair sobre uma borda ou outro rótulo, ajuste `label_at`, `from_at`/`to_at` ou o `gap` do `stack`; o modo `--strict` acusa sobreposição de rótulos.

## Dicas de composição

- **Larguras**: em `row`, misture `w` fixo e `flex`. Se todos têm `w` e `justify: "between"`, a sobra vira espaçamento (bom para atores e datastores).
- **Altura**: a altura de uma linha é a do filho mais alto; os demais esticam. Use `grow: true` no último card de uma coluna para ocupar o vazio.
- **Módulos**: coloque 3–5 por linha. Com mais de 5, divida em duas linhas de `row` dentro de um `stack`.
- **Linhas de módulo dentro de frames**: `frame` → `layout: "stack"` → `row` de `module`s. Para a linha ao lado de um worker, use `row` com `align_layers: false` e dois `frame`s.
- **Sistemas sem camadas**: use `card` em vez de `module`.
- **Largura do diagrama**: cada módulo precisa de ~440 px; planeje `width` = módulos × 460 + margens.
