# Retrospectiva sobre o Uso de IA — SangueConecta

**Disciplina:** Tópicos em Sistemas de Informação (UFAL) — Prof. Patrick Brito  
**Grupo:** Alex da Silva Nunes · Geovane Ventura Silva · Washington Medeiros Mazzone Gaia  
**Data:** 30/11/2026

---

## 1. Quais ferramentas e planos (gratuitos ou pagos) foram usados, e que limites atrapalharam o trabalho?

O desenvolvimento foi conduzido com o agente de código **Antigravity** (assistente integrado à IDE com alternância entre modelos **Claude** para planejamento/arquitetura e **Gemini** para execução de incrementos — *[confirmar no envio: plano gratuito/estudante ou pago]*).

Os principais limites e atritos observados durante o processo foram:
- **Compactação de contexto em conversas longas:** conforme os arquivos do repositório cresceram, a conversa exigiu sumarização automática de contexto, tornando indispensável manter o pacote `/docs` e o `AGENTS.md` atualizados como fonte de verdade persistente.
- **Limitações de ambiente/sandbox no Windows:** comandos com rede (`pip install`, `npm install`, testes HTTP no Render/Vercel) e o `TestClient` do FastAPI (`anyio` no Python 3.14) bloquearam dentro do *sandbox* padrão, exigindo execução explícita fora do *sandbox* para instalar pacotes, rodar `pytest` e consultar URLs públicas.
- **Restrições dos planos gratuitos de hospedagem:** o Render entra em hibernação após inatividade (atraso de ~50–60s no *cold start* da primeira requisição) e extensões locais de navegador (*ad-blocker*) bloquearam chamadas do frontend para `onrender.com/health` (`ERR_BLOCKED_BY_CLIENT`) até serem desabilitadas para o domínio da Vercel.

---

## 2. Quais critérios de qualidade a IA seguiu sozinha e quais só seguiu quando foram pedidos explicitamente?

- **Seguidos espontaneamente pela IA:** uso consistente do vocabulário do domínio em português (`bolsa`, `doador`, `triagem`, `estoque`), tipagem estrita em Python (Pydantic v2 / SQLAlchemy 2.0) e TypeScript (sem `any`), docstrings concisas e separação básica entre rotas, serviços e repositórios.
- **Seguidos apenas quando exigidos explicitamente via `AGENTS.md` e linters:**
  - Limites rígidos de tamanho e complexidade (**40 linhas úteis/função**, **4 parâmetros**, **complexidade ciclomática <= 10**, **3 níveis de aninhamento**): mesmo com o `AGENTS.md` ativo, o ESLint barrou `App.tsx` (51 linhas na Etapa 3) e `EstoquePage.tsx` (complexidade 14 na Etapa 6.3), forçando a decomposição em subcomponentes.
  - Eliminação de constantes numéricas literais em validadores/testes (`Ruff PLR2004`) e ordenação estrita de imports (`I001`).
  - Tratamento explícito de *cold start* na UI, estados vazios e atributos de acessibilidade (`role="status"`, `aria-live`, `<label htmlFor>`).

---

## 3. Quais três erros ou alucinações da IA o grupo detectou, e como os percebeu?

1. **Duplicação de prefixo em `CheckConstraint` no Alembic e ausência de `path_separator`:** na Etapa 4 (`v0001_esquema_inicial.py`), a IA nomeou restrições manualmente como `ck_bolsas_sangue_...` sobre uma `NAMING_CONVENTION` que já aplicava o prefixo `ck_%(table_name)s_`, além de omitir `path_separator = os` em `alembic.ini`. **Como percebemos:** executando `alembic upgrade head --sql` para inspecionar o DDL gerado antes de aplicar no Neon e rodando os testes `upgrade/downgrade/upgrade`.
2. **Uso de constante de status HTTP depreciada no Starlette/FastAPI:** na Etapa 5.1, a IA gerou código e testes utilizando `status.HTTP_422_UNPROCESSABLE_ENTITY`, gerando avisos de depreciação. **Como percebemos:** lendo a saída completa de `DeprecationWarning` do `pytest` e substituindo por `HTTP_422_UNPROCESSABLE_CONTENT`.
3. **Omissão inicial de endpoints de apoio no contrato e violações de tamanho/complexidade:** na revisão da Etapa 1, percebemos que o contrato inicial não previa `GET /api/v1/doadores`, `GET /api/v1/auth/me` e `GET /api/v1/bolsas`, necessários para as telas; posteriormente, nas Etapas 3 e 6.3, a IA gerou funções acima dos limites configurados. **Como percebemos:** cruzando cada passo das histórias de usuário contra o `contrato-api.md` e executando `eslint .` antes de cada commit.

