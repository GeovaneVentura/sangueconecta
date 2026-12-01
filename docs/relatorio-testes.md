# Relatório de Integração e Testes — SangueConecta

**Data da verificação:** 30/11/2026  
**Escopo avaliado:** Núcleo de rastreabilidade de bolsas de sangue e monitoramento de estoque (**US28**, **US09**, **US10**, **US11**, **US12**, **US13**, **US15**).

---

## 1. Resumo Executivo e Ambientes Publicados

O protótipo **SangueConecta** foi validado de ponta a ponta em código local (suíte automatizada, linters, formatadores, build de produção e auditoria de camadas) e por inspeção HTTP nas URLs publicadas:

| Camada / Serviço | URL / Local | Resultado Verificado |
|---|---|---|
| **Frontend (Vercel)** | `https://sangueconecta.vercel.app` | `HTTP/1.1 200 OK` (`Content-Type: text/html; charset=utf-8`, `Content-Length: 401`) |
| **Backend (Render — `/health`)** | `https://sangueconecta.onrender.com/health` | `HTTP/1.1 200 OK` — `{"status":"ok","api":"ok","database":"ok"}` |
| **OpenAPI publicado (Render)** | `https://sangueconecta.onrender.com/openapi.json` | `HTTP 200`, idêntico (`paths`) ao arquivo versionado em [`docs/openapi.json`](./openapi.json) (10 rotas) |
| **Banco de Dados (Neon)** | PostgreSQL (`production`) | Migrations aplicadas (`alembic upgrade head`) e *seeds* carregados (7 tabelas operacionais) |
| **Suíte `pytest` (Backend)** | `backend/tests/` | **23 passed** em `13.69s` (0 falhas) |
| **Qualidade Backend (Ruff)** | `backend/app` e `backend/tests` | `ruff check`: `All checks passed!` · `ruff format --check`: `51 files already formatted` |
| **Qualidade e Build Frontend** | `frontend/` | `prettier --check`: OK · `eslint .`: 0 erros/warnings · `tsc -b && vite build`: OK (`59 modules`, `1.00s`) |

---

## 2. Matriz de Rastreabilidade (Critérios de Aceite vs. Verificação)

