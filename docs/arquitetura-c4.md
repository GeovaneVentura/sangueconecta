# Arquitetura C4 — SangueConecta

Este documento apresenta os **3 níveis do Modelo C4** (Contexto, Contêineres e Componentes) do **SangueConecta**, alinhados às decisões registradas nos **ADR-001**, **ADR-002** e **ADR-003**.

---

## Nível 1 — Diagrama de Contexto

Mostra o sistema **SangueConecta** e todos os atores/sistemas externos mapeados no projeto arquitetural, destacando quais estão ativos no recorte deste protótipo (`Operador do Hemocentro` e `Gestor do Hemocentro`).

```mermaid
flowchart TD
    Operador["Operador do Hemocentro (Ativo no protótipo)"]
    Gestor["Gestor do Hemocentro (Ativo no protótipo)"]
    Doador["Doador (Incremento futuro)"]
    Hospital["Hospital Solicitante (Incremento futuro)"]
    Admin["Administrador do Sistema (Incremento futuro)"]

    Sistema["SangueConecta - Sistema de Software (Monólito Modular)"]
    Notificacao["Serviço de Notificação Externo - E-mail / Push (Incremento futuro)"]

    Operador -->|"Registra coleta, código QR e triagem; consulta timeline"| Sistema
    Gestor -->|"Monitora estoque por tipo sanguíneo; consulta timeline"| Sistema
    Doador -.->|"Agenda doações e consulta histórico"| Sistema
    Hospital -.->|"Solicita bolsas de sangue"| Sistema
    Admin -.->|"Gerencia unidades e acessos"| Sistema
    Sistema -.->|"Dispara alertas e confirmações"| Notificacao
```

---

## Nível 2 — Diagrama de Contêineres

Detalha os contêineres executáveis e a infraestrutura de publicação exigida (**Vercel**, **Render** e **Neon**). Conforme o **ADR-002**, o contêiner da API utiliza **Python 3.11+ / FastAPI** mantendo o estilo de Monólito Modular.

```mermaid
flowchart LR
    Usuario["Usuários: Operador e Gestor"]

    subgraph SangueConecta["SangueConecta (Monólito Modular)"]
        WebApp["Web App - SPA React + Vite + TypeScript (Hospedado na Vercel)"]
        API["API - Python / FastAPI Monólito Modular (Hospedada no Render)"]
        DB[("Banco de Dados - PostgreSQL (Hospedado no Neon)")]
        Worker["Worker de Alertas - Background Job (Fora do protótipo)"]
    end

    Notificacao["Serviço de Notificação Externo (Fora do protótipo)"]

    Usuario -->|"HTTPS"| WebApp
    WebApp -->|"REST / JSON via camada de serviços"| API
    API -->|"SQL via Camada de Repositórios (SQLAlchemy)"| DB
    Worker -.->|"Lê estoque periodicamente"| DB
    API -.->|"Dispara alertas urgentes"| Notificacao
```

### Responsabilidades dos Contêineres Ativos

1. **Web App (`SPA · React + Vite + TypeScript`, Vercel):** interface web responsiva e acessível para login, cadastro de coleta, visualização de QR Code, registro de triagem sorológica, linha do tempo da bolsa e painel de estoque. Toda comunicação com o backend passa por uma camada de serviços que lê `VITE_API_URL`.
2. **API (`Python / FastAPI`, Render):** expõe endpoints REST/JSON documentados via OpenAPI, autentica via JWT, aplica RBAC por perfil, executa regras de negócio transacionais e persiste no banco via camada de repositórios.
3. **Banco de Dados (`PostgreSQL`, Neon):** armazena doadores, usuários, hemocentros, bolsas, triagens, eventos imutáveis de rastreabilidade e parâmetros de estoque com integridade referencial e transações ACID.

---

## Nível 3 — Diagrama de Componentes (Dentro da API)

Mostra os módulos internos do Monólito Modular e as **fronteiras estritas de camadas** que tanto os desenvolvedores quanto as ferramentas de IA devem respeitar:

```mermaid
flowchart TD
    Cliente["Web App (React SPA)"]

    subgraph API["API - Python / FastAPI (Monólito Modular)"]
        subgraph ModAuth["Módulo: Autenticação e Perfis (US28)"]
            AuthRouter["Auth Router (Controller)"]
            AuthService["Auth Service"]
        end

        subgraph ModDoadores["Módulo: Doadores (Apoio US09)"]
            DoadorRouter["Doador Router (Controller)"]
            DoadorService["Doador Service"]
        end

        subgraph ModRastreabilidade["Módulo: Rastreabilidade de Bolsas (US09-US13)"]
            BolsaRouter["Bolsa Router (Controller)"]
            BolsaService["Bolsa Service (Coleta, Triagem, Descarte, Timeline)"]
        end

        subgraph ModEstoque["Módulo: Estoque (US15)"]
            EstoqueRouter["Estoque Router (Controller)"]
            EstoqueService["Estoque Service (Contagem e Níveis)"]
        end

        RepoLayer["Camada de Repositórios (Data Access / SQLAlchemy)"]
    end

    DB[("Banco de Dados PostgreSQL (Neon)")]

    Cliente -->|"REST/JSON + JWT"| AuthRouter
    Cliente -->|"REST/JSON + JWT"| DoadorRouter
    Cliente -->|"REST/JSON + JWT"| BolsaRouter
    Cliente -->|"REST/JSON + JWT"| EstoqueRouter

    AuthRouter --> AuthService
    DoadorRouter --> DoadorService
    BolsaRouter --> BolsaService
    EstoqueRouter --> EstoqueService

    AuthService --> RepoLayer
    DoadorService --> RepoLayer
    BolsaService --> RepoLayer
    EstoqueService --> RepoLayer

    RepoLayer -->|"SQL / Transações ACID"| DB
```

### Regras Arquiteturais Invioláveis do Nível 3

- **Routers (Controllers):** apenas extraem parâmetros HTTP, validam DTOs (Pydantic), verificam autenticação/perfil (`Depends`) e chamam o `Service` correspondente. **Proibido:** regras de negócio ou queries SQL nos routers.
- **Services:** executam validações de domínio (ex.: volume entre 350–500 ml, transição `COLETADA -> APTA | DESCARTADA`, bloqueio de bolsa descartada, classificação `CRITICO/BAIXO/NORMAL`) e delimitam transações ACID. **Proibido:** escrever SQL diretamente no service.
- **Repositories:** encapsulam todas as consultas e persistências no PostgreSQL usando SQLAlchemy. **Proibido:** conter lógica de decisão de negócio (ex.: decidir se uma bolsa é descartada).
- **Fronteira entre módulos:** módulos não acessam tabelas de outro módulo diretamente via SQL; quando precisarem de dados de outro domínio (ex.: `BolsaService` consultar tipo sanguíneo do `Doador` ou `EstoqueService` agregar bolsas `APTA`), utilizam os repositórios/serviços designados por interface clara.