---

## 4. Onde o código gerado divergiu da arquitetura projetada, e como o grupo corrigiu?

- **Lacunas entre as entregas anteriores (C4/ADRs) e a stack Python:** os artefatos prévios definiam o estilo Monólito Modular (ADR-001), mas sem especificar a stack do protótipo nem a modelagem detalhada de JWT/RBAC e LGPD. **Correção:** formalizamos os [ADRs 002](./adrs/ADR-002-stack-tecnologica-e-persistencia.md) e [003](./adrs/ADR-003-autenticacao-rbac-e-lgpd.md) e atualizamos os diagramas C4 na Etapa 1 antes de gerar código.
- **Fronteira entre módulos (`bolsas` e `estoque`) e camada HTTP no frontend:** para impedir consultas SQL cruzadas entre módulos e `fetch` espalhado em componentes React, reforçamos no `AGENTS.md` a interface explícita `contar_bolsas_aptas_por_tipo` em `bolsas/service.py` e auditamos `frontend/src` com busca textual confirmando `fetch(` apenas em `apiClient.ts`.
- **Validação de e-mails `.local` e configuração de CORS em produção:** o `EmailStr` do Pydantic rejeitaria os usuários fictícios de *seed* (`@hemocentro.local`), sendo trocado por validação por regex simples; no deploy da Etapa 2, um erro de digitação em `CORS_ORIGINS` no Render causou `Failed to fetch` na Vercel, diagnosticado pelos logs e corrigido nas variáveis de ambiente.

---

## 5. Qual foi, aproximadamente, a proporção de código aceito como veio, ajustado e reescrito à mão?

*(Estimativa do processo observado no repositório — revisar valores finais com os integrantes antes da entrega)*:
- **~65% aceito como veio:** estrutura base de módulos, schemas Pydantic, repositórios SQLAlchemy, serviços React, testes `pytest` e componentes de UI já gerados em conformidade com o `AGENTS.md`.
- **~25% ajustado após verificação:** refatoração de funções barradas por ESLint/Ruff (`App.tsx`, `EstoquePage.tsx`, constantes `PLR2004`, imports `alembic`), ajuste das *constraints* na migration, substituição de `HTTP_422_UNPROCESSABLE_ENTITY` e ajustes de CORS/validação `.local`.
- **~10% produzido/configurado diretamente pelo grupo:** definição de escopo (Opção A), revisão arquitetural das ADRs e diagramas, criação manual de contas e variáveis secretas no Neon/Render/Vercel, execução das migrations/seeds em produção e revisão de cada incremento.

---

## 6. O que o grupo faria diferente nos prompts e no processo se começasse de novo?

1. **Distribuir os incrementos em branches/PRs por integrante desde a Etapa 1:** centralizar a geração em uma única máquina concentrou os commits em um único autor; dividir backend, banco e frontend por integrante melhora o histórico colaborativo e a revisão cruzada por pares.
2. **Manter sessões de chat mais curtas (uma conversa por endpoint ou tela) e automação via CI:** abrir um contexto focado por incremento evita perda de detalhes por compactação, e configurar **GitHub Actions** desde a Etapa 3 automatizaria `ruff`, `pytest`, `eslint`, `prettier` e `vite build` a cada *push*.
3. **Exigir zero warnings e métricas de complexidade já no bloco de verificação do prompt:** além de testar o caminho feliz, incluir explicitamente no template que a saída não pode conter *deprecation warnings* nem ultrapassar o teto de linhas/complexidade antes da entrega.
