# SangueConecta

Protótipo funcional do sistema **SangueConecta** (doação e rastreamento completo de bolsas de sangue entre hemocentros), desenvolvido para a disciplina **Tópicos em Sistemas de Informação** (UFAL) — Atividade Prática: *da Arquitetura ao Protótipo Implantado com Apoio de IA*.

## Integrantes do Grupo

- Alex da Silva Nunes
- Geovane Ventura Silva
- Washington Medeiros Mazzone Gaia

## Objetivo do Protótipo

Materializar o núcleo arquitetural do SangueConecta em um protótipo ponta a ponta publicado na internet, priorizando **rastreabilidade auditável de bolsas de sangue** (da coleta à triagem sorológica e descarte automático) e **monitoramento de estoque por tipo sanguíneo**, com controle de acesso por perfil (`OPERADOR` e `GESTOR`).

Toda a documentação de contexto, escopo, decisões arquiteturais e contrato da API está centralizada em [docs/README.md](./docs/README.md).

## Stack Tecnológica e Hospedagem

| Camada | Tecnologia | Hospedagem |
|---|---|---|
| **Frontend** | React + Vite + TypeScript (ESLint + Prettier) | Vercel |
| **Backend** | Python 3.11+ + FastAPI + SQLAlchemy 2.0 + Alembic (Ruff + pytest) | Render |
| **Banco de Dados** | PostgreSQL | Neon |

## Estrutura do Repositório

```text
.
├── docs/          # Pacote de contexto para IA (histórias, ADRs, C4, modelo preliminar, contrato da API e registro de IA)
├── backend/       # API REST em FastAPI (Monólito Modular: router -> service -> repository)
├── frontend/      # SPA em React + Vite + TypeScript (camada de serviços dedicada para consumo da API)
├── AGENTS.md      # Guia de código, regras de arquitetura/qualidade e template de prompt para IA
├── .gitignore
└── README.md
```

## Ambientes Publicados

- **Frontend (Vercel):** [https://sangueconecta.vercel.app](https://sangueconecta.vercel.app)
- **Backend (Render):** [https://sangueconecta.onrender.com](https://sangueconecta.onrender.com)
- **Documentação OpenAPI (Swagger UI):** [https://sangueconecta.onrender.com/docs](https://sangueconecta.onrender.com/docs)
- **Health Check (`/health`):** [https://sangueconecta.onrender.com/health](https://sangueconecta.onrender.com/health)

> **Nota sobre o plano gratuito do Render:** O serviço de backend no plano gratuito do Render entra em hibernação após períodos de inatividade e pode atrasar a primeira requisição (*cold start*) em **50 segundos ou mais** (com observado ~53s de inicialização/deploy no Render). O frontend exibe um aviso explícito durante o carregamento para orientar o usuário nessa latência inicial.

## Verificação Rápida de Qualidade (Etapa 3)

Consulte as regras completas em [AGENTS.md](./AGENTS.md).

- **Backend (Ruff + pytest):** `ruff check app`, `ruff format --check app` e `pytest tests` em `backend/`
- **Frontend (ESLint + Prettier):** `npm run lint`, `npm run format:check` e `npm run build` em `frontend/`

## Acompanhamento das Etapas

- [x] **Etapa 1:** Pacote de contexto para a IA (`/docs` completo)
- [x] **Etapa 2:** Ambiente e esqueleto ambulante (Neon + Render + Vercel)
- [x] **Etapa 3:** Guia de código do projeto (`AGENTS.md`, linters e template de prompt)
- [x] **Etapa 4:** Banco de dados com IA (migrations, seeds e [DER](./docs/diagrama-er.md))
- [x] **Etapa 5:** Backend com IA (endpoints, testes e [OpenAPI](./docs/openapi.json))
- [x] **Etapa 6:** Frontend com IA (telas consumindo a API real)
- [x] **Etapa 7:** Integração, testes ponta a ponta e retrospectiva sobre o uso de IA

## Entregáveis da Atividade

- **Pacote de contexto e arquitetura:** [docs/README.md](./docs/README.md) (histórias, ADRs 001–003, C4, DER e contrato OpenAPI)
- **Guia de código e linters:** [AGENTS.md](./AGENTS.md)
- **Relatório de integração e testes:** [docs/relatorio-testes.md](./docs/relatorio-testes.md)
- **Registro de uso de IA:** [docs/registro-uso-ia.md](./docs/registro-uso-ia.md)
- **Retrospectiva sobre o uso de IA:** [docs/retrospectiva-uso-ia.pdf](./docs/retrospectiva-uso-ia.pdf) (versão texto em [docs/retrospectiva-uso-ia.md](./docs/retrospectiva-uso-ia.md))
