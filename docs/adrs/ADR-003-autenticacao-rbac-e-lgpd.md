# ADR-003 — Autenticação, Controle de Acesso (RBAC) e Privacidade (LGPD)

- **Status:** Aceito
- **Data:** 28/11/2026

## Contexto

As histórias **US11** (triagem sorológica) e **US28** (permissões por perfil) estabelecem segurança e controle de acesso rígidos como atributos de qualidade críticos, pois manipulam resultados sensíveis de triagem sorológica e operações que afetam o estoque de sangue apto. Além disso, a Etapa 4 exige aderência à LGPD na modelagem dos dados.

## Decisão

### 1. Autenticação Stateless via JWT
- O login ocorre via `POST /api/v1/auth/login` (e-mail e senha).
- As senhas são armazenadas exclusivamente como *hash* seguro utilizando **bcrypt** (nunca em texto plano nem em logs).
- Após validação, a API emite um **JWT (algoritmo HS256)** assinado com chave secreta injetada via variável de ambiente (`JWT_SECRET_KEY`) e tempo de expiração configurável (`JWT_EXPIRES_MINUTES`, padrão `480` = 8 horas).
- O *payload* do token carrega apenas o estritamente necessário: `sub` (ID do usuário), `perfil` (`OPERADOR` ou `GESTOR`), `hemocentro_id` e `exp`.

### 2. Autorização por Perfil (RBAC)
No escopo do protótipo, existem dois perfis ativos com segregação estrita aplicada por dependências (`Depends`) do FastAPI na camada de *Router*:

| Recurso / Endpoint | `OPERADOR` | `GESTOR` | Público |
|---|---|---|---|
| `GET /health` | ✅ | ✅ | ✅ |
| `POST /api/v1/auth/login` | ✅ | ✅ | ✅ |
| `GET /api/v1/auth/me` | ✅ | ✅ | ❌ (`401`) |
| `GET /api/v1/doadores` | ✅ | ✅ | ❌ (`401`) |
| `POST /api/v1/bolsas` (Registrar coleta — US09/10) | ✅ | ❌ (`403`) | ❌ (`401`) |
| `GET /api/v1/bolsas` e `GET /api/v1/bolsas/{id}` | ✅ | ✅ | ❌ (`401`) |
| `POST /api/v1/bolsas/{id}/triagem` (Triagem — US11/13) | ✅ | ❌ (`403`) | ❌ (`401`) |
| `GET /api/v1/bolsas/{id}/timeline` (Linha do tempo — US12) | ✅ | ✅ | ❌ (`401`) |
| `GET /api/v1/estoque` (Painel de estoque — US15) | ❌ (`403`) | ✅ | ❌ (`401`) |

*(Perfis `DOADOR`, `HOSPITAL` e `ADMIN` pertencem ao sistema completo e serão adicionados quando suas respectivas histórias entrarem em escopo.)*

### 3. Minimização de Dados e LGPD
- **Dados fictícios apenas:** todos os usuários e doadores de teste (*seeds*) utilizam nomes, e-mails e documentos fictícios; nenhum dado pessoal real pode ser usado no código, no banco ou em prompts de IA.
- **Minimização na tabela de doadores:** no protótipo (onde a coleta exige apenas identificar o doador e herdar seu tipo sanguíneo), armazenam-se apenas `id`, `nome`, `tipo_sanguineo`, `codigo_doador` (ex.: `DOA-0001`) e `ativo`. CPF completo, endereço, telefone e e-mail pessoal do doador **não** são armazenados nesta fase por não serem necessários às histórias do recorte (US09–US15).
- **Sigilo sorológico:** resultados individuais da triagem (`hiv`, `hepatite_b`, `hepatite_c`, `sifilis`, `chagas`) ficam restritos aos endpoints autenticados de detalhe/timeline da bolsa, nunca expostos no painel agregado de estoque (`GET /api/v1/estoque`).

## Consequências

- **Ganhos:** API *stateless* compatível com hibernação/reinício do Render (o token não se perde em memória do servidor), separação clara de responsabilidades entre perfis e conformidade direta com a minimização de dados da LGPD.
- **Custos aceitos:** tokens emitidos permanecem válidos até expirarem (sem *blacklist* de revogação imediata no MVP); mitigado por expiração curta (8h) e rotação de `JWT_SECRET_KEY` em caso de incidente.
