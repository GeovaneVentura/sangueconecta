# ADR-002 — Stack Tecnológica e Estratégia de Persistência

- **Status:** Aceito
- **Data:** 28/11/2026

## Contexto

O ADR-001 definiu o estilo arquitetural (Monólito Modular com banco relacional único), sem fixar a linguagem de implementação do backend. Na etapa de implementação do protótipo, é necessário escolher uma stack coerente com:
- os requisitos da atividade (Neon PostgreSQL, backend no Render, frontend na Vercel);
- a manutenção estrita da separação em camadas (`Router → Service → Repository`);
- a geração de documentação OpenAPI, testes automatizados e regras verificáveis por linter;
- a produtividade e familiaridade da equipe.

> **Nota de evolução em relação ao C4 preliminar:** Os slides anteriores citavam `Node / NestJS` como exemplo ilustrativo no C4 Nível 2 e na Proposta A. O grupo decidiu adotar **Python + FastAPI** mantendo intactos o estilo de Monólito Modular e a estrutura de componentes do C4 Nível 3. O diagrama C4 Nível 2 em `/docs/arquitetura-c4.md` foi atualizado para refletir esta decisão.

## Decisão

1. **Backend (API):** **Python 3.11+** com **FastAPI** (executado via `uvicorn`), hospedado no **Render**.
   - **Validação e serialização:** **Pydantic v2** (schemas de entrada/saída separados dos modelos de banco).
   - **Documentação da API:** geração automática de esquema **OpenAPI 3.x** pelo FastAPI, conferida contra `/docs/contrato-api.md`.
   - **Qualidade estática:** **Ruff** como linter e formatter único, incluindo regras de complexidade ciclomática (`C901`), estilo, imports e tipagem básica.
   - **Testes:** **pytest** + **httpx** (`TestClient`) cobrindo regras de negócio na camada de serviço e testes de integração dos endpoints.
2. **Persistência e Migrations:** **PostgreSQL (Neon)** acessado exclusivamente pela **Camada de Repositórios** via **SQLAlchemy 2.0** (modo explícito, sem *lazy loading* implícito entre camadas) e migrations versionadas via **Alembic** (rodando do zero em banco vazio, com *seeds* separados e idempotentes).
3. **Frontend (SPA):** **React + Vite + TypeScript**, hospedado na **Vercel**, mantendo fidelidade total ao contêiner `Web App [SPA · React]` do C4 Nível 2.
   - **Comunicação com a API:** isolada em uma camada de serviços dedicada (`src/services/`), usando exclusivamente a variável de ambiente `VITE_API_URL`.
   - **Qualidade estática:** **ESLint + Prettier** com regras de tamanho/complexidade.

## Alternativas Consideradas

- **Node.js / NestJS (TypeScript):** excelente aderência ao Monólito Modular, mas descartado pela preferência do grupo em desenvolver o backend em Python (FastAPI) mantendo o mesmo nível de organização modular.
- **Python / Django + DRF:** descartado por acoplar fortemente modelos ORM, validações e regras de negócio no padrão *Active Record*, dificultando o isolamento estrito exigido entre `Service` e `Repository`.
- **Frontend em Python (Streamlit / NiceGUI):** descartado por fugir do C4 (`SPA · React`), não ser um framework de componentes adequado para deploy nativo na Vercel e limitar o controle de acessibilidade e estados de interface.

## Consequências

- **Ganhos:** código backend conciso e legível, validação de contratos tipada no Python e no TypeScript, geração nativa de OpenAPI e testes rápidos com `pytest`.
- **Cuidados necessários:**
  - Configurar o *pool* de conexões do SQLAlchemy compatível com o PostgreSQL serverless do Neon (`pool_pre_ping=True`, `sslmode=require`).
  - Registrar e tratar no frontend a latência de *cold start* (~1 minuto) do plano gratuito do Render.
  - Garantir que modelos ORM do SQLAlchemy não vazem diretamente para os *routers* (sempre mapear para schemas/DTOs na fronteira do módulo).