| História | Critério de Aceite | Cobertura Automatizada (`pytest`) | Cobertura no Frontend |
|---|---|---|---|
| **US28** — Autenticação e RBAC | Login válido (`OPERADOR` / `GESTOR`) emite JWT com perfil e hemocentro; `/auth/me` retorna sessão | `test_login_operador_e_gestor_caminho_feliz` (`test_auth.py`) | [`LoginPage.tsx`](../frontend/src/pages/LoginPage.tsx) + [`useAuth.ts`](../frontend/src/hooks/useAuth.ts) |
| **US28** | Credenciais inválidas/usuário inativo e acesso sem token retornam `401`; entrada inválida retorna `422` | `test_login_validacoes_entrada_422`, `test_login_credenciais_invalidas_e_usuario_inativo_401`, `test_me_rejeita_sem_token_token_invalido_e_expirado_401` | [`apiClient.ts`](../frontend/src/services/apiClient.ts) + [`LoginPage.tsx`](../frontend/src/pages/LoginPage.tsx) |
| **US28** | Segregação estrita `OPERADOR` vs. `GESTOR` (`403 Forbidden`) | `test_rbac_exigir_perfis_bloqueia_perfil_nao_autorizado_403`, `test_bolsas_rbac_401_e_403`, `test_triagem_e_timeline_rbac_401_e_403`, `test_painel_estoque_rbac_401_e_403` | [`AppHeader.tsx`](../frontend/src/components/AppHeader.tsx) + [`App.tsx`](../frontend/src/App.tsx) |
| **US09 + US10** — Coleta e QR Code | Listagem de doadores ativos, criação da bolsa (`SC-YYYYMMDD-XXXXXX`), herança de tipo sanguíneo e evento `COLETA_REGISTRADA` em transação única | `test_listar_doadores_caminho_feliz_e_filtros`, `test_criar_bolsa_caminho_feliz_e_evento_inicial`, `test_listar_e_detalhar_bolsas_com_e_sem_triagem` | [`NovaBolsaForm.tsx`](../frontend/src/components/bolsas/NovaBolsaForm.tsx) + [`BolsaQrCard.tsx`](../frontend/src/components/bolsas/BolsaQrCard.tsx) (`qrcode.react`) |
| **US09** | Volume fora de `[350, 500]` ml, data futura (`422`) e doador inexistente (`404`) | `test_criar_bolsa_validacoes_422_e_erros_404`, `test_constraints_rejeitam_dados_invalidos` | Validação de formulário + tratamento do envelope de erro em `NovaBolsaForm.tsx` |
| **US11 + US13** — Triagem e Descarte Automático | 5 marcadores `NEGATIVO` -> status `APTA` + evento `TRIAGEM_APROVADA` | `test_triagem_aprovada_e_timeline_cronologica` | [`TriagemForm.tsx`](../frontend/src/components/bolsas/TriagemForm.tsx) + [`TriagemResultadoCard.tsx`](../frontend/src/components/bolsas/TriagemResultadoCard.tsx) |
| **US11 + US13** | Ao menos 1 marcador `POSITIVO` -> status `DESCARTADA`, `bloqueada=true`, evento `DESCARTE_AUTOMATICO` com reagentes listados | `test_triagem_reagente_descarte_automatico_e_auditoria` | `TriagemForm.tsx` + `TriagemResultadoCard.tsx` + destaque visual em `BolsaTimeline.tsx` |
| **US11 + US13** | Bloqueio de nova triagem em bolsa `APTA` ou `DESCARTADA` (`409 Conflict`) e validações `422`/`404` | `test_triagem_conflito_409_em_bolsa_apta_ou_descartada`, `test_triagem_e_timeline_validacoes_422_e_404` | Formulário de triagem ocultado quando `status !== "COLETADA" \|\| bloqueada` em `BolsaDetalhePanel.tsx` |
| **US12** — Linha do Tempo Imutável | Eventos ordenados por `ocorrido_em ASC, id ASC` sem endpoints de edição/remoção; `404` para bolsa inexistente | `test_triagem_aprovada_e_timeline_cronologica`, `test_triagem_e_timeline_validacoes_422_e_404` | [`BolsaTimeline.tsx`](../frontend/src/components/bolsas/BolsaTimeline.tsx) |
| **US15** — Painel de Estoque | Contagem exclusiva de `APTA` e `bloqueada=false`, retorno dos 8 tipos sanguíneos (`CRITICO`, `BAIXO`, `NORMAL`) e atualização imediata pós-triagem | `test_painel_estoque_caminho_feliz_com_dados_seed`, `test_painel_estoque_atualiza_apos_triagem_aprovada_e_ignora_descarte` | [`EstoquePage.tsx`](../frontend/src/pages/EstoquePage.tsx) + [`EstoqueResumoCards.tsx`](../frontend/src/components/estoque/EstoqueResumoCards.tsx) + [`EstoqueTipoCard.tsx`](../frontend/src/components/estoque/EstoqueTipoCard.tsx) |
| **Banco & Contrato** | Migrations do zero/reversão, idempotência dos seeds e sincronia OpenAPI vs. contrato | `test_migrations_rodando_do_zero_e_reversao`, `test_seed_popula_tabelas_e_eh_idempotente`, `test_openapi_cobre_todos_endpoints_do_contrato_e_esta_sincronizado` | N/A (camada de infraestrutura e documentação) |

---

## 3. Auditoria de Aderência Arquitetural e Qualidade

Verificações executadas diretamente sobre o código-fonte em **30/11/2026**:

