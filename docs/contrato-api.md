# Contrato da API REST — SangueConecta

Este documento define o contrato oficial de todos os endpoints do protótipo **SangueConecta**. Qualquer alteração durante o desenvolvimento deve manter sincronia entre este contrato, o código FastAPI e o frontend React.

---

## 1. Convenções Gerais

- **Formato:** `application/json; charset=utf-8`.
- **Datas e Horários:** ISO 8601 em UTC (ex.: `2026-11-28T14:30:00Z`).
- **Prefixo:**
  - Infraestrutura/saúde: `GET /health` (na raiz, conforme exigido na Etapa 2).
  - Endpoints de domínio: prefixo `/api/v1`.
- **Autenticação:** `Authorization: Bearer <access_token>` (JWT HS256).
- **Tipos Sanguíneos Válidos:** `"A+"`, `"A-"`, `"B+"`, `"B-"`, `"AB+"`, `"AB-"`, `"O+"`, `"O-"`.
- **Status de Bolsa Válidos:** `"COLETADA"`, `"APTA"`, `"DESCARTADA"`.
- **Resultados de Marcador Sorológico:** `"NEGATIVO"`, `"POSITIVO"`.
- **Identificadores:** inteiros positivos (`int`) ou UUID conforme definido nas migrations (exemplos abaixo usam inteiros sequenciais para legibilidade).

### Formato Padronizado de Erro

Todas as respostas `4xx` e `5xx` devem seguir o mesmo envelope JSON:

```json
{
  "error": {
    "code": "CODIGO_ERRO",
    "message": "Mensagem clara explicando o erro.",
    "details": []
  }
}
```

| Status HTTP | Significado Padrão |
|---|---|
| `400 Bad Request` | Erro semântico de requisição malformada |
| `401 Unauthorized` | Token ausente, inválido ou expirado; ou credenciais inválidas no login |
| `403 Forbidden` | Usuário autenticado sem permissão para o perfil exigido |
| `404 Not Found` | Recurso solicitado (doador, bolsa, etc.) não encontrado |
| `409 Conflict` | Violação de regra de estado/unicidade (ex.: tentar triar bolsa já `APTA` ou `DESCARTADA`) |
| `422 Unprocessable Entity` | Erro de validação de campos (ex.: volume fora de 350–500 ml, data futura, campo ausente) |
| `500 Internal Server Error` | Falha inesperada de servidor ou banco de dados |

---

## 2. Endpoints

### 2.1. `GET /health` — Verificação de Saúde (Etapa 2)

- **Acesso:** Público
- **História / Requisito:** Etapa 2 (Esqueleto ambulante — Neon + Render + Vercel)
- **Entrada:** Nenhuma.
- **Saída (`200 OK`):**
```json
{
  "status": "ok",
  "api": "ok",
  "database": "ok"
}
```
*(Executa `SELECT 1` no PostgreSQL antes de responder `200`.)*
- **Erros possíveis:**
  - `503 Service Unavailable` / `500`: caso a conexão com o PostgreSQL falhe (`{ "error": { "code": "DATABASE_UNAVAILABLE", "message": "Banco de dados indisponível.", "details": [] } }`).

---

### 2.2. `POST /api/v1/auth/login` — Autenticação (US28)

- **Acesso:** Público
- **História:** US28
- **Entrada (JSON):**
```json
{
  "email": "operador@hemocentro.local",
  "senha": "********"
}
```
  - `email`: string, formato e-mail válido, obrigatório.
  - `senha`: string, mínimo 6 caracteres, obrigatória.
