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
├── .gitignore
└── README.md
```

## Ambientes Publicados

> *Espaço reservado para a Etapa 2 (Ambiente e Esqueleto Ambulante).*

- **Frontend (Vercel):** *A configurar na Etapa 2*
- **Backend (Render):** *A configurar na Etapa 2*
- **Health Check (`/health`):** *A configurar na Etapa 2*

> **Nota sobre o plano gratuito do Render:** O serviço de backend no plano gratuito do Render entra em hibernação após períodos de inatividade. Como resultado, a primeira requisição após um período ocioso (*cold start*) pode levar cerca de **1 minuto** para responder. O frontend tratará estados de carregamento adequadamente para essa latência inicial, e o tempo exato observado será registrado aqui na Etapa 2.

## Acompanhamento das Etapas

- [x] **Etapa 1:** Pacote de contexto para a IA (`/docs` completo)
- [ ] **Etapa 2:** Ambiente e esqueleto ambulante (Neon + Render + Vercel)
- [ ] **Etapa 3:** Guia de código do projeto (`AGENTS.md`, linters e template de prompt)
- [ ] **Etapa 4:** Banco de dados com IA (migrations, seeds e DER)
- [ ] **Etapa 5:** Backend com IA (endpoints, testes e OpenAPI)
- [ ] **Etapa 6:** Frontend com IA (telas consumindo a API real)
- [ ] **Etapa 7:** Integração, testes ponta a ponta e retrospectiva sobre o uso de IA