1. **Fronteiras de Camadas no Backend (`router -> service -> repository`):**
   - Varredura em `backend/app/modules/*/router.py` confirmou ausência de consultas SQL (`select(`, `execute(`, `.query(`).
   - Varredura em `backend/app/modules/*/service.py` e `repository.py` confirmou ausência de `HTTPException` ou dependências de roteamento HTTP.
   - Comunicação entre módulos segue interfaces explícitas de serviço/repositório (`contar_bolsas_aptas_por_tipo` consumido por `estoque/service.py`).
2. **Camada Única HTTP no Frontend:**
   - Varredura em `frontend/src/**/*.{ts,tsx}` confirmou que `fetch(` aparece **exclusivamente** em [`frontend/src/services/apiClient.ts`](../frontend/src/services/apiClient.ts#L88) lendo `import.meta.env.VITE_API_URL`, sem URLs fixas da API no código.
3. **Limites de Código e Complexidade (`AGENTS.md`):**
   - `ruff check` + `ruff format --check` aprovados em 51 arquivos Python (complexidade `<= 10`, máx. 4 parâmetros, máx. 35 statements, linha `<= 100` chars).
   - `eslint .` + `prettier --check .` aprovados sem erros ou avisos (máx. 40 linhas úteis por função, complexidade `<= 10`, profundidade `<= 3`, zero `any`).
4. **Contrato OpenAPI Sincronizado:**
   - As 10 rotas retornadas por `https://sangueconecta.onrender.com/openapi.json` correspondem integralmente ao arquivo local [`docs/openapi.json`](./openapi.json):
     - `/`, `/health`
     - `/api/v1/auth/login`, `/api/v1/auth/me`
     - `/api/v1/doadores`
     - `/api/v1/bolsas`, `/api/v1/bolsas/{bolsa_id}`, `/api/v1/bolsas/{bolsa_id}/triagem`, `/api/v1/bolsas/{bolsa_id}/timeline`
     - `/api/v1/estoque`
5. **Segurança e LGPD:**
   - `.env` ignorado no `.gitignore`; `.env.example` sem segredos; dados exclusivamente fictícios nos *seeds* (`operador@hemocentro.local`, `gestor@hemocentro.local`, doadores `DOA-0001` a `DOA-0008`).

---

## 4. Roteiro de Validação Manual Ponta a Ponta (URL Publicada)

Para demonstração ao professor ou validação final antes da entrega em `https://sangueconecta.vercel.app` (usando a senha configurada para os usuários de *seed*):

1. **Status da Infraestrutura (Deslogado):** clicar em **Status API** no cabeçalho e confirmar exibição de **API OK · Banco OK** (em caso de hibernação do Render, aguardar o aviso de *cold start* de até ~1 min).
2. **Fluxo `OPERADOR` (`operador@hemocentro.local`):**
   - Realizar login e confirmar acesso às abas **Bolsas** e **Status API** (sem aba **Estoque**).
   - Clicar em **+ Registrar Coleta**, selecionar um doador (ex.: `O-`), informar `450` ml, data/hora atual e responsável; confirmar geração do código `SC-YYYYMMDD-XXXXXX`, exibição do QR Code em tela e criação do evento `COLETA_REGISTRADA`.
   - Em uma bolsa `COLETADA`, submeter triagem com todos os 5 marcadores `NEGATIVO` -> confirmar transição para **Apta** e evento `TRIAGEM_APROVADA` na linha do tempo.
   - Em outra bolsa `COLETADA`, submeter ao menos 1 marcador `POSITIVO` -> confirmar transição para **Descartada** (bloqueada) e evento `DESCARTE_AUTOMATICO` listando os marcadores reagentes, sem opção de nova triagem.
3. **Fluxo `GESTOR` (`gestor@hemocentro.local`):**
   - Realizar logout e entrar como `GESTOR`; confirmar redirecionamento para o **Painel de Estoque** e ausência do botão **+ Registrar Coleta** na aba **Bolsas**.
   - Conferir os 4 cards KPI, os alertas de nível crítico e todos os **8 tipos sanguíneos** (`A+` até `O-`), verificando incremento imediato no tipo aprovado como `APTA` e não contabilização da bolsa `DESCARTADA`.
