# Guia de Código e Regras para IA — SangueConecta

Este documento define as regras arquiteturais, padrões de qualidade e restrições que **todos os integrantes e todas as ferramentas de IA** devem seguir neste repositório. Ele materializa a **Etapa 3** da atividade prática.

---

## 1. Fontes de Verdade (Pacote de Contexto)

Antes de gerar ou alterar qualquer código, consulte:

- Índice do contexto: [docs/README.md](./docs/README.md)
- Histórias priorizadas e critérios de aceite: [docs/historias-usuario.md](./docs/historias-usuario.md)
- Decisões Arquiteturais:
  - [ADR-001 — Estilo Arquitetural](./docs/adrs/ADR-001-estilo-arquitetural.md)
  - [ADR-002 — Stack Tecnológica e Persistência](./docs/adrs/ADR-002-stack-tecnologica-e-persistencia.md)
  - [ADR-003 — Autenticação, RBAC e LGPD](./docs/adrs/ADR-003-autenticacao-rbac-e-lgpd.md)
- Diagramas C4: [docs/arquitetura-c4.md](./docs/arquitetura-c4.md)
- Modelo de Dados Preliminar: [docs/modelo-dados-preliminar.md](./docs/modelo-dados-preliminar.md)
- Contrato Oficial da API: [docs/contrato-api.md](./docs/contrato-api.md)

---

## 2. Camadas da Arquitetura e Fronteiras

O projeto segue o estilo **Monólito Modular** (ADR-001) com separação estrita de responsabilidades.

### Backend (`backend/app/modules/<modulo>/` — Python 3.12 / FastAPI)

Cada módulo de domínio (`auth`, `doadores`, `bolsas`, `estoque`, `health`) é organizado em arquivos com papéis bem delimitados:

| Camada / Arquivo | O que PODE fazer | O que é PROIBIDO |
|---|---|---|
| `router.py` (Controller) | Receber requisições HTTP, validar entrada/saída com schemas Pydantic, aplicar `Depends` de autenticação/RBAC, chamar `service` e converter exceções de domínio em respostas HTTP padronizadas. | Conter regras de negócio (`if` de domínio, cálculos, transições de status) ou qualquer query SQL/SQLAlchemy. |
| `service.py` | Implementar regras de negócio, validações de domínio (ex.: volume 350–500 ml, descarte automático), delimitar transações ACID e lançar exceções específicas de domínio. | Manipular `Request`/`Response`/`HTTPException` ou escrever queries SQL/ORM diretamente. |
| `repository.py` | Executar consultas, inserções e atualizações no PostgreSQL via SQLAlchemy 2.0, retornando modelos/dados para o `service`. | Conter decisões de regra de negócio ou lógica HTTP. |
| `schemas.py` | Definir DTOs Pydantic v2 para entrada e saída da API. | Misturar modelos de tabela SQLAlchemy ou lógica de banco. |
| `models.py` | Definir mapeamentos ORM SQLAlchemy correspondentes às migrations Alembic. | Conter regras de negócio ou lógica de apresentação. |

> **Fronteira entre módulos:** um módulo não consulta diretamente as tabelas internas de outro módulo por SQL; quando precisar de dados de outro domínio, deve fazê-lo por interface explícita definida na camada de serviço/repositório.

### Frontend (`frontend/src/` — React + Vite + TypeScript)

| Camada / Diretório | O que PODE fazer | O que é PROIBIDO |
|---|---|---|
| `src/services/` | **Única camada** autorizada a fazer chamadas HTTP à API, lendo exclusivamente `import.meta.env.VITE_API_URL` via `apiClient`. | Guardar estado visual de tela ou renderizar JSX. |
| `src/pages/` e `src/components/` | Renderizar interface, controlar formulários e tratar obrigatoriamente estados de **carregamento** (considerando *cold start* do Render), **erro** e **lista vazia**, com acessibilidade básica (rótulos `<label>` nos campos, contraste adequado, uso completo pelo teclado). | Chamar `fetch`/`axios` diretamente ou conter URLs fixas hardcoded da API. |
| `src/types/` | Definir interfaces e tipos TypeScript alinhados ao contrato da API. | Conter lógica de requisição ou side effects. |

---

## 3. Convenções de Nomes

- **Vocabulário do domínio (em português, fiel às histórias):** `bolsa`, `doador`, `triagem`, `estoque`, `hemocentro`, `evento_rastreabilidade`, `operador`, `gestor`.
- **Backend (Python):**
  - Arquivos, módulos, funções e variáveis: `snake_case` (ex.: `registrar_triagem_sorologica`, `bolsa_repository.py`).
  - Classes e schemas Pydantic: `PascalCase` (ex.: `BolsaSangue`, `TriagemCreateRequest`).
  - Constantes e enums de domínio: `UPPER_SNAKE_CASE` (ex.: `VOLUME_MINIMO_ML = 350`).
- **Frontend (TypeScript / React):**
  - Componentes React e arquivos `.tsx`: `PascalCase` (ex.: `HealthStatusFeedback.tsx`).
  - Funções, hooks, serviços e arquivos `.ts` não-componentes: `camelCase` (ex.: `healthService.ts`, `checkHealth`).
  - Interfaces e Types: `PascalCase` (ex.: `HealthResponse`).

---

## 4. Limites de Tamanho e Complexidade

Estes limites são verificados automaticamente pelo **Ruff** (backend) e pelo **ESLint + Prettier** (frontend):

