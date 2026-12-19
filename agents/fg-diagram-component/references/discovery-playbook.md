# Playbook de descoberta da arquitetura

Objetivo: reunir fatos suficientes para preencher a spec **sem inventar nada**. Faça buscas direcionadas (glob/grep), não leia o repositório inteiro. Anote o arquivo de origem de cada fato; isso permite conferir depois.

## Ordem sugerida

1. **Mapa do repositório**: listar a raiz e dois níveis de `src/`, `apps/`, `services/`, `modules/`, `packages/`.
2. **Processos executáveis**: quais artefatos sobem em produção?
3. **Módulos e camadas** de cada processo.
4. **Contratos entre módulos** (portas, eventos, DTOs compartilhados).
5. **Adaptadores e sistemas externos**.
6. **Regras de dependência e qualidade** (testes de arquitetura, CI).
7. **Estado real** (o que está validado, mockado ou pendente).

## 1. Processos e deploy

| Procurar | Revela |
|---|---|
| `Dockerfile*`, `docker-compose*.yml`, `k8s/`, `helm/`, `deploy/` | Quais contêineres/processos existem, portas, volumes, dependências (banco, fila, SMTP) |
| `Program.cs`, `Startup.cs`, `main.go`, `app.py`, `server.ts`, `Application.java` | Pipeline HTTP, middlewares, DI, hosted services |
| `*.csproj` com `Microsoft.NET.Sdk.Worker`, `BackgroundService` | Workers |
| `.github/workflows`, `azure-pipelines.yml`, `Jenkinsfile` | Etapas de CI (testes, SCA, e2e, build de imagens) |
| `nginx*.conf`, `ingress`, `Caddyfile` | Borda, proxy `/api`, CSP, cache |

## 2. Módulos e camadas

- **.NET**: `*.sln`, `*.csproj` e seus `ProjectReference`. Padrão `Modulo.Api/Application/Domain/Infrastructure` indica camadas por módulo.
  `Select-String` por `ProjectReference` em todos os `.csproj` monta o grafo de dependências.
- **Java/Kotlin**: `pom.xml`/`build.gradle` multi-módulo, pacotes `domain`, `application`, `adapter`/`infrastructure`.
- **Node/TS**: `package.json` workspaces, `nx.json`, `apps/*`, `libs/*`, `src/modules/*`.
- **Python**: pacotes top-level, `pyproject.toml`, `apps/`, camadas `domain/services/adapters`.
- **Front-end (SPA)**: `features/`, `pages/`, `core/` (auth, http, config), `shared/`, `libs/ui-kit`. Liste os arquivos principais por feature.
- **Legado (Web Forms, JSP, PHP)**: páginas, user controls, classes de acesso a dados; agrupe por área funcional, não arquivo a arquivo.

## 3. Endpoints por módulo

| Stack | Padrão de busca |
|---|---|
| ASP.NET minimal API | `MapGroup(`, `MapGet(`, `MapPost(`, `MapPut(`, `MapDelete(` |
| ASP.NET controllers | `[HttpGet`, `[Route(`, `[ApiController]` |
| Spring | `@RestController`, `@RequestMapping`, `@GetMapping` |
| Express/Fastify/Nest | `router.get(`, `app.post(`, `@Controller(`, `@Get(` |
| FastAPI/Flask/Django | `@app.get`, `@router.post`, `urlpatterns` |

Prefixos de grupo viram o `pill` do módulo (ex.: `/api/itens`). Liste as rotas mais representativas (até ~12 por módulo); agrupe o excedente (`"extratos (+6 rotas)"` só se for literal; prefira a lista real).

## 4. Portas e contratos

Procure interfaces em projetos "SharedKernel", "Contracts", "Abstractions", "Ports", e interfaces em `Application`:

- Quem **declara** (provê) a interface? Quem **implementa**? Quem **injeta** (consome)?
- Busca útil: nome da interface em todo o código, listando os arquivos distintos por módulo.
- No diagrama: `provides` no módulo que implementa a porta para uso dos outros; `consumes` onde é injetada.

## 5. Adaptadores e sistemas externos

| Categoria | Pistas |
|---|---|
| Banco relacional | `Npgsql`, `Microsoft.Data.SqlClient`, `EntityFramework`, `Dapper`, `psycopg`, `JPA`, `Prisma`; pasta `Migrations`/`db/migrate` (schemas e tabelas) |
| Mensageria | `RabbitMQ`, `Kafka`, `ServiceBus`, `SQS`, tabela `outbox` |
| Cache | `Redis`, `IMemoryCache` |
| Arquivos/objetos | `S3`, `BlobServiceClient`, diretório em volume do compose |
| E-mail | `MailKit`, `SmtpClient`, `nodemailer`, `sendgrid` |
| HTTP de terceiros | `HttpClient`, `RestTemplate`, `axios`, `requests`; URLs em options (sem copiar segredos) |
| Identidade | `Microsoft.Identity.Web`, `MSAL`, `OIDC`, `Keycloak`, `Auth0`, `LDAP` |
| Telemetria | `OpenTelemetry`, `Serilog`, `Sentry`, `Prometheus`, `OTLP` |
| Feature flags / config | tabela `feature_flag`, `appsettings*.json`, `.env.example` |

Cada adaptador vira chip no `Infra` do módulo (com `@tom` do sistema acessado) e, se compartilhado, uma caixa na `band` e um `datastore`.

## 6. Regras de dependência e qualidade

- Testes de arquitetura (`ArchUnit`, `NetArchTest`, `dependency-cruiser`, `import-linter`): transformam-se no painel "Regras de dependência", citando o projeto de teste.
- CI: lista curta no painel "Modos de execução e entrega" (build com warnings-as-errors, testes, SCA, e2e, imagens).
- Flags e modos (`Mode=Mock|Real`, `Auth:Mode`): mostram como o sistema roda localmente vs. produção.

## 7. Estado real do projeto

Leia README, `docs/*status*`, ADRs, changelog e seção "não validado" para saber o que está **entregue**, **mockado** ou **pendente**. Reflita isso no diagrama:

- Mock/simulado: chip `mock:...` (tracejado).
- Integração escrita mas nunca executada em ambiente real: `badge` laranja no `datastore`/`actor` correspondente.
- Coexistência com sistema legado: `actor` laranja + seta tracejada.

## Se o projeto usa o Reversa

Existem artefatos prontos em `_reversa_sdd/` (`c4-context.md`, `c4-containers.md`, `c4-components.md`, `architecture.md`, `dependencies.md`, ADRs). Use-os como **ponto de partida e conferência**, mas confirme no código: eles podem estar defasados. Respeite a política de escrita em `.reversa/reversa-config.json` antes de gravar arquivos fora das pastas do framework.

## Anti-padrões

- Copiar a árvore de pastas como se fosse arquitetura. Pastas não são componentes; responsabilidades são.
- Listar todas as classes. Escolha as que explicam o papel do módulo (serviços, portas, adaptadores principais).
- Desenhar dependências que não existem no código "porque deveriam existir".
- Esconder o que não funciona. O diagrama é documentação honesta.