- **Saída (`200 OK`):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "usuario": {
    "id": 1,
    "nome": "Técnico João",
    "email": "operador@hemocentro.local",
    "perfil": "OPERADOR",
    "hemocentro_id": 1,
    "hemocentro_nome": "Hemocentro Central"
  }
}
```
- **Erros possíveis:**
  - `401 Unauthorized` (`INVALID_CREDENTIALS`): e-mail não encontrado, usuário inativo ou senha incorreta.
  - `422 Unprocessable Entity` (`VALIDATION_ERROR`): campos ausentes ou e-mail inválido.

---

### 2.3. `GET /api/v1/auth/me` — Dados do Usuário Autenticado (US28)

- **Acesso:** `OPERADOR`, `GESTOR`
- **História:** US28 (apoio à restauração de sessão no frontend)
- **Entrada:** Cabeçalho `Authorization: Bearer <token>`.
- **Saída (`200 OK`):**
```json
{
  "id": 1,
  "nome": "Técnico João",
  "email": "operador@hemocentro.local",
  "perfil": "OPERADOR",
  "hemocentro_id": 1,
  "hemocentro_nome": "Hemocentro Central"
}
```
- **Erros possíveis:**
  - `401 Unauthorized` (`UNAUTHORIZED`): token ausente, inválido ou expirado.

---

### 2.4. `GET /api/v1/doadores` — Listagem de Doadores Pré-Cadastrados (Apoio US09)

- **Acesso:** `OPERADOR`, `GESTOR`
- **História:** US09 (permite selecionar o doador ao registrar uma coleta)
- **Query Params (opcionais):**
  - `busca`: string (filtra por `nome` ou `codigo_doador`, case-insensitive)
  - `tipo_sanguineo`: enum de tipo sanguíneo
- **Saída (`200 OK`):**
```json
{
  "items": [
    {
      "id": 10,
      "codigo_doador": "DOA-0001",
      "nome": "Maria Silva (Fictício)",
      "tipo_sanguineo": "O-"
    }
  ],
  "total": 1
}
```
- **Erros possíveis:**
  - `401 Unauthorized` (`UNAUTHORIZED`): token ausente ou inválido.
  - `422 Unprocessable Entity` (`VALIDATION_ERROR`): `tipo_sanguineo` fora da lista válida.

---

### 2.5. `POST /api/v1/bolsas` — Registrar Nova Bolsa Coletada (US09, US10)

- **Acesso:** Exclusivo `OPERADOR`
- **Histórias:** US09, US10
- **Entrada (JSON):**
```json
{
  "doador_id": 10,
  "data_coleta": "2026-11-28T14:20:00Z",
  "volume_ml": 450,
  "responsavel_coleta": "Enf. Carla Souza"
}
```
  - `doador_id`: inteiro positivo, obrigatório.
  - `data_coleta`: datetime ISO 8601 UTC, obrigatório, **não pode ser futura**.
  - `volume_ml`: inteiro, obrigatório, **entre 350 e 500** (inclusive).
  - `responsavel_coleta`: string não vazia (3 a 120 caracteres), obrigatória.
- **Comportamento:**
  - Herda `tipo_sanguineo` do doador e `hemocentro_id` do operador autenticado.
  - Gera `codigo_unico` no padrão `SC-YYYYMMDD-XXXXXX`.
  - Cria a bolsa com `status = "COLETADA"` e `bloqueada = false`.
  - Insere evento `"COLETA_REGISTRADA"` na linha do tempo na mesma transação ACID.
- **Saída (`201 Created`):**
```json
{
  "id": 42,
  "codigo_unico": "SC-20261128-A7F3C9",
  "doador_id": 10,
  "doador_nome": "Maria Silva (Fictício)",
  "hemocentro_id": 1,
  "tipo_sanguineo": "O-",
  "volume_ml": 450,
  "data_coleta": "2026-11-28T14:20:00Z",
  "responsavel_coleta": "Enf. Carla Souza",
  "status": "COLETADA",
  "bloqueada": false,
  "criado_em": "2026-11-28T14:21:05Z"
}
```
- **Erros possíveis:**
  - `401 Unauthorized` (`UNAUTHORIZED`): não autenticado.
  - `403 Forbidden` (`FORBIDDEN`): perfil diferente de `OPERADOR`.
  - `404 Not Found` (`DOADOR_NOT_FOUND`): `doador_id` inexistente ou inativo.
  - `422 Unprocessable Entity` (`VALIDATION_ERROR`): `volume_ml` fora de `[350, 500]`, `data_coleta` futura ou campo obrigatório inválido.

---

### 2.6. `GET /api/v1/bolsas` — Listar Bolsas (US09–US13)

- **Acesso:** `OPERADOR`, `GESTOR`
- **Histórias:** US09, US10, US11, US12, US13
- **Query Params (opcionais):**
  - `status`: `"COLETADA"` | `"APTA"` | `"DESCARTADA"`
  - `tipo_sanguineo`: enum de tipo sanguíneo
  - `codigo`: string (busca parcial ou exata em `codigo_unico`)
- **Saída (`200 OK`):**
```json
{
  "items": [
    {
      "id": 42,
      "codigo_unico": "SC-20261128-A7F3C9",
      "doador_id": 10,
      "doador_nome": "Maria Silva (Fictício)",
      "tipo_sanguineo": "O-",
      "volume_ml": 450,
      "data_coleta": "2026-11-28T14:20:00Z",
      "status": "COLETADA",
      "bloqueada": false
    }
  ],
  "total": 1
}
```
- **Erros possíveis:**
  - `401 Unauthorized` (`UNAUTHORIZED`): não autenticado.
  - `422 Unprocessable Entity` (`VALIDATION_ERROR`): filtro inválido.

---

### 2.7. `GET /api/v1/bolsas/{bolsa_id}` — Detalhes da Bolsa (US09–US13)

- **Acesso:** `OPERADOR`, `GESTOR`
- **Histórias:** US09, US10, US11, US13
- **Path Param:** `bolsa_id` (inteiro positivo).
- **Saída (`200 OK`):**
```json
{
  "id": 42,
  "codigo_unico": "SC-20261128-A7F3C9",
  "doador_id": 10,
  "doador_nome": "Maria Silva (Fictício)",
  "hemocentro_id": 1,
  "tipo_sanguineo": "O-",
  "volume_ml": 450,
  "data_coleta": "2026-11-28T14:20:00Z",
  "responsavel_coleta": "Enf. Carla Souza",
  "status": "APTA",
  "bloqueada": false,
  "triagem": {
    "id": 15,
    "hiv": "NEGATIVO",
    "hepatite_b": "NEGATIVO",
    "hepatite_c": "NEGATIVO",
    "sifilis": "NEGATIVO",
    "chagas": "NEGATIVO",
    "resultado_final": "APTA",
    "observacoes": null,
    "realizada_em": "2026-11-28T16:10:00Z",
    "operador_nome": "Técnico João"
  },
  "criado_em": "2026-11-28T14:21:05Z"
}
```
*(Quando a bolsa ainda está `"COLETADA"`, `"triagem"` retorna `null`.)*
- **Erros possíveis:**
  - `401 Unauthorized` (`UNAUTHORIZED`): não autenticado.
  - `404 Not Found` (`BOLSA_NOT_FOUND`): bolsa não encontrada.

---

### 2.8. `POST /api/v1/bolsas/{bolsa_id}/triagem` — Registrar Triagem Sorológica (US11, US13)

- **Acesso:** Exclusivo `OPERADOR`
- **Histórias:** US11, US13
- **Path Param:** `bolsa_id` (inteiro positivo).
- **Entrada (JSON):**
```json
{
  "hiv": "NEGATIVO",
  "hepatite_b": "NEGATIVO",
  "hepatite_c": "NEGATIVO",
  "sifilis": "NEGATIVO",
  "chagas": "NEGATIVO",
  "observacoes": "Amostra analisada sem intercorrências."
}
```
  - `hiv`, `hepatite_b`, `hepatite_c`, `sifilis`, `chagas`: obrigatórios, valores `"NEGATIVO"` ou `"POSITIVO"`.
  - `observacoes`: string opcional (máx. 500 caracteres).
- **Comportamento (transação ACID):**
  - Verifica se a bolsa existe e se `status == "COLETADA"` e `bloqueada == false`.
  - Todos `"NEGATIVO"` → bolsa muda para `status = "APTA"`, `bloqueada = false`, grava evento `"TRIAGEM_APROVADA"`.
  - Ao menos um `"POSITIVO"` → bolsa muda para `status = "DESCARTADA"`, `bloqueada = true`, grava evento de auditoria `"DESCARTE_AUTOMATICO"` com lista dos marcadores positivos em `detalhes`.
- **Saída (`201 Created`):**
```json
{
  "bolsa_id": 42,
  "codigo_unico": "SC-20261128-A7F3C9",
  "status_bolsa": "DESCARTADA",
  "bloqueada": true,
  "triagem": {
    "id": 15,
    "hiv": "NEGATIVO",
    "hepatite_b": "POSITIVO",
    "hepatite_c": "NEGATIVO",
    "sifilis": "NEGATIVO",
    "chagas": "NEGATIVO",
    "resultado_final": "DESCARTADA",
    "observacoes": "Reagente para Hepatite B.",
    "realizada_em": "2026-11-28T16:10:00Z"
  }
}
```
- **Erros possíveis:**
  - `401 Unauthorized` (`UNAUTHORIZED`): não autenticado.
  - `403 Forbidden` (`FORBIDDEN`): perfil diferente de `OPERADOR`.
  - `404 Not Found` (`BOLSA_NOT_FOUND`): bolsa não encontrada.
  - `409 Conflict` (`BOLSA_BLOQUEADA_OU_JA_TRIADA`): bolsa já está `APTA`, `DESCARTADA` ou `bloqueada = true`.
  - `422 Unprocessable Entity` (`VALIDATION_ERROR`): marcador ausente ou diferente de `NEGATIVO`/`POSITIVO`.

---

### 2.9. `GET /api/v1/bolsas/{bolsa_id}/timeline` — Linha do Tempo Imutável da Bolsa (US12)

- **Acesso:** `OPERADOR`, `GESTOR`
- **História:** US12
- **Path Param:** `bolsa_id` (inteiro positivo).
- **Saída (`200 OK`):** *(sempre ordenada cronologicamente do evento mais antigo ao mais recente)*
```json
{
  "bolsa_id": 42,
  "codigo_unico": "SC-20261128-A7F3C9",
  "status_atual": "DESCARTADA",
  "bloqueada": true,
  "eventos": [
    {
      "id": 101,
      "tipo_evento": "COLETA_REGISTRADA",
      "descricao": "Coleta de 450 ml registrada por Enf. Carla Souza.",
      "detalhes": {
        "volume_ml": 450,
        "tipo_sanguineo": "O-"
      },
      "ator_nome": "Técnico João",
      "ocorrido_em": "2026-11-28T14:21:05Z"
    },
    {
      "id": 102,
      "tipo_evento": "DESCARTE_AUTOMATICO",
      "descricao": "Bolsa descartada e bloqueada automaticamente após triagem sorológica reagente.",
      "detalhes": {
        "marcadores_positivos": ["hepatite_b"]
      },
      "ator_nome": "Técnico João",
      "ocorrido_em": "2026-11-28T16:10:00Z"
    }
  ]
}
```
- **Erros possíveis:**
  - `401 Unauthorized` (`UNAUTHORIZED`): não autenticado.
  - `404 Not Found` (`BOLSA_NOT_FOUND`): bolsa não encontrada.

---

### 2.10. `GET /api/v1/estoque` — Painel de Estoque por Tipo Sanguíneo (US15)

- **Acesso:** Exclusivo `GESTOR`
- **História:** US15
- **Entrada:** Nenhum parâmetro obrigatório (usa o `hemocentro_id` do gestor autenticado).
- **Saída (`200 OK`):** *(sempre retorna os 8 tipos sanguíneos)*
```json
{
  "hemocentro_id": 1,
  "hemocentro_nome": "Hemocentro Central",
  "atualizado_em": "2026-11-28T16:15:00Z",
  "resumo": {
    "total_bolsas_aptas": 18,
    "tipos_criticos": 2,
    "tipos_baixos": 2,
    "tipos_normais": 4
  },
  "itens": [
    {
      "tipo_sanguineo": "O-",
      "quantidade_apta": 1,
      "nivel_critico": 3,
      "nivel_baixo": 6,
      "nivel": "CRITICO"
    },
    {
      "tipo_sanguineo": "O+",
      "quantidade_apta": 5,
      "nivel_critico": 4,
      "nivel_baixo": 8,
      "nivel": "BAIXO"
    },
    {
      "tipo_sanguineo": "A+",
      "quantidade_apta": 12,
      "nivel_critico": 4,
      "nivel_baixo": 8,
      "nivel": "NORMAL"
    }
  ]
}
```
- **Erros possíveis:**
  - `401 Unauthorized` (`UNAUTHORIZED`): não autenticado.
  - `403 Forbidden` (`FORBIDDEN`): perfil diferente de `GESTOR`.

---

## 3. Revisão de Consistência (Histórias × Contrato da API)

Conforme orientado na Etapa 1 (*"revisar o contrato da API contra as histórias e apontar endpoints faltantes ou inconsistentes"*), o contrato foi confrontado com cada critério de aceite das histórias priorizadas:

| História | Requisitos / Critérios | Endpoints que Atendem | Lacunas Identificadas e Resolvidas |
|---|---|---|---|
| **US28** | Login e controle de acesso por perfil | `POST /api/v1/auth/login`, `GET /api/v1/auth/me` | Adicionado `GET /auth/me` (não previsto inicialmente) para o frontend restaurar o usuário logado ao recarregar a página. |
| **US09** | Registrar bolsa vinculada ao doador | `GET /api/v1/doadores`, `POST /api/v1/bolsas` | Adicionado `GET /doadores` para preencher o seletor de doadores na tela de coleta sem precisar digitar IDs numéricos manualmente. |
| **US10** | Código único e QR Code | `POST /api/v1/bolsas`, `GET /api/v1/bolsas/{id}` | Definido formato determinístico `SC-YYYYMMDD-XXXXXX`; QR Code gerado no frontend a partir de `codigo_unico`. |
| **US11 / US13** | Triagem, status `APTA`/`DESCARTADA`, bloqueio e auditoria | `POST /api/v1/bolsas/{id}/triagem`, `GET /api/v1/bolsas/{id}` | Incluído erro explícito `409 Conflict` para impedir qualquer re-triagem ou movimentação de bolsa bloqueada/descartada. |
| **US12** | Linha do tempo cronológica e imutável | `GET /api/v1/bolsas`, `GET /api/v1/bolsas/{id}/timeline` | Adicionado `GET /bolsas` com filtros para permitir buscar/selecionar a bolsa antes de abrir sua timeline; eventos sem rota de `PUT`/`DELETE`. |
| **US15** | Estoque por tipo sanguíneo com nível | `GET /api/v1/estoque` | Garantido o retorno fixo dos 8 tipos sanguíneos (inclusive com `0` bolsas) e regra explícita de contagem apenas para `status = 'APTA' AND bloqueada = false`. |
| **Etapa 2** | Esqueleto ambulante | `GET /health` | Mantido na raiz fora de `/api/v1`, executando `SELECT 1` real no PostgreSQL. |