| Métrica | Limite | Ferramenta / Regra |
|---|---|---|
| Comprimento máximo de linha | **100 caracteres** | Ruff `line-length = 100` / Prettier `printWidth: 100` |
| Tamanho máximo de função | **40 linhas** (úteis) / **35 statements** | ESLint `max-lines-per-function` / Ruff `PLR0915` |
| Máximo de parâmetros por função | **4 parâmetros** | Ruff `PLR0913` / ESLint `max-params` |
| Complexidade ciclomática máxima | **10** | Ruff `C901` / ESLint `complexity` |
| Aninhamento máximo (`if`/`for`/`try`) | **3 níveis** / **6 branches** | ESLint `max-depth` / Ruff `PLR0912` |
| Tipagem dinâmica (`any` no TS) | **Proibido** | ESLint `@typescript-eslint/no-explicit-any` |

> Se uma função estiver crescendo além do limite, extraia funções auxiliares pequenas e use retornos antecipados (*early return*).

---

## 5. Tratamento de Erros

- **Sem silenciamento de erros:** é proibido usar `except Exception: pass` (Python) ou blocos `catch {}` vazios sem tratamento justificado (TypeScript).
- **Exceções específicas de domínio:** cada regra de negócio violada lança uma exceção clara (ex.: `BolsaBloqueadaError`, `DoadorNaoEncontradoError`), mapeada na borda HTTP para o status correto (`404`, `409`, `422`, `401`, `403`).
- **Envelope HTTP padronizado:** toda resposta de erro da API deve seguir:
  ```json
  {
    "error": {
      "code": "CODIGO_ERRO",
      "message": "Mensagem clara para o usuário.",
      "details": []
    }
  }
  ```
- Nunca expor stacktraces, variáveis de ambiente, credenciais ou strings de conexão em respostas HTTP ou logs.

---

## 6. Regras de Comentários e Documentação

- **Não comente o óbvio:** não escreva comentários que apenas repetem o código (ex.: `# incrementa contador`).
- **Comente o *porquê*:** documente decisões de negócio não triviais, restrições normativas de hemocentro (ex.: intervalo 350–500 ml), cuidados com LGPD e compensações de infraestrutura (ex.: *cold start* do Render).
- **Docstrings:** toda função pública e classe nova em Python deve ter uma docstring concisa de uma ou poucas linhas.

---

## 7. Exigência de Testes e Fluxo de Trabalho

- **Backend:** todo novo endpoint ou regra de negócio implementado na Etapa 5 deve vir acompanhado de testes automatizados com `pytest` cobrindo:
  1. Caminho feliz;
  2. Validações de entrada (`422`);
  3. Regras de negócio / conflitos de estado (`404`, `409`);
  4. Controle de acesso / RBAC (`401`, `403`).
- **Incrementos pequenos:** implementar **um endpoint ou uma tela por vez**, mantendo o sistema rodando e validado antes de commitar.
- **Checklist antes de cada commit:**
  - Backend: `ruff check app` e `ruff format --check app` sem erros + `pytest` passando.
  - Frontend: `npm run lint`, `npm run format:check` e `npm run build` sem erros.

---

## 8. Segurança, LGPD e Dependências

- **Segredos:** senhas, chaves JWT (`JWT_SECRET_KEY`) e `DATABASE_URL` ficam exclusivamente em variáveis de ambiente (`.env` local ignorado no Git e painéis do Render/Vercel). Nunca incluir segredos em código ou em prompts de IA.
- **Dados fictícios (LGPD):** usar somente dados fictícios em *seeds*, testes e prompts.
- **Verificação de dependências:** antes de instalar qualquer biblioteca sugerida por IA, confirmar que o pacote existe, é mantido e é necessário.

---

## 9. Template Fixo de Prompt para Tarefas

Ao solicitar novos incrementos (Etapas 4, 5 e 6) em qualquer ferramenta de IA — especialmente em conversas novas ou chats gratuitos — use sempre esta estrutura de 5 blocos:

```markdown
### 1. Contexto
- Projeto: SangueConecta (Monólito Modular — Python/FastAPI + SQLAlchemy/Alembic + PostgreSQL Neon | React + Vite + TypeScript).
- Regras obrigatórias: seguir `AGENTS.md` (camadas `router -> service -> repository` no back; camada `src/services/` no front; limites de 40 linhas/4 parâmetros/complexidade <= 10).
- Referência de domínio: [citar história(s) em `docs/historias-usuario.md` e endpoint(s) em `docs/contrato-api.md`].

### 2. Tarefa
[Descrever exatamente UM endpoint, UMA migration ou UMA tela/componente a implementar.]

### 3. Critérios de qualidade
- Respeitar separação estrita de camadas e nomes do domínio.
- Incluir tratamento de erros padronizado (ou estados de loading/erro/vazio + acessibilidade no front).
- Incluir testes automatizados `pytest` para caminho feliz, validações, erros e RBAC (no backend).
- Passar sem erros no linter e formatter (`ruff` / `eslint` + `prettier`).

### 4. Restrições
- Não inventar requisitos fora do escopo nem instalar bibliotecas não verificadas.
- Não colocar regra de negócio em router nem SQL fora de repository.
- Não usar dados reais nem segredos.

### 5. Formato de saída
- Listar apenas os arquivos criados/alterados e o trecho completo de cada arquivo modificado, além dos comandos para rodar testes e linter.
```
